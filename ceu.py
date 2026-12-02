# -*- coding: utf-8 -*-
"""
ceu.py — o robo do ceu (sala O CEU AGORA).
Le 4 fontes vivas e grava ceu-agora.json:
  fogos   = NASA FIRMS (VIIRS, mundo, ultimas 24h) — chave no cofre (NASA_FIRMS_KEY)
  avioes  = OpenSky (anonimo, dentro dos creditos: mundo 4 + Japao 3 por rodada)
  sismo   = USGS (feed publico M4.5+ 24h, sem chave)
  iss     = wheretheiss.at (sem chave)
Cada fonte falha sozinha: o que nao responder vira null + nota honesta no JSON.
"""
import csv
import io
import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone, timedelta

JST = timezone(timedelta(hours=9))
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
JP_BOX = (30.0, 46.0, 129.0, 147.0)  # lat min/max, lon min/max


def get(url, timeout=60, headers=None):
    h = dict(UA)
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def _conta_firms(key, fonte):
    url = "https://firms.modaps.eosdis.nasa.gov/api/area/csv/%s/%s/world/1" % (key, fonte)
    raw = get(url, timeout=120).decode("utf-8", "replace")
    linhas = raw.splitlines()
    with open("ceu.log", "a", encoding="utf-8") as f:
        f.write("[ceu diag] %s -> %d bytes, %d linhas, cabecalho: %s\n"
                % (fonte, len(raw), len(linhas), (linhas[0][:110] if linhas else "VAZIO")))
    if not linhas or "latitude" not in linhas[0]:
        raise ValueError("resposta inesperada da FIRMS (%s)" % fonte)
    return list(csv.DictReader(io.StringIO(raw)))


def _conf_firms(v):
    if v is None:
        return "n"
    v = str(v).strip().lower()
    if v in ("l", "n", "h"):
        return v
    try:
        n = float(v)
    except Exception:
        return "n"
    return "h" if n >= 80 else ("n" if n >= 30 else "l")


def _hora_firms(r):
    try:
        dt = datetime.strptime((r.get("acq_date") or "") + " "
                               + (r.get("acq_time") or "").zfill(4),
                               "%Y-%m-%d %H%M").replace(tzinfo=timezone.utc)
        return int(dt.timestamp() * 1000)
    except Exception:
        return None


def _alarme_fonte_vazia(fonte):
    """B34: fonte com 0 linhas de dados ganha ALARME nomeado no log
    (o SNPP voltava so o cabecalho em TODA corrida, sem ninguem ver)."""
    linha = ("[ceu ALARME] FIRMS %s: 0 linhas de dados nesta corrida "
             "— download morto ou fonte vazia" % fonte)
    print(linha, flush=True)
    try:
        with open("ceu.log", "a", encoding="utf-8") as f:
            f.write(linha + "\n")
    except Exception:
        pass


def fogos(key):
    """NASA FIRMS: le SNPP, NOAA20 e MODIS; usa a fonte com MAIS dados (arquivo parcial nao engana)."""
    tentativas = []
    for fonte in ("VIIRS_SNPP_NRT", "VIIRS_NOAA20_NRT", "MODIS_NRT"):
        try:
            r = _conta_firms(key, fonte)
        except Exception:
            continue
        if r:
            tentativas.append((fonte, r))
        else:
            _alarme_fonte_vazia(fonte)
    if not tentativas:
        raise ValueError("FIRMS nao respondeu em nenhuma fonte")
    fonte_usada, rows = max(tentativas, key=lambda t: len(t[1]))
    sensor = "MODIS" if fonte_usada.startswith("MODIS") else "VIIRS"
    mundo = len(rows)
    japao = 0
    pts = []
    maior = None
    for r in rows:
        try:
            la, lo = float(r["latitude"]), float(r["longitude"])
        except Exception:
            continue
        if JP_BOX[0] <= la <= JP_BOX[1] and JP_BOX[2] <= lo <= JP_BOX[3]:
            japao += 1
        try:
            frp = float(r.get("frp") or 0)
        except Exception:
            frp = 0.0
        if maior is None or frp > maior["frp"]:
            maior = {"frp": round(frp, 1), "lat": round(la, 2), "lon": round(lo, 2)}
        pts.append([round(la, 2), round(lo, 2), round(frp, 1),
                    _conf_firms(r.get("confidence")), _hora_firms(r)])
    pts.sort(key=lambda p: -p[2])
    pts = pts[:4000]
    return {"mundo": mundo, "japao": japao, "pontos": pts, "maior_frp": maior,
            "fonte": "NASA FIRMS · %s · ultimas 24h" % sensor, "sensor": sensor}


