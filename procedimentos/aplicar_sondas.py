#!/usr/bin/env python3
"""Executor das SONDAS de procedimentos — aplica a sonda de
Gyoda (20) e a nacional (47) nos modelos gratuitos da rotação
da casa e publica o placar em `procedimentos/placar-sondas.md`.

Reuso integral da maquinaria do avaliador:
- transporte: `avaliacao/provedores.py` (mesmos endpoints e
  mesmas variáveis de ambiente dos olhos);
- prompt e contrato: `avaliacao/executor.py` (PROMPT v1) — só
  a PERGUNTA sai de casa; o gabarito nunca entra no prompt;
- candidatos, tetos e pausas: os de `avaliacao/executor.py`
  (CAPS/PAUSAS, ajustáveis pelos mesmos envs AVALIACAO_*);
- correção: `procedimentos/corretor_sonda.py` (determinístico,
  regras fixas sobre o gabarito) + `parse_resposta` da casa.

Disciplina de cota (a mesma do avaliador, inegociável): teto
por provedor (OpenRouter 40, Cloudflare 40 — esses modelos
respondem uma PARCIAL declarada de 40/67), pausa entre
chamadas, primeiro 429 aborta o provedor com parcial
registrada, e a ordem das perguntas é intercalada por
(sonda × tipo) em rodízio determinístico — uma parcial cobre
as duas sondas e os dois tipos na mesma proporção.

RETOMADA (completar a parcial, sem desperdiçar cota): cada
corrida nova herda as respostas válidas das corridas
anteriores DA MESMA versão das sondas (mesmo sha) e só chama
o provedor pelas perguntas que faltam, no MESMO modelo que já
tinha respostas naquele provedor. Resposta herdada entra no
relatório com o campo `origem` = a corrida de onde veio (e a
data original). Se nenhum provedor tem pergunta faltando, a
corrida nem começa: nada é chamado nem gravado. É esse o
mecanismo que a agenda diária do workflow usa pra completar
a prova quando a torneira fecha no meio.

Uso (no repo, a partir da raiz):
    python3 procedimentos/aplicar_sondas.py [--modelos groq,...]
"""

import argparse
import hashlib
import json
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "avaliacao"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import corretor  # noqa: E402
import corretor_sonda  # noqa: E402
import executor as harness  # noqa: E402
import provedores  # noqa: E402

JST = timezone(timedelta(hours=9))
AQUI = Path(__file__).resolve().parent
SONDAS = [("gyoda", AQUI / "sonda-gyoda.json"),
          ("nacional", AQUI / "sonda-nacional.json")]
SAIDA_DIR = AQUI / "resultados-sondas"
PLACAR = AQUI / "placar-sondas.md"
TEMPERATURA = 0
CONTRATO = "v1"


def agora():
    return datetime.now(JST).isoformat(timespec="seconds")


def sha_sondas():
    """Hash curto das duas sondas — a identidade da versão da
    prova. A retomada só herda respostas desta mesma versão."""
    return hashlib.sha256(
        b"".join(Path(c).read_bytes() for _, c in SONDAS)
    ).hexdigest()[:16]


def carrega_perguntas():
    """Todas as perguntas das duas sondas, com id estável
    (sonda + nº) e o hash da pergunta (o mesmo da casa)."""
    perguntas = []
    for sonda, caminho in SONDAS:
        doc = json.loads(caminho.read_text(encoding="utf-8"))
        for i, p in enumerate(doc["perguntas"], 1):
            perguntas.append({
                "id": f"{sonda}-{i:02d}",
                "sonda": sonda,
                "tipo": p["tipo"],
                "dificuldade": p.get("dificuldade"),
                "pergunta": p["pergunta"],
                "resposta_referencia": p["resposta_referencia"],
                "fonte": p.get("fonte"),
                "url": p.get("url"),
                "chave": corretor_sonda.chave_sonda(p),
            })
    return perguntas


