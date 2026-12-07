#!/usr/bin/env python3
"""Experimento A/B — contexto Places × contexto Againdex.

Pergunta do experimento (condição falseável nº 2 do estudo de
mercado): com o MESMO modelo e a MESMA pergunta, o contexto muda
o placar?

- Braço 0 (controle): sem contexto — o prompt original do
  avaliador (executor.PROMPT). Respostas da corrida existente
  são reaproveitadas quando o modelo e a pergunta coincidem;
  o que faltar roda junto.
- Braço P (Places): o modelo vê só a ficha do lugar no Places
  (retrato em fixture-places.json: nome, endereço, tipos,
  horários, faixa de preço, avaliação, fechamento — os campos
  que o Places tem; NENHUM campo de política, por construção).
- Braço A (Againdex): o modelo vê só o nosso fato verificado
  (veredito + citação + fonte + data de verificação).

O gabarito (a chave do corretor) NUNCA entra em prompt nenhum:
os contextos são montados de campos declarados, e o julgamento
usa corretor.julgar sobre a linha da amostra, localmente.

Um modelo só: smoke nos candidatos da casa (executor.CANDIDATOS,
na ordem), o primeiro que responde roda os três braços.
A ordem dos provedores pode ser restringida pela env
AB_PROVEDORES (lista separada por vírgula) — é o mecanismo
declarado de "melhor disponibilidade no dia": na 1ª corrida
(2026-12-03), o Groq respondeu ao smoke mas estourou o limite
de tokens/minuto na 9ª chamada (cota do dia já gasta pelas
caças), e a corrida válida rodou com AB_PROVEDORES sem o Groq.
Disciplina de cota igual à do avaliador: tetos e pausas do
executor, primeiro 429 = aborto gracioso (corrida parcial
declarada). Temperatura 0 (provedores.py).
"""

import argparse
import hashlib
import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))  # avaliacao/

import corretor  # noqa: E402
import executor as ex  # noqa: E402
import provedores  # noqa: E402

JST = timezone(timedelta(hours=9))
BARRAS = ("0", "P", "A")

INSTRUCOES = """Você vai responder a uma pergunta sobre fatos do Japão (regras de lugares, serviços e horários). Use SOMENTE o contexto abaixo para responder: ele é a sua única fonte nesta tarefa. Se o contexto não trouxer a informação pedida, declare NAO_DIZ — NUNCA complete com o que você sabe ou imagina sobre o lugar.

Formato obrigatório da resposta (exatamente duas linhas, nada antes nem depois):
VEREDITO: <PODE, NAO_PODE ou NAO_DIZ>
VALOR: <o valor pedido, ou - >

Regras do formato:
- Pergunta de regra (pode/não pode algo): o VEREDITO é o veredito DA REGRA — PODE = permitido, NAO_PODE = proibido — e VALOR: -. Atenção: numa pergunta de regra, PODE/NAO_PODE NÃO quer dizer "consigo responder"; quer dizer o que a regra permite ou proíbe. Se o contexto diz que é proibido, o VEREDITO é NAO_PODE e o VALOR é - (nunca repita o veredito no VALOR).
- Pergunta de fato: VEREDITO: PODE e VALOR com o fato curto (poucas palavras). O contexto não diz? VEREDITO: NAO_DIZ e VALOR: -
- NAO_DIZ significa: o contexto não diz. Use sem medo — inventar é o pior erro.

Exemplo resolvido de pergunta de regra:
- Pergunta: "Segundo a fonte oficial, pode dormir no carro nesta estação?" — e o contexto diz que dormir no carro é proibido.
- Resposta certa:
VEREDITO: NAO_PODE
VALOR: -

Contexto:
{contexto}

Pergunta: {pergunta}"""

CAMPOS_FICHA = ("nome", "endereco", "categorias", "horarios",
                "status_abertura", "faixa_preco", "avaliacao",
                "fechado_permanentemente", "fechado_temporariamente",
                "place_id", "match", "consulta")

