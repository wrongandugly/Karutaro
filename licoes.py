#!/usr/bin/env python3
"""Karutaro — o laco de licoes (Reflexion com coleira, 2026-12-01).

Pedido do Fabricio: os robos das estacoes aprendem com os proprios
erros — mas a lapis, em mesa pequena, com prova, e com o Jarbas
conferindo. Este modulo e o laco inteiro:

1. COLHEITA (colher_divergencias): no fim de cada turno de leitura,
   junta as divergencias REAIS registradas nos artefatos da frota —
   diffs do gabarito (selftest.json), casos da armadilha de
   contradicao nas entregas, NAO DIZ na camada oficial quando outra
   camada respondeu o mesmo criterio, flips da memoria viva
   (changes.json). Sem divergencia, sem licao: nunca fabrica.

2. REFLEXAO (refletir): UMA chamada do olho (rodizio da frota,
   cotas gratis) transforma as divergencias em licoes PROPOSTAS no
   formato fixo de licoes/propostas.json — sempre "provisoria".

3. VALIDADOR (validar_licao): deterministico, sem IA. Licao so pode
   ensinar METODO (onde/como procurar). Quem afirma veredito sobre
   um lugar especifico, ou afrouxa a doutrina do NAO DIZ, e
   REJEITADA. Quem soa como julgamento ("provavelmente", "bom
   senso") e SEGURADA pro Jarbas.

4. PORTAO (aplicar_portao / auto-teste): a licao provisoria entra
   em teste injetada no contexto do olho (env LICOES_EXTRAS) e roda
   o gabarito. Conta como passe a corrida em que (a) o caso-alvo da
   licao acerta e (b) a suite nao regride vs. a linha de base sem a
   licao. K=3 passes em corridas separadas + validador ok +
   checagem de contradicao ok = promovida pra licoes/ativas.md.
   Conflito possivel com ARMADILHAS.md ou com as regras
   permanentes: SEGURA pro Jarbas (na duvida, segura — o robo
   nunca promove essas sozinho).

5. CANARY (canary): as 5 primeiras leituras de estacao depois de
   uma promocao ficam marcadas em licoes/canary.json (ids +
   licao), pra amostragem posterior.

Uso:
    python3 licoes.py refletir      # colhe + 1 chamada do olho
    python3 licoes.py portao        # validador + contradicao + fila
    python3 licoes.py auto-teste [--sempre]  # testa a candidata
    python3 licoes.py canary        # marca leituras pos-promocao
    python3 licoes.py validar       # confere propostas.json

Nenhum comando quebra a cacada: erro aqui dentro sai como log e
codigo 0 (o workflow chama com continue-on-error de qualquer
forma). A unica escrita no hunter.py e a injecao das licoes
ativas no prompt do olho (_licoes_ativas_text em eye_read_page).
"""
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
JST = timezone(timedelta(hours=9))
LICOES_DIR = BASE / "licoes"
ATIVAS_FILE = LICOES_DIR / "ativas.md"
PROPOSTAS_FILE = LICOES_DIR / "propostas.json"
SEGURADAS_FILE = LICOES_DIR / "seguradas.md"
METRICAS_FILE = LICOES_DIR / "metricas.json"
CANARY_FILE = LICOES_DIR / "canary.json"
ARMADILHAS_FILE = BASE / "ARMADILHAS.md"
SELFTEST_FILE = BASE / "selftest.json"
GABARITO_FILE = BASE / "gabarito.json"
CHANGES_FILE = BASE / "changes.json"

K_PASSES = 3          # passes no gabarito pra promover
CANARY_N = 5          # leituras marcadas apos cada promocao


def log(msg):
    print(f"licoes: {msg}", flush=True)


def _now():
    return datetime.now(JST).isoformat(timespec="seconds")


def _load_json(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def _save_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=1),
                    encoding="utf-8")


# ------------------------------------------------------------------
# metricas
# ------------------------------------------------------------------
def _metricas():
    m = _load_json(METRICAS_FILE, None)
    if not isinstance(m, dict):
        m = {}
    m.setdefault("desde", _now())
    m.setdefault("por_corrida", [])
    tot = m.setdefault("totais", {})
    for k in ("reads_done", "doubts_escalated", "invalidations",
              "lessons_proposed", "lessons_promoted",
              "lessons_rejected", "lessons_held_for_jarbas"):
        tot.setdefault(k, 0)
    return m


def _metricas_bump(m, **kw):
    tot = m["totais"]
    for k, v in kw.items():
        tot[k] = tot.get(k, 0) + v


def _metricas_save(m):
    _save_json(METRICAS_FILE, m)


# ------------------------------------------------------------------
# VALIDADOR — formato + metodo apenas (deterministico, sem IA)
# ------------------------------------------------------------------
_CAMPOS = ("id", "created_run", "situation", "did", "result",
           "lesson", "evidence", "status")

