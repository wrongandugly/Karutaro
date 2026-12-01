#!/usr/bin/env python3
"""Adaptador Rakuten Travel (OTA secundária).

Lê o HTML da página da hospedagem e das páginas de área.
Extrai SOMENTE: nota média + nº de avaliações (agregados, do
cabeçalho oficial da página), respostas do FAQ publicado pela
própria hospedagem (JSON-LD da página) e, das páginas de área, o
sinal de preço mínimo por hospedagem. NUNCA copia texto de
avaliação individual nem fotos.

Padrões conferidos contra páginas reais em 2026-12-02
(Yorozuya HOTEL/52848; área de Kakuma Onsen OK01641).
"""

import json
import re


def _limpa(s):
    s = re.sub(r"<br\s*/?>", " ", s or "")
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\s+", " ", s).strip()


def parse_propriedade(html):
    out = {"fonte": "rakuten"}
    m = re.search(r"<title>([^<]+)</title>", html)
    if m:
        nome = re.sub(r"〖.*$", "", m.group(1))
        nome = re.sub(r"\s*宿泊予約【楽天トラベル】\s*$", "", nome)
        out["nome"] = nome.strip()
    m = re.search(r"hotelinfoheader\.score\s*=\s*([0-9.]+)", html)
    out["avaliacao"] = float(m.group(1)) if m else None
    m = re.search(r"hotelinfoheader\.total\s*=\s*\"([0-9,]+)\"", html)
    out["avaliacoes_n"] = int(m.group(1).replace(",", "")) if m else None
    # FAQ publicado pela hospedagem (JSON-LD) — fato, não review
    faq = {}
    for bloco in re.findall(r'<script type="application/ld\+json">(.*?)</script>',
                            html, re.S):
        try:
            data = json.loads(bloco)
        except Exception:
            continue
        for ent in data.get("mainEntity", []) or []:
            nome = ent.get("name")
            resp = (ent.get("acceptedAnswer") or {}).get("text")
            if nome and resp:
                faq[nome] = _limpa(resp)
    out["faq"] = faq
    # dia de uso (day-use) declarado no FAQ, quando houver
    out["higaeri"] = None
    for p, r in faq.items():
        if "日帰り" in p:
            out["higaeri"] = ("実施しておりません" not in r
                              and "行っておりません" not in r
                              and "できません" not in r)
    return out


def parse_area(html):
    """Página de área do Rakuten -> {rakuten_id: {nome, avaliacao,
    avaliacoes_n, preco_min, preco_min_taxa_incl}}."""
    # nomes: o mapa JS da própria página (hotel_no -> hotel_name)
    nomes = {}
    for m in re.finditer(r'"hotel_no":"(\d+)","hotel_name":"([^"]+)"', html):
        nomes[m.group(1)] = m.group(2).replace("　", " ").strip()
    itens = {}
    for bloco in re.split(r"HOTEL/", html)[1:]:
        m = re.match(r"(\d+)", bloco)
        if not m:
            continue
        rid = m.group(1)
        if rid in itens:
            continue
        seg = re.sub(r"<[^>]+>", "\n", bloco[:5000])
        item = {"rakuten_id": rid, "nome": nomes.get(rid)}
        m = re.search(r"お客さまの声（([0-9,]+)件）", seg)
        item["avaliacoes_n"] = int(m.group(1).replace(",", "")) if m else None
        m = re.search(r"総合\s*\n\s*([0-9]\.[0-9]{1,2})", seg)
        item["avaliacao"] = float(m.group(1)) if m else None
        m = re.search(r"\[最安料金\]\s*\n?\s*([0-9,]+)\s*\n?\s*円～\s*\n?\s*"
                      r"（消費税込([0-9,]+)円～）", seg)
        if m:
            item["preco_min"] = int(m.group(1).replace(",", ""))
            item["preco_min_taxa_incl"] = int(m.group(2).replace(",", ""))
        else:
            item["preco_min"] = None
            item["preco_min_taxa_incl"] = None
        if item["avaliacoes_n"] is not None or item["preco_min"] is not None:
            itens[rid] = item
    return itens
