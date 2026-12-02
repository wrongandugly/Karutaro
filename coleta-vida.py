#!/usr/bin/env python3
# coleta-vida.py — Karutaro: a foto semanal da CESTA DA VIDA (passo 8).
# Fontes OFICIAIS, sem chave, sem olho (so baixa arquivo e faz conta):
#   arroz 5kg nacional  — MAFF, PDF estavel ksppos.pdf (KSP-POS, ~1.000 lojas, semanal)
#     o PDF SO carrega arroz, em 3 cortes da mesma semana: media geral (desde o inicio),
#     marca (銘柄米) e mistura (ブレンド米等) — estes dois entraram em 2026-11-30.
#   combustivel Saitama — ANRE/METI, Excel semanal detalhado (por provincia)
#     a planilha por provincia traz 5 series; gasolina/diesel/lampiao-loja desde o inicio,
#     haioku (ハイオク) e lampiao-entrega (灯油・配達) entraram em 2026-11-30.
# Series novas comecam na primeira semana em que sao coletadas de verdade (sem
# retropreencher): se a semana corrente ja estiver no caderno sem elas, a mesma
# semana e enriquecida com os valores DOS MESMOS arquivos oficiais (valores
# antigos nunca sao tocados nem sobrescritos).
# Caderno: indice-vida.json (uma linha por semana; indice base 100 na 1a semana
# de cada serie). O indice "cesta" segue a media das 4 series originais, para a
# serie historica nao mudar de significado; series novas tem indice proprio.
# Nunca inventa numero: fonte que falhar entra como null + nota em "falhas".
import json, os, re, subprocess, sys, unicodedata, urllib.request, zipfile
from datetime import datetime, timedelta, timezone
from xml.etree import ElementTree as ET

AVISOS = []  # sub-leituras que falharam sem derrubar a serie principal


JST = timezone(timedelta(hours=9))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
MAFF_PDF = "https://www.maff.go.jp/j/nousan/kokumotu/ksppos.pdf"
ANRE_PAGE = "https://www.enecho.meti.go.jp/statistics/petroleum_and_lpgas/pl007/results.html"
CAD = "indice-vida.json"
LOG = "coleta-vida.log"


def agora():
    return datetime.now(JST)


def log(msg):
    line = "[%s] %s" % (agora().strftime("%Y-%m-%d %H:%M JST"), msg)
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def baixa(url, timeout=60):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def squash(s):
    return unicodedata.normalize("NFKC", s or "")


# ---------- ARROZ (MAFF) ----------
def pdf_texto(b):
    # caminho 1: pdftotext (poppler) se existir
    try:
        with open("/tmp/_cesta.pdf", "wb") as f:
            f.write(b)
        out = subprocess.run(["pdftotext", "-layout", "/tmp/_cesta.pdf", "-"],
                             capture_output=True, timeout=60)
        if out.returncode == 0 and len(out.stdout) > 500:
            return out.stdout.decode("utf-8", "ignore")
    except Exception:
        pass
    # caminho 2: pdfplumber (pip, MIT) — texto mais limpo que o pypdf
    try:
        import io
        import pdfplumber
        with pdfplumber.open(io.BytesIO(b)) as pdf:
            t = "\n".join((p.extract_text() or "") for p in pdf.pages)
        if len(t) > 500:
            return t
    except Exception:
        pass
    # caminho 3: pypdf (pip, BSD-3)
    import io
    from pypdf import PdfReader
    r = PdfReader(io.BytesIO(b))
    return "\n".join((p.extract_text() or "") for p in r.pages)


def reiwa(y, m, d):
    return "%04d-%02d-%02d" % (2018 + int(y), int(m), int(d))


def _sub_arroz(t, rotulo, padrao):
    # sub-serie do mesmo PDF/semana; falhar aqui NAO derruba o preco principal
    m = re.search(padrao, t)
    if m:
        return int(m.group(1).replace(",", ""))
    AVISOS.append("arroz/%s: padrao nao encontrado no PDF" % rotulo)
    return None


