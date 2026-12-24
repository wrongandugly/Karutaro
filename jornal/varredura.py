#!/usr/bin/env python3
"""varredura.py — a ponte entre a sala SO FAR e o robo do jornal.

A pagina da sala grava o pedido (data de nascimento) na tabela
`jornal_pedidos` do Supabase Againdex. Esta varredura roda a cada
~10 min (workflow jornal-varredura.yml) e faz o ciclo fechar:

1) le os pedidos pendentes (pronto=false) com a chave secreta —
   a mesma SUPABASE_AGAINDEX_SECRET do intake_sb.py — PAGINANDO
   (PostgREST corta em 1.000 linhas por resposta; B21);
2) para cada data sem edicao em jornal/edicoes/, chama o
   monta_edicao.py daquela data (o robo monta sozinho, sem IA);
3) edicao pronta no disco -> marca pronto=true no banco (o
   contador `marcadas` conta LINHAS devolvidas pelo PATCH,
   nao datas unicas; B35);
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
- Pedido envenenado (B19): cada montagem que falha soma 1 no
  contador persistido em jornal/estado-varredura.json (arquivo
  de estado DESTA varredura, commitado pelo workflow junto com
  edicoes/catalogo). Apos MAX_TENTATIVAS (5) falhas, a data
  entra em QUARENTENA: continua pronto=false no banco, mas a
  varredura nao tenta mais monta-la. Pra liberar, um humano
  tira a data da quarentena no estado-varredura.json.
- Orcamento de tempo (B21): o job do workflow tem
  timeout-minutes: 20 (= ORCAMENTO_JOB_SEG). MAX_DATAS nao e
  um numero solto: e derivado do orcamento (ver a conta nas
  constantes abaixo) pra o pior caso caber no job com margem.
- Codigos de saida (B19) — documentados no jornal/README.md:
    0 = varredura ok (montagens individuais que falharam ficam
        pendentes/quarentena e NAO derrubam o codigo);
    2 = a fila do banco NAO pode ser lida (segredo ausente ou
        erro na leitura) — a fila de arquivos e o catalogo
        ainda rodam antes de sair;
    3 = a fila foi lida, mas algum PATCH de pronto=true falhou
        (parcial: as edicoes existem no disco/catalogo e a
        marcacao e retentada na proxima varredura).
  Falhas parciais sao logadas com o prefixo PARCIAL:.
"""
import json, os, re, subprocess, sys, time, urllib.request, urllib.error
from datetime import date, datetime, timezone, timedelta
from pathlib import Path

BASE = Path(__file__).resolve().parent          # jornal/
EDICOES = BASE / "edicoes"
PEDIDOS_DIR = BASE / "pedidos"
CATALOGO = BASE / "catalogo.json"
ESTADO = BASE / "estado-varredura.json"
MONTA = BASE / "monta_edicao.py"
JST = timezone(timedelta(hours=9))
SB_URL = "https://epfntdlcewejocymrmxh.supabase.co"
CHAVE_SB = os.environ.get("SUPABASE_AGAINDEX_" + "SECRET", "")

# --- Orcamento de tempo (B21) -----------------------------------
# Job: timeout-minutes: 20 no workflow = 1.200s no total.
# Reserva de 300s: checkout + setup-python + leitura da fila +
# catalogo + passo de salvar (commit/push) no fim.
# Cada montagem pode gastar ate TEMPO_POR_DATA_SEG (o timeout
# do subprocesso em monta_uma). Logo:
#   MAX_DATAS = (1200 - 300) // 600 = 1
# Pior caso: 1 x 600s de montagem + 300s de reserva = 900s,
# dentro dos 1.200s com 300s de folga. Se um dia o timeout
# por data cair (ex.: 300s), MAX_DATAS sobe pela mesma conta —
# nao aumentar MAX_DATAS sem refazer esta conta.
ORCAMENTO_JOB_SEG = 20 * 60
RESERVA_SEG = 300
TEMPO_POR_DATA_SEG = 600
MAX_DATAS = (ORCAMENTO_JOB_SEG - RESERVA_SEG) // TEMPO_POR_DATA_SEG

PAGINA_SB = 1000       # teto padrao do PostgREST por resposta
MAX_TENTATIVAS = 5     # B19: falhas seguidas ate a quarentena
DATA_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# codigos de saida (ver docstring e jornal/README.md)
SAIDA_OK = 0
SAIDA_FILA_ILEGIVEL = 2
SAIDA_PATCH_FALHOU = 3


def log(msg):
    print(f"varredura: {msg}", flush=True)


