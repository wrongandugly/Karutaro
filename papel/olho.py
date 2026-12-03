#!/usr/bin/env python3
"""OLHO DE PAPEL — a camada de leitura de PDF da frota
(Againdex, 2026-12-03). Capacidade COMPARTILHADA: qualquer
família que esbarre num PDF oficial chama este módulo em vez de
estacionar direto.

O que ele faz: recebe um PDF (bytes, caminho ou URL) e devolve o
texto extraído, página a página, com o MÉTODO de cada página e a
CONFIANÇA quando o método é OCR. A escada de leitura, nesta
ordem:

  1. TEXTO EMBUTIDO — a maioria dos PDFs municipais nasce digital
     e carrega a própria camada de texto; extrair é determinístico
     (poppler/pdftotext, modo fluxo + modo layout) e NÃO precisa
     de olho nenhum;
  2. OCR — só pras páginas que são imagem escaneada: renderiza
     (pdftocairo) e lê com o Tesseract (dados `jpn`), gravando a
     confiança média das palavras de cada página;
  3. VAZIO — nem texto nem OCR legível: a página volta marcada
     'vazio' e a família chamadora estaciona com motivo, como
     sempre.

Os portões (o coração do desenho — papel NÃO afrouxa a
disciplina):
  - o veredito continua exigindo citação verbatim ENCONTRADA no
    texto extraído (a conferência é da família chamadora, com a
    normalização de espaços de sempre);
  - a procedência registra que a fonte é PDF + o método
    (texto embutido × OCR) + a página — ver `metodo_do_trecho`;
  - trecho que só existe em página de OCR com confiança abaixo
    de CONFIANCA_MINIMA NÃO sustenta fato: `sustenta_fato`
    devolve False e a família grava NÃO DIZ ou estaciona com
    motivo OCR_FRACO — nunca veredito em cima de leitura fraca;
  - número, data ou regra lidos de trecho fraco seguem a mesma
    regra: sem confiança, sem fato.

Custo: ¥0 — CPU comum, sem GPU, sem API paga, sem cota de olho.
Ferramentas externas (pacotes padrão do Ubuntu): poppler-utils
(pdftotext, pdftocairo) e tesseract-ocr + tesseract-ocr-jpn
(só o degrau 2 usa o Tesseract; sem ele, página-imagem volta
'vazio' com o motivo declarado em `avisos`).

Uso:
  from papel.olho import extrair, texto_para_portao, sustenta_fato
  res = extrair(url_ou_bytes_ou_caminho)
  texto = texto_para_portao(res)          # pras citações
  ok = sustenta_fato(res, citacao)        # portão de confiança
"""

import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "Chrome/120.0 Safari/537.36")
TIMEOUT_SEG = 60

# página com menos caracteres úteis que isto na camada de texto
# é tratada como imagem e desce pro degrau do OCR
MIN_CHARS_TEXTO = 40
# confiança média (0–100, escala do Tesseract) mínima pra um
# trecho de OCR sustentar um fato
CONFIANCA_MINIMA = 60.0
# resolução da renderização pro OCR
OCR_DPI = 300


def _rodar(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, timeout=120,
                          **kw)


def _util(txt):
    """Caracteres úteis (sem espaço) de um texto extraído."""
    return len(re.sub(r"\s+", "", txt or ""))


# ---------- degrau 1: texto embutido ----------

def _pdftotext(pdf_bytes, layout=False):
    """PDF -> texto por página (lista de str), via poppler.
    Devolve None se o poppler não estiver disponível."""
    if not shutil.which("pdftotext"):
        return None
    with tempfile.TemporaryDirectory() as td:
        pdf = Path(td) / "doc.pdf"
        pdf.write_bytes(pdf_bytes)
        cmd = ["pdftotext"]
        if layout:
            cmd.append("-layout")
        cmd += [str(pdf), "-"]
        r = _rodar(cmd)
        if r.returncode != 0:
            return None
        bruto = r.stdout.decode("utf-8", errors="replace")
    return bruto.split("\f")