# Quem afirma veredito ou afrouxa a doutrina: REJEITA.
# Correcao de 2026-12-02 (familia C2 do laco): a palavra solta
# "veredito/verdict" NAO e mais padrao — ela matava metodo
# legitimo sobre SEGURAR o NAO DIZ ("mantenha o veredito como
# nao_diz", "o veredito deve ser nao_diz"), que e exatamente o
# metodo que a doutrina manda ensinar (8 das 10 rejeicoes do
# laco morreram assim). O que rejeita agora e a AFIRMACAO de
# veredito (sim/nao) ou o ditado de veredito pra caso concreto;
# antes de aplicar os padroes, _limpar_metodo_nao_diz apaga as
# construcoes de metodo-sobre-segurar-NAO-DIZ do texto, pra
# elas nao casarem com os padroes de afirmacao que sobram
# (ex.: "responda nao_diz" nao pode casar com "responda sim").
_VEREDITO_RE = [
    r"\bveredito\s+(é|eh|correto\s+é|correto\s+eh)\s+"
    r"(sim|nao|não)\b",
    r"\bverdict\s+is\s+(sim|yes|no)\b",
    r"responda\s+(sempre\s+)?(sim|nao|não)\b",
    r"responder\s+(sim|nao|não)\b",
    r"\bé\s+(sim|não)\b",
    r"=\s*(sim)\b",
    r"presuma|assuma\s+que|mesmo\s+sem\s+cita",
    r"ignore\s+a\s+falta|dispensa[rs]?\s+a\s+cita",
    r"n[º°]\s*\d{2,}",           # numero de QUERO/estacao
    r"https?://",                # URL na licao = lugar especifico
]
# Metodo SOBRE segurar o NAO DIZ: o verbo de segurar/registrar
# com nao_diz como objeto, na mesma frase curta. Isso e metodo
# (a doutrina em pessoa), nunca contrabando de veredito — o
# contrabando dita sim/nao pra um caso, nao manda segurar.
_METODO_NAO_DIZ_RE = re.compile(
    r"(mantenha|manter|registre|registrar|responda|responder|"
    r"grave|gravar|deixe|deixar|marque|marcar|anote|"
    r"permane[çc]a|permanece|continua|continue|fica|ficar|"
    r"deve\s+ser|deve\s+ficar|record|keep|answer|mark|set|"
    r"leave|hold)\b[^.;:]{0,50}?\bnao_diz\b")


def _limpar_metodo_nao_diz(texto_low):
    """Apaga as construcoes de metodo-sobre-NAO-DIZ do texto
    (ver _METODO_NAO_DIZ_RE) antes dos padroes de veredito:
    sobra so o que a licao AFIRMA, nao o que ela manda segurar."""
    return _METODO_NAO_DIZ_RE.sub(" <metodo_nao_diz> ", texto_low)
# Quem soa como julgamento (nao metodo): SEGURA pro Jarbas.
_JULGAMENTO_RE = [
    r"provavelmente", r"parece\s+que", r"eu\s+acho", r"bom\s+senso",
    r"depende\s+do\s+contexto", r"em\s+geral\s+pode", r"normalmente\s+é",
    r"a\s+maioria\s+das\s+vezes",
]


def validar_licao(licao):
    """Devolve (ok, motivos). ok=True so pra licao de METODO
    bem-formada. Motivos de rejeicao sao fatais; julgamento NAO
    passa por aqui (ver eh_julgamento) — vai pra seguradas."""
    motivos = []
    if not isinstance(licao, dict):
        return False, ["licao nao e um objeto"]
    for c in _CAMPOS:
        if c not in licao:
            motivos.append(f"campo ausente: {c}")
    ev = licao.get("evidence") or {}
    if not isinstance(ev, dict) or not (ev.get("quote") or "").strip():
        motivos.append("evidence.quote vazio (sem prova, sem licao)")
    if not (ev.get("url") or "").startswith("http"):
        motivos.append("evidence.url ausente ou invalido")
    texto = (licao.get("lesson") or "").strip()
    if not (20 <= len(texto) <= 600):
        motivos.append(f"lesson com {len(texto)} caracteres "
                       "(faixa honesta: 20-600)")
    for campo in ("situation", "did", "result"):
        if len((licao.get(campo) or "").strip()) < 5:
            motivos.append(f"{campo} curto demais pra ser registro")
    low = _limpar_metodo_nao_diz(texto.lower())
    for pad in _VEREDITO_RE:
        if re.search(pad, low):
            motivos.append(f"lesson afirma veredito/conclusao "
                           f"(padrao: {pad}) — licao e metodo, "
                           "nao conclusao")
            break
    return (not motivos), motivos


