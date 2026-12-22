#!/usr/bin/env python3
"""Cofre do braço de dados — o gabarito NÃO mora no repo público.

Auditoria 2026-12-11: benchmark com respostas, dataset inteiro e
pares de treino estavam no repo público enquanto a página empresa
dizia "answer key locked". Correção: esses arquivos vivem no
bucket PRIVADO `dados-cofre` do Supabase Againdex (sem policy
anon, padrão JVGT). O pipeline continua gerando no runner; este
robô sobe os sensíveis pro cofre e o workflow apaga as cópias
locais antes do commit. Público fica só o que é vitrine: métricas,
resumos agregados e a amostra-50 (queimada, declarada).

Uso:
  python3 -m dados.cofre --subir          # sobe todos os sensíveis
  python3 -m dados.cofre --baixar <path>  # baixa um (ex.: benchmark
                                          # pra corrida de avaliação)

Organização do cofre (2026-12-11, ordem do Fabricio): dentro do
bucket os arquivos moram por categoria — provas-texto/, banco/,
retratos-banco/, treino/, documentos/, gabaritos/ — com índice em
INDICE.md na raiz do bucket. O caminho LOCAL no repo não muda:
MAPA_COFRE traduz local -> cofre na subida e na descida, então
workflow nenhum precisou mudar.

A chave é a SUPABASE_AGAINDEX_SECRET que a frota já usa. Sem ela,
--subir FALHA (exit 1): melhor a corrida quebrar do que o gabarito
voltar pro público em silêncio.
"""
import argparse
import fnmatch
import glob
import os
import sys
import urllib.request
import urllib.error
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SB_URL = "https://epfntdlcewejocymrmxh.supabase.co"
BUCKET = "dados-cofre"
SECRET = os.environ.get("SUPABASE_AGAINDEX_SECRET") or ""

# Arquivos que NUNCA vão pro repo público (também no .gitignore).
SENSIVEIS = [
    "dados/benchmark-v1.jsonl",
    "dados/benchmark-v2.jsonl",
    "dados/dataset-v1.jsonl",
    "dados/genealogia.json",
    "dados/grafo.json",
    "dados/memoria/retratos/*.json",
    "treino/pares-v1.jsonl",
    "treino/contraste-temporal-v1.jsonl",
    "treino/genealogia-treino.json",
    "gabarito.json",
    # Exposição D+A (2026-12-14, ordem do Fabricio): estratégia,
    # manual interno e auditorias saem do repo público pro cofre.
    "biblioteca/pesquisas/*.md",
    "MANUAL.md",
    "dados/JULGAMENTO-AUDITORIA.md",
    "dados/AUDITORIA-QUALIDADE.md",
]

# Caminho local (repo) -> caminho no cofre (bucket), por categoria.
# Retrato é glob: só a pasta muda, o nome datado fica.
MAPA_COFRE = {
    "dados/benchmark-v1.jsonl": "provas-texto/benchmark-v1-queimada.jsonl",
    "dados/benchmark-v2.jsonl": "provas-texto/benchmark-v2.jsonl",
    "dados/dataset-v1.jsonl": "banco/dataset-v1.jsonl",
    "dados/genealogia.json": "banco/genealogia.json",
    "dados/grafo.json": "banco/grafo.json",
    "treino/pares-v1.jsonl": "treino/pares-v1.jsonl",
    "treino/contraste-temporal-v1.jsonl":
        "treino/contraste-temporal-v1.jsonl",
    "treino/genealogia-treino.json": "treino/genealogia-treino.json",
    "gabarito.json": "gabaritos/gabarito-estacoes-selftest.json",
    "MANUAL.md": "interno/MANUAL.md",
    "dados/JULGAMENTO-AUDITORIA.md":
        "interno/JULGAMENTO-AUDITORIA.md",
    "dados/AUDITORIA-QUALIDADE.md":
        "interno/AUDITORIA-QUALIDADE.md",
}
PREFIXO_RETRATOS_LOCAL = "dados/memoria/retratos/"
PREFIXO_RETRATOS_COFRE = "retratos-banco/"
PREFIXO_PESQUISAS_LOCAL = "biblioteca/pesquisas/"
PREFIXO_PESQUISAS_COFRE = "interno/pesquisas/"


