#!/usr/bin/env python3
"""IMPACTO — a outra metade do robô de genealogia (peça 7).

Análise de impacto: dado um sinal de mudança numa página-
fonte, responde às 5 perguntas do Fabricio usando o índice
reverso do robô de genealogia (dados/genealogia.json):
  1. quais fatos foram extraídos daquela página?
  2. quais fichas usam esses fatos?
  3. quais datasets incluem essas informações?
  4. quais relatórios/métricas precisam ser reconstruídos?
  5. quais avaliações (perguntas do benchmark/amostra) podem
     ter sido afetadas?

Sinais de mudança — lidos dos arquivos, nunca inventados:
  - dados/validade.json: itens da fila de revisita com
    `pagina_alterada == true` (o robô de validade comparou a
    página viva com a assinatura guardada e ela mudou);
  - changes.json (o livro do vigia): flips de veredito
    gravados, cada um com url + data + diffs — o sinal traz a
    data do flip; o impacto é calculado sobre o estado ATUAL
    do índice;
  - URLs passadas por argumento: --url <url> (repetível).

Sem nenhum sinal na corrida, o relatório sai VAZIO com a
declaração disso — impacto não se fabrica.

Zero chamada de IA/olho: código determinístico puro.
Rodar: python3 -m dados.impacto [--url URL ...] (da raiz do
repo, depois de dados.genealogia).
"""

import argparse
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

JST = timezone(timedelta(hours=9))

# Artefatos derivados da cadeia do dataset: quando um fato
# muda, estes relatórios são reconstruídos pela corrida do
# braço (empacotador → gerador → validador → painel →
# validade → genealogia).
RECONSTRUIR = (
    "dados/dataset-v1.jsonl (empacotador)",
    "dados/benchmark-v1.jsonl e dados/amostra-50.jsonl "
    "(gerador)",
    "dados/painel-qualidade.json e dados/PAINEL.md (painel)",
    "dados/validade.json (robô de validade)",
    "dados/genealogia.json e dados/relatorio-impacto.json "
    "(genealogia)",
)

# fonte_arquivo das métricas do painel que derivam da cadeia
# do dataset (se movem quando qualquer fato da cadeia muda).
FONTES_DERIVADAS = {
    "dados/metricas.json", "dados/benchmark-resumo.json",
    "dados/dataset-v1.jsonl", "dados/amostra-50.jsonl",
    "dados/validade.json", "dados/genealogia.json",
}