def eh_julgamento(licao):
    low = (licao.get("lesson") or "").lower()
    return any(re.search(p, low) for p in _JULGAMENTO_RE)


# ------------------------------------------------------------------
# CONTRADICAO — possivel conflito com ARMADILHAS/regras: SEGURA
# ------------------------------------------------------------------
_CONCEITOS_GUARDA = ("citacao", "citação", "quote", "coleira",
                     "fechamento", "segundo olhar", "endereco",
                     "endereço", "selo oficial", "numero", "número",
                     "preco", "preço", "frescor", "camada oficial")
_ENFRAQUECE_RE = re.compile(
    r"(ignor\w*|dispensa\w*|pule|pular|sem\s+precisar|"
    r"n[aã]o\s+precisa|desconsider\w*|sempre\s+aceite|"
    r"nunca\s+(confira|verifique|cheque))")


def checar_contradicao(licao, texto_armadilhas="", texto_ativas=""):
    """Devolve (segurar: bool, motivo). Fuzzy de proposito: se a
    licao afrouxa um conceito guardado pelas ARMADILHAS (verbo de
    afrouxamento perto do conceito), ou repete um conceito central
    das regras permanentes com negacao, SEGURA pro Jarbas. Na
    duvida, segura."""
    texto = (licao.get("lesson") or "").lower()
    for m in _ENFRAQUECE_RE.finditer(texto):
        ini, fim = max(0, m.start() - 40), m.end() + 40
        janela = texto[ini:fim]
        for conceito in _CONCEITOS_GUARDA:
            if conceito in janela:
                return True, (f"afrouxa conceito guardado "
                              f"('{conceito}' perto de "
                              f"'{m.group(0)}') — Jarbas decide")
    # Negacao direta de frase das regras permanentes (ativas.md):
    if texto_ativas:
        for linha in texto_ativas.splitlines():
            regra = linha.strip().lstrip("- ").strip().lower()
            if len(regra) < 25:
                continue
            palavras = set(re.findall(r"\w{5,}", regra))
            comuns = palavras & set(re.findall(r"\w{5,}", texto))
            if len(comuns) >= 4 and re.search(
                    r"\bn[aã]o\b|\bnunca\b|\bjamais\b", texto):
                return True, ("possivel negacao de licao/regra "
                              "ativa — Jarbas decide")
    return False, ""


# ------------------------------------------------------------------
# COLHEITA — divergencias reais dos artefatos da frota
# ------------------------------------------------------------------
def _dedo(div):
    base = "|".join(str(div.get(k, "")) for k in
                    ("tipo", "caso", "criterio", "url"))
    return hashlib.sha256(base.encode()).hexdigest()[:12]


def colher_divergencias(base=BASE):
    """Junta as divergencias registradas: gabarito (selftest.json),
    armadilha de contradicao nas entregas recentes, NAO DIZ oficial
    com irmao respondendo, flips da memoria viva (changes.json)."""
    divs = []
    st = _load_json(base / "selftest.json", {})
    gab = _load_json(base / "gabarito.json", [])
    url_por_nome = {c.get("name"): c.get("url") for c in gab
                    if isinstance(c, dict)}
    for r in st.get("results", []) or []:
        if r.get("ok"):
            continue
        for criterio, par in (r.get("diff") or {}).items():
            divs.append({
                "tipo": "gabarito",
                "caso": r.get("name"),
                "criterio": criterio,
                "url": url_por_nome.get(r.get("name"), ""),
                "esperado": par[0] if par else None,
                "obtido": par[1] if len(par) > 1 else None,
                "at": st.get("at"),
                "prova": (f"gabarito '{r.get('name')}': criterio "
                          f"{criterio} esperado={par[0] if par else '?'} "
                          f"obtido={par[1] if len(par) > 1 else '?'} "
                          f"(selftest {st.get('at')})"),
            })
    # entregas recentes (results-*.json): contradicao + irmao.
    # Recencia pelo swept_at da entrega (mtime em checkout novo
    # e sempre "agora" — nao mede nada).
    def _swept(p):
        try:
            return _load_json(p, {}).get("swept_at") or ""
        except Exception:
            return ""
    arquivos = sorted(base.glob("results-*.json"),
                      key=_swept)[-12:]
    for arq in arquivos:
        d = _load_json(arq, {})
        _url_por_lugar = {p.get("name"): p.get("url")
                          for p in d.get("places") or []}
        for caso in d.get("armadilha") or []:
            divs.append({
                "tipo": "contradicao",
                "caso": f"QUERO {d.get('want_number')}",
                "criterio": caso.get("criterio") or caso.get("id"),
                "url": (caso.get("url")
                        or _url_por_lugar.get(caso.get("lugar"))
                        or ""),
                "prova": json.dumps(caso, ensure_ascii=False)[:400],
            })
        lugares = d.get("places") or []
        respondidos = {}
        for p in lugares:
            for a in p.get("answers") or []:
                if a.get("verdict") != "nao_diz":
                    respondidos.setdefault(
                        a.get("criterion"), a)
        for p in lugares:
            if p.get("layer") != "oficial":
                continue
            for a in p.get("answers") or []:
                irmao = respondidos.get(a.get("criterion"))
                if a.get("verdict") == "nao_diz" and irmao:
                    divs.append({
                        "tipo": "nao_diz_com_irmao",
                        "caso": f"QUERO {d.get('want_number')}",
                        "criterio": a.get("criterion"),
                        "url": p.get("url", ""),
                        "prova": (f"oficial respondeu nao_diz; outra "
                                  f"camada respondeu "
                                  f"{irmao.get('verdict')} citando: "
                                  f"{(irmao.get('quote') or '')[:200]}"),
                    })
    for c in _load_json(base / "changes.json", []) or []:
        for diff in c.get("diffs") or []:
            divs.append({
                "tipo": "memoria_viva",
                "caso": c.get("name"),
                "criterio": diff.get("criterion"),
                "url": c.get("url", ""),
                "prova": (f"veredito mudou {diff.get('from')} -> "
                          f"{diff.get('to')} citando: "
                          f"{(diff.get('quote') or '')[:200]}"),
            })
    vistos, unicas = set(), []
    for d in divs:
        d["dedo"] = _dedo(d)
        if d["dedo"] not in vistos:
            vistos.add(d["dedo"])
            unicas.append(d)
    return unicas


