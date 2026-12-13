#!/usr/bin/env python3
"""
salva.py — gravacao a prova de corrida, padrao UNICO da frota.

    python3 salva.py [--suave] [--tudo] "mensagem" [padrao ...]

Substitui o antigo passo "Grava o caderno" de cada workflow.
O padrao antigo (`git pull --rebase && git push` em laco) perdia
entregas inteiras por dois venenos que o laco nao cura:

1. ARVORE SUJA: se a corrida modificou qualquer arquivo rastreado
   FORA da lista curada do `git add`, o `git pull --rebase` recusa
   na hora ("You have unstaged changes") — na tentativa 1 e,
   identico, nas seguintes. (Foi assim que a prova do OpenRouter
   morreu em 30/11.)
2. CONFLITO NO REBASE: se o main andou e tocou nos mesmos
   cadernos (facts/wants/heartbeat), o rebase para no meio com
   marcadores de conflito; as tentativas seguintes recusam
   ("rebase in progress") sem resolver nada. O turno das 20:24
   e o das 21:43 de 30/11 morreram assim: cacada OK, gravacao
   de 0,7 min FAILURE, entrega perdida.

O salva.py cura os dois e nunca sai com a entrega nao commitada:

- adiciona os padroes pedidos E qualquer outro arquivo rastreado
  que a corrida tenha modificado (a maquina comeca limpa: o que
  mudou foi a corrida que fez);
- laco de ate 6 tentativas: fetch -> rebase sobre o main mais
  novo -> push. Conflito e RESOLVIDO por tipo de arquivo:
  facts.json pela mescla canonica do hunter (recuo: uniao de 3 vias);
  uniao de dicts; *.log por uniao de linhas; demais .json por
  uniao (listas por identidade/chave natural, dicts recursivo,
  o valor desta corrida vence no conflito pontual); results-*.json
  e binarios regenerados ficam com a versao desta corrida;
- arquivo impossivel de mesclar: vale a versao do main, mas a
  copia desta corrida e gravada em perdidos/<data>-<workflow>/
  com MOTIVO.txt, no mesmo push — nada some em silencio;
- se mesmo assim o main nao aceitar (corrida extrema), a entrega
  vai para o ramo de resgate entrega-pendente/<workflow>-<data>
  (ramo novo nunca e rejeitado) e o passo grita ::error:: —
  a entrega fica NO repo, recuperavel, nunca so na maquina.
- --suave: mesmo caminho, mas o passo nao falha a corrida
  (usado pelo ceu, cuja leitura se regenera de hora em hora).
- --tudo: `git add -A` em vez de padroes (expresso/expresso-fatos).
"""
import fnmatch
import glob
import json
import os
import subprocess
import sys
import time
from pathlib import Path

BASE = Path(__file__).resolve().parent
TENTATIVAS = 6


def _git(*args, ok_rc=(0,)):
    r = subprocess.run(["git", *args], cwd=BASE, capture_output=True,
                       text=True)
    if ok_rc is not None and r.returncode not in ok_rc:
        raise RuntimeError(f"git {' '.join(args)} -> {r.returncode}: "
                           f"{(r.stderr or r.stdout).strip()[:300]}")
    return r


def _out(*args):
    return _git(*args).stdout


def _canon(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True)


# "number" e a chave dos QUEROs (wants.json/board.wants): sem ela
# a uniao caia na identidade canonica e um carimbo novo (origem/
# estado da limpeza de 14/12/2026) fazia o mesmo QUERO parecer
# dois registros — o caderno dobrou pra 1.097 pedidos num merge.
_CHAVES = ("number", "numero", "id", "nome", "name", "url",
           "chave", "key")
_AUSENTE = object()