def le_arroz():
    t = squash(pdf_texto(baixa(MAFF_PDF)))
    detalhe = {
        "marca_5kg": _sub_arroz(t, "marca",
            r"銘柄米\s*\(\s*\d+%\s*\)\s*の平均販売価格は前週比\s*[▲+]\s*[\d,]+円\s*\(\s*[▲+]\s*[\d.]+%\s*\)\s*の\s*([\d,]+)円"),
        "mistura_5kg": _sub_arroz(t, "mistura",
            r"ブレンド米等\s*\(\s*\d+%\s*\)\s*の平均販売価格は前週比\s*[▲+]\s*[\d,]+円\s*\(\s*[▲+]\s*[\d.]+%\s*\)\s*の\s*([\d,]+)円"),
    }
    m = re.search(r"令和(\d+)年(\d+)月(\d+)日の週の平均価格は、([\d,]+)円", t)
    if m:
        ini = reiwa(m.group(1), m.group(2), m.group(3))
        preco = int(m.group(4).replace(",", ""))
        fim = (datetime.strptime(ini, "%Y-%m-%d") + timedelta(days=6)).strftime("%Y-%m-%d")
        out = {"preco_5kg": preco, "semana": ini + "/" + fim,
               "fonte": "農林水産省 KSP-POS（全国・週次）"}
        out.update(detalhe)
        return out
    m = re.search(r"直近の販売価格.*?令和\d+年(\d+)月(\d+)日～(\d+)月(\d+)日\s*([\d,]+)円", t, re.S)
    if m:
        # ano reiwa nao capturado aqui; usa o ano da coleta como aproximacao rotulada
        preco = int(m.group(5).replace(",", ""))
        out = {"preco_5kg": preco, "semana": None,
               "fonte": "農林水産省 KSP-POS（全国・週次）"}
        out.update(detalhe)
        return out
    raise ValueError("padrao do preco do arroz nao encontrado no PDF")


# ---------- GUARDA DE PRECOS (B6) ----------
# Faixas de sanidade por serie (recusa EM VOZ ALTA, nunca grava fora da
# faixa). Arroz/gasolina: faixas da auditoria. Diesel/haioku/lampiao:
# derivadas no mesmo espirito da serie gravada em indice-vida.json
# (diesel 154,2/L, haioku 175,6/L, lampiao loja 2.532/18L = ~141/L,
# lampiao entrega 2.788/18L = ~155/L em 2026-11-29) com folga larga
# p/ variacao real, mas estreita o bastante p/ pegar coluna trocada.
FAIXAS_PRECO = {
    "arroz_5kg": (1000, 9000),
    "arroz_marca_5kg": (1000, 9000),
    "arroz_mistura_5kg": (1000, 9000),
    "gasolina_l": (100, 300),
    "diesel_l": (90, 280),
    "haioku_l": (110, 320),
    "lampiao_18l": (1000, 5000),
    "lampiao_entrega_18l": (1200, 5500),
}
_SERIE_DO_CAMPO = {}  # (bloco, campo) -> nome da serie (preenchido apos SERIES)


def precos_fora_da_faixa(entrada):
    """[(serie, valor, (min, max))] de tudo que esta fora da faixa."""
    fora = []
    for nome, bloco, campo in SERIES:
        v = _valor(entrada, bloco, campo)
        if v is None:
            continue
        faixa = FAIXAS_PRECO.get(nome)
        if faixa and not (faixa[0] <= v <= faixa[1]):
            fora.append((nome, v, faixa))
    return fora


def validar_precos(entrada):
    """Remove series fora da faixa e registra a recusa em 'falhas'.

    Devolve a lista de recusas. Serie principal recusada derruba o
    bloco inteiro (preco trocado nao pode virar verdade parcial).
    """
    fora = precos_fora_da_faixa(entrada)
    for nome, valor, faixa in fora:
        msg = ("PRECO RECUSADO %s = %s (faixa %s..%s) — B6"
               % (nome, valor, faixa[0], faixa[1]))
        log(msg)
        entrada.setdefault("falhas", []).append(msg)
    if fora:
        blocos = {dict((n, b) for n, b, c in SERIES)[n] for n, v, f in fora}
        principais = {"arroz_5kg", "gasolina_l", "diesel_l", "lampiao_18l"}
        if {n for n, v, f in fora} & principais:
            for bloco in blocos:
                entrada[bloco] = None
        else:
            for nome, bloco, campo in SERIES:
                if any(nome == n for n, v, f in fora):
                    if entrada.get(bloco):
                        entrada[bloco][campo] = None
    return fora


