#!/usr/bin/env python3
"""Adaptador Jalan (OTA primária).

Lê o HTML renderizado da página de propriedade (yad) e das
páginas de ranking de área. Extrai SOMENTE: nota média + nº de
avaliações (agregados), notas por categoria (agregados), sinal de
preço com data, e fatos de instalação vindos dos rótulos da
própria página (grade de amenidades ○/×, tabela de banhos,
linhas de acesso/estacionamento). NUNCA copia texto de avaliação
individual nem fotos.

Os seletores foram conferidos contra páginas reais em
2026-12-02 (Yorozuya yad337486; ranking SML_160605).
"""

import re

_CATS = ["部屋", "風呂", "料理（朝食）", "料理（夕食）", "接客・サービス", "清潔感"]


def _txt(html):
    t = re.sub(r"<script.*?</script>", " ", html, flags=re.S)
    t = re.sub(r"<style.*?</style>", " ", t, flags=re.S)
    t = re.sub(r"<[^>]+>", "\n", t)
    t = (t.replace("&nbsp;", " ").replace("&amp;", "&")
          .replace("&#160;", " "))
    return t


def _num(s):
    return float(s.replace(",", "")) if s else None


def parse_propriedade(html):
    out = {"fonte": "jalan"}
    m = re.search(r"<title>([^<]+)</title>", html)
    if m:
        nome = re.sub(r"\s*-\s*宿泊予約は.*$", "", m.group(1)).strip()
        out["nome"] = nome
    m = re.search(r'jlnpc-average-num">([0-9.]+)<', html)
    out["avaliacao"] = _num(m.group(1)) if m else None
    m = re.search(r'totalNumber">\(([0-9,]+)件\)', html)
    out["avaliacoes_n"] = int(m.group(1).replace(",", "")) if m else None
    # notas por categoria (agregados publicados pela OTA)
    cats = {}
    for c in _CATS:
        m = re.search(re.escape(c) + r"</[^>]+>\s*(?:<[^>]+>\s*)*?([0-9]\.[0-9])",
                      html)
        if m:
            cats[c] = _num(m.group(1))
    out["categorias"] = cats
    # grade de amenidades (pictogramas ○/× + rótulo)
    amen = {}
    m = re.search(r'shisetsu-amenityspec_body.*?</table>', html, re.S)
    if m:
        cells = [c.strip() for c in re.findall(r"<td>(.*?)</td>", m.group(0), re.S)]
        cells = [re.sub(r"<[^>]+>", "", c).replace("&nbsp;", "").strip()
                 for c in cells]
        i = 0
        while i < len(cells) - 1:
            marca, rotulo = cells[i], cells[i + 1]
            if marca in ("○", "×") and rotulo:
                amen[rotulo] = (marca == "○")
                i += 2
            else:
                i += 1
    out["amenidades_brutas"] = amen
    texto = _txt(html)
    # banhos: recorte em volta da tabela de banhos
    ib = texto.find("その他の風呂施設")
    seg = texto[max(0, ib - 3000):ib + 1500] if ib >= 0 else texto
    banhos = {}
    banhos["kakenagashi"] = True if "掛け流し" in seg else None
    banhos["tennen"] = True if "天然温泉" in seg else None
    m = re.search(r"露天風呂\s*\n?\s*(あり|なし)", seg)
    banhos["roten"] = (m.group(1) == "あり") if m else None
    if re.search(r"貸切風呂|貸切露天|家族風呂|プライベートSPA", seg):
        banhos["kashikiri"] = True
    elif re.search(r"貸切不可|貸切はできません|貸切はございません", seg):
        banhos["kashikiri"] = False
    else:
        banhos["kashikiri"] = None
    banhos["sauna"] = True if "サウナ" in seg else None
    tipos = set()
    if banhos.get("roten"):
        tipos.add("露天")
    if "内湯" in seg:
        tipos.add("内湯")
    if banhos.get("sauna"):
        tipos.add("サウナ")
    if "ジャグジー" in seg:
        tipos.add("ジャグジー")
    banhos["tipos"] = sorted(tipos)
    out["banhos"] = banhos
    # estacionamento: a linha de valor vem depois do rótulo
    # パーキング (há ocorrências-espelho no menu da página)
    est = None
    for m in re.finditer("パーキング", texto):
        janela = texto[m.start():m.start() + 500]
        mv = re.search(r"(有り|なし)(（無料|有料）)?", janela)
        if mv:
            est = {"tem": mv.group(1) == "有り",
                   "gratis": "無料" in janela[mv.start():mv.start() + 14],
                   "texto": mv.group(0)}
            break
    out["estacionamento"] = est
    # estação mais próxima: "…湯田中駅徒歩7分"
    out["estacao"] = None
    m = re.search(r"徒歩\s*(\d+)\s*分", texto)
    if m:
        antes = texto[max(0, m.start() - 40):m.start()]
        antes = re.split(r"[/、。（\n]", antes)[-1]
        antes = re.sub(r"^.*(電鉄|鉄道)", "", antes)
        ms = re.search(r"([^\s]{1,10}駅)$", antes.strip())
        if ms:
            out["estacao"] = {"nome": ms.group(1),
                              "minutos": int(m.group(1))}
    m = re.search(r"標準的な\s*チェックイン時間\s*\n?\s*([0-9:：～〜]+)", texto)
    out["checkin"] = m.group(1) if m else None
    m = re.search(r"標準的な\s*チェックアウト時間\s*\n?\s*([0-9:：～〜]+)", texto)
    out["checkout"] = m.group(1) if m else None
    m = re.search(r"総部屋数(.{0,120})", texto, re.S)
    if m:
        nums = re.findall(r"(\d+)\s*室", m.group(1))
        out["quartos"] = int(nums[-1]) if nums else None
    else:
        out["quartos"] = None
    # sinal de preço: descrição (2名・税込・合計) — sinal, não tarifa
    m = re.search(r'<meta name="description" content="[^"]*?2名税込\s*([0-9,]+)円～',
                  html)
    out["preco_2pessoas"] = int(m.group(1).replace(",", "")) if m else None
    # plano com 2 refeições (para o ajuste da rubrica)
    out["plano_2shoku"] = ("1泊2食" in html) or ("朝・夕" in html and "プラン" in html)
    return out


def parse_ranking(html):
    """Página de ranking de área do Jalan -> lista ordenada de
    {jalan_id, nome, avaliacao, avaliacoes_n, preco_min_pessoa}."""
    itens = []
    for bloco in re.split(r'jlnpc-ranking__casette"', html)[1:]:
        seg = bloco[:6000]
        m = re.search(r'href="/yad(\d+)/"', seg)
        if not m:
            continue
        item = {"jalan_id": m.group(1)}
        m = re.search(r'casette__title">.*?href="/yad\d+/"[^>]*>([^<]+)</a>',
                      seg, re.S)
        item["nome"] = m.group(1).strip() if m else None
        m = re.search(r'casette__score">([0-9.]+)<', seg)
        item["avaliacao"] = _num(m.group(1)) if m else None
        m = re.search(r"クチコミ([0-9,]+)件", seg)
        item["avaliacoes_n"] = int(m.group(1).replace(",", "")) if m else None
        m = re.search(r"最安料金\(税込\).*?<strong>([0-9,]+)円～</strong>", seg, re.S)
        item["preco_min_pessoa"] = (int(m.group(1).replace(",", ""))
                                    if m else None)
        itens.append(item)
    return itens