# ---------- degrau 2: OCR ----------

def _limpa_espacos_ocr(texto):
    """O Tesseract insere espaços dentro de frases japonesas
    ('第 1 金曜日') que o documento não tem. Limpeza declarada:
    some o espaço que toca caractere não-ASCII de qualquer lado
    (espaço entre palavras latinas fica). É pós-processamento do
    OCR — a camada de texto embutido NÃO passa por isto."""
    return re.sub(r"(?<=[^\x00-\x7f]) +| +(?=[^\x00-\x7f])", "",
                  texto or "")


def _ocr_pagina(pdf_bytes, numero):
    """Renderiza UMA página (1-based) e roda o Tesseract (jpn).
    Devolve (texto, confianca_media|None). Sem Tesseract,
    devolve (None, None) — a página fica 'vazio' com aviso."""
    if not (shutil.which("tesseract") and
            shutil.which("pdftocairo")):
        return None, None
    with tempfile.TemporaryDirectory() as td:
        pdf = Path(td) / "doc.pdf"
        pdf.write_bytes(pdf_bytes)
        base = str(Path(td) / "pg")
        r = _rodar(["pdftocairo", "-png", "-r", str(OCR_DPI),
                    "-f", str(numero), "-l", str(numero),
                    str(pdf), base])
        pngs = sorted(Path(td).glob("pg*.png"))
        if r.returncode != 0 or not pngs:
            return None, None
        img = str(pngs[0])
        txt = _rodar(["tesseract", img, "stdout", "-l", "jpn",
                      "--psm", "6"])
        if txt.returncode != 0:
            return None, None
        texto = _limpa_espacos_ocr(
            txt.stdout.decode("utf-8", errors="replace"))
        tsv = _rodar(["tesseract", img, "stdout", "-l", "jpn",
                      "--psm", "6", "tsv"])
        confianca = None
        if tsv.returncode == 0:
            confs = []
            linhas = tsv.stdout.decode(
                "utf-8", errors="replace").splitlines()
            for i, linha in enumerate(linhas):
                if i == 0:
                    continue
                partes = linha.split("\t")
                if len(partes) == 12 and partes[11].strip():
                    try:
                        c = float(partes[10])
                    except ValueError:
                        continue
                    if c >= 0:
                        confs.append(c)
            if confs:
                confianca = round(sum(confs) / len(confs), 1)
        return texto, confianca


# ---------- a extração ----------

def _bytes_de(origem):
    """Aceita bytes, caminho local ou URL http(s)."""
    if isinstance(origem, (bytes, bytearray)):
        return bytes(origem), "bytes"
    s = str(origem)
    if s.startswith(("http://", "https://")):
        req = urllib.request.Request(s, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=TIMEOUT_SEG) as r:
            return r.read(), s
    p = Path(s)
    return p.read_bytes(), str(p)