# ---------- COMBUSTIVEL (ANRE) ----------
# A planilha e lida pelo NOME do cabecalho (B6b), nunca mais so pela
# posicao fixa: se a ANRE reordenar colunas, o preco segue o rotulo.
# Posicao historica fica como reserva, usada so se o cabecalho nao
# for reconhecido (e ai o fato e registrado em AVISOS).
_ROTULOS_ANRE = (
    ("haioku_l", ("ハイオク",)),
    ("gasolina_l", ("レギュラー", "ガソリン")),
    ("diesel_l", ("軽油",)),
    ("lampiao_18l", ("灯油",)),
    ("lampiao_entrega_18l", ("灯油",)),  # 2a coluna de lampiao = entrega
)
_POSICOES_ANRE = {"haioku_l": 3, "gasolina_l": 5, "diesel_l": 7,
                  "lampiao_18l": 9, "lampiao_entrega_18l": 11}


def _mapa_colunas_anre(linhas):
    """{serie: indice da coluna} a partir da linha de cabecalho.

    Procura nas primeiras linhas uma que carregue os rotulos das
    series; a 1a coluna '灯油' e a de loja, a 2a a de entrega.
    Devolve (mapa, usou_cabecalho).
    """
    for row in linhas[:8]:
        if not row:
            continue
        textos = [squash(str(c or "")) for c in row]
        mapa, lampiao = {}, []
        for idx, t in enumerate(textos):
            for nome, rotulos in _ROTULOS_ANRE:
                if any(r in t for r in rotulos):
                    if nome.startswith("lampiao"):
                        lampiao.append(idx)
                    elif nome not in mapa:
                        mapa[nome] = idx
                    break
        if lampiao:
            mapa["lampiao_18l"] = lampiao[0]
            if len(lampiao) > 1:
                mapa["lampiao_entrega_18l"] = lampiao[1]
        if "gasolina_l" in mapa and "diesel_l" in mapa:
            return mapa, True
    return dict(_POSICOES_ANRE), False


def _data_levantamento(linhas, idx_saitama, mapa):
    """Data do levantamento: linha de datas (a 6a, historicamente),
    lida nas colunas de preco JA mapeadas — nunca num indice fixo."""
    candidatas = []
    if len(linhas) > 5:
        candidatas.append(linhas[5])
    candidatas.extend(r for i, r in enumerate(linhas) if i != idx_saitama)
    for datas in candidatas:
        if not datas:
            continue
        for serie in ("gasolina_l", "diesel_l", "haioku_l"):
            idx = mapa.get(serie)
            if idx is None or idx >= len(datas):
                continue
            bruto = datas[idx]
            if bruto in (None, ""):
                continue
            if hasattr(bruto, "strftime"):
                return bruto.strftime("%Y-%m-%d")
            if isinstance(bruto, (int, float)):
                return (datetime(1899, 12, 30) +
                        timedelta(days=int(float(bruto)))).strftime("%Y-%m-%d")
    return ""


