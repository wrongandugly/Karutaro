#!/usr/bin/env python3
"""Radar OpenStreetMap da fatia de banhos — DESCOBERTA apenas.

Varre o OpenStreetMap (dados livres, sem chave, sem conta) pelas
prefeituras ativas da fatia e grava os candidatos em
banhos/fila-radar-osm-<slug>.json, no mesmo formato das outras
filas-semente. NENHUM fato (preço, horário, tatuagem) entra desta
fonte: o OSM só aponta onde cavar — tudo se confirma na página
oficial da casa antes de virar ficha (regra da casa).

Uso: python3 -m banhos.radar_osm [--pref nagano|niigata|yamagata|fukushima]...
Sem argumentos, varre as quatro prefeituras ativas.
"""
import json
import re
import sys
import time
import urllib.request
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
INSTANCIAS = [
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass.nchc.org.tw/api/interpreter",
    "https://overpass-api.de/api/interpreter",
]
UA = {"User-Agent": "karutaro-radar-osm/1.0 (wrongandugly; descoberta de banhos)"}

PREFS = {
    "nagano": ("長野県", "JP-20"),
    "niigata": ("新潟県", "JP-15"),
    "yamagata": ("山形県", "JP-06"),
    "fukushima": ("福島県", "JP-07"),
}

FONTE = {
    "nome": "OpenStreetMap — radar de descoberta (robô radar-osm)",
    "nota": "Descoberta apenas: NENHUM fato entra desta fonte. "
            "Tudo se confirma na página oficial da casa.",
}


def consultar(iso):
    q = (
        '[out:json][timeout:120];'
        f'area["ISO3166-2"="{iso}"]->.a;'
        'nwr["amenity"="public_bath"](area.a);'
        'out center tags;'
    )
    ultimo = None
    for base in INSTANCIAS:
        req = urllib.request.Request(
            base, data=q.encode("utf-8"), headers=UA, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:  # instância sobrecarregada: tenta a próxima
            ultimo = e
            time.sleep(10)
    raise RuntimeError(f"Overpass indisponível em todas as instâncias: {ultimo}")


def montar(resp, pref_ja):
    lugares, sem = [], []
    vistos = set()
    for el in resp.get("elements", []):
        t = el.get("tags") or {}
        nome = (t.get("name") or "").strip()
        if not nome:
            continue
        chave = (nome, round(el.get("lat", el.get("center", {}).get("lat", 0)), 3),
                 round(el.get("lon", el.get("center", {}).get("lon", 0)), 3))
        if chave in vistos:
            continue
        vistos.add(chave)
        site = (t.get("website") or t.get("contact:website") or "").strip()
        e = {
            "id": f"osm-{el['type']}-{el['id']}",
            "nome": nome,
            "municipio": (t.get("addr:city") or "").strip(),
            "prefeitura": pref_ja,
            "url_oficial": site or None,
            "osm_id": f"{el['type']}/{el['id']}",
            "fonte_lista": FONTE,
        }
        (lugares if site else sem).append(e)
    return lugares, sem


def rodar(slugs):
    for slug in slugs:
        pref_ja, iso = PREFS[slug]
        resp = consultar(iso)
        lugares, sem = montar(resp, pref_ja)
        doc = {
            "expandido_em": date.today().isoformat(),
            "fatia": "banhos",
            "origem": "radar-osm",
            "lugares": lugares,
            "sem_url_oficial": sem,
        }
        destino = RAIZ / "banhos" / f"fila-radar-osm-{slug}.json"
        destino.write_text(
            json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{slug}: {len(lugares)} com site, {len(sem)} sem site")
        time.sleep(5)  # polidez com o Overpass


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a in PREFS]
    rodar(args or list(PREFS))
