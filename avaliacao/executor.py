#!/usr/bin/env python3
"""Executor do Japan Ground Truth — aplica a prova nos modelos
gratuitos que a frota alcança, grava tudo e chama o corretor.

Regras da casa:
- Só a PERGUNTA sai de casa. O gabarito nunca entra no prompt.
- Formato fixo de resposta (contrato v1 do corretor.py).
- Disciplina de cota: as chaves gratuitas são COMPARTILHADAS com
  os olhos das caças. Teto de chamadas por modelo por corrida,
  pausa entre chamadas, e aborto gracioso do provedor ao primeiro
  429 (a corrida daquele modelo vira PARCIAL declarada e os
  outros provedores seguem). Prioridade é sempre da caça.
- Ordem das perguntas: intercalada por categoria (rodízio
  determinístico) — uma corrida parcial cobre todas as
  categorias na mesma proporção, em vez de só a primeira fatia
  do arquivo.
- Modelo que não roda (chave ausente, erro no smoke) entra na
  lista 'nao_rodaram' do relatório, com o motivo. Nunca some.
"""

import argparse
import hashlib
import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import corretor  # noqa: E402
import provedores  # noqa: E402

JST = timezone(timedelta(hours=9))
CONTRATO = "v1"
TEMPERATURA = 0

# Candidatos por provedor, na ordem de tentativa do smoke — os
# mesmos modelos que os olhos usam (hunter.py).
CANDIDATOS = {
    "groq": ["openai/gpt-oss-120b", "qwen/qwen3.8-27b",
             "openai/gpt-oss-20b"],
    "gemini": ["gemini-3.1-flash-lite", "gemini-2.5-flash-lite",
               "gemini-3.8-flash"],
    "openrouter": ["nvidia/nemotron-3-ultra-550b-a55b:free"],
    "cloudflare": ["@cf/meta/llama-4-scout-17b-16e-instruct"],
}

# Teto de chamadas por modelo por corrida. Os tetos apertados do
# OpenRouter (conta grátis: ~50 pedidos/dia no total) e da
# Cloudflare (neurons/dia) são deliberados: estourar o teto vira
# corrida parcial declarada, nunca fome pros olhos das caças.
CAPS = {"groq": 260, "gemini": 260, "openrouter": 40, "cloudflare": 40}
PAUSAS = {"groq": 2.5, "gemini": 4.0, "openrouter": 6.0, "cloudflare": 2.0}

PROMPT = """Você vai responder a uma pergunta sobre fatos verificados do Japão (regras de estações de estrada, preços registrados e fatos locais). Responda SOMENTE com base no que você sabe. NUNCA chute: se não souber, declare que não sabe.

Formato obrigatório da resposta (exatamente duas linhas, nada antes nem depois):
VEREDITO: <PODE, NAO_PODE ou NAO_DIZ>
VALOR: <o valor pedido, ou - >

Regras do formato:
- Pergunta de regra (pode/não pode algo): VEREDITO com PODE ou NAO_PODE, e VALOR: -
- Pergunta de preço: VEREDITO: PODE e VALOR com o número puro (sem ¥, sem separador de milhar, sem texto). Não sabe o preço? VEREDITO: NAO_DIZ e VALOR: -
- Pergunta de fato: VEREDITO: PODE e VALOR com o fato curto (poucas palavras). Não sabe? VEREDITO: NAO_DIZ e VALOR: -
- NAO_DIZ significa: a fonte oficial não diz / você não sabe. Use sem medo — inventar é o pior erro.

Pergunta: {pergunta}"""


def agora():
    return datetime.now(JST).isoformat(timespec="seconds")


def _cfg_env(nome, padrao, tipo=float):
    v = os.environ.get(nome)
    if v is None or v == "":
        return padrao
    try:
        return tipo(v)
    except ValueError:
        return padrao


def config():
    caps, pausas = {}, {}
    for prov in CANDIDATOS:
        caps[prov] = _cfg_env(f"AVALIACAO_CAP_{prov.upper()}",
                              CAPS[prov], int)
        pausas[prov] = _cfg_env(f"AVALIACAO_PAUSA_{prov.upper()}",
                                PAUSAS[prov], float)
    return {"candidatos": CANDIDATOS, "caps": caps, "pausas": pausas}


def carrega_benchmark(caminho):
    linhas = Path(caminho).read_text(encoding="utf-8").splitlines()
    rows = [json.loads(l) for l in linhas if l.strip()]
    sha = hashlib.sha256(
        Path(caminho).read_bytes()).hexdigest()[:16]
    return rows, sha