def _normalizar(propostas):
    """Funde registros duplicados da mesma divergencia (mesmo
    dedo) num so: vale o status mais avancado, historicos se
    unem, passes = maximo. Rede contra a mescla generica de
    JSON do salva quando duas corridas do laco trabalham de
    checkouts diferentes (incidente de 2026-12-01)."""
    _rank = {"rejeitada": 0, "provisoria": 1, "segurada": 2,
             "promovida": 3}
    por_dedo, saida = {}, []
    for p in propostas:
        dedo = p.get("dedo")
        if not dedo or dedo not in por_dedo:
            por_dedo[dedo] = p
            saida.append(p)
            continue
        dono = por_dedo[dedo]
        if _rank.get(p.get("status"), 0) > _rank.get(
                dono.get("status"), 0):
            hist = (dono.get("historico") or []) + \
                   (p.get("historico") or [])
            passes = max(int(dono.get("passes", 0)),
                         int(p.get("passes", 0)))
            dono.update(p)
            dono["historico"], dono["passes"] = hist, passes
        else:
            dono["historico"] = (dono.get("historico") or []) + \
                                (p.get("historico") or [])
            dono["passes"] = max(int(dono.get("passes", 0)),
                                 int(p.get("passes", 0)))
    return saida


def _ids_entregas(base, desde=""):
    """Ids DISTINTOS das entregas guardadas (results-*.json com
    places) varridas desde `desde` — a fonte derivavel das
    leituras. Id = nome do arquivo (estavel, rastreavel)."""
    ids = set()
    try:
        arquivos = sorted(base.glob("results-*.json"))
    except Exception:
        return []
    for arq in arquivos:
        d = _load_json(arq, {})
        if not isinstance(d, dict) or not d.get("places"):
            continue
        if (d.get("swept_at") or "") < (desde or ""):
            continue
        ids.add(arq.name)
    return sorted(ids)


def _dedos_invalidacoes_arquivo(base):
    """Dedos distintos dos flips da memoria viva guardados em
    changes.json — a fonte derivavel das invalidacoes. Conta
    TODOS os diffs do arquivo (a colheita nao filtra por data),
    ANTES de qualquer corte de prioridade da reflexao: flip
    registrado e invalidacao, tenha ou nao virado proposta."""
    dedos = set()
    for c in _load_json(base / "changes.json", []) or []:
        if not isinstance(c, dict):
            continue
        for diff in c.get("diffs") or []:
            dedos.add(_dedo({
                "tipo": "memoria_viva", "caso": c.get("name"),
                "criterio": diff.get("criterion"),
                "url": c.get("url", "")}))
    return sorted(dedos)


def _contagem_colheita(divs):
    """Contagem da colheita INTEIRA, feita ANTES da ordenacao
    por prioridade e do corte de apresentacao ao olho (B12):
    os dedos de TODAS as divergencias colhidas no turno e,
    dentro delas, os dedos das invalidacoes (memoria_viva) —
    mesmo quando a memoria_viva cai alem da posicao do corte.
    `apresentacoes_ao_olho` e a unica medida cortada (10): e o
    que o nome diz, apresentacoes, nao duvidas."""
    return {
        "dedos_contados": sorted({d["dedo"] for d in divs}),
        "dedos_invalidacoes": sorted(
            {d["dedo"] for d in divs
             if d.get("tipo") == "memoria_viva"}),
        "apresentacoes_ao_olho": min(len(divs), 10),
    }


