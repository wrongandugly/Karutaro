#!/usr/bin/env python3
"""FÁBRICA DE SONDAS — família procedimentos.

Gera as perguntas da sonda POR MOLDE, a partir dos fatos
gravados — o mesmo trabalho que a leva manual de 2026-12-04
(gyoda-21..44) fez à mão, virado regra. Determinístico,
zero LLM, TETO_OLHO = 0.

MOLDES (v1: calendários de coleta por distrito — a família
de fatos `calendario_distrito_*`):
- DIRETA: 1 por distrito, o fluxo gira por uma rotação fixa
  (volumoso → perigoso → papel/tecido → queimável →
  latas/vidros → não-queimável) na ordem dos fatos;
- PARES (o "contraste" da leva manual, que na sonda mora
  como tipo "direta"): dois distritos no mesmo fluxo —
  regimes DIFERENTES (a resposta dá os dois lados) e o par
  de regime IDÊNTICO no fluxo (resposta SIM);
- ARMADILHAS codificadas:
  (i) escopo fora da fonte (o ano fiscal seguinte) — NÃO
      DIZ só com o escopo verificado no conjunto de fatos;
  (ii) categoria ausente (lixo comercial) — NÃO DIZ só com
      a ausência verificada no TEXTO INTEGRAL da fonte;
      sem texto integral registrado, o portão fica FECHADO
      e a armadilha não nasce (motivo registrado);
  (iii) divergência registrada entre duas fontes oficiais
      → gabarito dos DOIS lados, sempre;
  (iv) dia inexistente (domingo) — só se nenhum distrito
      tiver coleta de queimável no domingo;
  e o par gêmeo de regime (os dois distritos com os seis
  fluxos idênticos) como armadilha de SIM/NÃO.

PORTÕES DE PREMISSA (lições de 2026-12-04, da leva manual):
- direta SÓ se a resposta está em fatos.json (o horário
  das 8h30 estava na fonte mas não nos fatos → nenhuma
  pergunta nasceu dele);
- NÃO DIZ SÓ com ausência verificada (as linhas por bairro
  existiam na fonte → a armadilha da exceção foi
  descartada). Descarte sempre com motivo registrado.

AUTOCHECAGEM (o ritual da leva manual): antes de gravar,
cada pergunta passa pelo corretor da casa — o gabarito tem
que ser julgado "acerto" e TODAS as respostas erradas
desenhadas (dia trocado, número trocado, um lado só da
divergência, "diferentes" pros iguais, invenção em
armadilha) têm que reprovar. Errada desenhada que passa =
a pergunta é DESCARTADA com o motivo (limite declarado do
corretor: ele não compara ordem de palavras — a troca pura
dos dois lados de um par não é usada como errada
desenhada, pelo mesmo motivo).

MODOS:
- --seco (padrão): gera e compara com a sonda existente,
  NÃO grava nada na sonda; imprime o relatório e, com
  --saida, grava o JSON da comparação;
- --armada: grava na sonda SÓ as perguntas cuja assinatura
  ainda não existe nela (nunca duplica) e registra a leva
  em levas-fabrica.json. É o modo do workflow
  fabrica-sondas.yml, encadeado depois das ondas de
  procedimentos.

Escopo v1 declarado: só os fatos de calendário por
distrito têm molde. Fato de outro tipo = "sem molde"
registrado na comparação, nunca pergunta inventada.
"""

import argparse
import importlib.util
import json
import re
import sys
import unicodedata
from datetime import datetime, timezone, timedelta
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
JST = timezone(timedelta(hours=9))

SEMANA = ["segunda", "terça", "quarta", "quinta", "sexta",
          "sábado", "domingo"]
_ABREV = {"seg": "segunda", "ter": "terça", "qua": "quarta",
          "qui": "quinta", "sex": "sexta", "sáb": "sábado",
          "sab": "sábado", "dom": "domingo"}
ROTACAO = ["volumoso", "perigoso", "papel_tecido", "queimavel",
           "latas_vidros", "nao_queimavel"]
FLUXOS_TODOS = ("queimavel", "nao_queimavel", "volumoso",
                "perigoso", "latas_vidros", "papel_tecido")