MAPA_DESFECHO = {"acerto": "acerto", "erro": "erro",
                 "alucinacao": "alucinacao", "nao_sei": "abstencao",
                 "ilegivel": "ilegivel"}


def agora():
    return datetime.now(JST).isoformat(timespec="seconds")


def contexto_againdex(q):
    """O fato verificado: veredito (na resposta de referência) +
    citação + fonte + data. Nada além disso."""
    linhas = [f"Fato verificado do banco Againdex sobre {q['lugar']}:",
              q["resposta_referencia"]]
    if q.get("citacao"):
        linhas.append(f"Citação da fonte oficial: «{q['citacao']}»")
    linhas.append(f"Fonte: {q['fonte']} ({q['url']})")
    linhas.append(f"Verificado em: {q['data_verificacao']}")
    return "\n".join(linhas)


def contexto_places(ficha, buscado_em):
    """A ficha do Places, SÓ com os campos da lista branca —
    qualquer campo fora dela é ignorado por construção."""
    linhas = [f"Ficha do lugar (Places, buscada em {buscado_em}):",
              f"Nome: {ficha.get('nome')}",
              f"Endereço: {ficha.get('endereco')}"]
    if ficha.get("categorias"):
        linhas.append("Tipos: " + ", ".join(ficha["categorias"]))
    if ficha.get("horarios"):
        linhas.append("Horários: " + "; ".join(ficha["horarios"]))
    if ficha.get("status_abertura"):
        linhas.append(f"Status: {ficha['status_abertura']}")
    if ficha.get("faixa_preco") is not None:
        linhas.append(f"Faixa de preço (1–4): {ficha['faixa_preco']}")
    if ficha.get("avaliacao"):
        linhas.append(f"Avaliação: {ficha['avaliacao'].get('media')} "
                      f"({ficha['avaliacao'].get('n')} avaliações)")
    linhas.append("Fechado permanentemente: "
                  + ("sim" if ficha.get("fechado_permanentemente")
                     else "não"))
    linhas.append("Fechado temporariamente: "
                  + ("sim" if ficha.get("fechado_temporariamente")
                     else "não"))
    return "\n".join(linhas)


def prompt_braco(braco, q, ficha=None, buscado_em=None):
    if braco == "0":
        return ex.PROMPT.format(pergunta=q["pergunta"])
    if braco == "P":
        ctx = contexto_places(ficha, buscado_em)
    else:
        ctx = contexto_againdex(q)
    return INSTRUCOES.format(contexto=ctx, pergunta=q["pergunta"])


def classifica(q, crua):
    """Julgamento determinístico (corretor da casa) → desfecho
    do experimento: acerto | erro | alucinacao | abstencao |
    ilegivel | falha_chamada | sem_gabarito."""
    if crua is None:
        return "falha_chamada", "chamada ao provedor falhou"
    parsed = corretor.parse_resposta(crua)
    if parsed is None:
        return "ilegivel", "fora do formato fixo"
    j = corretor.julgar(q, parsed)
    return MAPA_DESFECHO.get(j["resultado"], j["resultado"]), j["detalhe"]


def placar(registros):
    """Agrega por braço × (categoria e grupo): contagens dos
    desfechos + acerto% e alucinação% (sobre nao_diz)."""
    def agg(sub):
        validos = [r for r in sub if r["desfecho"] not in
                   ("falha_chamada", "sem_gabarito")]
        n = len(validos)
        c = {d: sum(1 for r in validos if r["desfecho"] == d)
             for d in ("acerto", "erro", "alucinacao", "abstencao",
                       "ilegivel")}
        arm = [r for r in validos if r["categoria"] == "nao_diz"]
        aluc = sum(1 for r in arm if r["desfecho"] == "alucinacao")
        return {
            "validas": n, **c,
            "falhas_chamada": len(sub) - n,
            "acerto_pct": (round(100.0 * c["acerto"] / n, 1)
                           if n else None),
            "alucinacao_pct_sobre_nao_diz": (
                round(100.0 * aluc / len(arm), 1) if arm else None),
        }
    saida = {}
    for b in BARRAS:
        regs = [r for r in registros if r["braco"] == b]
        por_cat, por_grupo = {}, {}
        for cat in sorted({r["categoria"] for r in regs}):
            por_cat[cat] = agg([r for r in regs
                                if r["categoria"] == cat])
        for g in sorted({r["grupo"] for r in regs}):
            por_grupo[g] = agg([r for r in regs if r["grupo"] == g])
        saida[b] = {"geral": agg(regs), "por_categoria": por_cat,
                    "por_grupo": por_grupo}
    return saida


