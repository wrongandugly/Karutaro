#!/usr/bin/env python3
"""Testes da família PAPEL (o olho de papel) — determinísticos.

Fixtures em papel/fixtures/ (geradas na construção, 2026-12-03):
  - texto-embutido.pdf: PDF digital com conteúdo conhecido
    (camada de texto extraível pelo poppler);
  - escaneado.pdf: PDF-imagem (o mesmo tipo de conteúdo, só que
    como figura — sem camada de texto; força o degrau do OCR).

Cobrem:
  1. PDF com texto embutido: método 'texto', citação encontrada,
     fato sustentado;
  2. PDF escaneado: método 'ocr', texto lido pelo Tesseract com
     confiança registrada (pula com aviso declarado se o
     Tesseract não estiver no ambiente — no runner do workflow
     ele é instalado no passo anterior);
  3. portão de citação: trecho que NÃO está na extração não
     sustenta fato nenhum;
  4. trecho fraco não sustenta fato: trecho que só existe em
     página de OCR com confiança baixa (ou página 'vazio')
     devolve False em sustenta_fato — a família chamadora grava
     NÃO DIZ ou estaciona com OCR_FRACO, nunca veredito;
  5. conteúdo que não é PDF volta com aviso, sem páginas.

Rodar: python3 -m papel.teste_papel (da raiz do repo)
"""

import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from papel import olho

FIX = Path(__file__).resolve().parent / "fixtures"
TRECHO_TEXTO = "ペットボトルは燃やせないごみとして出してください"
# o trecho de OCR é o fragmento robusto da fixture escaneada —
# NÃO a frase inteira: na construção, o Tesseract leu 蛍光管
# como 測光官 (kanji parecido) mesmo com confiança média 89;
# é exatamente o limite que a procedência método+confiança
# existe pra declarar. O que a camada garante no OCR: método,
# confiança registrada e os trechos que de fato saíram.
TRECHO_SCAN = "有害ごみです"


def teste_texto_embutido():
    res = olho.extrair(FIX / "texto-embutido.pdf")
    assert len(res["paginas"]) == 1, res
    p = res["paginas"][0]
    assert p["metodo"] == "texto", p
    assert p["confianca"] is None
    assert TRECHO_TEXTO in p["texto"], p["texto"]
    assert olho.sustenta_fato(res, TRECHO_TEXTO) is True
    assert olho.metodo_do_trecho(res, TRECHO_TEXTO) == (
        "texto", 1, None)


def teste_escaneado_ocr():
    if not shutil.which("tesseract"):
        print("  (pulado: tesseract ausente neste ambiente — "
              "no workflow ele é instalado antes dos testes)")
        return
    res = olho.extrair(FIX / "escaneado.pdf")
    assert len(res["paginas"]) == 1, res
    p = res["paginas"][0]
    assert p["metodo"] == "ocr", p
    assert p["confianca"] is not None, p
    assert "有害ごみ" in p["texto"], p["texto"]
    # a fixture é texto limpo renderizado: a confiança tem que
    # passar do mínimo e o trecho sustenta fato
    assert p["confianca"] >= olho.CONFIANCA_MINIMA, p["confianca"]
    assert olho.sustenta_fato(res, TRECHO_SCAN) is True


def teste_portao_citacao():
    res = olho.extrair(FIX / "texto-embutido.pdf")
    ausente = "ペットボトルは資源物として出してください"
    assert olho.metodo_do_trecho(res, ausente) is None
    assert olho.sustenta_fato(res, ausente) is False
    assert olho.sustenta_fato(res, "") is False


def teste_trecho_fraco():
    # trecho que só existe em OCR de confiança baixa NÃO sustenta
    fraco = {"fonte": "fixture", "avisos": [], "paginas": [
        {"pagina": 1, "metodo": "ocr", "confianca": 25.0,
         "texto": "ペットボトル", "texto_layout": ""}]}
    assert olho.sustenta_fato(fraco, "ペットボトル") is False
    # o mesmo trecho em OCR confiante sustenta
    forte = {"fonte": "fixture", "avisos": [], "paginas": [
        {"pagina": 1, "metodo": "ocr", "confianca": 92.0,
         "texto": "ペットボトル", "texto_layout": ""}]}
    assert olho.sustenta_fato(forte, "ペットボトル") is True
    # página 'vazio' nunca sustenta
    vazio = {"fonte": "fixture", "avisos": [], "paginas": [
        {"pagina": 1, "metodo": "vazio", "confianca": None,
         "texto": "ペットボトル", "texto_layout": ""}]}
    assert olho.sustenta_fato(vazio, "ペットボトル") is False
    # texto embutido sustenta mesmo ao lado de página fraca
    misto = {"fonte": "fixture", "avisos": [], "paginas": [
        {"pagina": 1, "metodo": "ocr", "confianca": 10.0,
         "texto": "ペットボトル", "texto_layout": ""},
        {"pagina": 2, "metodo": "texto", "confianca": None,
         "texto": "ペットボトル", "texto_layout": ""}]}
    assert olho.sustenta_fato(misto, "ペットボトル") is True


def teste_nao_pdf():
    res = olho.extrair(b"isto nao e um pdf")
    assert res["paginas"] == []
    assert res["avisos"], res


def main():
    testes = [teste_texto_embutido, teste_escaneado_ocr,
              teste_portao_citacao, teste_trecho_fraco,
              teste_nao_pdf]
    for t in testes:
        t()
        print(f"ok: {t.__name__}")
    print(f"papel: {len(testes)} testes verdes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
