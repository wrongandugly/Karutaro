#!/usr/bin/env python3
"""Rigor estatístico do exame, em linguagem simples.

Duas peças, sem dependência externa:

1. faixa_provavel(k, n) — intervalo de Wilson (95%) de uma taxa.
   Em palavras de leigo: "0% (faixa provável 0–8,8%, 0 de 40)".
   Poucas perguntas = faixa larga; muitas = faixa estreita.
   É a dúvida escrita do lado do número, nunca escondida.

2. media_repeticoes(resumos) — a prova roda 2–3 vezes (temperatura
   zero, mesma leva); o número publicado é a MÉDIA das repetições,
   com a variação entre rodadas declarada (menor–maior). A faixa de
   Wilson da média usa as respostas somadas das repetições; como as
   perguntas se repetem, ela mede precisão da taxa, não perguntas
   novas — o relatório diz isso com todas as letras.
"""
import math

Z95 = 1.959963984540054


def faixa_provavel(k, n, z=Z95):
    """Wilson 95%: devolve [baixo, alto] em %, 1 casa. None sem n."""
    if not n or n <= 0 or k is None:
        return None
    k = max(0, min(k, n))
    p = k / n
    den = 1 + z * z / n
    centro = (p + z * z / (2 * n)) / den
    margem = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [round(100 * max(0.0, centro - margem), 1),
            round(100 * min(1.0, centro + margem), 1)]


def faixa_texto(k, n, idioma="en"):
    """'likely range 0.0–8.8% (0 of 40)' / 'faixa provável ...'."""
    f = faixa_provavel(k, n)
    if f is None:
        return ""
    if idioma == "pt":
        return (f"faixa provável {f[0]:.1f}–{f[1]:.1f}% "
                f"({k} de {n})").replace(".", ",")
    return f"likely range {f[0]:.1f}–{f[1]:.1f}% ({k} of {n})"


def _media(valores):
    vals = [v for v in valores if v is not None]
    if not vals:
        return None, None
    return round(sum(vals) / len(vals), 1), [min(vals), max(vals)]


def media_repeticoes(resumos_por_repeticao):
    """[{condicao: metricas}, ...] -> {condicao: metricas_media}.

    Contagens somadas (denominador honesto), taxas = média das
    repetições, variacao_* = [menor, maior] entre rodadas,
    faixa Wilson sobre o total somado. Uma repetição só devolve
    ela mesma com faixa — formato único pro relatório."""
    reps = [r for r in resumos_por_repeticao if r]
    if not reps:
        return {}
    condicoes = []
    for r in reps:
        for c in r:
            if c not in condicoes:
                condicoes.append(c)
    saida = {}
    for cond in condicoes:
        ms = [r[cond] for r in reps if cond in r]
        soma = lambda campo: sum(m.get(campo, 0) or 0 for m in ms)  # noqa: E731
        total = soma("perguntas_validas")
        acertos = soma("acertos")
        aluc = soma("alucinacoes")
        arm = soma("armadilhas_total")
        media_acerto, var_acerto = _media(
            [m.get("acerto_geral_pct") for m in ms])
        media_aluc, var_aluc = _media(
            [m.get("taxa_alucinacao_pct") for m in ms])
        por_cat = {}
        cats = []
        for m in ms:
            for c in (m.get("por_categoria") or {}):
                if c not in cats:
                    cats.append(c)
        for cat in cats:
            ds = [(m.get("por_categoria") or {}).get(cat)
                  for m in ms]
            ds = [d for d in ds if d]
            t = sum(d.get("total", 0) for d in ds)
            a = sum(d.get("acertos", 0) for d in ds)
            media_cat, var_cat = _media([d.get("acerto_pct")
                                         for d in ds])
            por_cat[cat] = {
                "total": t, "acertos": a, "acerto_pct": media_cat,
                "variacao_pct": var_cat,
                "faixa_provavel_pct": faixa_provavel(a, t),
            }
        saida[cond] = {
            "repeticoes": len(ms),
            "perguntas_validas": total,
            "acertos": acertos, "erros": soma("erros"),
            "alucinacoes": aluc, "armadilhas_total": arm,
            "ilegiveis": soma("ilegiveis"),
            "nao_sei_indevidos": soma("nao_sei_indevidos"),
            "acertos_nao_sei": soma("acertos_nao_sei"),
            "falhas_chamada": soma("falhas_chamada"),
            "sem_gabarito": soma("sem_gabarito"),
            "acerto_geral_pct": media_acerto,
            "variacao_acerto_pct": var_acerto,
            "acerto_faixa_provavel_pct": faixa_provavel(acertos, total),
            "taxa_alucinacao_pct": media_aluc,
            "variacao_alucinacao_pct": var_aluc,
            "alucinacao_faixa_provavel_pct": faixa_provavel(aluc, arm),
            "taxa_ilegiveis_pct": (round(100.0 * soma("ilegiveis") / total, 1)
                                   if total else None),
            "por_categoria": por_cat,
        }
    return saida