def _ler_json(caminho):
    try:
        return json.loads(Path(caminho).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


# ---------- sinais ----------

def coletar_sinais(raiz, urls_argumento=()):
    """Devolve (sinais_por_url, contagens): sinais_por_url é
    dict url -> lista de {origem, em, detalhe}, só de campos
    gravados nos arquivos."""
    raiz = Path(raiz)
    sinais = {}

    def add(url, origem, em, detalhe):
        if url:
            sinais.setdefault(url, []).append(
                {"origem": origem, "em": em, "detalhe": detalhe})

    val = _ler_json(raiz / "dados" / "validade.json") or {}
    n_val = 0
    for item in val.get("fila_revisita") or []:
        if item.get("pagina_alterada") is True:
            add(item.get("url"), "validade",
                (val.get("gerado_em") or "")[:10] or None,
                "robô de validade detectou a página alterada "
                "(assinatura viva ≠ assinatura guardada)")
            n_val += 1

    vigia = _ler_json(raiz / "changes.json") or []
    n_vigia = 0
    for e in vigia:
        diffs = e.get("diffs") or []
        detalhe = "; ".join(
            f"{d.get('criterion')}: {d.get('from')} → "
            f"{d.get('to')}" for d in diffs) or "flip gravado"
        add(e.get("url"), "vigia",
            (e.get("at") or "")[:10] or None,
            f"flip de veredito gravado pelo vigia "
            f"({e.get('name')}): {detalhe}")
        n_vigia += 1

    for url in urls_argumento:
        add(url, "argumento", None,
            "URL passada por argumento na linha de comando")

    contagens = {
        "validade_paginas_alteradas": n_val,
        "vigia_flips": n_vigia,
        "urls_argumento": len(urls_argumento),
        "urls_distintas_com_sinal": len(sinais),
    }
    return sinais, contagens


# ---------- impacto ----------

def bloco_impacto(url, sinais_url, entrada, painel):
    """Monta o bloco de impacto de uma URL a partir da sua
    entrada no índice de genealogia (None se fora do índice)."""
    metricas = ((painel or {}).get("metricas") or {})
    if entrada is None:
        return {
            "url": url,
            "sinais": sinais_url,
            "no_indice": True,
            "fatos_da_pagina": [],
            "fichas_que_usam": [],
            "datasets_que_incluem": [],
            "relatorios_a_reconstruir": [],
            "metricas_do_painel_a_reconstruir": [],
            "avaliacoes_afetadas": {"benchmark": [],
                                     "amostra": []},
            "nota": "URL com sinal de mudança, mas fora do "
                    "índice de genealogia: nenhum fato do "
                    "dataset carrega esta url — nada a "
                    "reconstruir a partir dela neste retrato "
                    "do banco.",
        }
    mets = sorted(
        m["rotulo"] for m in metricas.values()
        if isinstance(m, dict) and m.get("rotulo")
        and m.get("fonte_arquivo") in FONTES_DERIVADAS)
    return {
        "url": url,
        "sinais": sinais_url,
        "fatos_da_pagina": entrada["fatos"],
        "fichas_que_usam": entrada["fichas"],
        "datasets_que_incluem": entrada["datasets"],
        "relatorios_a_reconstruir": (
            list(RECONSTRUIR) if entrada["fatos"] else []),
        "metricas_do_painel_a_reconstruir": (
            mets if entrada["fatos"] else []),
        "avaliacoes_afetadas": {
            "benchmark": entrada["perguntas_benchmark"],
            "amostra": entrada["perguntas_amostra"]},
    }


def montar(raiz, urls_argumento=()):
    """Monta o relatório de impacto do banco sob `raiz`."""
    raiz = Path(raiz)
    gen = _ler_json(raiz / "dados" / "genealogia.json")
    if gen is None:
        raise ValueError(
            "dados/genealogia.json não encontrado — rode "
            "dados.genealogia antes do impacto")
    painel = _ler_json(raiz / "dados" / "painel-qualidade.json")
    indice = gen.get("indice") or {}
    sinais, contagens = coletar_sinais(raiz, urls_argumento)
    impactos = [bloco_impacto(url, sinais[url],
                              indice.get(url), painel)
                for url in sorted(sinais)]
    return {
        "robo": "impacto",
        "gerado_em": datetime.now(JST).isoformat(
            timespec="seconds"),
        "regra": (
            "Impacto só a partir de sinal gravado (página "
            "detectada alterada pelo robô de validade, flip "
            "de veredito gravado pelo vigia ou URL passada "
            "por argumento) e de ligação por campo gravado "
            "do índice de genealogia. Sem sinal, o relatório "
            "sai vazio com a declaração — impacto não se "
            "fabrica."),
        "sinais": contagens,
        "total_urls_impactadas": len(impactos),
        "declaracao": (
            None if impactos else
            "Nenhum sinal de mudança nos arquivos nesta "
            "corrida (nenhuma página detectada alterada na "
            "fila do robô de validade, nenhum flip novo do "
            "vigia, nenhuma URL por argumento): relatório "
            "vazio por honestidade, não por falha."),
        "impactos": impactos,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Relatório de impacto da genealogia")
    ap.add_argument("--url", action="append", default=[],
                    help="URL-fonte para analisar (repetível)")
    args = ap.parse_args(argv)
    base = Path(__file__).resolve().parent
    raiz = base.parent
    try:
        rel = montar(raiz, urls_argumento=args.url)
    except (OSError, ValueError) as e:
        print(f"IMPACTO: entrada ilegível: {e}")
        return 1
    (base / "relatorio-impacto.json").write_text(
        json.dumps(rel, ensure_ascii=False, indent=1),
        encoding="utf-8")
    s = rel["sinais"]
    fatos = sum(len(b["fatos_da_pagina"])
                for b in rel["impactos"])
    perg = sum(len(b["avaliacoes_afetadas"]["benchmark"])
               + len(b["avaliacoes_afetadas"]["amostra"])
               for b in rel["impactos"])
    print(f"IMPACTO OK: {rel['total_urls_impactadas']} URL(s) "
          f"com sinal (validade {s['validade_paginas_alteradas']}"
          f" · vigia {s['vigia_flips']} · argumento "
          f"{s['urls_argumento']}) — {fatos} fato(s) e "
          f"{perg} pergunta(s) de avaliação no impacto — "
          "relatorio-impacto.json gravado.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