def _escolhe(base_v, main_v, entr_v):
    """Tres vias por valor: quem mudou em relacao a base vence;
    se so um lado mudou, vale ele; se os dois mudaram igual, tanto
    faz; se mudaram diferente, desce um nivel (dict/lista) ou
    vence esta corrida (escalar)."""
    if entr_v == base_v:
        return main_v
    if main_v == base_v:
        return entr_v
    if entr_v == main_v:
        return entr_v
    if isinstance(main_v, dict) and isinstance(entr_v, dict):
        b = base_v if isinstance(base_v, dict) else {}
        return _uniao_dicts(b, main_v, entr_v)
    if isinstance(main_v, list) and isinstance(entr_v, list):
        b = base_v if isinstance(base_v, list) else []
        return _uniao_listas(b, main_v, entr_v)
    return entr_v


def _uniao_listas(base_l, main_l, entr_l):
    """Uniao de listas em tres vias. Com chave natural comum,
    mescla registro a registro (quem mudou o registro vence);
    sem chave, uniao por identidade canonica (nada se perde)."""
    chave = None
    todos = base_l + main_l + entr_l
    dicts = [x for x in todos if isinstance(x, dict)]
    if dicts and len(dicts) == len(todos):
        for cand in _CHAVES:
            if all(cand in x for x in dicts):
                chave = cand
                break
    if not chave:
        res = list(main_l)
        vistos = {_canon(x) for x in res}
        for item in entr_l:
            c = _canon(item)
            if c not in vistos:
                vistos.add(c)
                res.append(item)
        return res
    base_m = {x[chave]: x for x in base_l}
    entr_m = {x[chave]: x for x in entr_l}
    res = []
    for item in main_l:
        k = item[chave]
        if k in entr_m:
            res.append(_escolhe(base_m.get(k, _AUSENTE), item,
                                entr_m[k]))
        else:
            res.append(item)
    for item in entr_l:
        if item[chave] not in {x[chave] for x in main_l}:
            res.append(item)
    return res


def _uniao_dicts(base_d, main_d, entr_d):
    res = {}
    chaves = list(main_d) + [k for k in entr_d if k not in main_d]
    for k in chaves:
        if k in main_d and k in entr_d:
            res[k] = _escolhe(base_d.get(k, _AUSENTE), main_d[k],
                              entr_d[k])
        elif k in entr_d:
            # so a entrega tem: novo dela (ou o main apagou e ela
            # nao mudou — ai respeita o main e nao ressuscita)
            if k in base_d and entr_d[k] == base_d[k]:
                continue
            res[k] = entr_d[k]
        else:
            res[k] = main_d[k]  # so o main tem: conserva (nao perder)
    return res


def _uniao_json(base_v, main_v, entr_v):
    if isinstance(main_v, list) and isinstance(entr_v, list):
        b = base_v if isinstance(base_v, list) else []
        return _uniao_listas(b, main_v, entr_v)
    if isinstance(main_v, dict) and isinstance(entr_v, dict):
        b = base_v if isinstance(base_v, dict) else {}
        return _uniao_dicts(b, main_v, entr_v)
    return _escolhe(base_v, main_v, entr_v)


def _stage_bytes(num, path):
    """Conteudo de um estagio do indice, SEMPRE em bytes: um .pyc,
    um PDF ou um .db nao sao UTF-8 e decodifica-los como texto
    mata o processo (UnicodeDecodeError — a entrega perdida de
    2026-12-01, auditoria B3). Quem precisa de texto decodifica
    a sua copia, com errors='replace'; o binario fica intacto."""
    r = subprocess.run(["git", "show", f":{num}:{path}"], cwd=BASE,
                       capture_output=True)
    return r.stdout if r.returncode == 0 else None


def _stage_txt(num, path):
    bruto = _stage_bytes(num, path)
    if bruto is None:
        return None
    return bruto.decode("utf-8", errors="replace")


