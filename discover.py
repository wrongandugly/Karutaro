#!/usr/bin/env python3
"""Karutaro DISCOVER tool (plugged 2026-11-28; FIXED 2026-11-29, passo 9).

Two discovery arms, both free and keyless:
- "osm": OpenStreetMap via the Overpass API - every mapped place
  of a kind inside a named area, with the official website tag
  when the map carries one. Candidate factory for fact hunts.
- "cc": Common Crawl's index - every archived URL under a
  domain, so a whole directory can be inventoried at once.

Reads discover-request.json, writes discover-result.json.

FIX (2026-11-29): the 2026-11-28 test run FAILED silently - the
workflow's commit step only ran on success and the tool kept no
log, so the failure left no trace. The Overpass query itself was
proven correct (20 baths in Nagano city). Now:
- Overpass is tried across 3 mirrors with retries (GitHub's shared
  IPs get throttled by the main server);
- the result file is ALWAYS written - on failure it carries the
  error instead of items - and discover.log records every run;
- the workflow commits with if: always().
The request shape (Karutaro UA + Accept: application/json) is the
one proven live: without the Accept header the server answers 406.
"""
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
JST = timezone(timedelta(hours=9))
UA = {"User-Agent": "Karutaro/1.0 (hobby research robot)",
      "Accept": "application/json"}
MIRRORS = ["https://overpass-api.de/api/interpreter",
           "https://overpass.kumi.systems/api/interpreter",
           "https://overpass.nchc.org.tw/api/interpreter",
           "https://overpass.private.coffee/api/interpreter"]
LOG = BASE / "discover.log"


def _log(msg):
    line = "[%s] %s" % (datetime.now(JST).strftime("%Y-%m-%d %H:%M JST"), msg)
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def _get(url, timeout=60):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def _post(url, data, timeout=90):
    req = urllib.request.Request(
        url, data=urllib.parse.urlencode(data).encode(), headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def _overpass(ql, timeout=110):
    """Espelhos com paciencia e memoria: tenta todos, com esperas
    crescentes (o IP compartilhado do GitHub vive esbarrando no
    limite do servidor principal), e o erro final conta TODAS as
    tentativas — a falha de 2026-11-29 so mostrava a ultima."""
    erros = []
    for idx, mirror in enumerate(MIRRORS):
        esperas = (0, 25, 60) if idx == 0 else (0, 25)
        for tent, wait in enumerate(esperas, 1):
            if wait:
                time.sleep(wait)
            try:
                raw = _post(mirror, {"data": ql}, timeout=timeout)
                return raw, mirror
            except urllib.error.HTTPError as e:
                erros.append("%s HTTP %s (tent. %d)"
                             % (mirror.split("/")[2], e.code, tent))
                if e.code not in (429, 500, 502, 503, 504):
                    break  # erro de formato: nao adianta repetir aqui
            except Exception as e:  # timeout, rede
                erros.append("%s %s (tent. %d)"
                             % (mirror.split("/")[2], type(e).__name__, tent))
    raise RuntimeError("Overpass nao respondeu — " + "; ".join(erros))


def discover_osm(req):
    area = req.get("area", "")
    tipo = req.get("tipo", "public_bath")
    limite = int(req.get("limite", 40))
    ql = (f'[out:json][timeout:60];area[name="{area}"]->.a;'
          f'(node["amenity"="{tipo}"](area.a);'
          f'way["amenity"="{tipo}"](area.a););'
          f'out center tags {limite};')
    raw, mirror = _overpass(ql, timeout=100)
    items = []
    for el in json.loads(raw).get("elements", []):
        tags = el.get("tags", {})
        lat = el.get("lat") or (el.get("center") or {}).get("lat")
        lon = el.get("lon") or (el.get("center") or {}).get("lon")
        items.append({
            "nome": tags.get("name", ""),
            "site": tags.get("website") or
                    tags.get("contact:website", ""),
            "lat": lat, "lon": lon})
    return items, mirror


def discover_pet(req):
    """Pet mode (sweep 8, plugged 2026-11-29): every mapped place
    in the area that is a dog park or carries a dog=yes/leashed
    tag on a leisure/amenity/tourism feature. Candidate factory
    for the pet room - the eye then reads the official pages."""
    area = req.get("area", "")
    limite = int(req.get("limite", 80))
    ql = (f'[out:json][timeout:90];area[name="{area}"]->.a;'
          f'(nwr["leisure"="dog_park"](area.a);'
          f'nwr["dog"~"^(yes|leashed)$"]["leisure"](area.a);'
          f'nwr["dog"~"^(yes|leashed)$"]["amenity"](area.a);'
          f'nwr["dog"~"^(yes|leashed)$"]["tourism"](area.a););'
          f'out center tags {limite};')
    raw, mirror = _overpass(ql, timeout=130)
    items = []
    for el in json.loads(raw).get("elements", []):
        tags = el.get("tags", {})
        lat = el.get("lat") or (el.get("center") or {}).get("lat")
        lon = el.get("lon") or (el.get("center") or {}).get("lon")
        classe = (tags.get("leisure") or tags.get("amenity")
                  or tags.get("tourism") or "")
        items.append({
            "nome": tags.get("name", ""),
            "site": tags.get("website") or
                    tags.get("contact:website", ""),
            "lat": lat, "lon": lon,
            "classe": classe,
            "cachorro": tags.get("dog", "") or
                        ("dog_park" if classe == "dog_park" else "")})
    return items, mirror


def discover_cc(req):
    dominio = req.get("dominio", "")
    limite = int(req.get("limite", 60))
    colls = json.loads(_get(
        "https://index.commoncrawl.org/collinfo.json"))
    idx = colls[0]["cdx-index-api"]
    raw = _get(f"{idx}?url={urllib.parse.quote(dominio)}/*"
               f"&output=json&limit={limite}")
    items = []
    for line in raw.splitlines():
        if line.strip():
            d = json.loads(line)
            items.append({"url": d.get("url", ""),
                          "arquivado_em": d.get("timestamp", ""),
                          "status": d.get("status", "")})
    return items, "commoncrawl"


def _dedupe(items):
    """O mesmo lugar vem do mapa duas vezes (o ponto E o
    contorno) e lugar sem nome nao serve de candidato.
    Deduplica por nome+coordenada e descarta os sem nome
    (2026-11-29)."""
    vistos, out = set(), []
    for it in items:
        chave = (re.sub(r"\s+", "", (it.get("nome") or "").lower()),
                 round(it.get("lat") or 0, 3),
                 round(it.get("lon") or 0, 3))
        if not chave[0] or chave in vistos:
            continue
        vistos.add(chave)
        out.append(it)
    return out


def main():
    req = json.loads((BASE / "discover-request.json").read_text(
        encoding="utf-8"))
    modo = req.get("modo", "osm")
    out = {"modo": modo, "pedido": req,
           "gerado_em": datetime.now(JST).isoformat(timespec="seconds")}
    try:
        if modo == "osm":
            items, fonte = discover_osm(req)
            items = _dedupe(items)
        elif modo == "pet":
            items, fonte = discover_pet(req)
            items = _dedupe(items)
        else:
            items, fonte = discover_cc(req)
        out["itens"] = items
        out["fonte"] = fonte
        _log("discover[%s]: %d itens via %s" % (modo, len(items), fonte))
    except Exception as e:
        out["itens"] = []
        out["erro"] = "%s: %s" % (type(e).__name__, e)
        _log("discover[%s] FALHOU: %s" % (modo, out["erro"]))
    (BASE / "discover-result.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1),
        encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