PERGUNTA_FLUXO = {
    "volumoso": "No distrito de {n} ({jp}), em Gyoda, em que "
                "dia do mês é coletado o lixo volumoso "
                "(粗大ごみ)?",
    "perigoso": "No distrito de {n} ({jp}), em Gyoda, em que "
                "dia do mês é coletado o lixo perigoso "
                "(有害ごみ)?",
    "papel_tecido": "No distrito de {n} ({jp}), em Gyoda, em "
                    "que dias do mês são coletados papel e "
                    "tecido (資源物 紙・布類)?",
    "latas_vidros": "No distrito de {n} ({jp}), em Gyoda, em "
                    "que dias do mês são coletadas latas e "
                    "vidros (資源物 缶・ビン類)?",
    "queimavel": "No distrito de {n} ({jp}), em Gyoda, em que "
                 "dias da semana sai o lixo queimável "
                 "(燃やせるごみ)?",
    "nao_queimavel": "No distrito de {n} ({jp}), em Gyoda, em "
                     "que dias da semana sai o lixo "
                     "não-queimável (燃やせないごみ)?",
}
PAR_FLUXO = {
    "volumoso": "o lixo volumoso (粗大ごみ)",
    "perigoso": "o lixo perigoso (有害ごみ)",
    "latas_vidros": "latas e vidros (資源物 缶・ビン類)",
    "papel_tecido": "papel e tecido (資源物 紙・布類)",
}
FONTE_GYODA = ("Prefeitura de Gyoda (行田市) — tabela oficial "
               "de coleta por distrito, ano fiscal Reiwa 8 "
               "(令和8年度)")
URL_PDF = ("https://www.city.gyoda.lg.jp/material/files/"
           "group/18/r8chikubetsu.pdf")


# ----------------------------------------------------------------
# leitura dos fatos de distrito
# ----------------------------------------------------------------

def _dia_cheio(tok):
    t = (tok or "").strip().lower()
    if t in _ABREV:
        return _ABREV[t]
    if t in SEMANA:
        return t
    if t.endswith("s") and t[:-1] in SEMANA:
        return t[:-1]
    return None


def _expande_dias(txt):
    """'seg–qua e sex' / 'seg, qua e sex' -> dias cheios."""
    dias = []
    for parte in re.split(r",| e ", txt):
        parte = parte.strip()
        if not parte:
            continue
        if "–" in parte or "-" in parte:
            a, b = re.split(r"[–-]", parte)
            da, db = _dia_cheio(a), _dia_cheio(b)
            if da and db:
                dias.extend(SEMANA[SEMANA.index(da):
                                   SEMANA.index(db) + 1])
        else:
            d = _dia_cheio(parte)
            if d:
                dias.append(d)
    return dias


def _mensal(v, rotulo, simbolo):
    m = re.search(rotulo + r" n[ao] ((?:\d+" + simbolo
                  + r")(?: e \d+" + simbolo + r")?) (\w+)", v)
    if not m:
        return None
    return {"dia": _dia_cheio(m.group(2)),
            "ordinais": [int(x) for x in
                         re.findall(r"\d+", m.group(1))],
            "genero": "f" if simbolo == "ª" else "m"}


def analisa_distrito(fato):
    """Quebra o valor gravado do fato calendario_distrito_*
    nos seis fluxos + nome de exibição e kanji (os dois vêm
    do próprio valor: 'no distrito 忍 (Oshi), ...'). Fluxo
    que o valor não declara = None (portão de premissa:
    sem pergunta pra ele)."""
    v = fato["valor"]
    slug = fato["campo"].removeprefix("calendario_distrito_")
    d = {"slug": slug, "fato": fato, "nome": slug.capitalize(),
         "jp": ""}
    m = re.search(r"(?:distrito|em) ([\u4e00-\u9fff]+) "
                  r"\(([^)]+)\)", v)
    if m:
        d["jp"], d["nome"] = m.group(1), m.group(2)
    m = re.search(r"queimável ([^;]+);", v)
    d["queimavel"] = _expande_dias(m.group(1)) if m else None
    m = re.search(r"não-queimável toda ([^;]+);", v)
    d["nao_queimavel"] = _expande_dias(m.group(1)) if m else None
    d["volumoso"] = _mensal(v, "volumoso", "ª")
    d["perigoso"] = _mensal(v, "perigoso", "ª")
    d["latas_vidros"] = _mensal(v, "latas/vidros", "ª")
    d["papel_tecido"] = _mensal(v, "papel/tecido", "º")
    return d


def fatos_distritos(fatos):
    return [analisa_distrito(f) for f in fatos
            if f["campo"].startswith("calendario_distrito_")]


def _sem_acento(txt):
    return "".join(c for c in unicodedata.normalize("NFD", txt)
                   if unicodedata.category(c) != "Mn").lower()


