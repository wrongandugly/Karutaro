#!/usr/bin/env python3
"""Karutaro OCR tool (sweep 8, plugged 2026-11-29).

Reads text from an IMAGE - the case the eye cannot handle today:
price tables published as photos/scans on official pages (pet
clinics and salons do this a lot). Offline, no quota, no key:
RapidOCR (Apache-2.0) running PP-OCR ONNX models.

Reads ocr-request.json {"imagem": "<url ou caminho>"},
writes ocr-result.json (ALWAYS - on failure it carries the error)
and appends to ocr.log. Same honesty contract as discover.py.
"""
import json
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
JST = timezone(timedelta(hours=9))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 Chrome/124.0 Safari/537.36"}
LOG = BASE / "ocr.log"


def _log(msg):
    line = "[%s] %s" % (datetime.now(JST).strftime("%Y-%m-%d %H:%M JST"), msg)
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def _baixa(url_ou_caminho):
    if url_ou_caminho.startswith(("http://", "https://")):
        req = urllib.request.Request(url_ou_caminho, headers=UA)
        with urllib.request.urlopen(req, timeout=60) as r:
            dados = r.read()
        destino = BASE / "_ocr-img.bin"
        destino.write_bytes(dados)
        return destino
    return Path(url_ou_caminho)


def _linhas(resultado):
    """RapidOCR devolve [caixa, texto, nota] por trecho; ordena por
    posicao (cima->baixo, esquerda->direita) e junta em linhas."""
    itens = []
    for box, texto, nota in (resultado or []):
        xs = [p[0] for p in box]
        ys = [p[1] for p in box]
        itens.append({"x": min(xs), "y": min(ys), "texto": texto,
                      "confianca": round(float(nota), 3)})
    itens.sort(key=lambda i: (round(i["y"] / 18), i["x"]))
    linhas, atual, y_atual = [], [], None
    for it in itens:
        if y_atual is None or abs(it["y"] - y_atual) <= 18:
            atual.append(it)
            y_atual = it["y"] if y_atual is None else y_atual
        else:
            linhas.append(atual)
            atual, y_atual = [it], it["y"]
    if atual:
        linhas.append(atual)
    saida = []
    for grupo in linhas:
        grupo.sort(key=lambda i: i["x"])
        saida.append({
            "texto": " ".join(g["texto"] for g in grupo),
            "confianca": min(g["confianca"] for g in grupo)})
    return saida


def main():
    req = json.loads((BASE / "ocr-request.json").read_text(encoding="utf-8"))
    out = {"pedido": req,
           "gerado_em": datetime.now(JST).isoformat(timespec="seconds")}
    try:
        from rapidocr_onnxruntime import RapidOCR
        caminho = _baixa(req["imagem"])
        # Se um dia existir models/japan_PP-OCRv4_rec_infer.onnx (o modelo
        # de reconhecimento japones compativel, altura 48), ele e usado;
        # se ele falhar, cai pro modelo padrao em vez de quebrar a leitura.
        # (O modelo japones v1/CRNN, altura 32, NAO serve nesta biblioteca —
        # testado 2026-11-29. O padrao chines le numeros/precos certo e
        # embaralha parte dos kana/kanji.)
        rec = BASE / "models" / "japan_PP-OCRv4_rec_infer.onnx"
        dic = BASE / "models" / "japan_dict.txt"
        resultado = None
        if rec.exists() and dic.exists():
            try:
                engine = RapidOCR(rec_model_path=str(rec),
                                  rec_char_dict_path=str(dic))
                resultado, _ = engine(str(caminho))
                out["modelo_rec"] = "japan_PP-OCRv4"
            except Exception:
                resultado = None
        if resultado is None:
            engine = RapidOCR()
            resultado, _ = engine(str(caminho))
            out["modelo_rec"] = "padrao (chines)"
        linhas = _linhas(resultado)
        out["linhas"] = linhas
        out["texto"] = "\n".join(l["texto"] for l in linhas)
        _log("ocr: %d linhas de %s" % (len(linhas), req["imagem"]))
    except Exception as e:
        out["linhas"] = []
        out["erro"] = "%s: %s" % (type(e).__name__, e)
        _log("ocr FALHOU: %s" % out["erro"])
    (BASE / "ocr-result.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