def sb(method, path, payload=None, prefer=None):
    req = urllib.request.Request(SB_URL + path, method=method)
    req.add_header("apikey", CHAVE_SB)
    req.add_header("Authorization", "Bearer " + CHAVE_SB)
    data = None
    if payload is not None:
        req.add_header("Content-Type", "application/json")
        # B35: quem precisa CONTAR linhas marcadas pede
        # return=representation; o resto segue no minimal.
        req.add_header("Prefer", prefer or "return=minimal")
        data = json.dumps(payload).encode("utf-8")
    with urllib.request.urlopen(req, data=data, timeout=30) as r:
        raw = r.read().decode("utf-8")
        return json.loads(raw) if raw.strip() else None


def le_fila_sb():
    """Le TODOS os pedidos pendentes, paginando (B21): o
    PostgREST devolve no maximo PAGINA_SB linhas por resposta.
    Devolve as linhas (dicts com data_nasc). Levanta em erro —
    quem chama decide o codigo de saida."""
    linhas = []
    offset = 0
    while True:
        pagina = sb("GET", "/rest/v1/jornal_pedidos"
                           "?pronto=eq.false&order=criado_em.asc"
                           "&select=data_nasc"
                           f"&limit={PAGINA_SB}&offset={offset}") or []
        linhas.extend(pagina)
        if len(pagina) < PAGINA_SB:
            return linhas
        offset += PAGINA_SB


# --- Estado persistido: tentativas + quarentena (B19) -----------
def carrega_estado():
    if ESTADO.exists():
        try:
            estado = json.loads(ESTADO.read_text(encoding="utf-8"))
            if isinstance(estado, dict):
                estado.setdefault("tentativas", {})
                estado.setdefault("quarentena", {})
                return estado
        except Exception as e:
            log(f"PARCIAL: estado ilegivel ({e}) — recomecando "
                "o contador de tentativas do zero")
    return {"tentativas": {}, "quarentena": {}}


def salva_estado(estado):
    ESTADO.write_text(json.dumps(estado, ensure_ascii=False,
                                 indent=1, sort_keys=True),
                      encoding="utf-8")


def registra_falha(estado, ds):
    """Soma 1 tentativa; ao atingir MAX_TENTATIVAS, quarentena.
    Devolve True se a data entrou em quarentena nesta falha."""
    tent = int((estado.get("tentativas") or {}).get(ds, 0)) + 1
    if tent >= MAX_TENTATIVAS:
        estado.setdefault("tentativas", {}).pop(ds, None)
        estado.setdefault("quarentena", {})[ds] = {
            "tentativas": tent,
            "desde": datetime.now(JST).isoformat(timespec="seconds"),
            "motivo": (f"montagem falhou {tent} vezes seguidas; "
                       "varredura nao tenta mais ate um humano "
                       "tirar a data da quarentena neste arquivo"),
        }
        return True
    estado.setdefault("tentativas", {})[ds] = tent
    return False