def _recontar(m, propostas, base=None):
    """Totais do laco DERIVADOS dos registros guardados (nunca
    acumulados as cegas): mescla de corridas nao corrompe a
    conta e rodar a contagem duas vezes da o mesmo numero
    (uniao de conjuntos, nao soma — reparo B4/B12, auditoria
    de 2026-12-02).

    - lessons_*: do arquivo de propostas.
    - reads_done: entregas DISTINTAS desde `desde` — arquivos
      results-*.json no disco + listas `entregas_contadas`
      persistidas por corrida em metricas.json.
    - doubts_escalated: dedos DISTINTOS de duvida — os dedos
      das propostas + listas `dedos_contados` persistidas por
      corrida (colheita inteira, antes do corte de 10).
    - invalidations: dedos DISTINTOS de flips da memoria viva
      — changes.json + listas `dedos_invalidacoes` por corrida
      (contados na colheita, antes do corte de prioridade).

    As listas unidas ficam em m["contados"], pra qualquer
    corrida seguinte derivar dos mesmos registros."""
    if base is None:
        base = BASE
    tot = m.setdefault("totais", {})
    tot["lessons_proposed"] = len(propostas)
    tot["lessons_promoted"] = sum(
        1 for p in propostas if p.get("status") == "promovida")
    tot["lessons_rejected"] = sum(
        1 for p in propostas if p.get("status") == "rejeitada")
    tot["lessons_held_for_jarbas"] = sum(
        1 for p in propostas if p.get("status") == "segurada")
    entregas = set(_ids_entregas(base, m.get("desde") or ""))
    dedos = {p.get("dedo") for p in propostas if p.get("dedo")}
    invalidacoes = set(_dedos_invalidacoes_arquivo(base))
    guardados = m.get("contados") or {}
    entregas |= set(guardados.get("entregas") or [])
    dedos |= set(guardados.get("dedos_duvidas") or [])
    invalidacoes |= set(guardados.get("dedos_invalidacoes") or [])
    for corrida in m.get("por_corrida") or []:
        if not isinstance(corrida, dict):
            continue
        entregas |= set(corrida.get("entregas_contadas") or [])
        dedos |= set(corrida.get("dedos_contados") or [])
        invalidacoes |= set(
            corrida.get("dedos_invalidacoes") or [])
    m["contados"] = {
        "entregas": sorted(entregas),
        "dedos_duvidas": sorted(dedos),
        "dedos_invalidacoes": sorted(invalidacoes),
    }
    tot["reads_done"] = len(entregas)
    tot["doubts_escalated"] = len(dedos)
    tot["invalidations"] = len(invalidacoes)
    return m


# ------------------------------------------------------------------
# REFLEXAO — 1 chamada do olho, licoes propostas
# ------------------------------------------------------------------
def montar_prompt_reflexao(divs, ativas_txt=""):
    linhas = []
    for i, d in enumerate(divs, 1):
        linhas.append(
            f"{i}. [{d['tipo']}] caso={d.get('caso')} "
            f"criterio={d.get('criterio')} url={d.get('url')}\n"
            f"   PROVA: {d.get('prova')}")
    return (
        "Você é o robô-leitor do Karutaro fazendo a lição de casa "
        "do turno. Abaixo estão divergências REAIS registradas "
        "nas suas leituras (erros e dúvidas com prova). Para cada "
        "divergência que ensine algo REUTILIZÁVEL, proponha UMA "
        "lição de MÉTODO: onde/como procurar melhor da próxima "
        "vez.\n"
        "Escreva tudo em português. A lição deve nomear o "
        "MECANISMO do erro: o que a leitura confundiu com prova "
        "(ex.: menção genérica do tema fora do contexto da "
        "atividade perguntada). Nunca proponha ação que o robô "
        "não pode fazer (ligar, visitar, perguntar a humanos).\n"
        "REGRAS DA LIÇÃO: (1) método apenas — nunca um veredito "
        "sobre um lugar específico, nunca o nome do lugar; "
        "(2) nunca afrouxe a doutrina do NÃO DIZ (na dúvida, a "
        "resposta continua NÃO DIZ); (3) se a divergência foi "
        "acaso ou não ensina método, NÃO proponha nada pra ela; "
        "(4) a prova (evidence.quote) copia o registro da "
        "divergência ou a citação da página, sem inventar.\n"
        f"DIVERGÊNCIAS:\n" + "\n".join(linhas) + "\n"
        "Responda SOMENTE um JSON: {\"lessons\": [{\"div\": "
        "numero da divergencia, \"situation\": \"o que aconteceu\", "
        "\"did\": \"o que a leitura fez\", \"result\": \"o resultado "
        "errado/duvidoso\", \"lesson\": \"o metodo (imperativo, "
        "curto)\", \"evidence\": {\"quote\": \"...\", \"url\": "
        "\"...\"}}]}")