def avioes():
    """OpenSky anonimo: estados globais (4 creditos) + caixa do Japao (3 creditos)."""
    out = {"mundo": None, "japao": None, "fonte": "OpenSky · ao vivo"}
    try:
        d = json.loads(get("https://opensky-network.org/api/states/all", timeout=90).decode())
        st = d.get("states") or []
        pts = [[round(s[6], 2), round(s[5], 2),
                int(s[10]) if s[10] is not None else 0,
                int(round(s[9] * 3.6)) if s[9] is not None else 0,
                int(round(s[13])) if s[13] is not None else (int(round(s[7])) if s[7] is not None else 0),
                (s[1] or "").strip(), s[2] or "",
                round(s[11], 1) if s[11] is not None else 0] for s in st
               if s[8] is False and s[5] is not None and s[6] is not None][:6000]
        out["pontos"] = pts
        # B34: o contador conta DEPOIS do corte [:6000] — o numero
        # que a sala mostra e o numero de pontos que o mapa tem.
        out["mundo"] = len(pts)
    except Exception as e:
        out["nota_mundo"] = type(e).__name__
    try:
        u = ("https://opensky-network.org/api/states/all?lamin=%s&lomin=%s&lamax=%s&lomax=%s"
             % (JP_BOX[0], JP_BOX[2], JP_BOX[1], JP_BOX[3]))
        d = json.loads(get(u, timeout=90).decode())
        st = d.get("states") or []
        out["japao"] = sum(1 for s in st if s[8] is False)
    except Exception as e:
        out["nota_japao"] = type(e).__name__
    return out


def sismo():
    d = json.loads(get("https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_day.geojson",
                       timeout=60).decode())
    fs = [f for f in d.get("features", []) if isinstance(f["properties"].get("mag"), (int, float))]
    if not fs:
        return {"n": 0, "maior_mag": None, "maior_local": None, "fonte": "USGS · M4.5+ · 24h"}
    m = max(fs, key=lambda f: f["properties"]["mag"])
    pts = [{"lat": f["geometry"]["coordinates"][1], "lon": f["geometry"]["coordinates"][0],
            "mag": f["properties"]["mag"], "local": f["properties"].get("place"),
            "hora": f["properties"].get("time"),
            "prof": round(f["geometry"]["coordinates"][2]) if len(f["geometry"]["coordinates"]) > 2 else None} for f in fs]
    return {"n": len(fs), "maior_mag": m["properties"]["mag"],
            "maior_local": m["properties"].get("place"), "pontos": pts,
            "fonte": "USGS · M4.5+ · 24h"}


def _rumo(la1, lo1, la2, lo2):
    import math
    p1, p2 = math.radians(la1), math.radians(la2)
    dl = math.radians(lo2 - lo1)
    x = math.sin(dl) * math.cos(p2)
    y = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return round((math.degrees(math.atan2(x, y)) + 360) % 360, 1)


def iss():
    d = json.loads(get("https://api.wheretheiss.at/v1/satellites/25544", timeout=30).decode())
    out = {"lat": round(d["latitude"], 2), "lon": round(d["longitude"], 2),
           "alt_km": round(d["altitude"]), "vel_kmh": round(d["velocity"]),
           "ts": d.get("timestamp"),
           "fonte": "wheretheiss.at · ISS agora"}
    try:
        time.sleep(40)
        d2 = json.loads(get("https://api.wheretheiss.at/v1/satellites/25544", timeout=30).decode())
        out["rumo"] = _rumo(d["latitude"], d["longitude"],
                            d2["latitude"], d2["longitude"])
    except Exception:
        pass
    return out


