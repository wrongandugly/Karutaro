# -*- coding: utf-8 -*-
"""diretorio/traduzir_notas.py — robô tradutor das notas.

Nasceu em 2026-12-16: as 361 notas detalhadas (e as 328
especialidades) das fichas de estação viviam em português
rotulado dentro das páginas EN/JP — língua pela metade, o
Fabricio cobrou. A tradução mora em
diretorio/notas-traducoes.json, chaveada pelo hash do texto
PT: nota já traduzida nunca é retraduzida; nota nova que
entrar numa leitura é detectada aqui e traduzida pelo olho
gratuito (Gemini, dado público) antes da montagem publicar.
O vigia diretorio/teste_estacoes_vigia.py reprova nota sem
tradução — resíduo não volta em silêncio.

Uso:
  python3 -m diretorio.traduzir_notas --conferir  # só lista faltantes
  GEMINI_API_KEY=... python3 -m diretorio.traduzir_notas
"""
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ARQUIVO = Path(__file__).resolve().parent / "notas-traducoes.json"
PAGINA_PT = RAIZ / "diretorio" / "michi-no-eki.html"
MODELOS = ("gemini-3.5-flash-lite", "gemini-3.1-flash-lite")


def chave(texto):
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:16]


def textos_da_pagina():
    """Notas (b.nota), especialidades (e), curiosidades (cur)
    e horários (h) únicos da página PT. Horário entrou em
    2026-12-16: o campo h escapava em português nas páginas
    EN/JP (mesma classe das notas)."""
    html = PAGINA_PT.read_text(encoding="utf-8")
    m = re.search(r"const DATA = (.*?);\nconst COORDS", html, re.S)
    if not m:
        raise ValueError("bloco DATA das estações não reconhecido")
    dado = json.loads(m.group(1).replace("<\\/", "</"))
    textos = set()
    for pref in dado["prefs"]:
        for s in pref["stations"]:
            v = s.get("v") or {}
            b = v.get("b")
            if isinstance(b, dict) and b.get("nota"):
                textos.add(b["nota"])
            if v.get("e"):
                textos.add(v["e"])
            if v.get("h"):
                textos.add(v["h"])
            for curiosidade in s.get("cur") or []:
                textos.add(curiosidade)
    return textos


def carregar():
    if ARQUIVO.exists():
        return json.loads(ARQUIVO.read_text(encoding="utf-8"))
    return {}


def faltantes():
    trad = carregar()
    return sorted(t for t in textos_da_pagina()
                  if chave(t) not in trad
                  or not trad[chave(t)].get("en")
                  or not trad[chave(t)].get("ja"))


def _chamar(modelo, prompt, api_key):
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.1,
                                 "maxOutputTokens": 16000,
                                 "responseMimeType": "application/json"}}
    req = urllib.request.Request(
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{modelo}:generateContent",
        data=json.dumps(body).encode("utf-8"), method="POST",
        headers={"Content-Type": "application/json",
                 "x-goog-api-key": api_key})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, {}


def traduzir_lote(lote, api_key):
    items = [{"id": i, "pt": t} for i, t in enumerate(lote)]
    prompt = (
        "Translate each Portuguese text (note, specialty, curiosity or "
        "opening-hours line) about a Japanese michi-no-eki "
        "roadside station into natural English (en) and natural Japanese "
        "(ja). Rules: keep every proper name, number, time, price, URL and "
        "Japanese term exactly as in the original; month abbreviations "
        "(jan fev mar abr mai jun jul ago set out nov dez) become the "
        "month name/abbreviation of each language; do not add or drop "
        "facts; keep seals like NÃO DIZ / PODE / NÃO PODE as NOT STATED / "
        "CAN / CAN'T in English and 記載なし / できる / できない in "
        "Japanese; no Portuguese words left in either translation (proper "
        "names excepted). Reply ONLY a JSON array with one object per "
        'input, same id: [{"id":0,"en":"...","ja":"..."}]. Input:\n'
        + json.dumps(items, ensure_ascii=False))
    for modelo in MODELOS:
        status, out = _chamar(modelo, prompt, api_key)
        if status == 429:
            raise SystemExit(f"traduzir_notas: 429 em {modelo} — "
                             "cota do olho esgotada, paro sem chutar")
        if status != 200:
            continue
        try:
            txt = "".join(p.get("text", "") for p in
                          out["candidates"][0]["content"]["parts"])
            arr = json.loads(txt)
            assert len(arr) == len(lote)
            resultado = {}
            for item in arr:
                assert item["en"].strip() and item["ja"].strip()
                resultado[lote[item["id"]]] = {
                    "en": item["en"].strip(), "ja": item["ja"].strip()}
            return resultado
        except Exception:
            continue
    raise SystemExit("traduzir_notas: lote não traduziu em nenhum "
                     "modelo — nada gravado pela metade")


def main():
    falta = faltantes()
    if "--conferir" in sys.argv:
        print(f"traduzir_notas: {len(falta)} nota(s) sem tradução")
        return 1 if falta else 0
    if not falta:
        print("traduzir_notas: todas as notas já traduzidas")
        return 0
    api_key = os.environ.get("GEMINI_API_KEY", "")
    if not api_key:
        print("traduzir_notas: sem GEMINI_API_KEY e "
              f"{len(falta)} nota(s) faltando — não invento tradução")
        return 1
    trad = carregar()
    for i in range(0, len(falta), 20):
        lote = falta[i:i + 20]
        for pt, tr in traduzir_lote(lote, api_key).items():
            trad[chave(pt)] = {"pt": pt, "en": tr["en"], "ja": tr["ja"]}
        ARQUIVO.write_text(json.dumps(trad, ensure_ascii=False,
                                      indent=1, sort_keys=True) + "\n",
                           encoding="utf-8")
        print(f"traduzir_notas: {min(i + 20, len(falta))}/"
              f"{len(falta)} traduzidas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
