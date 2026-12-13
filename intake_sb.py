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
import json, os, re, sys, unicodedata, urllib.request, urllib.error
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
    """B39: normalizacao da guarda de duplicado — NFKD sem
    acentos + sem pontuacao nem espacos: 'número 29', 'numero 29'
    e 'Numero, 29!' sao o MESMO pedido."""
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^\w]+", "", s.lower())


def entrega_valida(results, kind=None):
    """B11: o predicado UNICO de 'entregue' — o mesmo que a pista
    expressa (corrida.py) usa pra decidir se um QUERO ja foi
    entregue. Existir results-N.json NAO basta (foi assim que o
    QUERO 116, com fits_total 0, ganhou selo 'Entregue'):
    - qualquer kind: sem eye_error, sem parcial, sem carimbo
      requer_reclassificacao (B26);
    - fato/vigia: places nao vazio;
    - prazo: veredito presente;
    - produto: varredura registrada (swept) E fits_total > 0."""
    if not isinstance(results, dict):
        return False
    if results.get("eye_error") or results.get("parcial"):
        return False
    if results.get("requer_reclassificacao"):
        return False
    k = (kind or results.get("kind") or "produto").lower()
    if k in ("fato", "lugar", "vigia"):
        return bool(results.get("places"))
    if k == "prazo":
        return bool(results.get("verdict"))
    if not results.get("fits_total"):
        return False
    return results.get("swept") is not None


def _destino_orfao(p, wants):
    """B27: destino de um pedido 'cacando' no banco SEM QUERO
    local correspondente (o PATCH pra 'cacando' gravou mas a
    gravacao do wants.json se perdeu). Devolve (status, motivo)
    ou None se o pedido tem QUERO local (nada a reconciliar).
    o_que vazio nao tem conserto: arquiva. O resto volta pra
    'novo' e o intake o recria como QUERO no mesmo turno."""
    if any(w.get("pedido_id") == p.get("id") for w in wants):
        return None
    if not (p.get("o_que") or "").strip():
        return ("arquivado", "o_que vazio — nada pra cacar")
    return ("novo", "cacando sem QUERO local — a gravacao do "
                    "wants.json se perdeu; volta pra fila")


def main():
    if not SECRET:
        log("SUPABASE_AGAINDEX_SECRET ausente — intake do banco pulado")
        return 0
    wants = []
    if WANTS_FILE.exists():
        wants = json.loads(WANTS_FILE.read_text(encoding="utf-8"))

    # 1) entregas concluidas -> marca 'entregue' no banco
    # B11: so com o predicado entrega_valida — arquivo existir
    # nao basta (erro do olho, entrega vazia e 0 fits NAO sao
    # entrega; e a mesma doutrina da pista expressa).
    entregues = 0
    for w in wants:
        pid = w.get("pedido_id")
        if pid and not w.get("pedido_entregue"):
            res_file = BASE / f"results-{w.get('number')}.json"
            valido = False
            if res_file.exists():
                try:
                    valido = entrega_valida(
                        json.loads(res_file.read_text(
                            encoding="utf-8")), w.get("kind"))
                except Exception:
                    valido = False
            if valido:
                try:
                    sb("PATCH", f"/rest/v1/pedidos?id=eq.{pid}",
                       {"status": "entregue"})
                    w["pedido_entregue"] = True
                    entregues += 1
                except Exception as e:
                    log(f"falha ao marcar entregue {pid}: {e}")

    # 1b) B27: reconciliacao — pedido 'cacando' no banco sem
    # QUERO local e orfao (o PATCH gravou, o wants.json nao):
    # sem esta consulta ele ficava 'cacando' PARA SEMPRE.
    reconciliados = 0
    try:
        cacando = sb("GET", "/rest/v1/pedidos?status=eq.cacando"
                            "&order=criado_em.asc&select=*") or []
    except Exception as e:
        log(f"reconciliacao: falha ao ler 'cacando' ({e}) — "
            "sigo sem reconciliar neste turno")
        cacando = []
    for p in cacando:
        destino = _destino_orfao(p, wants)
        if destino is None:
            continue
        status, motivo = destino
        try:
            sb("PATCH", f"/rest/v1/pedidos?id=eq.{p['id']}",
               {"status": status})
            reconciliados += 1
            log(f"reconciliacao: pedido {p['id']} 'cacando' orfao "
                f"-> '{status}' ({motivo})")
        except Exception as e:
            log(f"reconciliacao: falha ao mover {p['id']}: {e}")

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
            # B27: o_que vazio nao vira QUERO nunca — arquiva na
            # hora com o motivo no log, em vez de ser relido todo
            # turno com a pagina mostrando 'Anotado' eternamente.
            try:
                sb("PATCH", f"/rest/v1/pedidos?id=eq.{p['id']}",
                   {"status": "arquivado"})
                arquivados += 1
                log(f"pedido {p['id']} arquivado: o_que vazio "
                    "(nada pra cacar)")
            except Exception as e:
                log(f"falha ao arquivar pedido vazio {p['id']}: {e}")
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
            "origem": "pessoa",
            "estado": "ativa",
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
              f"marcados, {reconciliados} orfaos reconciliados")
    if novos or entregues or reconciliados:
        log(resumo)  # com novidade, fica no caderno
    else:
        print(f"intake_sb: {resumo}")  # turno vazio: so no log do Actions
    return 0


if __name__ == "__main__":
    sys.exit(main())