def _saitama_de_linhas(linhas):
    """Extrai Saitama de linhas ja lidas (lista de sequencias)."""
    for i, row in enumerate(linhas):
        if row is None or len(row) < 4:
            continue
        nome_pref = squash(str(row[1] or "")).replace(" ", "")
        if nome_pref != "埼玉":
            continue
        mapa, por_cabecalho = _mapa_colunas_anre(linhas)
        if not por_cabecalho:
            AVISOS.append("combustivel: cabecalho ANRE nao reconhecido; "
                          "usadas as posicoes historicas")

        def _v(serie, rotulo, derruba=True):
            idx = mapa.get(serie)
            try:
                v = row[idx] if idx is not None and idx < len(row) else None
                return float(v) if v not in (None, "") else None
            except Exception:
                if derruba:
                    raise
                AVISOS.append("combustivel/%s: coluna %s ilegivel"
                              % (rotulo, idx))
                return None

        gasolina = _v("gasolina_l", "gasolina")
        diesel = _v("diesel_l", "diesel")
        lampiao = _v("lampiao_18l", "lampiao")
        if gasolina is None or diesel is None or lampiao is None:
            raise ValueError("preco principal ilegivel na linha de Saitama")
        return {
            "gasolina_l": gasolina, "diesel_l": diesel,
            "lampiao_18l": lampiao,
            "haioku_l": _v("haioku_l", "haioku", derruba=False),
            "lampiao_entrega_18l": _v("lampiao_entrega_18l",
                                       "lampiao_entrega", derruba=False),
            "levantamento": _data_levantamento(linhas, i, mapa),
            "fonte": "資源エネルギー庁 石油製品価格調査（埼玉県・週次）",
        }
    raise ValueError("linha de Saitama nao encontrada no Excel")


def xlsx_saitama_openpyxl(b):
    # caminho novo (varredura 8): openpyxl (MIT) le a planilha de verdade
    import io
    from openpyxl import load_workbook
    wb = load_workbook(io.BytesIO(b), read_only=True, data_only=True)
    for ws in wb.worksheets:
        linhas = []
        for i, row in enumerate(ws.iter_rows(values_only=True)):
            linhas.append(row)
            if i > 60:
                break
        try:
            return _saitama_de_linhas(linhas)
        except ValueError:
            continue
    raise ValueError("linha de Saitama nao encontrada no Excel (openpyxl)")


def xlsx_saitama(b):
    try:
        return xlsx_saitama_openpyxl(b)
    except Exception:
        return xlsx_saitama_std(b)


def xlsx_saitama_std(b):
    M = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    ns = {"m": M}
    z = zipfile.ZipFile(__import__("io").BytesIO(b))
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        root = ET.fromstring(z.read("xl/sharedStrings.xml"))
        shared = ["".join(x.text or "" for x in si.iter("{%s}t" % M))
                  for si in root.findall("m:si", ns)]

    def val(c):
        v = c.find("m:v", ns)
        if c.get("t") == "s" and v is not None:
            return shared[int(v.text)]
        return v.text if v is not None else ""

    def serial(n):
        return (datetime(1899, 12, 30) + timedelta(days=int(float(n)))).strftime("%Y-%m-%d")

    for nome in z.namelist():
        if not re.match(r"xl/worksheets/sheet\d+\.xml$", nome):
            continue
        sheet = ET.fromstring(z.read(nome))
        linhas = []
        for r in sheet.iter("{%s}row" % M):
            cel = {}
            for c in r.findall("m:c", ns):
                col = "".join(ch for ch in c.get("r") if ch.isalpha())
                cel[col] = val(c)
            linhas.append(cel)
        # dict por letra de coluna -> lista posicional, p/ reusar a
        # MESMA leitura por cabecalho do caminho openpyxl (B6b)
        def _lista(cel):
            if not cel:
                return []
            mx = max((ord(k[0]) - 64 for k in cel if k), default=0)
            out = [None] * mx
            for k, v in cel.items():
                idx = 0
                for ch in k:
                    idx = idx * 26 + (ord(ch) - 64)
                out[idx - 1] = v
            # datas seriais chegam como texto neste caminho
            return [float(x) if isinstance(x, str) and x.replace(".", "", 1).isdigit()
                    and len(x) >= 5 and "." not in x else x for x in out]

        listas = [_lista(c) for c in linhas]
        # serial de data em texto -> numero, p/ _data_levantamento
        for lst in listas:
            for j, x in enumerate(lst):
                if isinstance(x, float) and x > 20000:
                    lst[j] = int(x)
        try:
            res = _saitama_de_linhas(listas)
        except ValueError:
            continue
        if res["levantamento"] and not re.match(r"\d{4}-", res["levantamento"]):
            bruto = res["levantamento"]
            try:
                res["levantamento"] = serial(bruto)
            except Exception:
                pass
        return res
    raise ValueError("linha de Saitama nao encontrada no Excel")