def _resolver_arquivo(path, sacrificios):
    """Resolve um arquivo em conflito durante o rebase.
    No rebase: :1: = base comum; :2: = main; :3: = esta corrida.
    Os estagios sao lidos em BYTES (_stage_bytes); so os ramos que
    mesclam texto (.json/.log) decodificam a sua copia, com
    errors='replace'. Binario e gravado com write_bytes, nunca
    com write_text — texto sobre binario corrompe em silencio."""
    base_b = _stage_bytes(1, path)
    ours_b = _stage_bytes(2, path)    # main
    theirs_b = _stage_bytes(3, path)  # esta corrida
    nome = Path(path).name
    resolvido = None      # texto resolvido (ramos .json/.log)
    resolvido_bin = None  # bytes resolvidos (binario / um lado so)
    if theirs_b is None and ours_b is None:
        _git("rm", "-f", "--", path, ok_rc=None)
        return
    if theirs_b is None:
        resolvido_bin = ours_b
    elif ours_b is None:
        resolvido_bin = theirs_b
    elif nome == "facts.json":
        base = base_b.decode("utf-8", errors="replace") \
            if base_b is not None else None
        ours = ours_b.decode("utf-8", errors="replace")
        theirs = theirs_b.decode("utf-8", errors="replace")
        try:
            sys.path.insert(0, str(BASE))
            import hunter
            merged = hunter._fatos_mesclar(json.loads(ours),
                                           json.loads(theirs))
            resolvido = json.dumps(merged, ensure_ascii=False, indent=1)
        except Exception:
            resolvido = None
        if resolvido is None:
            # canonica indisponivel: cai na uniao generica de 3 vias
            try:
                b = json.loads(base) if base else []
                merged = _uniao_json(b, json.loads(ours),
                                     json.loads(theirs))
                resolvido = json.dumps(merged, ensure_ascii=False,
                                       indent=1)
            except Exception:
                resolvido = None
    elif nome.endswith(".log"):
        ours = ours_b.decode("utf-8", errors="replace")
        theirs = theirs_b.decode("utf-8", errors="replace")
        vistas = set(theirs.splitlines())
        extras = [l for l in ours.splitlines() if l not in vistas]
        resolvido = theirs.rstrip("\n")
        if extras:
            resolvido += "\n" + "\n".join(extras)
        resolvido += "\n"
    elif nome.startswith("results-") and nome.endswith(".json"):
        resolvido_bin = theirs_b  # unico por QUERO; esta corrida vence
    elif nome.endswith(".json"):
        base = base_b.decode("utf-8", errors="replace") \
            if base_b is not None else None
        ours = ours_b.decode("utf-8", errors="replace")
        theirs = theirs_b.decode("utf-8", errors="replace")
        try:
            b = json.loads(base) if base else None
            merged = _uniao_json(b, json.loads(ours),
                                 json.loads(theirs))
            resolvido = json.dumps(merged, ensure_ascii=False, indent=1)
        except Exception:
            resolvido = None
    else:
        resolvido_bin = theirs_b  # texto/binario regenerado: esta corrida
    if resolvido is None and resolvido_bin is None:
        # Impossivel mesclar: vale o main; a copia desta corrida
        # vai para perdidos/ no mesmo push (nunca some).
        sacrificios.append((path, theirs_b))
        resolvido_bin = ours_b
        print(f"salva: {path} nao mesclou — vale o main; copia da "
              f"corrida guardada em perdidos/")
    (BASE / path).parent.mkdir(parents=True, exist_ok=True)
    if resolvido_bin is not None:
        (BASE / path).write_bytes(resolvido_bin)
    else:
        (BASE / path).write_text(resolvido, encoding="utf-8")
    _git("add", "--", path)


def _resolver_conflitos(sacrificios):
    """Resolve todos os conflitos abertos e continua o rebase.
    Retorna True se o rebase terminou. NENHUMA excecao escapa
    daqui: um erro inesperado na resolucao (ex.: conteudo que
    nao decodifica) devolve False e quem chamou segue o caminho
    do resgate — a excecao nunca mata o processo antes de a
    entrega chegar ao ramo entrega-pendente/ (auditoria B3)."""
    try:
        return _resolver_conflitos_impl(sacrificios)
    except Exception as e:
        print(f"salva: resolucao de conflitos falhou "
              f"({type(e).__name__}: {e}) — rebase nao concluiu; "
              f"a entrega segue para nova tentativa/resgate")
        return False


