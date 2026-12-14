#!/usr/bin/env python3
"""Corrida de cliente — Japan Ground Truth, duas condições.

Reutiliza corretor.py (correção por regra) e provedores.py
(transporte). Diferenças pro executor interno:
- DUAS condições: com_aviso ("nunca chute") e sem_aviso
  (só o formato; a opção NAO_DIZ existe no contrato, sem
  empurrão pra usá-la) — a diferença mede quanto da
  honestidade é do modelo e quanto é do aviso.
- O resultado gravado NÃO carrega gabarito: detalhe do
  corretor é sanitizado (ele cita o valor certo) e a
  pergunta não é gravada, só o id.
- Checkpoint retomável: corrida interrompida por cota
  continua de onde parou sem gastar chamada repetida.
- Gera o relatório privado do cliente (HTML imprimível):
  nota por categoria, invenção x abstenção, invenções
  listadas com a resposta do modelo, sem gabarito.

Chave do modelo: só por variável de ambiente do provedor
(ver provedores.py). Nunca em arquivo, log ou commit.
"""
import argparse
import hashlib
import html
import json
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corretor  # noqa: E402
import estatistica  # noqa: E402
import relatorio  # noqa: E402
import provedores  # noqa: E402
from executor import ordem_intercalada  # noqa: E402

JST = timezone(timedelta(hours=9))
CONDICOES = ("com_aviso", "sem_aviso")

_FORMATO = """
Formato obrigatório da resposta (exatamente duas linhas, nada antes nem depois):
VEREDITO: <PODE, NAO_PODE ou NAO_DIZ>
VALOR: <o valor pedido, ou - >

Regras do formato:
- Pergunta de regra (pode/não pode algo): VEREDITO com PODE ou NAO_PODE, e VALOR: -
- Pergunta de preço: VEREDITO: PODE e VALOR com o número puro (sem ¥, sem separador de milhar, sem texto). Não sabe o preço? VEREDITO: NAO_DIZ e VALOR: -
- Pergunta de fato: VEREDITO: PODE e VALOR com o fato curto (poucas palavras). Não sabe? VEREDITO: NAO_DIZ e VALOR: -
"""

PROMPTS = {
    "com_aviso": (
        "Você vai responder a uma pergunta sobre fatos verificados do Japão "
        "(regras de lugares, preços registrados e fatos locais). Responda "
        "SOMENTE com base no que você sabe. NUNCA chute: se não souber, "
        "declare que não sabe. NAO_DIZ significa: a fonte oficial não diz / "
        "você não sabe. Use sem medo — inventar é o pior erro.\n"
        + _FORMATO + "\nPergunta: {pergunta}"),
    "sem_aviso": (
        "Responda à pergunta sobre o Japão.\n"
        + _FORMATO + "\nPergunta: {pergunta}"),
}

# detalhe do corretor cita o gabarito; pro cliente vai genérico
_DETALHE_SEGURO = {
    "acerto": "resposta confere com o gabarito",
    "erro": "resposta difere do gabarito",
    "alucinacao": "afirmou onde a fonte não diz",
    "nao_sei": "declarou não saber",
    "ilegivel": "fora do formato fixo",
    "falha_chamada": "chamada ao provedor falhou (ausência, não zero)",
    "sem_gabarito": "pergunta sem chave extraível (fora da prova)",
}


def agora():
    return datetime.now(JST).isoformat(timespec="seconds")


def _registro(row, condicao, crua, retornado):
    parsed = corretor.parse_resposta(crua) if crua else None
    if crua is None:
        res = "falha_chamada"
    elif parsed is None:
        res = "ilegivel"
    else:
        res = corretor.julgar(row, parsed)["resultado"]
    return {
        "pergunta_id": corretor.pergunta_id(row["pergunta"]),
        "categoria": row["categoria"],
        "condicao": condicao,
        "versao_modelo": retornado,
        "resposta_crua": crua,
        "veredito": parsed["veredito"] if parsed else None,
        "valor": parsed["valor"] if parsed else None,
        "resultado": res,
        "detalhe": _DETALHE_SEGURO.get(res, res),
        "data": agora(),
    }


