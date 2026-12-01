#!/usr/bin/env python3
"""varredura.py — a ponte entre a sala SO FAR e o robo do jornal.

A pagina da sala grava o pedido (data de nascimento) na tabela
`jornal_pedidos` do Supabase Againdex. Esta varredura roda a cada
~10 min (workflow jornal-varredura.yml) e faz o ciclo fechar:

1) le os pedidos pendentes (pronto=false) com a chave secreta —
   a mesma SUPABASE_AGAINDEX_SECRET do intake_sb.py;
2) para cada data sem edicao em jornal/edicoes/, chama o
   monta_edicao.py daquela data (o robo monta sozinho, sem IA);
3) edicao pronta no disco -> marca pronto=true no banco;
4) reconstroi jornal/catalogo.json a partir dos ARQUIVOS de
   edicao que existem (a fonte da verdade e o disco, nao o
   banco): e o catalogo que a pagina consulta pra saber se a
   edicao ja esta pronta.

Tambem honra a fila antiga de arquivos (jornal/pedidos/*.txt):
data pedida em arquivo e sem edicao entra no mesmo ciclo.

Regras da casa:
- Falha honesta em tudo: montagem que falhou deixa o pedido
  pendente pra proxima varredura — nunca marca pronto sem o
  arquivo existir, nunca inventa edicao.
- Sem o segredo no ambiente, ou com o banco fora do ar, imprime
  e sai com 0: a varredura nunca derruba nada.
- No maximo MAX_DATAS datas por varredura (as mais antigas
  primeiro); o resto espera a proxima — fila anda, nao trava.
"""
import json, os, re, subprocess, sys, time, urllib.request, urllib.error
from datetime import date, datetime, timezone, timedelta
from pathlib import Path

BASE = Path(__file__).resolve().parent          # jornal/
EDICOES = BASE / "edicoes"
PEDIDOS_DIR = BASE / "pedidos"
CATALOGO = BASE / "catalogo.json"
MONTA = BASE / "monta_edicao.py"
JST = timezone(timedelta(hours=9))
SB_URL = "https://epfntdlcewejocymrmxh.supabase.co"
CHAVE_SB = os.environ.get("SUPABASE_AGAINDEX_" + "SECRET", "")
MAX_DATAS = 20
DATA_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def log(msg):
    print(f"varredura: {msg}", flush=True)


def sb(method, path, payload=None):
    req = urllib.request.Request(SB_URL + path, method=method)
    req.add_header("apikey", CHAVE_SB)
    req.add_header("Authorization", "Bearer " + CHAVE_SB)
    data = None
    if payload is not None:
        req.add_header("Content-Type", "application/json")
        req.add_header("Prefer", "return=minimal")
        data = json.dumps(payload).encode("utf-8")
    with urllib.request.urlopen(req, data=data, timeout=30) as r:
        raw = r.read().decode("utf-8")
        return json.loads(raw) if raw.strip() else None


def data_valida(ds):
    if not DATA_RE.match(ds or ""):
        return False
    try:
        date.fromisoformat(ds)
        return True
    except ValueError:
        return False


def edicao_existe(ds):
    return (EDICOES / f"{ds}.html").exists()


