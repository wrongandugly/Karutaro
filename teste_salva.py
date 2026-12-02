# -*- coding: utf-8 -*-
"""Testes offline da defesa em profundidade do salva.py (auditoria B3).

Rede nunca. Reproduz a cadeia PROVADA da entrega perdida de
2026-12-01: um .pyc rastreado muda de bytes, o rebase conflita,
_stage_txt lia o estagio com text=True (UTF-8 estrito) e o
UnicodeDecodeError nascia fora de qualquer try, matando o
processo antes do ramo de resgate entrega-pendente/.

Cobre:
1. binario invalido como UTF-8 (cabecalho de .pyc, byte 0xcb)
   fluindo por _stage_bytes/_stage_txt/_resolver_arquivo SEM
   UnicodeDecodeError e preservado byte a byte;
2. excecao forcada na resolucao de conflitos NAO propaga:
   _resolver_conflitos devolve False e o main() cai no resgate;
3. regressao: conflito de texto .json continua mesclando pela
   uniao de 3 vias e .log pela uniao de linhas, como antes;
4. a varredura do passo 1 ignora __pycache__/ e *.pyc.
"""
import importlib.util, json, os, subprocess, sys, tempfile
from pathlib import Path
from types import SimpleNamespace

_RAIZ = Path(__file__).resolve().parent
if not (_RAIZ / "salva.py").exists():
    _RAIZ = Path("/tmp/salva_work")