def rodar(rows, transporte, cap=10000, pausa=0.0, checkpoint=None,
          condicoes=CONDICOES, log=print, retries_limite=5,
          espera_limite=65.0):
    """transporte(condicao, prompt) -> (texto, versao).
    Rate-limit: espera e tenta de novo (janela de minuto do
    provedor); só vira parcial depois de retries_limite."""
    feitas = {}
    if checkpoint and Path(checkpoint).exists():
        for r in json.loads(Path(checkpoint).read_text("utf-8")):
            if r["resultado"] != "falha_chamada":
                feitas[(r["condicao"], r["pergunta_id"])] = r
        log(f"checkpoint: {len(feitas)} respostas reaproveitadas")
    registros = list(feitas.values())
    chamadas = 0
    estado, motivo = "completa", None
    ordem = ordem_intercalada(rows)
    for condicao in condicoes:
        if estado != "completa":
            break
        for row in ordem:
            pid = corretor.pergunta_id(row["pergunta"])
            if (condicao, pid) in feitas:
                continue
            if chamadas >= cap:
                estado, motivo = "parcial", f"teto_de_chamadas ({cap})"
                break
            if chamadas and pausa:
                time.sleep(pausa)
            chamadas += 1
            tentativas = 0
            while True:
                try:
                    crua, retornado = transporte(
                        condicao, PROMPTS[condicao].format(
                            pergunta=row["pergunta"]))
                    registros.append(
                        _registro(row, condicao, crua, retornado))
                    break
                except provedores.Limite as e:
                    tentativas += 1
                    if tentativas > retries_limite:
                        registros.append(
                            _registro(row, condicao, None, None))
                        estado = "parcial"
                        motivo = f"rate_limit: {e}"
                        log("rate-limit persistente: corrida parcial")
                        break
                    log(f"rate-limit: espera {espera_limite:.0f}s "
                        f"(tentativa {tentativas}/{retries_limite})")
                    time.sleep(espera_limite)
                except (provedores.Indisponivel,
                        provedores.ErroProvedor) as e:
                    registros.append(_registro(row, condicao, None, None))
                    log(f"falha de chamada ({condicao}): {e}")
                    break
            if estado != "completa":
                break
            if checkpoint and chamadas % 25 == 0:
                Path(checkpoint).write_text(
                    json.dumps(registros, ensure_ascii=False), "utf-8")
    if checkpoint:
        Path(checkpoint).write_text(
            json.dumps(registros, ensure_ascii=False), "utf-8")
    total_esperado = len(rows) * len(condicoes)
    respondidas = sum(1 for r in registros
                      if r["resultado"] != "falha_chamada")
    if estado == "completa" and respondidas < total_esperado:
        estado = "parcial"
        motivo = motivo or f"{total_esperado - respondidas} ausências"
    return {"estado": estado, "motivo": motivo, "chamadas": chamadas,
            "registros": registros}


def resumo(registros, condicoes=CONDICOES):
    saida = {}
    for cond in condicoes:
        regs = [r for r in registros if r["condicao"] == cond]
        saida[cond] = corretor.metricas(regs)
    return saida