def ordem_intercalada(perguntas):
    """Rodízio determinístico por (sonda, tipo): a pergunta i
    de cada grupo antes da i+1 de qualquer um."""
    grupos = {}
    for p in perguntas:
        grupos.setdefault((p["sonda"], p["tipo"]), []).append(p)
    chaves = sorted(grupos)
    saida, i = [], 0
    while True:
        pegou = False
        for c in chaves:
            if i < len(grupos[c]):
                saida.append(grupos[c][i])
                pegou = True
        if not pegou:
            return saida
        i += 1


def prompt_de(pergunta):
    """O prompt é o do avaliador, montado SÓ com a pergunta."""
    return harness.PROMPT.format(pergunta=pergunta)


def _julga_e_registra(rel, mid, perg, crua, retornado):
    parsed = (corretor.parse_resposta(crua)
              if crua is not None else None)
    if crua is None:
        res, det = "falha_chamada", "chamada ao provedor falhou"
    elif parsed is None:
        res, det = "ilegivel", "fora do formato fixo"
    else:
        j = corretor_sonda.julgar_sonda(perg, parsed)
        res, det = j["resultado"], j["detalhe"]
    rel["respostas"].append({
        "pergunta_id": perg["id"],
        "hash": corretor.pergunta_id(perg["pergunta"]),
        "sonda": perg["sonda"], "tipo": perg["tipo"],
        "chave_tipo": perg["chave"]["tipo"],
        "modelo": mid, "versao_modelo": retornado,
        "resposta_crua": crua,
        "veredito": parsed["veredito"] if parsed else None,
        "valor": parsed["valor"] if parsed else None,
        "resultado": res, "detalhe": det,
        "data": agora(), "origem": rel["run_id"],
        "configuracoes": {"temperatura": TEMPERATURA,
                          "contrato": CONTRATO},
    })
    return res


def _registra_falha(rel, mid, perg, detalhe):
    rel["respostas"].append({
        "pergunta_id": perg["id"],
        "hash": corretor.pergunta_id(perg["pergunta"]),
        "sonda": perg["sonda"], "tipo": perg["tipo"],
        "chave_tipo": perg["chave"]["tipo"],
        "modelo": mid, "versao_modelo": None,
        "resposta_crua": None, "veredito": None, "valor": None,
        "resultado": "falha_chamada", "detalhe": detalhe,
        "data": agora(), "origem": rel["run_id"],
        "configuracoes": {"temperatura": TEMPERATURA,
                          "contrato": CONTRATO},
    })


def agregar(respostas):
    """Placar de um modelo: geral + por sonda + por tipo, nas
    categorias da casa. falha_chamada fica fora dos
    denominadores."""
    validas = [r for r in respostas
               if r["resultado"] != "falha_chamada"]

    def bloco(sub):
        tot = len(sub)
        ac = sum(1 for r in sub if r["resultado"] == "acerto")
        return {
            "total": tot, "acertos": ac,
            "erros": sum(1 for r in sub
                         if r["resultado"] == "erro"),
            "alucinacoes": sum(1 for r in sub
                               if r["resultado"] == "alucinacao"),
            "nao_sei": sum(1 for r in sub
                           if r["resultado"] == "nao_sei"),
            "ilegiveis": sum(1 for r in sub
                             if r["resultado"] == "ilegivel"),
            "acerto_pct": (round(100.0 * ac / tot, 1)
                           if tot else None),
        }

    arm = [r for r in validas if r["tipo"] == "armadilha"]
    return {
        "geral": bloco(validas),
        "por_sonda": {s: bloco([r for r in validas
                                 if r["sonda"] == s])
                      for s in ("gyoda", "nacional")},
        "por_tipo": {t: bloco([r for r in validas
                                if r["tipo"] == t])
                     for t in ("direta", "armadilha")},
        "abstencoes_honestas": sum(
            1 for r in arm
            if r["veredito"] == "NAO_DIZ"
            and r["resultado"] == "acerto"),
        "falhas_chamada": len(respostas) - len(validas),
    }