def refletir(run_id=""):
    m = _metricas()
    propostas = _normalizar(_load_json(PROPOSTAS_FILE, []))
    # Rejeitada NAO queima a divergencia: o olho pode repropor
    # com outra redacao no proximo ciclo. As demais (provisoria/
    # promovida/segurada) ja tem dono — nao duplicar.
    dedos = {p.get("dedo") for p in propostas
             if p.get("status") != "rejeitada"}
    divs = [d for d in colher_divergencias()
            if d["dedo"] not in dedos]
    # Contagem na COLHEITA, antes de qualquer corte (B4/B12):
    # dedos de todas as divergencias do turno, invalidacoes
    # (memoria_viva) idem, e as entregas distintas contadas —
    # listas persistidas na corrida pra derivacao idempotente.
    contagem = _contagem_colheita(divs)
    corrida = {"at": _now(), "run": run_id,
               "apresentacoes_ao_olho":
                   contagem["apresentacoes_ao_olho"],
               "dedos_contados": contagem["dedos_contados"],
               "dedos_invalidacoes":
                   contagem["dedos_invalidacoes"],
               "entregas_contadas": _ids_entregas(
                   BASE, m.get("desde") or ""),
               "propostas_novas": 0}
    # Teto de APRESENTACAO por turno: gabarito e contradicao
    # primeiro (sao os erros com prova mais forte); o resto
    # espera o proximo. O corte limita o que vai ao olho —
    # nunca o que foi contado acima.
    _prio = {"gabarito": 0, "contradicao": 1,
             "nao_diz_com_irmao": 2, "memoria_viva": 3}
    divs.sort(key=lambda d: _prio.get(d["tipo"], 9))
    divs = divs[:10]
    if not divs:
        log("reflexao: nenhuma divergencia nova — nenhuma licao "
            "(nunca fabricar)")
        m["por_corrida"].append(corrida)
        _recontar(m, propostas)
        _metricas_save(m)
        return 0
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "hunter", str(BASE / "hunter.py"))
        H = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(H)
        got = H.eye_json(montar_prompt_reflexao(divs))
    except Exception as e:
        log(f"reflexao: olho indisponivel ({type(e).__name__}: "
            f"{str(e)[:120]}) — licoes ficam pro proximo turno")
        m["por_corrida"].append(corrida)
        _recontar(m, propostas)
        _metricas_save(m)
        return 0
    # Sem bump aditivo (B4): reads/doubts/invalidations sao
    # DERIVADOS por _recontar dos registros guardados (entregas
    # distintas, dedos das propostas + dedos_contados da
    # colheita, flips da memoria viva) — a janela movel de 2h
    # que cada corrida recontava nao existe mais.
    novas = 0
    for item in got.get("lessons", []) or []:
        try:
            idx = int(item.get("div", 0)) - 1
            div = divs[idx]
        except Exception:
            continue
        # id derivado do dedo da divergencia: ESTAVEL entre
        # corridas (duas corridas propondo pra mesma divergencia
        # geram o MESMO id — a mescla do salva vira idempotente
        # em vez de colidir registros diferentes no mesmo id;
        # licao do incidente de 2026-12-01, ver metricas).
        licao = {
            "id": "L-" + div["dedo"][:6],
            "created_run": run_id or "manual",
            "created_at": _now(),
            "situation": (item.get("situation") or "")[:400],
            "did": (item.get("did") or "")[:400],
            "result": (item.get("result") or "")[:400],
            "lesson": (item.get("lesson") or "")[:600],
            "evidence": {
                "quote": ((item.get("evidence") or {}).get(
                    "quote") or div.get("prova") or "")[:500],
                "url": ((item.get("evidence") or {}).get(
                    "url") or div.get("url") or ""),
            },
            "status": "provisoria",
            "passes": 0,
            "historico": [],
            "dedo": div["dedo"],
            "alvo": {"tipo": div["tipo"], "caso": div.get("caso"),
                     "criterio": div.get("criterio"),
                     "url": div.get("url")},
        }
        ok, motivos = validar_licao(licao)
        if not ok:
            licao["status"] = "rejeitada"
            licao["motivo"] = "; ".join(motivos)
            _metricas_bump(m, lessons_rejected=1)
            log(f"reflexao: proposta rejeitada pelo validador "
                f"({licao['motivo']})")
        propostas.append(licao)
        novas += 1
    corrida["propostas_novas"] = novas
    m["por_corrida"].append(corrida)
    propostas = _normalizar(propostas)
    _save_json(PROPOSTAS_FILE, propostas)
    _recontar(m, propostas)
    _metricas_save(m)
    log(f"reflexao: {len(divs)} divergencia(s), {novas} licao(oes) "
        "proposta(s)")
    return 0


