#!/usr/bin/env python3
"""Sentinela diário — o alarme que faltava (auditoria 2026-12-11).

Nenhum workflow avisava quando falhava; família muda passava
semanas. O sentinela roda todo dia de manhã (JST) e confere:
1) SILÊNCIO: último commit de cada família × cadência esperada;
2) FACHADA: páginas no ar respondem 200 com o marcador esperado;
3) VALIDADES: chaves/tokens conhecidos vencendo em <= 30 dias.

Grava sentinela/relatorio.md + estado.json e sai com código 0
sempre (quem abre/fecha a issue de alerta é o workflow, uma
issue viva só — sem spam). Problema encontrado NÃO é chute:
cada linha carrega o número medido.
"""
import json
import subprocess
import sys
import urllib.request
import urllib.error
from datetime import datetime, date, timezone, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
JST = timezone(timedelta(hours=9))

# família -> (caminhos, silêncio máximo em dias)
FAMILIAS = {
    "caçada (hunt)": (["heartbeat.json"], 2),
    "banhos": (["diretorio/banhos.html", "banhos/estado.json"], 3),
    "diretório estações": (["diretorio/michi-no-eki.html"], 3),
    "braço de dados": (["dados/metricas.json"], 9),
    "carteiro JVGT": (["jvgt/indice-caixa.json"], 2),
    "coleta da cesta": (["precos-varejo.json", "indice-vida.json"], 9),
    "faxina": (["faxina/"], 5),
    # reparo agenda 30 em 30 min; >2h sem sinal = silêncio nomeado
    # (2026-12-16: ficou ~12h mudo e ninguém avisou)
    "reparo": (["reparo/estado.json"], 2 / 24),
}

PAGINAS = [
    ("casa", "https://wrongandugly.github.io/Karutaro/casa/",
     "AGAINDEX"),
    ("diretório estações",
     "https://wrongandugly.github.io/Karutaro/diretorio/michi-no-eki.html",
     "Michi-no-eki"),
    ("diretório banhos",
     "https://wrongandugly.github.io/Karutaro/diretorio/banhos.html",
     "ficha"),
    ("empresa", "https://wrongandugly.github.io/Karutaro/empresa/",
     "Againdex"),
    ("karutaro", "https://wrongandugly.github.io/Karutaro/",
     "Karutaro"),
]

# validades conhecidas (renovar = gesto do Fabricio; aqui só avisa)
VALIDADES = [
    ("PAT GitHub do Jarbas", date(2027, 2, 19)),
    ("token Supabase do Jarbas", date(2027, 2, 28)),
]


def ultimo_commit_dias(caminhos, raiz=RAIZ, agora=None):
    """Dias desde o último commit que tocou os caminhos (None =
    nunca / sem git)."""
    try:
        r = subprocess.run(
            ["git", "log", "-1", "--format=%ct", "--"] + caminhos,
            cwd=raiz, capture_output=True, text=True, timeout=60)
        ts = r.stdout.strip()
        if not ts:
            return None
        agora = agora or datetime.now(timezone.utc)
        return (agora.timestamp() - int(ts)) / 86400
    except Exception:
        return None


def checar_silencio(agora=None, raiz=RAIZ):
    problemas, linhas = [], []
    for familia, (caminhos, limite) in FAMILIAS.items():
        dias = ultimo_commit_dias(caminhos, raiz, agora)
        if dias is None:
            problemas.append(f"{familia}: nenhum commit encontrado "
                             f"em {caminhos}")
            linhas.append(f"- 🔴 {familia}: sem commit")
        elif dias > limite:
            problemas.append(
                f"{familia}: muda há {dias:.1f} dias "
                f"(limite {limite})")
            linhas.append(f"- 🔴 {familia}: {dias:.1f} dias de "
                          f"silêncio (limite {limite})")
        else:
            linhas.append(f"- 🟢 {familia}: último sinal há "
                          f"{dias:.1f} dias")
    return problemas, linhas


def checar_paginas(buscador=None):
    problemas, linhas = [], []
    for nome, url, marcador in PAGINAS:
        try:
            if buscador:
                status, corpo = buscador(url)
            else:
                req = urllib.request.Request(
                    url, headers={"User-Agent": "againdex-sentinela"})
                with urllib.request.urlopen(req, timeout=30) as r:
                    status, corpo = r.status, r.read().decode(
                        "utf-8", "ignore")
        except Exception as e:
            problemas.append(f"página {nome}: não respondeu ({e})")
            linhas.append(f"- 🔴 {nome}: sem resposta")
            continue
        if status != 200 or marcador not in corpo:
            problemas.append(
                f"página {nome}: HTTP {status}, marcador "
                f"{marcador!r} {'presente' if marcador in corpo else 'AUSENTE'}")
            linhas.append(f"- 🔴 {nome}: HTTP {status}")
        else:
            linhas.append(f"- 🟢 {nome}: 200 com marcador")
    return problemas, linhas


def checar_validades(hoje=None):
    hoje = hoje or datetime.now(JST).date()
    problemas, linhas = [], []
    for nome, vence in VALIDADES:
        faltam = (vence - hoje).days
        if faltam < 0:
            problemas.append(f"{nome}: VENCEU em {vence} "
                             f"({-faltam} dias atrás)")
            linhas.append(f"- 🔴 {nome}: venceu em {vence}")
        elif faltam <= 30:
            problemas.append(f"{nome}: vence em {vence} "
                             f"({faltam} dias) — renovar")
            linhas.append(f"- 🟡 {nome}: vence em {vence} "
                             f"({faltam} dias)")
        else:
            linhas.append(f"- 🟢 {nome}: vence em {vence} "
                          f"({faltam} dias)")
    return problemas, linhas


def main():
    agora = datetime.now(JST)
    secoes = []
    todos = []
    for titulo, fn in (("Famílias (silêncio)", checar_silencio),
                       ("Fachada (páginas no ar)", checar_paginas),
                       ("Validades", checar_validades)):
        problemas, linhas = fn()
        todos += problemas
        secoes.append(f"## {titulo}\n" + "\n".join(linhas))
    cab = (f"# Sentinela — {agora:%Y-%m-%d %H:%M} JST\n\n"
           + (f"**{len(todos)} problema(s).**\n\n" if todos
              else "**Tudo verde.**\n\n"))
    relatorio = cab + "\n\n".join(secoes) + "\n"
    destino = RAIZ / "sentinela"
    destino.mkdir(exist_ok=True)
    (destino / "relatorio.md").write_text(relatorio, encoding="utf-8")
    (destino / "estado.json").write_text(json.dumps({
        "em": agora.isoformat(), "problemas": todos,
        "verde": not todos}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    print(relatorio)
    return 0


if __name__ == "__main__":
    sys.exit(main())