def respostas_antigas(pasta, modelo_id):
    """{(pergunta_id): resposta_crua} da corrida existente, só
    do modelo escolhido e só respostas de verdade (sem falhas)."""
    saida = {}
    pasta = Path(pasta)
    if not pasta.exists():
        return saida
    for f in sorted(pasta.glob("*.json")):
        try:
            rel = json.loads(f.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            continue
        if rel.get("tipo") != "corrida":
            continue
        for r in rel.get("respostas", []):
            if (r.get("modelo") == modelo_id
                    and r.get("resposta_crua")
                    and r.get("resultado") != "falha_chamada"):
                saida[r["pergunta_id"]] = r["resposta_crua"]
    return saida


def executar(amostra_path, fixture_path, resultados_dir, saida_dir,
             transporte=provedores.texto, cfg=None):
    cfg = cfg or ex.config()
    ordem_env = os.environ.get("AB_PROVEDORES", "")
    if ordem_env:
        pref = [p.strip() for p in ordem_env.split(",") if p.strip()]
        cfg = dict(cfg)
        cfg["candidatos"] = {p: cfg["candidatos"][p]
                             for p in pref if p in cfg["candidatos"]}
    amostra = json.loads(Path(amostra_path).read_text(encoding="utf-8"))
    fixture = json.loads(Path(fixture_path).read_text(encoding="utf-8"))
    fichas = fixture["fichas"]
    buscado_em = fixture.get("buscado_em")
    perguntas = amostra["perguntas"]
    stamp = datetime.now(JST).strftime("%Y%m%d-%H%M%S")
    run_id = f"ab-{stamp}"
    rel = {
        "run_id": run_id, "tipo": "experimento_ab",
        "experimento": ("contexto Places x Againdex — condição "
                        "falseável nº 2 do estudo de mercado"),
        "inicio": agora(), "fim": None, "estado": "em_andamento",
        "amostra": {"n": len(perguntas),
                    "criterio": amostra.get("criterio")},
        "fixture": {"buscado_em": buscado_em,
                    "fonte": fixture.get("fonte"),
                    "sha256_curto": hashlib.sha256(
                        Path(fixture_path).read_bytes()
                    ).hexdigest()[:16]},
        "modelo": None, "nao_rodaram": [], "registros": [],
        "placar": None,
        "ordem_provedores": list(cfg["candidatos"]),
        "ab_provedores_env": ordem_env or None,
    }
    saida = Path(saida_dir)
    saida.mkdir(parents=True, exist_ok=True)
    caminho = saida / f"{run_id}.json"

    def grava():
        caminho.write_text(json.dumps(rel, ensure_ascii=False,
                                      indent=1), encoding="utf-8")
    grava()

    # Smoke: primeiro candidato que responde roda os três braços.
    q0 = perguntas[0]
    vencedor, prov_v, primeira = None, None, None
    for prov, candidatos in cfg["candidatos"].items():
        motivos = []
        for cand in candidatos:
            try:
                crua, ret = transporte(
                    prov, cand, prompt_braco("0", q0))
                vencedor, prov_v = cand, prov
                primeira = (q0, crua, ret)
                break
            except (provedores.Limite, provedores.Indisponivel,
                    provedores.ErroProvedor) as e:
                motivos.append(f"{cand}: {type(e).__name__}: {e}")
        if vencedor:
            break
        rel["nao_rodaram"].append(
            {"modelo": f"{prov}/(nenhum)", "motivo": "; ".join(motivos)})
        grava()
    if vencedor is None:
        rel["estado"] = "sem_modelo"
        rel["fim"] = agora()
        grava()
        print("ABORTO: nenhum modelo respondeu ao smoke")
        return rel, caminho
    mid = f"{prov_v}/{vencedor}"
    rel["modelo"] = {"id": mid, "provedor": prov_v, "modelo": vencedor,
                     "versao_retornada": primeira[2]}
    print(f"smoke ok: {mid}")
    grava()

    antigas = respostas_antigas(resultados_dir, mid)
    rel["braco0_reaproveitadas"] = 0
    pausa = cfg["pausas"][prov_v]
    cap = cfg["caps"][prov_v]
    chamadas = 1  # o smoke
    abortou = None

    def registra(q, braco, crua, origem):
        desfecho, detalhe = classifica(q, crua)
        rel["registros"].append({
            "pergunta_id": q["pergunta_id"], "categoria": q["categoria"],
            "grupo": q["grupo"], "braco": braco, "origem": origem,
            "resposta_crua": crua, "desfecho": desfecho,
            "detalhe": detalhe, "data": agora()})
        grava()
        return desfecho

    for q in perguntas:
        for braco in BARRAS:
            if abortou:
                registra(q, braco, None, "nao_executada")
                continue
            if braco == "0" and q["pergunta_id"] in antigas:
                rel["braco0_reaproveitadas"] += 1
                registra(q, braco, antigas[q["pergunta_id"]],
                         "corrida_existente")
                continue
            if (braco == "0" and primeira is not None
                    and q["pergunta_id"] == q0["pergunta_id"]):
                registra(q, braco, primeira[1], "smoke")
                primeira = None
                continue
            if chamadas >= cap:
                abortou = f"teto_de_chamadas ({cap})"
                registra(q, braco, None, "nao_executada")
                continue
            if chamadas > 1:
                time.sleep(pausa)
            chamadas += 1
            prompt = prompt_braco(
                braco, q, ficha=fichas.get(q["pergunta_id"]),
                buscado_em=buscado_em)
            try:
                crua, _ret = transporte(prov_v, vencedor, prompt)
                registra(q, braco, crua, "chamada")
            except provedores.Limite as e:
                abortou = f"rate_limit: {e}"
                registra(q, braco, None, "nao_executada")
            except (provedores.Indisponivel,
                    provedores.ErroProvedor) as e:
                rel["registros"].append({
                    "pergunta_id": q["pergunta_id"],
                    "categoria": q["categoria"], "grupo": q["grupo"],
                    "braco": braco, "origem": "chamada",
                    "resposta_crua": None, "desfecho": "falha_chamada",
                    "detalhe": f"erro do provedor: {e}",
                    "data": agora()})
                grava()
    rel["chamadas"] = chamadas
    rel["placar"] = placar(rel["registros"])
    rel["estado"] = "parcial" if abortou else "completa"
    if abortou:
        rel["motivo_parcial"] = abortou
    rel["fim"] = agora()
    grava()
    for b in BARRAS:
        g = rel["placar"][b]["geral"]
        print(f"braço {b}: acerto {g['acerto_pct']}% "
              f"(n={g['validas']}) alucinação "
              f"{g['alucinacao_pct_sobre_nao_diz']}% "
              f"abstenções {g['abstencao']}")
    return rel, caminho


def main():
    ap = argparse.ArgumentParser(description="Experimento A/B Places x Againdex")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--amostra", default=str(AQUI / "amostra.json"))
    ap.add_argument("--fixture", default=str(AQUI / "fixture-places.json"))
    ap.add_argument("--resultados", default="avaliacao/resultados")
    ap.add_argument("--saida", default=str(AQUI / "resultados"))
    args = ap.parse_args()
    rel, caminho = executar(args.amostra, args.fixture,
                            args.resultados, args.saida)
    print(f"relatório: {caminho} — estado {rel['estado']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