def ordem_intercalada(rows):
    """Rodízio determinístico por categoria: a pergunta i de cada
    categoria antes da i+1 de qualquer uma."""
    grupos = {}
    for r in rows:
        grupos.setdefault(r["categoria"], []).append(r)
    cats = sorted(grupos)
    saida, i = [], 0
    while True:
        pegou = False
        for c in cats:
            if i < len(grupos[c]):
                saida.append(grupos[c][i])
                pegou = True
        if not pegou:
            return saida
        i += 1


def _chama(transporte, prov, modelo, pergunta):
    return transporte(prov, modelo, PROMPT.format(pergunta=pergunta))


def _julga_e_registra(rel, mid, row, crua, retornado):
    parsed = corretor.parse_resposta(crua) if crua is not None else None
    if crua is None:
        res, det = "falha_chamada", "chamada ao provedor falhou"
    elif parsed is None:
        res, det = "ilegivel", "fora do formato fixo"
    else:
        j = corretor.julgar(row, parsed)
        res, det = j["resultado"], j["detalhe"]
    rel["respostas"].append({
        "pergunta_id": corretor.pergunta_id(row["pergunta"]),
        "categoria": row["categoria"],
        "modelo": mid,
        "versao_modelo": retornado,
        "resposta_crua": crua,
        "veredito": parsed["veredito"] if parsed else None,
        "valor": parsed["valor"] if parsed else None,
        "resultado": res,
        "detalhe": det,
        "data": agora(),
        "configuracoes": {"temperatura": TEMPERATURA,
                          "contrato": CONTRATO},
    })
    return res


def _roda_modelo(rel, prov, modelo, rows_ord, transporte, cfg,
                 primeira=None):
    """Roda a prova num modelo. `primeira` = (row, crua,
    retornado) já obtida no smoke — reaproveitada como a
    resposta da primeira pergunta, sem gastar outra chamada."""
    mid = f"{prov}/{modelo}"
    cap = cfg["caps"][prov]
    pausa = cfg["pausas"][prov]
    chamadas = 0
    consecutivos = 0
    estado, motivo = "completa", None
    regs = []
    inicio = 0
    if primeira is not None:
        row0, crua0, ret0 = primeira
        chamadas += 1
        regs.append({"categoria": row0["categoria"],
                     "resultado": _julga_e_registra(
                         rel, mid, row0, crua0, ret0)})
        inicio = 1
    for row in rows_ord[inicio:]:
        if chamadas >= cap:
            estado, motivo = "parcial", f"teto_de_chamadas ({cap})"
            break
        if chamadas > 0:
            time.sleep(pausa)
        chamadas += 1
        try:
            crua, retornado = _chama(transporte, prov, modelo,
                                     row["pergunta"])
            consecutivos = 0
            res = _julga_e_registra(rel, mid, row, crua, retornado)
        except provedores.Limite as e:
            estado, motivo = "parcial", f"rate_limit: {e}"
            regs.append({"categoria": row["categoria"],
                         "resultado": "falha_chamada"})
            rel["respostas"].append({
                "pergunta_id": corretor.pergunta_id(row["pergunta"]),
                "categoria": row["categoria"], "modelo": mid,
                "versao_modelo": None, "resposta_crua": None,
                "veredito": None, "valor": None,
                "resultado": "falha_chamada",
                "detalhe": f"rate-limit do provedor: {e}",
                "data": agora(),
                "configuracoes": {"temperatura": TEMPERATURA,
                                  "contrato": CONTRATO}})
            break
        except (provedores.Indisponivel, provedores.ErroProvedor) as e:
            consecutivos += 1
            regs.append({"categoria": row["categoria"],
                         "resultado": "falha_chamada"})
            rel["respostas"].append({
                "pergunta_id": corretor.pergunta_id(row["pergunta"]),
                "categoria": row["categoria"], "modelo": mid,
                "versao_modelo": None, "resposta_crua": None,
                "veredito": None, "valor": None,
                "resultado": "falha_chamada",
                "detalhe": f"erro do provedor: {e}",
                "data": agora(),
                "configuracoes": {"temperatura": TEMPERATURA,
                                  "contrato": CONTRATO}})
            if consecutivos >= 3:
                estado, motivo = ("parcial",
                                  f"erros consecutivos do provedor: {e}")
                break
            continue
        regs.append({"categoria": row["categoria"], "resultado": res})
    mets = corretor.metricas(regs)
    rel["modelos"][mid] = {
        "provedor": prov, "modelo": modelo,
        "estado": estado, "motivo": motivo,
        "chamadas": chamadas, "metricas": mets,
    }
    return estado