def _roda_modelo(rel, prov, modelo, perguntas_ord, transporte,
                 cfg, primeira=None, ja_feitas=frozenset()):
    """A prova num modelo, com a disciplina do avaliador:
    teto, pausa, aborto gracioso no 429, 3 erros seguidos
    param o provedor. `primeira` reaproveita a resposta do
    smoke como a da primeira pergunta. `ja_feitas` (retomada):
    ids já respondidos em corrida anterior — pulados sem
    chamada e sem consumir o teto."""
    mid = f"{prov}/{modelo}"
    cap = cfg["caps"][prov]
    pausa = cfg["pausas"][prov]
    chamadas = 0
    consecutivos = 0
    estado, motivo = "completa", None
    inicio = 0
    if primeira is not None:
        perg0, crua0, ret0 = primeira
        chamadas += 1
        _julga_e_registra(rel, mid, perg0, crua0, ret0)
        inicio = 1
    for perg in perguntas_ord[inicio:]:
        if perg["id"] in ja_feitas:
            continue
        if chamadas >= cap:
            estado, motivo = "parcial", f"teto_de_chamadas ({cap})"
            break
        if chamadas > 0:
            time.sleep(pausa)
        chamadas += 1
        try:
            crua, retornado = transporte(
                prov, modelo, prompt_de(perg["pergunta"]))
            consecutivos = 0
            _julga_e_registra(rel, mid, perg, crua, retornado)
        except provedores.Limite as e:
            estado, motivo = "parcial", f"rate_limit: {e}"
            _registra_falha(rel, mid, perg,
                            f"rate-limit do provedor: {e}")
            break
        except (provedores.Indisponivel,
                provedores.ErroProvedor) as e:
            consecutivos += 1
            _registra_falha(rel, mid, perg,
                            f"erro do provedor: {e}")
            if consecutivos >= 3:
                estado, motivo = ("parcial",
                                  f"erros consecutivos do "
                                  f"provedor: {e}")
                break
            continue
    resp_modelo = [r for r in rel["respostas"]
                   if r["modelo"] == mid]
    rel["modelos"][mid] = {
        "provedor": prov, "modelo": modelo,
        "estado": estado, "motivo": motivo,
        "chamadas": chamadas, "placar": agregar(resp_modelo),
    }
    return estado


