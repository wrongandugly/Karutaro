#!/usr/bin/env python3
"""
resolver_conflito.py — destrava o rebase da gravacao quando a
pista rapida e o turno completo empurram ao mesmo tempo.

Chamado pelo passo "Grava o caderno" do expresso-fatos.yml
quando o `git pull --rebase` bate em conflito. Resolve cada
arquivo em conflito do jeito certo pro tipo dele:

- facts.json (a biblioteca): MESCLA CANONICA sobre a versao
  mais nova — hunter._fatos_mesclar(novo do main, o meu):
  uniao por nome+municipio, leitura mais recente vence.
  Nunca sobrescreve: fato lido pelo turno nao se perde.
- plans.json: uniao dos dois dicts (o meu vence na mesma chave;
  plano e cache por QUERO, o conteudo e o mesmo).
- hunter.log (o diario): uniao das linhas — as minhas primeiro,
  mais as linhas que so o main tem.
- qualquer outro (results-N.json, releituras.json, board.json):
  fica a versao DESTA corrida (o results e unico por QUERO e
  esta corrida e a autoridade sobre ele; a fila e desta pista).

So resolve e da `git add`; quem continua o rebase e o workflow.
"""
import json
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))


def _git(*args):
    return subprocess.run(["git", *args], cwd=BASE,
                          capture_output=True, text=True)


def _stage(num, path):
    r = _git("show", f":{num}:{path}")
    return r.stdout if r.returncode == 0 else None


def _resolve(path):
    # No rebase: :2: = a base (origin/main, o mais novo);
    # :3: = o commit desta corrida sendo reaplicado.
    ours = _stage(2, path)
    theirs = _stage(3, path)
    resolved = None
    try:
        if path == "facts.json" and ours and theirs:
            import hunter
            merged = hunter._fatos_mesclar(json.loads(ours),
                                            json.loads(theirs))
            resolved = json.dumps(merged, ensure_ascii=False,
                                  indent=1)
        elif path == "plans.json" and ours and theirs:
            a, b = json.loads(ours), json.loads(theirs)
            if isinstance(a, dict) and isinstance(b, dict):
                a.update(b)
                resolved = json.dumps(a, ensure_ascii=False,
                                      indent=1)
        elif path == "hunter.log" and ours is not None \
                and theirs is not None:
            seen = set(theirs.splitlines())
            extra = [l for l in ours.splitlines() if l not in seen]
            resolved = theirs.rstrip("\n")
            if extra:
                resolved += "\n" + "\n".join(extra)
            resolved += "\n"
    except Exception:
        resolved = None
    if resolved is not None:
        (BASE / path).write_text(resolved, encoding="utf-8")
    elif theirs is not None:
        (BASE / path).write_text(theirs, encoding="utf-8")
    elif ours is not None:
        (BASE / path).write_text(ours, encoding="utf-8")
    else:
        _git("rm", "-f", "--", path)
        return
    _git("add", "--", path)


def main():
    r = _git("diff", "--name-only", "--diff-filter=U")
    paths = [p for p in r.stdout.splitlines() if p.strip()]
    if not paths:
        print("resolver: nenhum conflito aberto")
        return 0
    for path in paths:
        _resolve(path)
        print(f"resolver: {path} resolvido")
    return 0


if __name__ == "__main__":
    sys.exit(main())