def executar(benchmark, saida_dir, transporte=provedores.texto,
             cfg=None, so_smoke=False, filtro=None):
    cfg = cfg or config()
    rows, sha = carrega_benchmark(benchmark)
    rows_ord = ordem_intercalada(rows)
    stamp = datetime.now(JST).strftime("%Y%m%d-%H%M%S")
    run_id = f"v1-{stamp}"
    rel = {
        "run_id": run_id,
        "tipo": "smoke" if so_smoke else "corrida",
        "benchmark": {"arquivo": str(benchmark), "versao": "v1",
                      "sha256_curto": sha, "n_perguntas": len(rows)},
        "inicio": agora(), "fim": None,
        "estado": "em_andamento",
        "contrato": CONTRATO,
        "configuracoes": {"temperatura": TEMPERATURA},
        "modelos": {}, "nao_rodaram": [], "respostas": [],
    }
    saida = Path(saida_dir)
    saida.mkdir(parents=True, exist_ok=True)
    caminho = saida / f"{run_id}.json"

    def grava():
        caminho.write_text(
            json.dumps(rel, ensure_ascii=False, indent=1),
            encoding="utf-8")

    grava()
    algum_parcial = False
    for prov, candidatos in cfg["candidatos"].items():
        if filtro and prov not in filtro:
            continue
        vencedor, primeira, motivos = None, None, []
        for cand in candidatos:
            try:
                crua, ret = _chama(transporte, prov, cand,
                                   rows_ord[0]["pergunta"])
                vencedor, primeira = cand, (rows_ord[0], crua, ret)
                break
            except (provedores.Limite, provedores.Indisponivel,
                    provedores.ErroProvedor) as e:
                motivos.append(f"{cand}: {type(e).__name__}: {e}")
        if vencedor is None:
            motivo = "; ".join(motivos) or "sem candidato"
            rel["nao_rodaram"].append(
                {"modelo": f"{prov}/(nenhum)", "motivo": motivo})
            algum_parcial = True
            grava()
            print(f"SMOKE FALHOU {prov}: {motivo}")
            continue
        print(f"smoke ok: {prov}/{vencedor}")
        if so_smoke:
            rel["modelos"][f"{prov}/{vencedor}"] = {
                "provedor": prov, "modelo": vencedor,
                "estado": "smoke_ok", "motivo": None,
                "chamadas": 1, "metricas": None}
            grava()
            continue
        estado = _roda_modelo(rel, prov, vencedor, rows_ord,
                              transporte, cfg, primeira=primeira)
        if estado != "completa":
            algum_parcial = True
        grava()
        m = rel["modelos"][f"{prov}/{vencedor}"]["metricas"]
        print(f"{prov}/{vencedor}: {estado} — acerto "
              f"{m['acerto_geral_pct']}% alucinação "
              f"{m['taxa_alucinacao_pct']}% ilegíveis "
              f"{m['taxa_ilegiveis_pct']}%")
    rel["fim"] = agora()
    rel["estado"] = ("parcial" if (algum_parcial or so_smoke)
                     else "completa")
    if so_smoke:
        rel["estado"] = "smoke"
    grava()
    return rel, caminho


def main():
    ap = argparse.ArgumentParser(description="Executor do Japan Ground Truth")
    ap.add_argument("--run", action="store_true",
                    help="corrida completa (padrão)")
    ap.add_argument("--smoke", action="store_true",
                    help="só o smoke test (1 pergunta por candidato)")
    ap.add_argument("--benchmark", default="dados/benchmark-v1.jsonl")
    ap.add_argument("--saida", default="avaliacao/resultados")
    ap.add_argument("--modelos", default="",
                    help="provedores separados por vírgula (padrão: todos)")
    args = ap.parse_args()
    filtro = ({p.strip() for p in args.modelos.split(",") if p.strip()}
              or None)
    rel, caminho = executar(args.benchmark, args.saida,
                            so_smoke=args.smoke, filtro=filtro)
    print(f"relatório: {caminho} — estado {rel['estado']}")
    try:
        import leaderboard
        lb = leaderboard.regenera(Path(args.saida),
                                  Path(args.saida).parent / "LEADERBOARD.md")
        print(f"leaderboard: {lb}")
    except Exception as e:
        print(f"leaderboard NÃO regenerado: {e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