def monta_uma(ds):
    """Chama o robo montador pra UMA data. True se a edicao
    apareceu no disco ao fim da chamada."""
    t0 = time.monotonic()
    try:
        r = subprocess.run(
            [sys.executable, str(MONTA), ds],
            capture_output=True, text=True, timeout=600,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        for linha in (r.stdout or "").strip().splitlines():
            log(f"  monta[{ds}]: {linha}")
        if r.returncode != 0:
            log(f"  monta[{ds}] saiu {r.returncode}: "
                f"{(r.stderr or '').strip()[:300]}")
    except subprocess.TimeoutExpired:
        log(f"  monta[{ds}]: tempo esgotado (600s)")
    except Exception as e:
        log(f"  monta[{ds}]: erro ao chamar o montador: {e}")
    ok = edicao_existe(ds)
    log(f"  monta[{ds}]: {'edicao no disco' if ok else 'SEM edicao'} "
        f"em {time.monotonic() - t0:.1f}s")
    return ok


def datas_do_catalogo():
    """Datas com edicao de verdade no disco (fonte da verdade)."""
    if not EDICOES.exists():
        return []
    return sorted(p.stem for p in EDICOES.glob("*.html")
                  if data_valida(p.stem))


def atualiza_catalogo():
    prontas = datas_do_catalogo()
    atual = None
    if CATALOGO.exists():
        try:
            atual = json.loads(CATALOGO.read_text(encoding="utf-8"))
        except Exception:
            atual = None
    if atual and atual.get("prontas") == prontas:
        log(f"catalogo sem mudanca ({len(prontas)} edicoes)")
        return False
    CATALOGO.write_text(json.dumps({
        "prontas": prontas,
        "gerado_em": datetime.now(JST).isoformat(timespec="seconds"),
        "nota": ("Edicoes prontas do jornal O SEU DIA. Fonte da "
                 "verdade: os arquivos em jornal/edicoes/."),
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    log(f"catalogo atualizado: {len(prontas)} edicoes prontas")
    return True


def main():
    if not CHAVE_SB:
        log("SUPABASE_AGAINDEX_SECRET ausente — fila do banco "
            "pulada (so a fila de arquivos e o catalogo rodam)")

    pendentes_sb = []
    if CHAVE_SB:
        try:
            rows = sb("GET", "/rest/v1/jornal_pedidos"
                             "?pronto=eq.false&order=criado_em.asc"
                             "&select=data_nasc") or []
            pendentes_sb = [r["data_nasc"] for r in rows]
        except urllib.error.HTTPError as e:
            log(f"ERRO ao ler a fila (HTTP {e.code}) — chave "
                "recusada? Varredura do banco pulada neste turno")
        except Exception as e:
            log(f"ERRO ao ler a fila: {e} — varredura do banco "
                "pulada neste turno")

    fila_arquivos = []
    if PEDIDOS_DIR.exists():
        fila_arquivos = sorted(p.stem.strip()
                               for p in PEDIDOS_DIR.glob("*.txt"))

    # fila unica, mais antigas primeiro (a ordem do banco ja vem
    # por criado_em; arquivos entram pelo nome, que e a data)
    fila = list(dict.fromkeys(pendentes_sb + fila_arquivos))
    trabalho = [ds for ds in fila if data_valida(ds)
                and not edicao_existe(ds)]
    invalidas = [ds for ds in fila if not data_valida(ds)]
    for ds in invalidas:
        log(f"data invalida na fila, ignorada: {ds!r}")
    if len(trabalho) > MAX_DATAS:
        log(f"fila tem {len(trabalho)} datas sem edicao; esta "
            f"varredura monta as {MAX_DATAS} primeiras")
        trabalho = trabalho[:MAX_DATAS]

    log(f"fila: {len(pendentes_sb)} do banco, "
        f"{len(fila_arquivos)} de arquivo; {len(trabalho)} "
        "sem edicao pra montar")
    montadas, falharam = [], []
    for ds in trabalho:
        (montadas if monta_uma(ds) else falharam).append(ds)
    if falharam:
        log(f"ficaram pendentes (proxima varredura tenta de "
            f"novo): {', '.join(falharam)}")

    # marca pronto no banco: tudo que esta pendente e cuja
    # edicao existe no disco (montada agora ou ja pronta)
    if CHAVE_SB and pendentes_sb:
        marcadas = 0
        for ds in pendentes_sb:
            if edicao_existe(ds):
                try:
                    sb("PATCH",
                       f"/rest/v1/jornal_pedidos?data_nasc=eq.{ds}",
                       {"pronto": True})
                    marcadas += 1
                except Exception as e:
                    log(f"falha ao marcar pronto {ds}: {e}")
        log(f"banco: {marcadas} pedido(s) marcados como pronto")

    atualiza_catalogo()
    log(f"fim: {len(montadas)} montadas neste turno, "
        f"{len(falharam)} pendentes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