def caminho_cofre(rel):
    """Traduz caminho local sensível pro caminho organizado no cofre."""
    if rel in MAPA_COFRE:
        return MAPA_COFRE[rel]
    if rel.startswith(PREFIXO_RETRATOS_LOCAL):
        return PREFIXO_RETRATOS_COFRE + rel[len(PREFIXO_RETRATOS_LOCAL):]
    if rel.startswith(PREFIXO_PESQUISAS_LOCAL):
        return PREFIXO_PESQUISAS_COFRE + rel[len(PREFIXO_PESQUISAS_LOCAL):]
    return rel


def log(msg):
    print(f"cofre: {msg}", flush=True)


def _req(method, path, data=None, content_type="application/octet-stream"):
    req = urllib.request.Request(SB_URL + path, method=method, data=data)
    req.add_header("apikey", SECRET)
    req.add_header("Authorization", "Bearer " + SECRET)
    if data is not None:
        req.add_header("Content-Type", content_type)
        req.add_header("x-upsert", "true")
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.status, r.read()


def arquivos_sensiveis(raiz=RAIZ):
    """Expande a lista (com glob) pros arquivos que existem."""
    achados = []
    for padrao in SENSIVEIS:
        for caminho in sorted(glob.glob(str(raiz / padrao))):
            achados.append(Path(caminho).relative_to(raiz).as_posix())
    return achados


def subir(raiz=RAIZ):
    arquivos = arquivos_sensiveis(raiz)
    if not arquivos:
        # Idempotente (conserto 2026-12-16): obra unica ja cumprida,
        # segundo disparo acha nada a subir = trabalho feito, verde.
        # Vermelho aqui era resíduo sem baixa formal.
        log("nenhum arquivo sensível encontrado — nada a subir "
            "(ja esta no cofre; idempotente)")
        return 0
    if not SECRET:
        log("SUPABASE_AGAINDEX_SECRET ausente — NÃO subo e NÃO deixo "
            "publicar: corrida abortada de propósito")
        return 1
    for rel in arquivos:
        dados = (raiz / rel).read_bytes()
        try:
            status, _ = _req(
                "POST",
                f"/storage/v1/object/{BUCKET}/{caminho_cofre(rel)}",
                data=dados)
            # Conferencia (2026-12-23, auditoria das rotas de
            # subida): upsert cego nao pode apagar em silencio.
            # Se o cofre nao guarda o que subimos, outro turno
            # escreveu no meio — falha alto, nunca sobrescreve
            # de volta sem mescla (gabarito nao tem mescla).
            _, conferido = _req(
                "GET",
                f"/storage/v1/object/{BUCKET}/{caminho_cofre(rel)}")
        except urllib.error.HTTPError as e:
            log(f"FALHOU {rel}: HTTP {e.code}")
            return 1
        if conferido != dados:
            log(f"FALHOU {rel}: cofre nao guarda o que subimos "
                f"(outro turno escreveu no meio) — subida nao "
                f"confirmada, nada sobrescrito de volta")
            return 1
        log(f"subiu {rel} -> {caminho_cofre(rel)} "
            f"({len(dados)} bytes, HTTP {status})")
    log(f"{len(arquivos)} arquivos no cofre privado {BUCKET}")
    return 0


def _rel_sensivel(rel):
    """So arquivo da lista SENSIVEIS pode baixar/escrever local:
    sem .., sem absoluto, sem caminho inventado via input."""
    rel = str(rel or "")
    if not rel or rel.startswith("/") or ".." in Path(rel).parts:
        return False
    return any(fnmatch.fnmatch(rel, p) for p in SENSIVEIS)


def baixar(rel, raiz=RAIZ):
    if not _rel_sensivel(rel):
        log(f"baixar recusado: {rel!r} fora da lista de sensiveis")
        return 1
    if not SECRET:
        log("SUPABASE_AGAINDEX_SECRET ausente — não baixo")
        return 1
    try:
        status, dados = _req(
            "GET", f"/storage/v1/object/{BUCKET}/{caminho_cofre(rel)}")
    except urllib.error.HTTPError as e:
        log(f"FALHOU baixar {rel}: HTTP {e.code}")
        return 1
    destino = raiz / rel
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(dados)
    log(f"baixou {rel} ({len(dados)} bytes, HTTP {status})")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Cofre do braço de dados")
    ap.add_argument("--subir", action="store_true")
    ap.add_argument("--baixar", metavar="PATH")
    args = ap.parse_args()
    if args.subir:
        return subir()
    if args.baixar:
        return baixar(args.baixar)
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