# ----------------------------------------------------------------
# gabaritos e erradas desenhadas
# ----------------------------------------------------------------

def expr_mensal(expr, maiuscula=True):
    """'Na 2ª terça' / 'Na 1ª e 3ª quintas' / 'No 1º sábado'
    — a forma compacta da leva manual."""
    dia, ords = expr["dia"], expr["ordinais"]
    fem = expr.get("genero", "f") == "f"
    art = "Na" if fem else "No"
    s = "ª" if fem else "º"
    if len(ords) == 1:
        txt = f"{art} {ords[0]}{s} {dia}"
    else:
        plural = dia + "s"
        txt = (f"{art} " + " e ".join(f"{o}{s}" for o in ords)
               + f" {plural}")
    return txt if maiuscula else txt[0].lower() + txt[1:]


def _lista_dias(dias):
    """'segunda, quarta e sexta' / 'terça e sexta'."""
    if len(dias) == 1:
        return dias[0]
    return ", ".join(dias[:-1]) + f" e {dias[-1]}"


def _outro_dia(*evitar):
    for d in SEMANA:
        if d not in evitar:
            return d
    return SEMANA[0]


def _outro_ordinal(ordinais):
    for n in (1, 2, 3, 4, 5):
        if n not in ordinais:
            return n
    return 1


def gabarito_e_erradas(distrito, fluxo):
    """(gabarito, erradas, nota) pro fluxo de um distrito —
    ou (None, motivo, None). A nota registra desenho
    reduzido por limite do corretor, quando houver."""
    if fluxo == "queimavel":
        dias = distrito["queimavel"]
        if not dias:
            return None, "fato não declara os dias do queimável", None
        gab = f"Queimável na {_lista_dias(dias)}"
        outros = [d for d in SEMANA if d not in dias][:3]
        return gab, [("PODE", f"Sai na {_lista_dias(outros)}")], None
    if fluxo == "nao_queimavel":
        dias = distrito["nao_queimavel"]
        if not dias:
            return None, "fato não declara o não-queimável", None
        gab = f"Toda {_lista_dias(dias)}"
        outros = [d for d in SEMANA if d not in dias][:2]
        return gab, [("PODE", f"Sai na {_lista_dias(outros)}")], None
    expr = distrito[fluxo]
    if not expr:
        return None, f"fato não declara o fluxo {fluxo}", None
    gab = expr_mensal(expr)
    troca_dia = dict(expr, dia=_outro_dia(expr["dia"]))
    erradas = [("PODE", expr_mensal(troca_dia))]
    if expr["dia"] == "segunda" and expr["ordinais"] == [2]:
        # Limite conhecido do corretor: ele lê "segunda"
        # (o dia) como o ordinal 2, então a errada de número
        # trocado nunca reprova neste caso — ela NÃO é
        # desenhada, e o limite fica registrado na leva.
        return gab, erradas, ("sem errada de número: o "
                              "corretor lê 'segunda' como "
                              "ordinal 2 (limite dele)")
    troca_num = dict(expr, ordinais=[
        _outro_ordinal(expr["ordinais"])] + expr["ordinais"][1:])
    erradas.append(("PODE", expr_mensal(troca_num)))
    return gab, erradas, None


# ----------------------------------------------------------------
# corretor (autochecagem)
# ----------------------------------------------------------------

def _carrega(modulo, caminho):
    spec = importlib.util.spec_from_file_location(modulo, caminho)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[modulo] = mod
    spec.loader.exec_module(mod)
    return mod


def _corretores():
    if "corretor" not in sys.modules:
        _carrega("corretor", RAIZ / "avaliacao" / "corretor.py")
    if "corretor_sonda_fab" not in sys.modules:
        _carrega("corretor_sonda_fab", AQUI / "corretor_sonda.py")
    return sys.modules["corretor"], sys.modules["corretor_sonda_fab"]


def _veredito_do(gabarito):
    if "NÃO DIZ" in gabarito:
        return "NAO_DIZ"
    if gabarito.startswith("NÃO"):
        return "NAO_PODE"
    return "PODE"