def _mod(nome):
    spec = importlib.util.spec_from_file_location(
        nome, str(_RAIZ / f"{nome}.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


S = _mod("salva")

FALHAS = []


def ok(cond, nome):
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FALHAS.append(nome)


TMP = Path(tempfile.mkdtemp(prefix="salva-"))
BASE_ORIG = S.BASE


def _git_cli(repo, *args, check=True):
    r = subprocess.run(["git", *args], cwd=repo, capture_output=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"git {args} -> {r.returncode}: "
                           f"{r.stderr.decode('utf-8', 'replace')[:300]}")
    return r


def _repo(nome):
    repo = TMP / nome
    repo.mkdir(parents=True)
    _git_cli(repo, "init", "-b", "main")
    _git_cli(repo, "config", "user.email", "teste@salva.local")
    _git_cli(repo, "config", "user.name", "Teste Salva")
    _git_cli(repo, "config", "commit.gpgsign", "false")
    return repo


def _commit_tudo(repo, msg):
    _git_cli(repo, "add", "-A")
    _git_cli(repo, "commit", "-m", msg)


def _conflito(repo, rel, base, ours, theirs):
    """Monta um conflito real de merge: estagio 1=base, 2=main
    (lado atual), 3=esta corrida — o mesmo mapa que o rebase
    entrega ao _resolver_arquivo."""
    p = repo / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(base, bytes):
        p.write_bytes(base)
    else:
        p.write_text(base, encoding="utf-8")
    _commit_tudo(repo, "base")
    _git_cli(repo, "checkout", "-b", "corrida")
    if isinstance(theirs, bytes):
        p.write_bytes(theirs)
    else:
        p.write_text(theirs, encoding="utf-8")
    _commit_tudo(repo, "corrida")
    _git_cli(repo, "checkout", "main")
    if isinstance(ours, bytes):
        p.write_bytes(ours)
    else:
        p.write_text(ours, encoding="utf-8")
    _commit_tudo(repo, "main")
    r = _git_cli(repo, "merge", "corrida", check=False)
    assert r.returncode != 0, "o merge devia conflitar"


# ---------- 1) o crash original: binario invalido como UTF-8 ----------
# bytes no espirito do cabecalho real: 0xcb na posicao 0 (hunter.pyc),
# 0xda (livro.pdf) e 0xb1 (catalogo.db) no meio — nenhum decodifica.
BIN_BASE = bytes([0xcb, 0x0d, 0x0d, 0x0a]) + b"base\x00\xff"
BIN_OURS = bytes([0xcb, 0x0d, 0x0d, 0x0a]) + b"main\xda\xb1\x00"
BIN_THEIRS = bytes([0xcb, 0x0d, 0x0d, 0x0a]) + b"corrida\xda\xb1\xfe" \
    + bytes(range(256))
REL_PYC = "__pycache__/hunter.cpython-312.pyc"
repo_bin = _repo("binario")
_conflito(repo_bin, REL_PYC, BIN_BASE, BIN_OURS, BIN_THEIRS)
S.BASE = repo_bin
try:
    bruto = S._stage_bytes(3, REL_PYC)
    ok(bruto == BIN_THEIRS,
       "_stage_bytes(3) devolve o binario byte a byte")
    try:
        txt = S._stage_txt(3, REL_PYC)
        sem_erro = isinstance(txt, str)
    except UnicodeDecodeError:
        sem_erro = False
    ok(sem_erro,
       "_stage_txt sobre .pyc NAO levanta UnicodeDecodeError "
       "(era o crash de 2026-12-01)")
    sacrificios = []
    try:
        S._resolver_arquivo(REL_PYC, sacrificios)
        sem_erro = True
    except UnicodeDecodeError:
        sem_erro = False
    ok(sem_erro, "_resolver_arquivo sobre .pyc nao levanta "
                 "UnicodeDecodeError")
    ok((repo_bin / REL_PYC).read_bytes() == BIN_THEIRS,
       "binario resolvido = versao desta corrida, byte a byte "
       "(write_bytes, nunca write_text)")
    staged = _git_cli(repo_bin, "show", f":{REL_PYC}").stdout
    ok(staged == BIN_THEIRS,
       "binario staged no indice tambem esta byte a byte")
    ok(sacrificios == [], "binario regenerado nao vira sacrificio")
finally:
    S.BASE = BASE_ORIG

# ---------- 2) excecao na resolucao -> resgate, nunca propagacao ----------
# 2a) _resolver_conflitos engole a excecao e devolve False.
repo_conf = _repo("conflito")
_conflito(repo_conf, "dados.txt", "base\n", "main\n", "corrida\n")
S.BASE = repo_conf
resolver_orig = S._resolver_arquivo


def _resolver_quebrado(path, sacrificios):
    raise RuntimeError("falha forcada pelo teste")


S._resolver_arquivo = _resolver_quebrado
try:
    try:
        resultado = S._resolver_conflitos([])
        propagou = False
    except Exception:
        resultado, propagou = None, True
    ok(not propagou and resultado is False,
       "_resolver_conflitos com excecao forcada devolve False, "
       "nao propaga")
finally:
    S._resolver_arquivo = resolver_orig
    S.BASE = BASE_ORIG

# 2b) main(): excecao escapando da resolucao cai no _resgate.
chamadas_add, resgates = [], []


class _Resp:
    def __init__(self, rc, stdout=""):
        self.returncode, self.stdout, self.stderr = rc, stdout, ""


def _git_falso_resgate(*args, ok_rc=(0,)):
    chamadas_add.append(args)
    if args[0] == "status":
        return _Resp(0, "")
    if args[:2] == ("diff", "--cached"):
        return _Resp(1)  # ha mudanca staged
    if args[0] == "fetch":
        return _Resp(0)
    if args[0] == "merge-base":
        return _Resp(1)  # main nao e ancestral: precisa rebase
    if args[0] == "rebase" and len(args) > 1 and args[1] == "origin/main":
        return _Resp(1, "")  # rebase para em conflito
    return _Resp(0)


def _resgate_falso(msg, workflow, suave):
    resgates.append((msg, workflow, suave))
    return 77


def _conflitos_quebrado(sacrificios):
    raise RuntimeError("falha forcada pelo teste (main)")


_orig = (S._git, S._em_rebase, S._resolver_conflitos, S._resgate,
         S.time.sleep, sys.argv)
_estado_rebase = {"chamadas": 0}


def _em_rebase_falso():
    _estado_rebase["chamadas"] += 1
    # False no inicio da tentativa; True quando o rebase parou
    # em conflito (e de novo True na limpeza do except).
    return _estado_rebase["chamadas"] > 1


S._git, S._em_rebase = _git_falso_resgate, _em_rebase_falso
S._resolver_conflitos = _conflitos_quebrado
S._resgate = _resgate_falso
S.time.sleep = lambda *_a, **_k: None
sys.argv = ["salva.py", "entrega-teste"]
try:
    rc = S.main()
finally:
    (S._git, S._em_rebase, S._resolver_conflitos, S._resgate,
     S.time.sleep, sys.argv) = _orig
ok(rc == 77 and len(resgates) == 1,
   "main(): excecao na resolucao cai no _resgate "
   "(entrega-pendente), nao mata o processo")

# ---------- 3) regressao de texto: .json 3 vias e .log uniao ----------
repo_json = _repo("json")
_conflito(repo_json, "dados.json",
          json.dumps({"a": 1, "so_main": 0, "lista": [1, 2]}),
          json.dumps({"a": 1, "so_main": 9, "lista": [1, 2, 3]}),
          json.dumps({"a": 5, "so_main": 0, "lista": [1, 2, 4]}))
S.BASE = repo_json
try:
    S._resolver_arquivo("dados.json", [])
    mesclado = json.loads((repo_json / "dados.json").read_text(
        encoding="utf-8"))
    ok(mesclado == {"a": 5, "so_main": 9, "lista": [1, 2, 3, 4]},
       ".json em conflito mescla pela uniao de 3 vias, como antes")
finally:
    S.BASE = BASE_ORIG

repo_log = _repo("log")
_conflito(repo_log, "corrida.log", "l1\n", "l1\nmain\n",
          "l1\ncorrida\n")
S.BASE = repo_log
try:
    S._resolver_arquivo("corrida.log", [])
    ok((repo_log / "corrida.log").read_text(encoding="utf-8")
       == "l1\ncorrida\nmain\n",
       ".log em conflito mescla por uniao de linhas, como antes")
finally:
    S.BASE = BASE_ORIG

# ---------- 4) varredura do passo 1 ignora bytecode ----------
adds = []


def _git_falso_varredura(*args, ok_rc=(0,)):
    if args[0] == "add":
        adds.append(args[-1])
    if args[0] == "status":
        return _Resp(0, " M __pycache__/hunter.cpython-312.pyc\n"
                        " M solto.pyc\n"
                        " M caderno.txt\n")
    if args[:2] == ("diff", "--cached"):
        return _Resp(1)
    if args[0] == "fetch":
        return _Resp(1)  # fetch falha: o laco esgota e vai ao resgate
    return _Resp(0)


_orig2 = (S._git, S._em_rebase, S._resgate, S.time.sleep, sys.argv)
S._git = _git_falso_varredura
S._em_rebase = lambda: False
S._resgate = lambda msg, workflow, suave: 0
S.time.sleep = lambda *_a, **_k: None
sys.argv = ["salva.py", "entrega-varredura"]
try:
    S.main()
finally:
    (S._git, S._em_rebase, S._resgate, S.time.sleep, sys.argv) = _orig2
ok("caderno.txt" in adds,
   "varredura continua adicionando rastreado modificado comum")
ok(not any("__pycache__" in a or a.endswith(".pyc") for a in adds),
   "varredura NAO adiciona __pycache__/ nem *.pyc")

print()
if FALHAS:
    print(f"FALHOU: {len(FALHAS)} teste(s): {FALHAS}")
    sys.exit(1)
print("TODOS OS TESTES DO SALVA PASSARAM")