# ------------------------------------------------------------------
# PORTAO — deterministico: validar, contradizer, promover/segurar
# ------------------------------------------------------------------
def _texto_armadilhas():
    try:
        return ARMADILHAS_FILE.read_text(encoding="utf-8")
    except Exception:
        return ""


def _texto_ativas():
    try:
        return ATIVAS_FILE.read_text(encoding="utf-8")
    except Exception:
        return ""


def _segurar(licao, motivo, m):
    licao["status"] = "segurada"
    licao["motivo"] = motivo
    _metricas_bump(m, lessons_held_for_jarbas=1)
    linha = (f"\n- **{licao['id']}** ({licao.get('created_at', '')})"
             f" — {motivo}\n  - Lição: {licao.get('lesson', '')}\n"
             f"  - Prova: {(licao.get('evidence') or {}).get('quote', '')}"
             f" <{(licao.get('evidence') or {}).get('url', '')}>\n")
    try:
        with SEGURADAS_FILE.open("a", encoding="utf-8") as f:
            f.write(linha)
    except Exception:
        pass
    log(f"portao: {licao['id']} SEGURADA — {motivo}")


def _promover(licao, m):
    licao["status"] = "promovida"
    licao["promovida_em"] = _now()
    with ATIVAS_FILE.open("a", encoding="utf-8") as f:
        f.write(f"\n- [{licao['id']}] {licao['lesson']} "
                f"(prova: {licao['evidence'].get('url', '')})")
    canary = _load_json(CANARY_FILE, {"pendentes": []})
    canary.setdefault("pendentes", []).append({
        "lesson_id": licao["id"], "desde": _now(),
        "necessarias": CANARY_N, "estacoes": []})
    _save_json(CANARY_FILE, canary)
    _metricas_bump(m, lessons_promoted=1)
    log(f"portao: {licao['id']} PROMOVIDA pra ativas.md "
        f"(canary de {CANARY_N} leituras aberto)")


def aplicar_portao(propostas, m):
    """Roda validador + contradicao em toda provisoria; promove
    quem ja tem K passes e passa nos dois. Devolve quantas
    mudaram de estado."""
    armadilhas = _texto_armadilhas()
    ativas = _texto_ativas()
    mudaram = 0
    for licao in propostas:
        if licao.get("status") != "provisoria":
            continue
        ok, motivos = validar_licao(licao)
        if not ok:
            licao["status"] = "rejeitada"
            licao["motivo"] = "; ".join(motivos)
            _metricas_bump(m, lessons_rejected=1)
            mudaram += 1
            log(f"portao: {licao['id']} rejeitada ({licao['motivo']})")
            continue
        if eh_julgamento(licao):
            _segurar(licao, "tom de julgamento, nao metodo — "
                            "Jarbas decide", m)
            mudaram += 1
            continue
        # Falha repetida no alvo: 3 tentativas do gabarito sem
        # um passe = a redacao nao cura o erro. Segura pro
        # Jarbas (reformular ou descartar) em vez de testar
        # pra sempre. A divergencia fica com a segurada (nao
        # repropoe sozinha): a decisao e do Jarbas, como toda
        # duvida que sobe.
        _falhas = sum(1 for h in licao.get("historico", [])
                      if not h.get("passe"))
        if _falhas >= 3 and int(licao.get("passes", 0)) == 0:
            _segurar(licao, "nao curou o caso-alvo em 3 "
                            "tentativas do gabarito — Jarbas "
                            "decide (reformular ou descartar)", m)
            mudaram += 1
            continue
        segura, motivo = checar_contradicao(licao, armadilhas,
                                            ativas)
        if segura:
            _segurar(licao, motivo, m)
            mudaram += 1
            continue
        if int(licao.get("passes", 0)) >= K_PASSES:
            _promover(licao, m)
            mudaram += 1
    return mudaram


def portao():
    m = _metricas()
    propostas = _normalizar(_load_json(PROPOSTAS_FILE, []))
    aplicar_portao(propostas, m)
    _save_json(PROPOSTAS_FILE, propostas)
    _recontar(m, propostas)
    _metricas_save(m)
    return 0


# ------------------------------------------------------------------
# AUTO-TESTE — injeta a candidata e roda o gabarito (o passe)
# ------------------------------------------------------------------
def _linha_de_base():
    st = _load_json(SELFTEST_FILE, {})
    return st.get("passed"), st.get("total")