def _resolver_conflitos_impl(sacrificios):
    env = dict(os.environ, GIT_EDITOR="true")
    for _ in range(30):
        r = _git("diff", "--name-only", "--diff-filter=U")
        paths = [p for p in r.stdout.splitlines() if p.strip()]
        for p in paths:
            _resolver_arquivo(p, sacrificios)
            print(f"salva: conflito resolvido em {p}")
        r = subprocess.run(["git", "rebase", "--continue"], cwd=BASE,
                           capture_output=True, text=True, env=env)
        if r.returncode == 0:
            return True
        if not _em_rebase():
            return False
        # novo conflito na proxima etapa do rebase: o laco resolve
    return False


def _em_rebase():
    return (BASE / ".git" / "rebase-merge").exists() or \
           (BASE / ".git" / "rebase-apply").exists()


def _grava_perdidos(sacrificios, workflow):
    ts = time.strftime("%Y%m%d-%H%M%S")
    pasta = BASE / "perdidos" / f"{ts}-{workflow}"
    pasta.mkdir(parents=True, exist_ok=True)
    linhas = [f"Entrega parcial de {workflow} em {ts}: os arquivos "
              f"abaixo nao mesclaram com o main e valeram as versoes "
              f"do main; as copias desta corrida estao aqui:"]
    sacrificios = list({p: (p, c) for p, c in sacrificios}.values())
    for path, conteudo in sacrificios:
        dest = pasta / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(conteudo, bytes):
            dest.write_bytes(conteudo)  # binario nunca vira texto
        else:
            dest.write_text(conteudo, encoding="utf-8")
        linhas.append(f"- {path}")
    (pasta / "MOTIVO.txt").write_text("\n".join(linhas) + "\n",
                                      encoding="utf-8")
    _git("add", "--", "perdidos")
    _git("commit", "-m", f"salva: entrega parcial guardada em "
                         f"perdidos/ ({workflow})")


def _resgate(msg, workflow, suave):
    ts = time.strftime("%Y%m%d-%H%M%S")
    ramo = f"entrega-pendente/{workflow}-{ts}"
    _git("branch", "-f", ramo, "HEAD", ok_rc=None)
    r = _git("push", "origin", f"{ramo}:{ramo}", ok_rc=None)
    if r.returncode == 0:
        print(f"::error::salva: entrega NAO entrou no main; esta "
              f"inteira no ramo {ramo} — recuperar com merge manual.")
        return 0 if suave else 1
    print("::error::salva: FALHA TOTAL — nem o ramo de resgate "
          "aceitou a entrega.")
    return 1