def le_combustivel():
    html = ""
    try:
        html = baixa(ANRE_PAGE, 40).decode("utf-8", "ignore")
    except Exception as e:
        log("pagina ANRE falhou direto (%s); tentando Jina" % e)
    links = re.findall(r"/pl007/xlsx/(\d{6})\.xlsx", html)
    if not links:
        txt = baixa("https://r.jina.ai/" + ANRE_PAGE, 60).decode("utf-8", "ignore")
        links = re.findall(r"/pl007/xlsx/(\d{6})\.xlsx", txt)
    if not links:
        raise ValueError("link do Excel detalhado nao encontrado")
    url = "https://www.enecho.meti.go.jp/statistics/petroleum_and_lpgas/pl007/xlsx/%s.xlsx" % links[0]
    return xlsx_saitama(baixa(url, 60))


# ---------- CADERNO ----------
# series: (chave no indice, bloco, campo) — as 4 primeiras sao a cesta original
SERIES = [("arroz_5kg", "arroz", "preco_5kg"),
          ("diesel_l", "combustivel_saitama", "diesel_l"),
          ("gasolina_l", "combustivel_saitama", "gasolina_l"),
          ("lampiao_18l", "combustivel_saitama", "lampiao_18l"),
          ("arroz_marca_5kg", "arroz", "marca_5kg"),
          ("arroz_mistura_5kg", "arroz", "mistura_5kg"),
          ("haioku_l", "combustivel_saitama", "haioku_l"),
          ("lampiao_entrega_18l", "combustivel_saitama", "lampiao_entrega_18l")]
SERIES_CESTA = ["arroz_5kg", "diesel_l", "gasolina_l", "lampiao_18l"]


def _valor(entrada, bloco, campo):
    return (entrada.get(bloco) or {}).get(campo)


def _base_serie(caderno, bloco, campo):
    # primeiro valor nao-nulo da serie no caderno (a base 100 dela)
    for e in caderno:
        v = _valor(e, bloco, campo)
        if v:
            return v
    return None