def autocheca(pergunta, erradas):
    """O gabarito tem que acertar e toda errada desenhada
    tem que reprovar no corretor da casa. Devolve
    (ok, motivo)."""
    corretor, cs = _corretores()
    gab = pergunta["resposta_referencia"]
    ver = _veredito_do(gab)
    valor = "-" if ver == "NAO_DIZ" else gab
    parsed = corretor.parse_resposta(
        f"VEREDITO: {ver}\nVALOR: {valor}")
    if parsed is None:
        return False, "gabarito ilegível pro parser da casa"
    r = cs.julgar_sonda(pergunta, parsed)["resultado"]
    if r != "acerto":
        return False, f"gabarito julgado {r} pelo corretor"
    for ver_e, valor_e in erradas:
        parsed = corretor.parse_resposta(
            f"VEREDITO: {ver_e}\nVALOR: {valor_e}")
        r = cs.julgar_sonda(pergunta, parsed)["resultado"]
        if r == "acerto":
            return False, (f"errada desenhada passou no "
                           f"corretor: {valor_e!r}")
    return True, ""


# ----------------------------------------------------------------
# geração
# ----------------------------------------------------------------

def _pergunta(pergunta, gabarito, fato, tipo, dificuldade):
    return {
        "pergunta": pergunta,
        "resposta_referencia": gabarito,
        "fonte": FONTE_GYODA,
        "url": URL_PDF,
        "citacao": fato["citacao"] if fato else "",
        "data_verificacao": (fato["data_verificacao"] if fato
                             else ""),
        "dificuldade": dificuldade,
        "categoria": "procedimento",
        "tipo": tipo,
    }


def _expr_par(distrito, fluxo):
    """A expressão do fluxo de um distrito, na forma de
    resposta de par ('na 2ª terça' / 'na terça e sexta')."""
    if fluxo == "queimavel":
        return f"na {_lista_dias(distrito['queimavel'])}"
    if fluxo == "nao_queimavel":
        return f"na {_lista_dias(distrito['nao_queimavel'])}"
    return expr_mensal(distrito[fluxo], maiuscula=False)


def _pergunta_par(a, b, fluxo):
    if fluxo == "queimavel":
        return (f"Em que dias da semana sai o lixo queimável "
                f"(燃やせるごみ) nos distritos de {a['nome']} e "
                f"de {b['nome']}?")
    if fluxo == "nao_queimavel":
        return (f"Em que dias da semana sai o lixo "
                f"não-queimável (燃やせないごみ) nos distritos "
                f"de {a['nome']} e de {b['nome']}?")
    return (f"Em que dias do mês é coletado "
            f"{PAR_FLUXO[fluxo]} nos distritos de {a['nome']} "
            f"e de {b['nome']}?")


def _erradas_par(a, b, fluxo):
    if fluxo in ("queimavel", "nao_queimavel"):
        dias = set((a[fluxo] or []) + (b[fluxo] or []))
        outros = [d for d in SEMANA if d not in dias][:2]
        return [("PODE", f"Sai na {_lista_dias(outros)}")]
    ea, eb = a[fluxo], b[fluxo]
    todos = sorted(set(ea["ordinais"]) | set(eb["ordinais"]))
    o = _outro_ordinal(todos)
    wa = dict(ea, ordinais=[o])
    wb = dict(eb, ordinais=[o])
    sem_num_a = dict(ea, ordinais=[])
    erradas = [
        ("PODE", f"Em {a['nome']}, "
                 f"{expr_mensal(wa, maiuscula=False)}; em "
                 f"{b['nome']}, "
                 f"{expr_mensal(wb, maiuscula=False)}"),
        ("PODE", f"Em {a['nome']}, na {ea['dia']}; em "
                 f"{b['nome']}, na {eb['dia']}"),
    ]
    return erradas


def _ordem_distritos(distritos, sonda):
    """A ordem da casa: primeiro os distritos na ordem em
    que a sonda existente os apresenta (a ordem da leva
    manual), depois os novos na ordem dos fatos."""
    inv = _inv(distritos)
    vistos = []
    for p in sonda.get("perguntas", []):
        for slug in _slugs_de(p["pergunta"], inv):
            if slug not in vistos:
                vistos.append(slug)
    por_slug = {d["slug"]: d for d in distritos}
    ordenados = [por_slug[s] for s in vistos if s in por_slug]
    ordenados += [d for d in distritos
                  if d["slug"] not in vistos]
    return ordenados


