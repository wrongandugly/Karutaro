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


# ---------- COMBUSTIVEL (ANRE) ----------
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
        for row in linhas:
            if row is None or len(row) < 10:
                continue
            nome_pref = squash(str(row[1] or "")).replace(" ", "")
            if nome_pref == "埼玉":
                datas = linhas[5] if len(linhas) > 5 else ()
                bruto = None
                for cand in (datas[5] if len(datas) > 5 else None,
                             datas[7] if len(datas) > 7 else None):
                    if cand not in (None, ""):
                        bruto = cand
                        break
                if hasattr(bruto, "strftime"):
                    levantamento = bruto.strftime("%Y-%m-%d")
                elif isinstance(bruto, (int, float)):
                    levantamento = (datetime(1899, 12, 30) +
                                    timedelta(days=int(float(bruto)))).strftime("%Y-%m-%d")
                else:
                    levantamento = str(bruto or "")

                def _extra(idx, rotulo):
                    # colunas novas da mesma planilha: falhar nao derruba as 3 originais
                    try:
                        v = row[idx]
                        return float(v) if v not in (None, "") else None
                    except Exception:
                        AVISOS.append("combustivel/%s: coluna %d ilegivel" % (rotulo, idx))
                        return None

                return {
                    "gasolina_l": float(row[5]), "diesel_l": float(row[7]),
                    "lampiao_18l": float(row[9]),
                    "haioku_l": _extra(3, "haioku"),
                    "lampiao_entrega_18l": _extra(11, "lampiao_entrega"),
                    "levantamento": levantamento,
                    "fonte": "資源エネルギー庁 石油製品価格調査（埼玉県・週次）",
                }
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
        for i, cel in enumerate(linhas):
            nome_pref = squash(cel.get("B") or "").replace(" ", "")
            if nome_pref == "埼玉":
                datas = linhas[5] if len(linhas) > 5 else {}

                def _extra_std(col, rotulo):
                    try:
                        v = cel.get(col)
                        return float(v) if v not in (None, "") else None
                    except Exception:
                        AVISOS.append("combustivel/%s: coluna %s ilegivel" % (rotulo, col))
                        return None

                return {
                    "gasolina_l": float(cel["F"]), "diesel_l": float(cel["H"]),
                    "lampiao_18l": float(cel["J"]),
                    "haioku_l": _extra_std("D", "haioku"),
                    "lampiao_entrega_18l": _extra_std("L", "lampiao_entrega"),
                    "levantamento": serial(datas.get("F") or datas.get("H")),
                    "fonte": "資源エネルギー庁 石油製品価格調査（埼玉県・週次）",
                }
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
    if entrada["arroz"] is None and entrada["combustivel_saitama"] is None:
        log("nenhuma fonte respondeu; caderno intocado")
        return 1

    caderno = []
    if os.path.exists(CAD):
        with open(CAD, encoding="utf-8") as f:
            caderno = json.load(f)
    chave = (entrada["arroz"] or {}).get("semana"), (entrada["combustivel_saitama"] or {}).get("levantamento")
    for e in caderno:
        if ((e.get("arroz") or {}).get("semana"), (e.get("combustivel_saitama") or {}).get("levantamento")) == chave:
            # mesma semana: NUNCA sobrescreve valor gravado; so incorpora series
            # novas que faltam, com os valores dos mesmos arquivos oficiais
            novos = []
            for nome, bloco, campo in SERIES:
                if _valor(e, bloco, campo) is None and _valor(entrada, bloco, campo) is not None:
                    e.setdefault(bloco, {})[campo] = _valor(entrada, bloco, campo)
                    novos.append(nome)
            if novos:
                idx = e.setdefault("indice", {})
                for nome, bloco, campo in SERIES:
                    if nome in novos:
                        b = _base_serie(caderno, bloco, campo)
                        v = _valor(e, bloco, campo)
                        if b and v:
                            idx[nome] = round(100.0 * v / b, 1)
                with open(CAD, "w", encoding="utf-8") as f:
                    json.dump(caderno, f, ensure_ascii=False, indent=1)
                log("semana ja registrada (%s); series novas incorporadas: %s"
                    % (chave, ", ".join(novos)))
            else:
                log("semana ja registrada (%s); nada a fazer" % (chave,))
            return 0
    # semana nova: indice base 100 na primeira semana de CADA serie
    idx = {}
    vals = []
    for nome, bloco, campo in SERIES:
        atual = _valor(entrada, bloco, campo)
        b = _base_serie(caderno, bloco, campo)
        if b is None:
            b = atual  # a serie nasce nesta semana: ela e a propria base
        if atual and b:
            idx[nome] = round(100.0 * atual / b, 1)
            if nome in SERIES_CESTA:
                vals.append(idx[nome])
    idx["cesta"] = round(sum(vals) / len(vals), 1) if vals else None
    entrada["indice"] = idx
    caderno.append(entrada)
    with open(CAD, "w", encoding="utf-8") as f:
        json.dump(caderno, f, ensure_ascii=False, indent=1)
    log("caderno: semana registrada; indice da cesta = %s" % idx.get("cesta"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
