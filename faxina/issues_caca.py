#!/usr/bin/env python3
"""Faxina das issues de novidade da caça (2026-12-16).

228 issues "🐾 Karutaro: novidade na caça" abertas acumuladas
escondiam alerta real. Regra: fecha todas as de título EXATO da
novidade, mantendo só a mais nova aberta. Título diferente NUNCA
é tocado (guardião, caçador, QUERO, reparo, sentinela ficam).
A caça (hunter._shout) também fecha a anterior ao abrir a nova,
pra ruído não voltar a acumular; este robô é a rede de segurança
diária e a faxina do acúmulo antigo.

Uso: GH_TOKEN=... GITHUB_REPOSITORY=owner/repo python3 -m faxina.issues_caca [--seco]
"""
import json
import os
import sys
import urllib.request

TITULO = "🐾 Karutaro: novidade na caça"


def _chamar(token, metodo, url, corpo=None):
    req = urllib.request.Request(
        url, method=metodo,
        data=json.dumps(corpo).encode("utf-8") if corpo else None,
        headers={"Authorization": "Bearer " + token,
                 "Accept": "application/vnd.github+json",
                 "Content-Type": "application/json",
                 "User-Agent": "karutaro-faxina-issues"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8") or "{}")


def escolher_para_fechar(issues):
    """Issues abertas de título exato, menos a mais nova."""
    novidades = [i for i in issues
                 if i.get("title") == TITULO
                 and i.get("state") == "open"
                 and "pull_request" not in i]
    if len(novidades) <= 1:
        return [], (novidades[0] if novidades else None)
    novidades.sort(key=lambda i: i["number"])
    return novidades[:-1], novidades[-1]


def main():
    seco = "--seco" in sys.argv
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN", "")
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    if not token or not repo:
        print("sem GH_TOKEN/GITHUB_REPOSITORY — nada a fazer aqui")
        return 0
    base = f"https://api.github.com/repos/{repo}"
    issues, pagina = [], 1
    while True:
        lote = _chamar(token, "GET",
                       f"{base}/issues?state=open&per_page=100"
                       f"&page={pagina}")
        if not lote:
            break
        issues += lote
        pagina += 1
    fechar, mantida = escolher_para_fechar(issues)
    print(f"abertas: {len(issues)} · novidade da caça a fechar: "
          f"{len(fechar)} · mantida: "
          f"{('#' + str(mantida['number'])) if mantida else 'nenhuma'}")
    for i in fechar:
        if seco:
            print(f"[seco] fecharia #{i['number']}")
            continue
        _chamar(token, "POST", f"{base}/issues/{i['number']}/comments",
                {"body": "Faxina de issues (2026-12-16): novidade "
                         "antiga da caça fechada pra não esconder "
                         "alerta real. A novidade viva é a mais "
                         "recente de mesmo título; o quadro segue em "
                         "https://wrongandugly.github.io/Karutaro/"})
        _chamar(token, "PATCH", f"{base}/issues/{i['number']}",
                {"state": "closed", "state_reason": "not_planned"})
        print(f"fechada #{i['number']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