def atualiza_caderno(caderno, entrada):
    """Aplica a entrada ao caderno. Devolve (mudou, acao).

    B6c/B7: semana ja gravada NUNCA e sobrescrita — coleta que
    falhou/parcial so preenche o que falta, e o que ja estava fica
    byte a byte. Semana nova com fonte faltante entra com
    cesta=null + a falha registrada na linha (nunca media parcial
    com o nome da cesta cheia).
    """
    chave = (entrada["arroz"] or {}).get("semana"), (entrada["combustivel_saitama"] or {}).get("levantamento")
    for e in caderno:
        if ((e.get("arroz") or {}).get("semana"), (e.get("combustivel_saitama") or {}).get("levantamento")) == chave:
            novos = []
            for nome, bloco, campo in SERIES:
                if _valor(e, bloco, campo) is None and _valor(entrada, bloco, campo) is not None:
                    e.setdefault(bloco, {})[campo] = _valor(entrada, bloco, campo)
                    novos.append(nome)
            if entrada.get("falhas"):
                gravadas = e.setdefault("falhas", [])
                for f in entrada["falhas"]:
                    if f not in gravadas:
                        gravadas.append(f)
            if novos:
                idx = e.setdefault("indice", {})
                for nome, bloco, campo in SERIES:
                    if nome in novos:
                        b = _base_serie(caderno, bloco, campo)
                        v = _valor(e, bloco, campo)
                        if b and v:
                            idx[nome] = round(100.0 * v / b, 1)
                # cesta so volta a existir se as 4 series estiverem la
                if all(_valor(e, b2, c2) is not None
                       for n2, b2, c2 in SERIES if n2 in SERIES_CESTA):
                    vals = [idx[n2] for n2, b2, c2 in SERIES
                            if n2 in SERIES_CESTA and idx.get(n2)]
                    if len(vals) == len(SERIES_CESTA):
                        idx["cesta"] = round(sum(vals) / len(vals), 1)
                log("semana ja registrada (%s); series novas incorporadas: %s"
                    % (chave, ", ".join(novos)))
                return True, "enriquecida"
            log("semana ja registrada (%s); nada a fazer" % (chave,))
            return bool(entrada.get("falhas")), "registrada"
    # B6c: recoleta PARCIAL de semana ja gravada (uma fonte falhou e
    # a chave veio pela metade) NAO vira linha nova nem toca nos
    # valores gravados — so registra a falha na linha existente.
    for e in caderno:
        mesma_semana = (chave[0] and (e.get("arroz") or {}).get("semana") == chave[0])
        mesmo_levant = (chave[1] and (e.get("combustivel_saitama") or {}).get("levantamento") == chave[1])
        if (mesma_semana or mesmo_levant) and (
                (entrada.get("arroz") is None and e.get("arroz")) or
                (entrada.get("combustivel_saitama") is None and e.get("combustivel_saitama"))):
            gravadas = e.setdefault("falhas", [])
            novas_f = [f for f in entrada.get("falhas", []) if f not in gravadas]
            gravadas.extend(novas_f)
            log("recoleta parcial da semana gravada (%s/%s): valores "
                "preservados, falha registrada (B6c)"
                % ((e.get("arroz") or {}).get("semana"),
                   (e.get("combustivel_saitama") or {}).get("levantamento")))
            return bool(novas_f), "falha_recoleta"
    idx = {}
    vals = []
    faltam_cesta = []
    for nome, bloco, campo in SERIES:
        atual = _valor(entrada, bloco, campo)
        b = _base_serie(caderno, bloco, campo)
        if b is None:
            b = atual
        if atual and b:
            idx[nome] = round(100.0 * atual / b, 1)
            if nome in SERIES_CESTA:
                vals.append(idx[nome])
        if nome in SERIES_CESTA and not atual:
            faltam_cesta.append(nome)
    if faltam_cesta or len(vals) != len(SERIES_CESTA):
        idx["cesta"] = None
        nota = ("cesta incompleta: faltam %s — cesta=null (B7)"
                % ", ".join(faltam_cesta or ["series da cesta"]))
        if nota not in entrada.setdefault("falhas", []):
            entrada["falhas"].append(nota)
        log("B7: " + nota)
    else:
        idx["cesta"] = round(sum(vals) / len(vals), 1)
    entrada["indice"] = idx
    caderno.append(entrada)
    log("caderno: semana registrada; indice da cesta = %s" % idx.get("cesta"))
    return True, "nova"


def main():
    entrada = {"coletado_em": agora().strftime("%Y-%m-%d %H:%M JST"), "falhas": []}
    try:
        entrada["arroz"] = le_arroz()
        a = entrada["arroz"]
        log("arroz: ¥%s (%s) marca ¥%s mistura ¥%s"
            % (a["preco_5kg"], a["semana"], a.get("marca_5kg"), a.get("mistura_5kg")))
    except Exception as e:
        entrada["arroz"] = None
        entrada["falhas"].append("arroz: %s" % e)
        log("arroz FALHOU: %s" % e)
    try:
        entrada["combustivel_saitama"] = le_combustivel()
        c = entrada["combustivel_saitama"]
        log("combustivel Saitama: diesel ¥%s/L gasolina ¥%s/L haioku ¥%s/L lampiao ¥%s entrega ¥%s (%s)"
            % (c["diesel_l"], c["gasolina_l"], c.get("haioku_l"),
               c["lampiao_18l"], c.get("lampiao_entrega_18l"), c["levantamento"]))
    except Exception as e:
        entrada["combustivel_saitama"] = None
        entrada["falhas"].append("combustivel: %s" % e)
        log("combustivel FALHOU: %s" % e)
    entrada["falhas"].extend("aviso: %s" % a for a in AVISOS)
    # B6: guarda de sanidade ANTES de qualquer gravacao
    validar_precos(entrada)
    if entrada["arroz"] is None and entrada["combustivel_saitama"] is None:
        log("nenhuma fonte respondeu (ou tudo recusado); caderno intocado")
        return 1

    caderno = []
    if os.path.exists(CAD):
        with open(CAD, encoding="utf-8") as f:
            caderno = json.load(f)
    mudou, _acao = atualiza_caderno(caderno, entrada)
    if mudou:
        with open(CAD, "w", encoding="utf-8") as f:
            json.dump(caderno, f, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
