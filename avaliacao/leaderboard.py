#!/usr/bin/env python3
"""Leaderboard do Japan Ground Truth — regenera LEADERBOARD.md a
partir de TODOS os relatórios em avaliacao/resultados/.

Histórico preservado por desenho: uma linha por (corrida,
modelo); corrida nova ACRESCENTA linhas, nunca apaga as
antigas. Arquivo interno — publicar é decisão separada do
Fabricio.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import estatistica  # noqa: E402


def _pct(v):
    return "—" if v is None else f"{v:.1f}%"


def _cat(mets, cat):
    if not mets:
        return "—"
    c = mets.get("por_categoria", {}).get(cat)
    if not c:
        return "—"
    faixa = estatistica.faixa_texto(c["acertos"], c["total"], "pt")
    return f"{_pct(c['acerto_pct'])} ({faixa})"


def _taxa_faixa(pct, k, n):
    faixa = estatistica.faixa_texto(k, n, "pt")
    return f"{_pct(pct)} ({faixa})" if faixa else _pct(pct)


def carrega_relatorios(pasta):
    rels = []
    for f in sorted(Path(pasta).glob("*.json")):
        try:
            rel = json.loads(f.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            continue
        if rel.get("tipo") == "corrida":
            rels.append(rel)
    rels.sort(key=lambda r: r["run_id"], reverse=True)
    return rels


def render(rels):
    linhas = [
        "# LEADERBOARD — Japan Ground Truth (INTERNO)",
        "",
        "Gerado por `avaliacao/leaderboard.py` a partir de "
        "`avaliacao/resultados/`.",
        "**Não publicar sem decisão do Fabricio.**",
        "Histórico completo: uma linha por corrida e modelo — "
        "corrida nova acrescenta, nunca apaga.",
        "Toda taxa carrega a faixa provável (Wilson 95%): poucas "
        "perguntas, faixa larga — amostra pequena não posa de "
        "grande. Prova de cliente roda 3 vezes e publica a média, "
        "com a variação entre rodadas no relatório.",
        "",
        "| Data (JST) | Modelo | Estado | Acerto geral | "
        "politica_local | preco_datado | fato_estacao | "
        "nao_diz (acerto) | Alucinação | Ilegíveis | Não-sei certos |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for rel in rels:
        data = (rel.get("inicio") or "")[:10]
        for mid, m in rel.get("modelos", {}).items():
            mets = m.get("metricas")
            if not mets:
                continue
            arm = (mets.get("armadilhas_total")
                   or (mets.get("por_categoria") or {})
                   .get("nao_diz", {}).get("total"))
            linhas.append(
                f"| {data} | {mid} | {m['estado']} | "
                f"{_taxa_faixa(mets['acerto_geral_pct'], mets.get('acertos'), mets.get('perguntas_validas'))} | "
                f"{_cat(mets, 'politica_local')} | "
                f"{_cat(mets, 'preco_datado')} | "
                f"{_cat(mets, 'fato_estacao')} | "
                f"{_cat(mets, 'nao_diz')} | "
                f"{_taxa_faixa(mets['taxa_alucinacao_pct'], mets.get('alucinacoes'), arm)} | "
                f"{_pct(mets['taxa_ilegiveis_pct'])} | "
                f"{mets['acertos_nao_sei']} |")
    if rels:
        ult = rels[0]
        linhas += ["", f"## Não rodaram na última corrida "
                       f"({ult['run_id']})", ""]
        if ult.get("nao_rodaram"):
            for n in ult["nao_rodaram"]:
                linhas.append(f"- `{n['modelo']}` — {n['motivo']}")
        else:
            linhas.append("- (todos os provedores rodaram)")
    ab_rel = (Path(__file__).resolve().parent / "ab"
              / "RELATORIO.md")
    if ab_rel.exists():
        linhas += ["",
                   "## Experimento A/B — contexto Places × Againdex",
                   "",
                   "- Placares e veredito em "
                   "`avaliacao/ab/RELATORIO.md` (condição "
                   "falseável nº 2 do estudo de mercado)."]
    linhas.append("")
    return "\n".join(linhas)


def regenera(pasta_resultados, destino):
    rels = carrega_relatorios(pasta_resultados)
    Path(destino).write_text(render(rels), encoding="utf-8")
    return destino


def main():
    pasta = Path(sys.argv[1] if len(sys.argv) > 1
                 else "avaliacao/resultados")
    destino = Path(sys.argv[2] if len(sys.argv) > 2
                   else "avaliacao/LEADERBOARD.md")
    regenera(pasta, destino)
    print(f"leaderboard regenerado: {destino}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