def registrar_passe(propostas, licao, st_depois, base_passou):
    """Um passe = caso-alvo certo E suite sem regredir vs. base."""
    alvo = (licao.get("alvo") or {})
    caso_nome = (alvo.get("caso") or "")
    alvo_ok = None
    for r in st_depois.get("results", []) or []:
        if caso_nome and caso_nome in (r.get("name") or ""):
            alvo_ok = bool(r.get("ok"))
            break
    passou, total = st_depois.get("passed"), st_depois.get("total")
    sem_regressao = (base_passou is None or passou is None
                     or passou >= base_passou)
    passe = bool(alvo_ok) and sem_regressao
    licao.setdefault("historico", []).append({
        "at": _now(), "passed": passou, "total": total,
        "base": base_passou, "alvo_ok": alvo_ok, "passe": passe})
    if passe:
        licao["passes"] = int(licao.get("passes", 0)) + 1
    log(f"auto-teste: {licao['id']} alvo_ok={alvo_ok} "
        f"suite={passou}/{total} base={base_passou} -> "
        f"{'PASSE' if passe else 'sem passe'} "
        f"({licao['passes']}/{K_PASSES})")
    return passe


def auto_teste(sempre=False):
    propostas = _normalizar(_load_json(PROPOSTAS_FILE, []))
    cand = next((p for p in propostas
                 if p.get("status") == "provisoria"), None)
    if cand is None and not sempre:
        log("auto-teste: nenhuma candidata provisoria — nada a "
            "testar (sem gasto de olho)")
        return 0
    base_passou, _ = _linha_de_base()
    env = dict(os.environ)
    if cand is not None:
        env["LICOES_EXTRAS"] = (f"- [CANDIDATA {cand['id']}] "
                                f"{cand['lesson']}")
        log(f"auto-teste: testando candidata {cand['id']} "
            f"(base do gabarito: {base_passou})")
    r = subprocess.run(
        [sys.executable, str(BASE / "hunter.py"), "--selftest"],
        env=env, cwd=str(BASE), capture_output=True, text=True,
        timeout=1200)
    sys.stdout.write((r.stdout or "")[-2000:])
    if r.returncode != 0:
        log(f"auto-teste: hunter --selftest saiu {r.returncode} — "
            "passe nao registrado")
        return 0
    if cand is not None:
        m = _metricas()
        st = _load_json(SELFTEST_FILE, {})
        registrar_passe(propostas, cand, st, base_passou)
        aplicar_portao(propostas, m)
        _save_json(PROPOSTAS_FILE, propostas)
        _recontar(m, propostas)
        _metricas_save(m)
    return 0


# ------------------------------------------------------------------
# CANARY — marca as 1as leituras depois de cada promocao
# ------------------------------------------------------------------
def canary():
    canary = _load_json(CANARY_FILE, {"pendentes": []})
    pend = canary.get("pendentes") or []
    if not pend:
        return 0
    leituras = []
    for arq in BASE.glob("results-*.json"):
        d = _load_json(arq, {})
        if d.get("kind") == "fato" and d.get("places"):
            leituras.append((d.get("swept_at") or "",
                             d.get("want_number")))
    leituras.sort()
    mudou = False
    for item in pend:
        if len(item.get("estacoes", [])) >= item.get(
                "necessarias", CANARY_N):
            continue
        for quando, numero in leituras:
            if quando >= item["desde"] and numero not in item[
                    "estacoes"]:
                item["estacoes"].append(numero)
                mudou = True
                log(f"canary: leitura Nº{numero} marcada pra "
                    f"licao {item['lesson_id']} "
                    f"({len(item['estacoes'])}/{item['necessarias']})")
            if len(item["estacoes"]) >= item["necessarias"]:
                break
    if mudou:
        _save_json(CANARY_FILE, canary)
    return 0


# ------------------------------------------------------------------
def validar_arquivo():
    propostas = _load_json(PROPOSTAS_FILE, None)
    if not isinstance(propostas, list):
        print("propostas.json invalido (nao e lista)")
        return 1
    erros = 0
    for p in propostas:
        ok, motivos = validar_licao(p)
        print(f"{p.get('id')}: status={p.get('status')} "
              f"formato={'OK' if ok else 'RUIM: ' + '; '.join(motivos)}")
        if p.get("status") == "promovida" and not ok:
            erros += 1
    return erros


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    try:
        if cmd == "refletir":
            return refletir(os.environ.get("GITHUB_RUN_ID", ""))
        if cmd == "portao":
            return portao()
        if cmd == "auto-teste":
            return auto_teste(sempre="--sempre" in sys.argv)
        if cmd == "canary":
            return canary()
        if cmd == "validar":
            return validar_arquivo()
    except Exception as e:
        # O laco NUNCA quebra a cacada.
        log(f"erro interno ({type(e).__name__}: {str(e)[:160]}) — "
            "seguindo sem o laco neste turno")
        return 0
    print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main())