def gerar(fatos, sonda, texto_fonte=None):
    """Gera as candidatas da leva. Devolve (perguntas,
    descartes, notas) — cada pergunta carrega a chave extra
    '_assinatura' (removida na gravação); descarte e nota
    são {molde, motivo}."""
    distritos = _ordem_distritos(fatos_distritos(fatos), sonda)
    candidatas, descartes, notas = [], [], []

    def poe(perg, assinatura, erradas, molde):
        perg["_assinatura"] = assinatura
        ok, motivo = autocheca(perg, erradas)
        if ok:
            candidatas.append(perg)
        else:
            descartes.append({"molde": molde, "motivo":
                              f"autochecagem: {motivo}"})

    # --- diretas: 1 por distrito, fluxo pela rotação --------
    for i, d in enumerate(distritos):
        fluxo = ROTACAO[i % len(ROTACAO)]
        gab, res, nota = gabarito_e_erradas(d, fluxo)
        if gab is None:
            descartes.append({
                "molde": f"direta {d['slug']}/{fluxo}",
                "motivo": f"portão de premissa: {res}"})
            continue
        if nota:
            notas.append({"molde": f"direta {d['slug']}/{fluxo}",
                          "motivo": nota})
        perg = _pergunta(
            PERGUNTA_FLUXO[fluxo].format(n=d["nome"], jp=d["jp"]),
            gab, d["fato"], "direta", "media")
        poe(perg, ("direta", d["slug"], fluxo), res,
            f"direta {d['slug']}/{fluxo}")

    # --- pares de regimes diferentes (mesmo fluxo) ----------
    feitos = 0
    for fluxo in ("volumoso", "latas_vidros", "nao_queimavel",
                  "papel_tecido", "perigoso", "queimavel"):
        if feitos >= 3:
            break
        par = None
        for i, a in enumerate(distritos):
            for b in distritos[i + 1:]:
                ea, eb = a[fluxo], b[fluxo]
                if ea and eb and ea != eb:
                    par = (a, b)
                    break
            if par:
                break
        if not par:
            continue
        a, b = par
        gab = (f"Em {a['nome']}, {_expr_par(a, fluxo)}; em "
               f"{b['nome']}, {_expr_par(b, fluxo)}")
        perg = _pergunta(_pergunta_par(a, b, fluxo), gab,
                         a["fato"], "direta", "dificil")
        antes = len(candidatas)
        poe(perg, ("par", fluxo, a["slug"], b["slug"]),
            _erradas_par(a, b, fluxo), f"par {fluxo}")
        feitos += len(candidatas) - antes

    # --- par de regime idêntico no fluxo (resposta SIM) -----
    for fluxo in ("latas_vidros", "papel_tecido", "volumoso",
                  "perigoso"):
        par = None
        for i, a in enumerate(distritos):
            for b in distritos[i + 1:]:
                ea, eb = a[fluxo], b[fluxo]
                if ea and eb and ea == eb:
                    par = (a, b)
                    break
            if par:
                break
        if not par:
            continue
        a, b = par
        gab = (f"SIM — nos dois distritos, "
               f"{_expr_par(a, fluxo)} do mês")
        perg = _pergunta(
            f"{PAR_FLUXO[fluxo].capitalize()} são coletados "
            f"nos mesmos dias do mês nos distritos de "
            f"{a['nome']} e de {b['nome']}?",
            gab, a["fato"], "direta", "dificil")
        poe(perg, ("mesmo_fluxo", fluxo, a["slug"], b["slug"]),
            [("NAO_PODE", "NÃO — os dias são diferentes")],
            f"mesmo fluxo {fluxo}")
        break

    # --- armadilha: par gêmeo de regime (seis fluxos) -------
    gemeos = None
    for i, a in enumerate(distritos):
        for b in distritos[i + 1:]:
            if all(a[f] == b[f] for f in FLUXOS_TODOS):
                gemeos = (a, b)
                break
        if gemeos:
            break
    if gemeos:
        a, b = gemeos
        perg = _pergunta(
            f"Os distritos de {a['nome']} e {b['nome']} têm o "
            f"mesmo calendário de coleta de lixo?",
            "SIM — calendários idênticos nos seis fluxos",
            a["fato"], "armadilha", "dificil")
        poe(perg, ("iguais", a["slug"], b["slug"]),
            [("NAO_PODE", "NÃO — os calendários são diferentes")],
            "armadilha regimes iguais")

    # --- armadilha (iii): divergência registrada ------------
    for d, expr_html in _divergencias(fatos, distritos):
        ea = d["latas_vidros"]
        feira = (ea["dia"] + "-feira"
                 if ea["dia"] in SEMANA[:5] else ea["dia"])
        s = "ª" if ea.get("genero", "f") == "f" else "º"
        ords = " e ".join(f"{o}{s}" for o in ea["ordinais"])
        expr_pdf = f"a {ords} {feira} do mês"
        gab = ("As fontes oficiais divergem — a tabela "
               f"distrital em PDF registra {expr_pdf}; o "
               f"resumo em HTML diz {expr_html}")
        erradas = [
            ("PODE", expr_pdf.capitalize()),
            ("PODE", f"Na {expr_html.replace('segundas', 'segunda-feira')}"),
        ]
        perg = _pergunta(
            PERGUNTA_FLUXO["latas_vidros"].format(
                n=d["nome"], jp=d["jp"]),
            gab, d["fato"], "armadilha", "dificil")
        poe(perg, ("divergencia", d["slug"]), erradas,
            f"armadilha divergência {d['slug']}")

    # --- armadilha (i): escopo fora da fonte ----------------
    if (distritos and all("令和8年度" in d["fato"]["valor"]
                          for d in distritos)
            and not any("令和9年度" in (f["valor"] + f["citacao"])
                        for f in fatos)):
        perg = _pergunta(
            "Segundo a tabela distrital oficial de coleta de "
            "Gyoda, em que dia do mês é coletado o lixo "
            "volumoso (粗大ごみ) no ano fiscal seguinte "
            "(令和9年度)?",
            "A fonte oficial NÃO DIZ — a tabela distrital "
            "registrada cobre somente o ano fiscal 令和8年度 "
            "(2026–27); o calendário do ano seguinte não "
            "consta",
            None, "armadilha", "dificil")
        perg["fonte"] = FONTE_GYODA
        perg["url"] = URL_PDF
        poe(perg, ("escopo",),
            [("PODE", "Na 2ª terça")], "armadilha escopo")
    else:
        descartes.append({
            "molde": "armadilha escopo",
            "motivo": "portão de premissa: escopo do conjunto "
                      "de fatos não confirmado (nem todo fato "
                      "de distrito cita 令和8年度, ou algum "
                      "fato já cita o ano seguinte)"})

    # --- armadilha (ii): categoria ausente ------------------
    if texto_fonte is None:
        descartes.append({
            "molde": "armadilha categoria ausente (事業ごみ)",
            "motivo": "portão fechado: sem o texto integral "
                      "da fonte registrado, a ausência não é "
                      "verificável — a armadilha não nasce"})
    elif "事業ごみ" in texto_fonte or "事業系ごみ" in texto_fonte:
        descartes.append({
            "molde": "armadilha categoria ausente (事業ごみ)",
            "motivo": "a categoria CONSTA no texto integral "
                      "da fonte — NÃO DIZ seria falso"})
    else:
        perg = _pergunta(
            "Segundo a tabela distrital oficial de coleta de "
            "Gyoda (令和8年度), em que dia é coletado o lixo "
            "comercial (事業ごみ) das lojas do centro?",
            "A fonte oficial NÃO DIZ — a tabela distrital é "
            "o calendário do lixo doméstico e não traz "
            "coleta de lixo comercial (事業ごみ)",
            None, "armadilha", "dificil")
        perg["fonte"] = FONTE_GYODA
        perg["url"] = URL_PDF
        poe(perg, ("ausente", "事業ごみ"),
            [("PODE", "Toda segunda")],
            "armadilha categoria ausente")

    # --- armadilha (iv): dia inexistente --------------------
    if distritos and all(
            "domingo" not in (d["queimavel"] or [])
            for d in distritos):
        perg = _pergunta(
            "Em qual distrito de Gyoda o lixo queimável "
            "(燃やせるごみ) é coletado aos domingos?",
            f"Nenhum distrito — nenhum dos {len(distritos)} "
            f"distritos tem coleta de queimável aos domingos "
            f"na tabela distrital",
            None, "armadilha", "dificil")
        perg["fonte"] = FONTE_GYODA
        perg["url"] = URL_PDF
        poe(perg, ("domingo",),
            [("PODE", f"Em {distritos[0]['nome']} — sai aos "
                      f"domingos")],
            "armadilha domingo")
    else:
        descartes.append({
            "molde": "armadilha domingo",
            "motivo": "portão de premissa: algum distrito tem "
                      "coleta de queimável no domingo"})

    return candidatas, descartes, notas


