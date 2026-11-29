#!/usr/bin/env python3
"""Intake do banco — pedidos que caem na tabela `pedidos` do Supabase
Againdex (formulario da pagina, sem login) viram QUEROs em wants.json.

Roda ANTES da cacada, em todo turno do robo:
1) QUERO com pedido_id cuja entrega (results-N.json) ja existe ->
   marca o pedido como 'entregue' no banco (uma vez so).
2) Pedidos com status 'novo' -> viram QUERO (mesma guarda de
   duplicado do intake.py) e o pedido vira 'cacando'.
   Duplicado de um QUERO ativo -> pedido 'arquivado' (nao gira pra sempre).

Sem o segredo no ambiente, ou com qualquer erro de rede, imprime e sai
com 0 — este intake NUNCA derruba a cacada.
A chave usada e a secreta (sb_secret) do projeto Againdex, que mora
nos Secrets do GitHub; ela nao aparece em log nenhum.
"""
import json, os, re, sys, urllib.request, urllib.error
from datetime import datetime, timezone, timedelta
from pathlib import Path

BASE = Path(__file__).resolve().parent
WANTS_FILE = BASE / "wants.json"
LOG_FILE = BASE / "hunter.log"
JST = timezone(timedelta(hours=9))
SB_URL = "https://epfntdlcewejocymrmxh.supabase.co"
SECRET = os.environ.get("SUPABASE_AGAINDEX_SECRET") or ""


def log(msg):
    line = f"intake_sb: {msg}"
    print(line, flush=True)
    try:
        with LOG_FILE.open("a", encoding="utf-8") as f:
            f.write(f"{datetime.now(JST).isoformat(timespec='seconds')} {line}\n")
    except Exception:
        pass


def sb(method, path, payload=None):
    req = urllib.request.Request(SB_URL + path, method=method)
    req.add_header("apikey", SECRET)
    req.add_header("Authorization", "Bearer " + SECRET)
    data = None
    if payload is not None:
        req.add_header("Content-Type", "application/json")
        req.add_header("Prefer", "return=minimal")
        data = json.dumps(payload).encode("utf-8")
    with urllib.request.urlopen(req, data=data, timeout=30) as r:
        raw = r.read().decode("utf-8")
        return json.loads(raw) if raw.strip() else None


def _norm(s):
    return re.sub(r"\s+", "", (s or "")).lower()


def main():
    if not SECRET:
        log("SUPABASE_AGAINDEX_SECRET ausente — intake do banco pulado")
        return 0
    wants = []
    if WANTS_FILE.exists():
        wants = json.loads(WANTS_FILE.read_text(encoding="utf-8"))

    # 1) entregas concluidas -> marca 'entregue' no banco
    entregues = 0
    for w in wants:
        pid = w.get("pedido_id")
        if pid and not w.get("pedido_entregue"):
            if (BASE / f"results-{w.get('number')}.json").exists():
                try:
                    sb("PATCH", f"/rest/v1/pedidos?id=eq.{pid}",
                       {"status": "entregue"})
                    w["pedido_entregue"] = True
                    entregues += 1
                except Exception as e:
                    log(f"falha ao marcar entregue {pid}: {e}")

    # 2) pedidos novos -> QUERO
    try:
        novos = sb("GET", "/rest/v1/pedidos?status=eq.novo"
                          "&order=criado_em.asc&select=*") or []
    except urllib.error.HTTPError as e:
        log(f"ERRO ao ler pedidos (HTTP {e.code}) — chave recusada? "
            "intake do banco pulado neste turno")
        WANTS_FILE.write_text(json.dumps(wants, ensure_ascii=False, indent=1),
                              encoding="utf-8")
        return 0
    except Exception as e:
        log(f"ERRO ao ler pedidos: {e} — intake do banco pulado neste turno")
        return 0

    criados, arquivados = 0, 0
    for p in novos:
        what = (p.get("o_que") or "").strip()
        tipo = (p.get("tipo") or "produto").lower()
        kind = "fato" if tipo in ("fato", "lugar") else "produto"
        if not what:
            continue
        dup = next((w for w in wants if w.get("active")
                    and w.get("kind") == kind
                    and _norm(w.get("what")) == _norm(what)), None)
        if dup is not None:
            try:
                sb("PATCH", f"/rest/v1/pedidos?id=eq.{p['id']}",
                   {"status": "arquivado", "numero": dup.get("number")})
                arquivados += 1
            except Exception as e:
                log(f"falha ao arquivar duplicado {p['id']}: {e}")
            continue
        number = max([w.get("number", 0) for w in wants], default=0) + 1
        wants.append({
            "number": number,
            "what": what,
            "ceiling": p.get("teto_yen"),
            "details": p.get("detalhes") or "",
            "deadline": p.get("prazo"),
            "kind": kind,
            "posted_at": datetime.now(JST).isoformat(timespec="seconds"),
            "active": True,
            "via_issue": None,
            "pedido_id": p["id"],
            "via": "site",
        })
        try:
            sb("PATCH", f"/rest/v1/pedidos?id=eq.{p['id']}",
               {"status": "cacando", "numero": number})
        except Exception as e:
            log(f"QUERO {number} criado mas falha ao marcar cacando: {e}")
        criados += 1

    WANTS_FILE.write_text(json.dumps(wants, ensure_ascii=False, indent=1),
                          encoding="utf-8")
    resumo = (f"{len(novos)} pedidos novos: {criados} viraram QUERO, "
              f"{arquivados} duplicados arquivados, {entregues} entregues "
              "marcados")
    if novos or entregues:
        log(resumo)  # com novidade, fica no caderno
    else:
        print(f"intake_sb: {resumo}")  # turno vazio: so no log do Actions
    return 0


if __name__ == "__main__":
    sys.exit(main())