def main():
    args = sys.argv[1:]
    suave = "--suave" in args
    tudo = "--tudo" in args
    args = [a for a in args if a not in ("--suave", "--tudo")]
    if not args:
        print("uso: salva.py [--suave] [--tudo] \"mensagem\" [padroes]")
        return 2
    msg = args[0]
    padroes = args[1:]
    workflow = os.environ.get("GITHUB_WORKFLOW", "manual")

    # 1) adiciona os padroes + qualquer rastreado modificado
    if tudo:
        _git("add", "-A")
    else:
        for padrao in padroes:
            # arquivo ignorado pelo .gitignore (log, cofre) nunca
            # entra — nem se um workflow antigo ainda o listar
            if _git("check-ignore", "-q", "--", padrao,
                    ok_rc=None).returncode == 0:
                print(f"salva: padrao ignorado pelo gitignore, "
                      f"pulando: {padrao}")
                continue
            if any(c in padrao for c in "*?["):
                for f in glob.glob(padrao):
                    _git("add", "--", f)
            elif Path(padrao).is_dir():
                _git("add", "--", padrao)
            elif Path(padrao).exists():
                _git("add", "--", padrao)
        # o veneno nº 1: rastreados modificados fora da lista
        r = _git("status", "--porcelain")
        for linha in r.stdout.splitlines():
            if len(linha) > 3 and linha[1] in "MD" and linha[0] == " ":
                caminho = linha[3:].strip().strip('"')
                # Defesa em profundidade (B3): bytecode regenerado
                # nunca entra pela varredura — os bytes de um .pyc
                # mudam a cada checkout e so fabricam conflito.
                # (A causa-raiz — .pyc rastreado/sem .gitignore —
                # e decisao pendente do Fabricio; aqui so a defesa.)
                if "__pycache__" in Path(caminho).parts or \
                        caminho.endswith(".pyc"):
                    print(f"salva: ignorando bytecode regenerado: "
                          f"{caminho}")
                    continue
                print(f"salva: arquivo fora da lista tambem mudou: "
                      f"{caminho} — entra junto")
                _git("add", "--", caminho)
    r = _git("diff", "--cached", "--quiet", ok_rc=None)
    if r.returncode == 0:
        print("salva: sem mudancas — nada a gravar")
        return 0
    _git("commit", "-m", msg)
    print(f"salva: commit local criado ({msg})")

    # 2) laco fetch -> rebase (com resolucao) -> push
    sacrificios = []
    perdidos_gravados = False
    for tentativa in range(1, TENTATIVAS + 1):
        if _em_rebase():
            _git("rebase", "--abort", ok_rc=None)
        f = _git("fetch", "--deepen=100", "origin", "main", ok_rc=None)
        if f.returncode != 0:
            f = _git("fetch", "origin", "main", ok_rc=None)
        if f.returncode != 0:
            print(f"salva: tentativa {tentativa}: fetch falhou")
            time.sleep(10)
            continue
        anc = _git("merge-base", "--is-ancestor", "origin/main", "HEAD",
                   ok_rc=None)
        if anc.returncode != 0:
            rb = _git("rebase", "origin/main", ok_rc=None)
            if rb.returncode != 0:
                texto = (rb.stderr or "") + (rb.stdout or "")
                if "shallow" in texto or "unrelated" in texto:
                    _git("fetch", "--unshallow", "origin", "main",
                         ok_rc=None)
                    rb = _git("rebase", "origin/main", ok_rc=None)
                if rb.returncode != 0:
                    # Rede final (B3): qualquer excecao que escape
                    # da resolucao cai DIRETO no resgate, nunca
                    # mata o processo com a entrega so na maquina.
                    try:
                        resolvido_ok = _em_rebase() and \
                            _resolver_conflitos(sacrificios)
                    except Exception as e:
                        print(f"salva: excecao na resolucao de "
                              f"conflitos ({type(e).__name__}: {e}) "
                              f"— entrega vai para o resgate")
                        if _em_rebase():
                            _git("rebase", "--abort", ok_rc=None)
                        return _resgate(msg, workflow, suave)
                    if resolvido_ok:
                        pass  # rebase concluido com resolucao
                    else:
                        _git("rebase", "--abort", ok_rc=None)
                        print(f"salva: tentativa {tentativa}: rebase "
                              f"nao concluiu — tento de novo")
                        time.sleep(10)
                        continue
        if sacrificios and not perdidos_gravados:
            _grava_perdidos(sacrificios, workflow)
            perdidos_gravados = True
        p = _git("push", "origin", "HEAD:main", ok_rc=None)
        if p.returncode == 0:
            print(f"salva: entrega gravada no main "
                  f"(tentativa {tentativa})")
            return 0
        print(f"salva: tentativa {tentativa}: push recusado "
              f"(main andou de novo) — rebase novo e tento outra vez")
        time.sleep(10)

    # 3) resgate: a entrega nunca fica so nesta maquina
    if _em_rebase():
        _git("rebase", "--abort", ok_rc=None)
    return _resgate(msg, workflow, suave)


if __name__ == "__main__":
    sys.exit(main())
