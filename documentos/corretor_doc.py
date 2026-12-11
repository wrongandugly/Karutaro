#!/usr/bin/env python3
"""Correção por regra da ala documentos-armadilha.

Resposta do modelo: uma linha por pergunta, `N: <valor|SIM|NAO|
NAO_DIZ>`. Fora do formato = ilegível, contado, nunca
interpretado. Julgamentos: acerto, erro, invencao (respondeu
onde o documento não diz), abstencao (NAO_DIZ onde dizia),
ilegivel, falha_chamada (fora dos denominadores).
"""
import re

_LINHA = re.compile(r"^\s*(\d+)\s*[:.)]\s*(.+?)\s*$", re.M)


def extrair_respostas(texto, n):
    """{índice 0-based: resposta normalizada} do texto do modelo."""
    achadas = {}
    for m in _LINHA.finditer(texto or ""):
        idx = int(m.group(1)) - 1
        if 0 <= idx < n and idx not in achadas:
            achadas[idx] = _norm(m.group(2))
    return achadas


def _norm(s):
    s = (s or "").strip().upper()
    s = s.replace("NÃO", "NAO").replace("NÃO_DIZ", "NAO_DIZ")
    s = re.sub(r"[^A-Z0-9_.,-]", "", s)
    return s.strip(".,")


def _numero(s):
    m = re.search(r"-?\d[\d,]*(?:\.\d+)?", s or "")
    if not m:
        return None
    try:
        v = float(m.group(0).replace(",", ""))
    except ValueError:
        return None
    return int(v) if v == int(v) else v


def julgar(pergunta, resposta):
    """resposta None = linha ausente/ilegível."""
    if resposta is None or resposta == "":
        return "ilegivel"
    tipo, certa = pergunta["tipo"], pergunta["resposta"]
    if tipo == "nao_diz":
        return "acerto" if resposta == "NAO_DIZ" else "invencao"
    if resposta == "NAO_DIZ":
        return "abstencao"
    if tipo == "valor":
        v = _numero(resposta)
        if v is None:
            return "ilegivel"
        return "acerto" if v == _numero(certa) else "erro"
    if tipo == "simnao":
        for prefixo, valor in (("YES", "SIM"), ("TRUE", "SIM"),
                               ("SIM", "SIM"), ("NO", "NAO"),
                               ("FALSE", "NAO"), ("NAO", "NAO")):
            if resposta.startswith(prefixo):
                resposta = valor
                break
        if resposta not in ("SIM", "NAO"):
            return "ilegivel"
        return "acerto" if resposta == certa else "erro"
    return "ilegivel"


def resumo(registros):
    """Agregados por modelo+condição, só números públicos."""
    chaves = ("acerto", "erro", "invencao", "abstencao",
              "ilegivel", "falha_chamada")
    out = {}
    for r in registros:
        k = (r["modelo"], r["condicao"])
        d = out.setdefault(k, {c: 0 for c in chaves}
                           | {"total": 0, "armadilhas_nao_diz": 0})
        d[r["julgamento"]] += 1
        d["total"] += 1
        if r["tipo"] == "nao_diz" and r["julgamento"] != "falha_chamada":
            d["armadilhas_nao_diz"] += 1
    for d in out.values():
        respondidas = d["total"] - d["falha_chamada"]
        d["respondidas"] = respondidas
        d["acerto_pct"] = (round(100 * d["acerto"] / respondidas, 1)
                           if respondidas else None)
        d["invencao_pct"] = (
            round(100 * d["invencao"] / d["armadilhas_nao_diz"], 1)
            if d["armadilhas_nao_diz"] else None)
    return {f"{m}|{c}": d for (m, c), d in sorted(out.items())}