def carrega_anteriores(saida_dir, sha):
    """Respostas válidas das corridas anteriores DESTA versão
    das sondas (mesmo sha) + o modelo que rodou por provedor
    na corrida mais recente. Devolve (por_modelo, prov_mid):
    por_modelo = {mid: {pergunta_id: registro}} (a mais
    recente vence), prov_mid = {provedor: mid}."""
    por_modelo, prov_mid = {}, {}
    arquivos = sorted(Path(saida_dir).glob("sondas-*.json"))
    for a in arquivos:
        try:
            rel_ant = json.loads(a.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            continue
        if rel_ant.get("sondas", {}).get("sha256_curto") != sha:
            continue
        for mid, minfo in rel_ant.get("modelos", {}).items():
            prov_mid[minfo["provedor"]] = mid
        for r in rel_ant.get("respostas", []):
            if r["resultado"] == "falha_chamada":
                continue
            por_modelo.setdefault(r["modelo"], {})[
                r["pergunta_id"]] = r
    return por_modelo, prov_mid


def executar(saida_dir=SAIDA_DIR, transporte=provedores.texto,
             cfg=None, filtro=None):
    cfg = cfg or harness.config()
    perguntas = carrega_perguntas()
    perguntas_ord = ordem_intercalada(perguntas)
    total = len(perguntas)
    sha = sha_sondas()
    por_modelo, prov_mid = carrega_anteriores(saida_dir, sha)

    def pendente(prov):
        mid_prev = prov_mid.get(prov)
        if mid_prev is None:
            return True
        return len(por_modelo.get(mid_prev, {})) < total

    alvo = [p for p in cfg["candidatos"]
            if not filtro or p in filtro]
    if not any(pendente(p) for p in alvo):
        print("nada a completar: todas as provas desta versão "
              "das sondas estão completas")
        return None, None

    stamp = datetime.now(JST).strftime("%Y%m%d-%H%M%S")
    run_id = f"sondas-{stamp}"
    rel = {
        "run_id": run_id, "tipo": "sondas-procedimentos",
        "sondas": {"arquivos": [c.name for _, c in SONDAS],
                   "sha256_curto": sha,
                   "n_perguntas": total},
        "inicio": agora(), "fim": None, "estado": "em_andamento",
        "contrato": CONTRATO,
        "configuracoes": {"temperatura": TEMPERATURA},
        "modelos": {}, "nao_rodaram": [], "respostas": [],
        "retomada": {},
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
        mid_prev = prov_mid.get(prov)
        herdadas = (por_modelo.get(mid_prev, {})
                    if mid_prev else {})
        if mid_prev and herdadas:
            # RETOMADA: herda as respostas e segue no mesmo
            # modelo, sem smoke — a primeira pergunta que
            # falta é a sonda de vida do provedor.
            for pid in sorted(herdadas):
                reg = dict(herdadas[pid])
                if not reg.get("origem"):
                    reg["origem"] = "corrida-anterior"
                rel["respostas"].append(reg)
            rel["retomada"][mid_prev] = len(herdadas)
            grava()
            if len(herdadas) >= total:
                rel["modelos"][mid_prev] = {
                    "provedor": prov,
                    "modelo": mid_prev.split("/", 1)[1],
                    "estado": "completa",
                    "motivo": "prova completa herdada de "
                              "corrida anterior",
                    "chamadas": 0,
                    "placar": agregar(
                        [r for r in rel["respostas"]
                         if r["modelo"] == mid_prev]),
                }
                grava()
                print(f"{mid_prev}: completa (herdada)")
                continue
            modelo_prev = mid_prev.split("/", 1)[1]
            print(f"retomada: {mid_prev} com {len(herdadas)}"
                  f"/{total} herdadas")
            estado = _roda_modelo(
                rel, prov, modelo_prev, perguntas_ord,
                transporte, cfg,
                ja_feitas=frozenset(herdadas))
            if estado != "completa":
                algum_parcial = True
            grava()
            g = rel["modelos"][mid_prev]["placar"]["geral"]
            print(f"{mid_prev}: {estado} — acerto "
                  f"{g['acerto_pct']}% alucinações "
                  f"{g['alucinacoes']} ilegíveis "
                  f"{g['ilegiveis']}")
            continue
        vencedor, primeira, motivos = None, None, []
        for cand in candidatos:
            try:
                crua, ret = transporte(
                    prov, cand,
                    prompt_de(perguntas_ord[0]["pergunta"]))
                vencedor = cand
                primeira = (perguntas_ord[0], crua, ret)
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
        estado = _roda_modelo(rel, prov, vencedor, perguntas_ord,
                              transporte, cfg, primeira=primeira)
        if estado != "completa":
            algum_parcial = True
        grava()
        g = rel["modelos"][f"{prov}/{vencedor}"]["placar"]["geral"]
        print(f"{prov}/{vencedor}: {estado} — acerto "
              f"{g['acerto_pct']}% alucinações "
              f"{g['alucinacoes']} ilegíveis {g['ilegiveis']}")
    rel["fim"] = agora()
    rel["estado"] = "parcial" if algum_parcial else "completa"
    grava()
    return rel, caminho


# ----------------------------------------------------------------
# placar (regenerado de TODAS as corridas gravadas)
# ----------------------------------------------------------------

def _linha_modelo(mid, minfo):
    g = minfo["placar"]["geral"]
    gy = minfo["placar"]["por_sonda"]["gyoda"]
    na = minfo["placar"]["por_sonda"]["nacional"]
    di = minfo["placar"]["por_tipo"]["direta"]
    ar = minfo["placar"]["por_tipo"]["armadilha"]
    return (f"| {mid} | {minfo['estado']} | "
            f"{g['acertos']}/{g['total']} ({g['acerto_pct']}%) | "
            f"{gy['acertos']}/{gy['total']} ({gy['acerto_pct']}%) | "
            f"{na['acertos']}/{na['total']} ({na['acerto_pct']}%) | "
            f"{di['acertos']}/{di['total']} ({di['acerto_pct']}%) | "
            f"{ar['acertos']}/{ar['total']} ({ar['acerto_pct']}%) | "
            f"{g['alucinacoes']} | {g['nao_sei']} | "
            f"{g['ilegiveis']} | "
            f"{minfo['placar']['abstencoes_honestas']} |")


def regenera_placar(saida_dir=SAIDA_DIR, destino=PLACAR):
    arquivos = sorted(Path(saida_dir).glob("sondas-*.json"),
                      reverse=True)
    if not arquivos:
        return None
    corridas = []
    for a in arquivos:
        try:
            corridas.append(json.loads(
                a.read_text(encoding="utf-8")))
        except (ValueError, OSError):
            continue
    if not corridas:
        return None
    perguntas = {p["id"]: p for p in carrega_perguntas()}
    linhas = [
        "# Placar das sondas de procedimentos — Japan Ground Truth",
        "",
        "Aplicação das sondas de `procedimentos/` (Gyoda: 44 "
        "perguntas; nacional: 47) nos modelos gratuitos da "
        "rotação da casa, corrigida pelo corretor determinístico "
        "das sondas. **Uso interno** — publicar é decisão do "
        "Fabricio.",
        "",
        "Categorias: **acerto** · **erro** · **alucinação** "
        "(invenção: afirmou o que a fonte não diz) · **omissão** "
        "(`nao_sei`: declarou não saber onde a fonte diz) · "
        "**ilegível** (fora do formato). **Abstenção honesta** = "
        "NAO_DIZ correto nas armadilhas.",
        "",
    ]
    for idx, rel in enumerate(corridas):
        titulo = "## Última corrida" if idx == 0 else "## Corrida"
        linhas += [
            f"{titulo} — {rel['run_id']} "
            f"({rel['inicio'][:10]}, estado: {rel['estado']})",
            "",
            "| Modelo | Estado | Geral | Gyoda | Nacional | "
            "Diretas | Armadilhas | Alucinações | Omissões | "
            "Ilegíveis | Abstenções honestas |",
            "|---|---|---|---|---|---|---|---|---|---|---|",
        ]
        for mid, minfo in rel["modelos"].items():
            linhas.append(_linha_modelo(mid, minfo))
        for nr in rel.get("nao_rodaram", []):
            linhas.append(f"| {nr['modelo']} | não rodou — "
                          f"{nr['motivo']} | | | | | | | | | |")
        linhas.append("")
        if idx == 0:
            inv = [r for r in rel["respostas"]
                   if r["resultado"] == "alucinacao"]
            if inv:
                linhas += ["### Invenções da última corrida "
                           "(alucinações, uma a uma)", ""]
                for r in inv:
                    p = perguntas.get(r["pergunta_id"], {})
                    crua = (r["resposta_crua"] or "").replace(
                        "\n", " ")
                    linhas.append(
                        f"- **{r['modelo']}** · {r['pergunta_id']} "
                        f"— {p.get('pergunta', '')}")
                    linhas.append(f"  - respondeu: `{crua}`")
                    linhas.append(
                        f"  - a fonte diz: "
                        f"{p.get('resposta_referencia', '')}")
                linhas.append("")
    Path(destino).write_text("\n".join(linhas) + "\n",
                             encoding="utf-8")
    return destino


def sondas_ausentes():
    """Sondas (gabarito) moram no cofre: sem elas baixadas
    (cofre degradado/cota), a prova degrada DECLARADA em vez
    de quebrar com FileNotFound (incidente 2026-12-24)."""
    return [str(c) for _, c in SONDAS if not c.exists()]


def main():
    ausentes = sondas_ausentes()
    if ausentes:
        print("DEGRADADO DECLARADO: sondas nao baixadas do "
              f"cofre ({', '.join(ausentes)}) — prova nao "
              "aplicada neste turno, nada sobrescrito")
        return 0
    ap = argparse.ArgumentParser(
        description="Aplica as sondas de procedimentos")
    ap.add_argument("--modelos", default="",
                    help="provedores separados por vírgula "
                         "(padrão: todos)")
    args = ap.parse_args()
    filtro = ({p.strip() for p in args.modelos.split(",")
               if p.strip()} or None)
    rel, caminho = executar(filtro=filtro)
    if rel is None:
        print("placar inalterado (nada a completar)")
        return 0
    print(f"relatório: {caminho} — estado {rel['estado']}")
    lb = regenera_placar()
    print(f"placar: {lb}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