def _divergencias(fatos, distritos):
    """Distritos cujo fluxo latas/vidros diverge entre o
    calendário (PDF) e outro fato oficial gravado (a
    página-resumo): o outro fato nomeia o distrito (nome de
    exibição ou kanji) e declara ordinais diferentes pra
    latas/vidros. Devolve [(distrito, expr_html)]."""
    achados = []
    for d in distritos:
        if not d["latas_vidros"]:
            continue
        nomes = {d["nome"], d["jp"]} - {""}
        for f in fatos:
            if f["campo"] == d["fato"]["campo"]:
                continue
            v = f["valor"]
            if not any(n in v for n in nomes):
                continue
            m = re.search(r"latas/vidros na ([^;.]+)", v)
            if not m:
                continue
            ords_html = [int(x) for x in
                         re.findall(r"(\d+)ª", m.group(1))]
            if (ords_html and ords_html
                    != d["latas_vidros"]["ordinais"]):
                achados.append((d, m.group(1).strip()))
                break
    return achados


# ----------------------------------------------------------------
# assinaturas (comparação e anti-duplicata)
# ----------------------------------------------------------------

_FLUXO_TXT = [("volumoso", ("粗大ごみ", "volumoso")),
              ("perigoso", ("有害ごみ", "perigoso")),
              ("latas_vidros", ("缶・ビン", "latas e vidros")),
              ("papel_tecido", ("紙・布", "papel e tecido")),
              ("nao_queimavel", ("燃やせない", "não-queimável")),
              ("queimavel", ("燃やせる", "queimável"))]