def registra_sucesso(estado, ds):
    (estado.get("tentativas") or {}).pop(ds, None)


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
            capture_output=True, text=True,
            timeout=TEMPO_POR_DATA_SEG,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        for linha in (r.stdout or "").strip().splitlines():
            log(f"  monta[{ds}]: {linha}")
        if r.returncode != 0:
            log(f"  monta[{ds}] saiu {r.returncode}: "
                f"{(r.stderr or '').strip()[:300]}")
    except subprocess.TimeoutExpired:
        log(f"  monta[{ds}]: tempo esgotado "
            f"({TEMPO_POR_DATA_SEG}s)")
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
    inicio = time.monotonic()
    estado = carrega_estado()
    fila_ilegivel = False
    patch_falhas = 0

    if not CHAVE_SB:
        # Sem segredo a fila do banco NAO pode ser lida (B19):
        # loga distinto e sai != 0 no fim — mas a fila de
        # arquivos e o catalogo ainda rodam neste turno.
        fila_ilegivel = True
        log("PARCIAL: SUPABASE_AGAINDEX_SECRET ausente — fila "
            "do banco ILEGIVEL neste turno (so a fila de "
            "arquivos e o catalogo rodam)")

    pendentes_sb = []
    if CHAVE_SB:
        try:
            pendentes_sb = [r["data_nasc"] for r in le_fila_sb()]
        except urllib.error.HTTPError as e:
            if e.code == 402:
                # Cota da organizacao Supabase (2026-12-24):
                # nao e chave recusada, e restricao temporaria.
                # Degrada declarado e sai 0 — a fila de arquivos
                # roda; vermelho de hora em hora nao conserta cota.
                log("PARCIAL DEGRADADO: fila do banco HTTP 402 "
                    "(cota Supabase) — varredura do banco pulada, "
                    "fila de arquivos segue")
            else:
                fila_ilegivel = True
                log(f"PARCIAL: ERRO ao ler a fila (HTTP {e.code}) — "
                    "chave recusada? Varredura do banco pulada "
                    "neste turno")
        except Exception as e:
            fila_ilegivel = True
            log(f"PARCIAL: ERRO ao ler a fila: {e} — varredura "
                "do banco pulada neste turno")

    fila_arquivos = []
    if PEDIDOS_DIR.exists():
        fila_arquivos = sorted(p.stem.strip()
                               for p in PEDIDOS_DIR.glob("*.txt"))

    # fila unica, mais antigas primeiro (a ordem do banco ja vem
    # por criado_em; arquivos entram pelo nome, que e a data)
    fila = list(dict.fromkeys(pendentes_sb + fila_arquivos))
    quarentena = estado.get("quarentena") or {}
    em_quarentena = [ds for ds in fila if ds in quarentena]
    for ds in em_quarentena:
        log(f"data em QUARENTENA (montagem falhou "
            f"{MAX_TENTATIVAS}x), pulada: {ds}")
    trabalho = [ds for ds in fila if data_valida(ds)
                and ds not in quarentena
                and not edicao_existe(ds)]
    invalidas = [ds for ds in fila if not data_valida(ds)]
    for ds in invalidas:
        log(f"data invalida na fila, ignorada: {ds!r}")
    if len(trabalho) > MAX_DATAS:
        log(f"fila tem {len(trabalho)} datas sem edicao; esta "
            f"varredura monta as {MAX_DATAS} primeiras "
            f"(orcamento B21: {ORCAMENTO_JOB_SEG}s de job - "
            f"{RESERVA_SEG}s de reserva, "
            f"{TEMPO_POR_DATA_SEG}s por data)")
        trabalho = trabalho[:MAX_DATAS]

    log(f"fila: {len(pendentes_sb)} do banco, "
        f"{len(fila_arquivos)} de arquivo; {len(trabalho)} "
        "sem edicao pra montar")
    montadas, falharam = [], []
    for ds in trabalho:
        # guarda do orcamento: nao comeca uma montagem que nao
        # cabe no que resta do job (fora a reserva do fim)
        decorrido = time.monotonic() - inicio
        if decorrido + TEMPO_POR_DATA_SEG > \
                ORCAMENTO_JOB_SEG - RESERVA_SEG:
            log(f"orcamento de tempo esgotado "
                f"({decorrido:.0f}s decorridos) — {ds} e o "
                "resto esperam a proxima varredura")
            break
        if monta_uma(ds):
            montadas.append(ds)
            registra_sucesso(estado, ds)
        else:
            falharam.append(ds)
            if registra_falha(estado, ds):
                log(f"QUARENTENA: {ds} falhou "
                    f"{MAX_TENTATIVAS}x seguidas — nao sera "
                    "mais tentada ate intervencao humana "
                    "(ver estado-varredura.json)")
            else:
                tent = (estado.get("tentativas") or {}).get(ds)
                log(f"tentativa {tent}/{MAX_TENTATIVAS} "
                    f"registrada pra {ds}")
    if falharam:
        log(f"ficaram pendentes (proxima varredura tenta de "
            f"novo, salvo quarentena): {', '.join(falharam)}")
    salva_estado(estado)

    # marca pronto no banco: tudo que esta pendente e cuja
    # edicao existe no disco (montada agora ou ja pronta).
    # B35: `marcadas` conta LINHAS — o PATCH responde com
    # return=representation e somamos as linhas devolvidas
    # (datas duplicadas na fila marcam varias linhas de uma vez).
    if CHAVE_SB and pendentes_sb:
        marcadas = 0
        for ds in dict.fromkeys(pendentes_sb):
            if edicao_existe(ds):
                try:
                    resp = sb("PATCH",
                              f"/rest/v1/jornal_pedidos"
                              f"?data_nasc=eq.{ds}",
                              {"pronto": True},
                              prefer="return=representation")
                    marcadas += len(resp or [])
                except Exception as e:
                    patch_falhas += 1
                    log(f"PARCIAL: falha ao marcar pronto "
                        f"{ds}: {e}")
        log(f"banco: {marcadas} pedido(s) marcados como pronto")

    atualiza_catalogo()
    log(f"fim: {len(montadas)} montadas neste turno, "
        f"{len(falharam)} pendentes")
    if fila_ilegivel:
        log("saida 2: a fila do banco nao pode ser lida "
            "neste turno")
        return SAIDA_FILA_ILEGIVEL
    if patch_falhas:
        log(f"saida 3: {patch_falhas} marcacao(oes) de pronto "
            "falharam (retentadas na proxima varredura)")
        return SAIDA_PATCH_FALHOU
    return SAIDA_OK


if __name__ == "__main__":
    sys.exit(main())