def extrair(origem):
    """Roda a escada sobre um PDF e devolve o resultado:
    {fonte, paginas: [{pagina, metodo, confianca, texto,
    texto_layout}], avisos: [...]}.

    metodo: 'texto' (camada embutida) | 'ocr' | 'vazio'.
    confianca: só no método 'ocr' (None nos demais)."""
    dados, fonte = _bytes_de(origem)
    avisos = []
    if not dados.startswith(b"%PDF"):
        return {"fonte": fonte, "paginas": [],
                "avisos": ["o conteúdo não é um PDF "
                           "(assinatura %PDF ausente)"]}
    fluxo = _pdftotext(dados, layout=False)
    layout = _pdftotext(dados, layout=True)
    if fluxo is None:
        return {"fonte": fonte, "paginas": [],
                "avisos": ["pdftotext (poppler-utils) não "
                           "disponível neste ambiente"]}
    # a última "página" do split é o resto depois do \f final
    if fluxo and not fluxo[-1].strip():
        fluxo = fluxo[:-1]
    if layout and not layout[-1].strip():
        layout = layout[:-1]
    npag = max(len(fluxo), len(layout))
    paginas = []
    for i in range(npag):
        tf = fluxo[i] if i < len(fluxo) else ""
        tl = layout[i] if i < len(layout) else ""
        if max(_util(tf), _util(tl)) >= MIN_CHARS_TEXTO:
            paginas.append({"pagina": i + 1, "metodo": "texto",
                            "confianca": None, "texto": tf,
                            "texto_layout": tl})
            continue
        texto_ocr, conf = _ocr_pagina(dados, i + 1)
        if texto_ocr is not None and _util(texto_ocr) > 0:
            paginas.append({"pagina": i + 1, "metodo": "ocr",
                            "confianca": conf, "texto": texto_ocr,
                            "texto_layout": ""})
            continue
        if texto_ocr is None:
            avisos.append(
                f"página {i + 1}: sem camada de texto e OCR "
                "indisponível (tesseract/pdftocairo ausentes)")
        paginas.append({"pagina": i + 1, "metodo": "vazio",
                        "confianca": None, "texto": tf,
                        "texto_layout": tl})
    return {"fonte": fonte, "paginas": paginas, "avisos": avisos}


# ---------- os portões ----------

def _normalizar(txt):
    return re.sub(r"\s+", " ", txt or "").strip()


def _paginas_com(resultado, trecho):
    """Páginas cujo texto (fluxo OU layout — os dois são o texto
    do próprio documento; muda só a ordem de leitura) contém o
    trecho, verbatim com espaços normalizados."""
    c = _normalizar(trecho)
    if not c:
        return []
    achadas = []
    for p in resultado.get("paginas") or []:
        if (c in _normalizar(p.get("texto")) or
                c in _normalizar(p.get("texto_layout"))):
            achadas.append(p)
    return achadas


def texto_para_portao(resultado):
    """O texto completo (fluxo + layout, com marcadores de
    página) pra família chamadora conferir citações."""
    partes = []
    for p in resultado.get("paginas") or []:
        partes.append(f"\n[[página {p['pagina']} — "
                      f"{p['metodo']}]]\n")
        partes.append(p.get("texto") or "")
        if p.get("texto_layout"):
            partes.append("\n[[layout]]\n")
            partes.append(p["texto_layout"])
    return "".join(partes)


def metodo_do_trecho(resultado, trecho):
    """Procedência do trecho: (metodo, pagina, confianca) da
    primeira página que o contém — ou None se não está no PDF."""
    achadas = _paginas_com(resultado, trecho)
    if not achadas:
        return None
    p = achadas[0]
    return p["metodo"], p["pagina"], p.get("confianca")


def sustenta_fato(resultado, trecho):
    """O portão de confiança: o trecho sustenta um fato se está
    numa página de texto embutido OU numa página de OCR com
    confiança >= CONFIANCA_MINIMA. Trecho ausente, ou só em OCR
    fraco/vazio, NÃO sustenta — a família grava NÃO DIZ ou
    estaciona com motivo OCR_FRACO."""
    achadas = _paginas_com(resultado, trecho)
    if not achadas:
        return False
    for p in achadas:
        if p["metodo"] == "texto":
            return True
        if (p["metodo"] == "ocr" and
                (p.get("confianca") or 0) >= CONFIANCA_MINIMA):
            return True
    return False


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    if not argv:
        print("uso: python3 -m papel.olho <pdf-ou-url> [trecho]")
        return 2
    res = extrair(argv[0])
    for a in res["avisos"]:
        print(f"aviso: {a}")
    for p in res["paginas"]:
        conf = ("" if p["confianca"] is None
                else f", confiança {p['confianca']}")
        print(f"página {p['pagina']}: {p['metodo']}{conf}, "
              f"{_util(p['texto'])} caracteres úteis")
    if len(argv) > 1:
        print(f"sustenta_fato({argv[1]!r}): "
              f"{sustenta_fato(res, argv[1])} "
              f"({metodo_do_trecho(res, argv[1])})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
