#!/usr/bin/env python3
"""Medidor da SOMBRA do OCR voto duplo (fase 5).

Dois modos, sempre gravando banhos/sombra_preco_imagem_ocr.json
e NUNCA tocando ficha/produção:

- (padrão, Actions) OCR REAL: baixa as imagens do gabarito
  (banhos/gabarito_preco_imagem.json), transcreve com RapidOCR
  e Tesseract, vota com o extrator determinístico dos cafés e
  mede contra o esperado. É a única fonte que pode passar no
  portão (preco_imagem_ocr.portao) — e passar não promove:
  a promoção é decisão do Fabricio.
- --fixtures (local, sem motor): as duas transcrições gravadas
  do gabarito fazem o papel dos motores. Prova a lógica do
  voto/extrator/portão; a fonte fica rotulada
  "fixtures_gabarito" e o portão recusa promoção por desenho.

Caso sem imagem no gabarito (loja sem tabela estática): o
esperado é recusa e o obtido é NÃO DIZ por ausência — conta
como recusa correta, rotulado no retrato.
"""

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent))

from banhos import cafes, preco_imagem, preco_imagem_ocr as ocr  # noqa: E402

JST = timezone(timedelta(hours=9))
SAIDA = BASE / "sombra_preco_imagem_ocr.json"


def _imagem_do_caso(caso):
    if caso.get("imagem"):
        return caso["imagem"]
    for duv in caso.get("duvidas") or []:
        for fonte in duv.get("fontes") or []:
            if fonte.endswith((".png", ".jpg", ".jpeg", ".webp")):
                return fonte
    return None


def medir_fixtures(casos):
    resultados = []
    for caso in casos:
        linhas = []
        for i in range(2):
            bruto = caso["transcricoes_brutas"][
                min(i, len(caso["transcricoes_brutas"]) - 1)]
            parsed = preco_imagem.parse_resposta_olho(bruto)
            linhas.append(parsed[0] if parsed else [])
        fato, duv, votos = ocr.votar(
            [("rapidocr", linhas[0]), ("tesseract", linhas[1])],
            cafes._extrai_preco_pacote,
            _imagem_do_caso(caso) or caso["pagina"])
        resultados.append({
            "loja": caso["loja"], "esperado": caso["esperado"],
            "obtido": fato["valor"] if fato else None,
            "votos": votos,
            "duvidas": [d["motivo"] for d in duv]})
    return resultados


def medir_real(casos):
    resultados = []
    for caso in casos:
        url_img = _imagem_do_caso(caso)
        if not url_img:
            resultados.append({
                "loja": caso["loja"], "esperado": caso["esperado"],
                "obtido": None, "votos": {},
                "nota": "sem imagem de tabela no gabarito — "
                        "NÃO DIZ por ausência"})
            continue
        try:
            raw, mime = preco_imagem.baixar_imagem(url_img)
        except Exception as e:
            resultados.append({
                "loja": caso["loja"], "esperado": caso["esperado"],
                "obtido": None, "votos": {},
                "nota": f"download da imagem falhou: {e}"})
            continue
        transcricoes, linhas_por_motor = [], {}
        for nome, fn in ocr.MOTORES_PADRAO:
            try:
                linhas = fn(raw, mime)
            except Exception as e:
                linhas = None
                linhas_por_motor[nome] = f"indisponível: {e}"
            else:
                linhas_por_motor[nome] = ocr.normalizar_linhas(linhas)
            transcricoes.append((nome, linhas))
        fato, duv, votos = ocr.votar(
            transcricoes, cafes._extrai_preco_pacote, url_img)
        resultados.append({
            "loja": caso["loja"], "esperado": caso["esperado"],
            "obtido": fato["valor"] if fato else None,
            "imagem": url_img, "votos": votos,
            "linhas": linhas_por_motor,
            "duvidas": [d["motivo"] for d in duv]})
    return resultados


def main():
    fixtures = "--fixtures" in sys.argv
    casos = json.loads((BASE / "gabarito_preco_imagem.json")
                       .read_text(encoding="utf-8"))["casos"]
    fonte = "fixtures_gabarito" if fixtures \
        else "ocr_real_dois_motores"
    resultados = medir_fixtures(casos) if fixtures \
        else medir_real(casos)
    metricas = ocr.avaliar(resultados)
    passa, motivos = ocr.portao(metricas, fonte)
    retrato = {
        "algoritmo": "banhos/preco_imagem_ocr.py — OCR voto "
                     "duplo (RapidOCR + Tesseract transcrevem, "
                     "extrator determinístico decide)",
        "estado": "SOMBRA — não ligado à produção, nenhuma "
                  "ficha escrita",
        "fonte": fonte,
        "medido_em": datetime.now(JST).isoformat(timespec="seconds"),
        "motores_no_ambiente": ocr.disponibilidade(),
        "gabarito": "banhos/gabarito_preco_imagem.json",
        "resultados": resultados,
        "metricas": metricas,
        "portao": {"passa": passa, "motivos": motivos,
                   "regra": "oposta zero, cobertura >= 2/3 dos "
                            "positivos, recusas respeitadas, "
                            "fonte OCR real dos dois motores; "
                            "passar não promove — promoção é "
                            "decisão do Fabricio"},
        "promovido": False,
    }
    SAIDA.write_text(json.dumps(retrato, ensure_ascii=False,
                                indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"fonte": fonte, "metricas": metricas,
                      "portao": retrato["portao"]},
                     ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