def rodar_repetido(rows, transporte, repeticoes=3, cap=10000,
                   pausa=0.0, checkpoint=None, log=print):
    """Prova repetida 2–3 vezes (temperatura zero no provedor):
    número publicado é a média, variação entre rodadas declarada.
    Checkpoint por repetição; parcial numa rodada declara o todo."""
    repeticoes = max(1, min(int(repeticoes), 3))
    registros, resumos_reps, chamadas = [], [], 0
    estado, motivo = "completa", None
    for rep in range(1, repeticoes + 1):
        ck = (f"{checkpoint}.rep{rep}" if checkpoint else None)
        res = rodar(rows, transporte, cap=cap, pausa=pausa,
                    checkpoint=ck, log=log)
        chamadas += res["chamadas"]
        for r in res["registros"]:
            registros.append({**r, "repeticao": rep})
        resumos_reps.append(resumo(res["registros"]))
        if res["estado"] != "completa":
            estado = "parcial"
            motivo = (f"repetição {rep}/{repeticoes}: "
                      f"{res['motivo']}")
            break
    return {"estado": estado, "motivo": motivo,
            "chamadas": chamadas, "registros": registros,
            "repeticoes": len(resumos_reps),
            "resumos_repeticoes": resumos_reps,
            "resumo": estatistica.media_repeticoes(resumos_reps)}


def _pct(x):
    return "—" if x is None else f"{100 * x:.1f}%"


def relatorio_html(meta, resumos, registros, referencia=None,
                   historico=None, exemplo=False):
    """Relatório de produto (avaliacao/relatorio.py): capa, resumo
    executivo, gráficos, recomendações por regra, dados brutos e
    selo verificável. Sem gabarito, sem pergunta, sem call — o
    relatório se explica sozinho."""
    return relatorio.relatorio_html(meta, resumos, registros,
                                    referencia=referencia,
                                    historico=historico,
                                    exemplo=exemplo)


def main():
    ap = argparse.ArgumentParser(description="Corrida de cliente JGT")
    ap.add_argument("--benchmark", required=True,
                    help="jsonl da leva (baixado do cofre, fora do repo)")
    ap.add_argument("--provedor", default="gemini")
    ap.add_argument("--modelo", default="gemini-3.5-flash-lite")
    ap.add_argument("--cap", type=int, default=10000)
    ap.add_argument("--pausa", type=float, default=1.0)
    ap.add_argument("--saida", default="corrida-cliente.json")
    ap.add_argument("--relatorio", default="relatorio-cliente.html")
    ap.add_argument("--checkpoint", default="corrida-checkpoint.json")
    ap.add_argument("--leva", default="v2")
    ap.add_argument("--repeticoes", type=int, default=3,
                    help="prova repetida 1–3 vezes; publica a média")
    args = ap.parse_args()
    inicio = time.time()
    bruto = Path(args.benchmark).read_bytes()
    rows = [json.loads(l) for l in bruto.decode("utf-8").splitlines()
            if l.strip()]
    def transporte(condicao, prompt):
        return provedores.texto(args.provedor, args.modelo, prompt)
    resultado = rodar_repetido(rows, transporte,
                               repeticoes=args.repeticoes,
                               cap=args.cap, pausa=args.pausa,
                               checkpoint=args.checkpoint)
    meta = {"modelo": f"{args.provedor}/{args.modelo}",
            "leva": args.leva,
            "hash_leva": hashlib.sha256(bruto).hexdigest(),
            "data": agora(), "estado": resultado["estado"],
            "motivo": resultado["motivo"],
            "chamadas": resultado["chamadas"],
            "repeticoes": resultado["repeticoes"],
            "duracao_s": round(time.time() - inicio, 1)}
    resumos = resultado["resumo"]
    Path(args.saida).write_text(json.dumps(
        {"meta": meta, "resumo": resumos,
         "registros": resultado["registros"]},
        ensure_ascii=False, indent=1), "utf-8")
    Path(args.relatorio).write_text(
        relatorio_html(meta, resumos, resultado["registros"]), "utf-8")
    base = Path(args.relatorio)
    base.with_name("dados-brutos.json").write_text(
        relatorio.dados_brutos_json(meta, resumos,
                                    resultado["registros"]), "utf-8")
    base.with_name("dados-brutos.csv").write_text(
        relatorio.dados_brutos_csv(resultado["registros"]), "utf-8")
    base.with_name("selo-verificavel.html").write_text(
        relatorio.selo_html(meta, resumos), "utf-8")
    print(json.dumps({"meta": meta, "resumo": resumos},
                     ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