def main():
    agora = datetime.now(JST)
    data = {"gerado_em": agora.strftime("%Y-%m-%d %H:%M JST")}
    key = os.environ.get("NASA_FIRMS_KEY", "").strip()
    if key:
        try:
            data["fogos"] = fogos(key)
        except Exception as e:
            data["fogos"] = {"mundo": None, "japao": None, "nota": type(e).__name__,
                             "fonte": "NASA FIRMS · ultimas 24h"}
    else:
        data["fogos"] = {"mundo": None, "japao": None, "nota": "sem chave no cofre",
                         "fonte": "NASA FIRMS · ultimas 24h"}
    for nome, fn in (("avioes", avioes), ("sismo", sismo), ("iss", iss)):
        try:
            data[nome] = fn()
        except Exception as e:
            data[nome] = {"nota": type(e).__name__}
    pontos = {"gerado_em": data["gerado_em"], "ts": int(agora.timestamp()),
              "fogos": (data.get("fogos") or {}).pop("pontos", []),
              "avioes": (data.get("avioes") or {}).pop("pontos", []),
              "sismo": (data.get("sismo") or {}).pop("pontos", []),
              "iss": data.get("iss")}
    # B18: TODAS as fontes mortas = corrida falha (exit != 0) e os
    # pontos bons gravados ficam INTOCADOS — nada de carimbo novo
    # sobre dado vazio.
    alguma_fonte = ((data.get("fogos") or {}).get("mundo") is not None
                    or (data.get("avioes") or {}).get("mundo") is not None
                    or "n" in (data.get("sismo") or {})
                    or "lat" in (data.get("iss") or {}))
    total_pontos = (len(pontos["fogos"]) + len(pontos["avioes"])
                    + len(pontos["sismo"]))
    if not alguma_fonte:
        linha = ("[ceu %s] ALARME: todas as fontes falharam — "
                 "ceu-pontos.json preservado, corrida = FALHA"
                 % agora.strftime("%Y-%m-%dT%H:%M"))
        with open("ceu.log", "a", encoding="utf-8") as f:
            f.write(linha + "\n")
        print(linha)
        return 1
    if total_pontos == 0 and os.path.exists("ceu-pontos.json"):
        try:
            with open("ceu-pontos.json", encoding="utf-8") as f:
                antigo = json.load(f)
            total_antigo = sum(len(antigo.get(k) or [])
                               for k in ("fogos", "avioes", "sismo"))
        except Exception:
            total_antigo = 0
        if total_antigo > 0:
            linha = ("[ceu %s] ALARME: coleta nova com 0 pontos — "
                     "pontos gravados (%d) preservados"
                     % (agora.strftime("%Y-%m-%dT%H:%M"), total_antigo))
            with open("ceu.log", "a", encoding="utf-8") as f:
                f.write(linha + "\n")
            print(linha)
            with open("ceu-agora.json", "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=1)
            return 1
    with open("ceu-pontos.json", "w", encoding="utf-8") as f:
        json.dump(pontos, f, ensure_ascii=False, separators=(",", ":"))
    with open("ceu-agora.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    linha = "[ceu %s] fogos=%s avioes=%s sismo=%s iss=%s" % (
        agora.strftime("%Y-%m-%dT%H:%M"),
        (data.get("fogos") or {}).get("mundo"), (data.get("avioes") or {}).get("mundo"),
        (data.get("sismo") or {}).get("n"), bool(data.get("iss")))
    with open("ceu.log", "a", encoding="utf-8") as f:
        f.write(linha + "\n")
    print(linha)
    return 0


if __name__ == "__main__":
    sys.exit(main())