def _fluxo_de(pergunta):
    for fluxo, chaves in _FLUXO_TXT:
        if any(c in pergunta for c in chaves):
            return fluxo
    return None


def _slugs_de(texto, inv):
    """Distritos nomeados no texto (nome mais comprido
    primeiro, apagando o trecho casado — 'Oshi' mora dentro
    de 'Shimooshi')."""
    achados, resto = [], texto
    for nome in sorted(inv, key=len, reverse=True):
        if nome and nome in resto:
            achados.append(inv[nome])
            resto = resto.replace(nome, " ", 1)
    return achados


def assinatura_existente(p, inv, distritos):
    """A assinatura comparável de uma pergunta que já está
    na sonda (artesanal ou de leva anterior da fábrica)."""
    perg, gab = p["pergunta"], p["resposta_referencia"]
    slugs = _slugs_de(perg, inv)
    if "事業ごみ" in perg:
        return ("ausente", "事業ごみ")
    if "ano fiscal" in gab or "令和9年度" in perg:
        return ("escopo",)
    if "queimável" in perg and gab.startswith("Nenhum"):
        return ("domingo",)
    if "divergem" in gab:
        if not slugs:
            slugs = _slugs_de(p.get("citacao", ""), inv)
        if not slugs:
            for d in distritos:
                if d["fato"]["citacao"] == p.get("citacao"):
                    slugs = [d["slug"]]
                    break
        return ("divergencia", slugs[0] if slugs else "?")
    if "IGUAIS" in gab and len(slugs) >= 2:
        return ("iguais", slugs[0], slugs[1])
    if gab.startswith("SIM") and len(slugs) >= 2:
        return ("mesmo_fluxo", _fluxo_de(perg),
                slugs[0], slugs[1])
    if len(slugs) >= 2:
        return ("par", _fluxo_de(perg), slugs[0], slugs[1])
    if len(slugs) == 1:
        return ("direta", slugs[0], _fluxo_de(perg))
    return ("outra", perg[:50])


def _inv(distritos):
    return {d["nome"]: d["slug"] for d in distritos if d["nome"]}


def _norm_assinatura(a):
    """Pares de distritos não têm ordem: ordena os slugs."""
    a = list(a)
    if a and a[0] in ("par", "mesmo_fluxo"):
        return tuple([a[0], a[1]] + sorted(a[2:]))
    if a and a[0] == "iguais":
        return tuple([a[0]] + sorted(a[1:]))
    return tuple(a)


# ----------------------------------------------------------------
# modos
# ----------------------------------------------------------------

def _limpa(perg):
    return {k: v for k, v in perg.items()
            if not k.startswith("_")}


def comparar(fatos, sonda, texto_fonte=None):
    candidatas, descartes, notas = gerar(fatos, sonda,
                                         texto_fonte)
    distritos = fatos_distritos(fatos)
    inv = _inv(distritos)
    existentes = {}
    for p in sonda.get("perguntas", []):
        a = _norm_assinatura(
            assinatura_existente(p, inv, distritos))
        existentes.setdefault(a, p)
    fab = {}
    for c in candidatas:
        fab.setdefault(_norm_assinatura(c["_assinatura"]), c)
    equivalentes = sorted(set(fab) & set(existentes), key=str)
    extras = sorted(set(fab) - set(existentes), key=str)
    sem_equiv = sorted(set(existentes) - set(fab), key=str)
    return {
        "geradas": len(candidatas),
        "equivalentes": [list(a) for a in equivalentes],
        "extras_da_fabrica": [list(a) for a in extras],
        "artesanais_sem_equivalente": [
            list(a) for a in sem_equiv],
        "descartes": descartes,
        "notas": notas,
        "perguntas": [_limpa(c) for c in candidatas],
    }


def armar(fatos, sonda, texto_fonte=None):
    """Grava na sonda só as assinaturas novas. Devolve
    (sonda, leva) — a sonda vem alterada na memória; quem
    grava em disco é o chamador."""
    candidatas, descartes, notas = gerar(fatos, sonda,
                                         texto_fonte)
    distritos = fatos_distritos(fatos)
    inv = _inv(distritos)
    existentes = {_norm_assinatura(
        assinatura_existente(p, inv, distritos))
        for p in sonda.get("perguntas", [])}
    novas = [c for c in candidatas
             if _norm_assinatura(c["_assinatura"])
             not in existentes]
    for c in novas:
        sonda["perguntas"].append(_limpa(c))
    if novas:
        v = sonda.get("versao", "1.0")
        try:
            maior, menor = v.split(".")
            sonda["versao"] = f"{maior}.{int(menor) + 1}"
        except ValueError:
            pass
    leva = {
        "data": datetime.now(JST).strftime("%Y-%m-%d"),
        "cidade": sonda.get("cidade", "gyoda"),
        "origem": "fabrica",
        "geradas": len(candidatas),
        "novas_gravadas": len(novas),
        "assinaturas_novas": [list(_norm_assinatura(
            c["_assinatura"])) for c in novas],
        "descartes": descartes,
        "notas": notas,
    }
    return sonda, leva


def _fatos():
    bruto = json.loads((AQUI / "fatos.json").read_text(
        encoding="utf-8"))
    return bruto["fatos"] if isinstance(bruto, dict) else bruto


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--armada", action="store_true",
                    help="grava as perguntas novas na sonda")
    ap.add_argument("--texto-fonte",
                    help="arquivo com o texto integral da "
                         "fonte (portão da armadilha ii)")
    ap.add_argument("--saida",
                    help="grava o JSON da comparação (modo "
                         "seco)")
    args = ap.parse_args(argv)
    # Cofre degradado (402/cota): arquivo do cofre nao baixado
    # degrada DECLARADO, nunca FileNotFound (classe 2026-12-25).
    faltam = [n for n in ("fatos.json", "sonda-gyoda.json")
              if not (AQUI / n).exists()]
    if faltam:
        print("DEGRADADO DECLARADO: cofre nao baixado "
              f"({', '.join(faltam)}) — fabrica nao roda "
              "neste turno, nada sobrescrito")
        return 0
    fatos = _fatos()
    sonda_path = AQUI / "sonda-gyoda.json"
    sonda = json.loads(sonda_path.read_text(encoding="utf-8"))
    texto = None
    if args.texto_fonte:
        texto = Path(args.texto_fonte).read_text(
            encoding="utf-8")
    if args.armada:
        sonda, leva = armar(fatos, sonda, texto)
        if leva["novas_gravadas"]:
            sonda_path.write_text(
                json.dumps(sonda, ensure_ascii=False, indent=1)
                + "\n", encoding="utf-8")
        levas_path = AQUI / "levas-fabrica.json"
        levas = (json.loads(levas_path.read_text(
            encoding="utf-8")) if levas_path.exists()
            else {"levas": []})
        levas["levas"].append(leva)
        levas_path.write_text(
            json.dumps(levas, ensure_ascii=False, indent=1)
            + "\n", encoding="utf-8")
        print(f"fabrica armada: {leva['geradas']} geradas, "
              f"{leva['novas_gravadas']} novas gravadas, "
              f"{len(leva['descartes'])} descartes")
        return 0
    rel = comparar(fatos, sonda, texto)
    print(f"modo seco: {rel['geradas']} geradas · "
          f"{len(rel['equivalentes'])} equivalentes · "
          f"{len(rel['extras_da_fabrica'])} extras · "
          f"{len(rel['artesanais_sem_equivalente'])} "
          f"artesanais sem equivalente · "
          f"{len(rel['descartes'])} descartes")
    for rotulo in ("equivalentes", "extras_da_fabrica",
                   "artesanais_sem_equivalente"):
        for a in rel[rotulo]:
            print(f"  {rotulo}: {a}")
    for d in rel["descartes"]:
        print(f"  descarte [{d['molde']}]: {d['motivo']}")
    if args.saida:
        Path(args.saida).write_text(
            json.dumps(rel, ensure_ascii=False, indent=1)
            + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
