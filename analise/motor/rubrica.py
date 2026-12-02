#!/usr/bin/env python3
"""Rubricas da ANÁLISE — as MESMAS regras públicas da página-modelo
aprovada (Yorozuya), generalizadas por tipo de lugar.

Regras comuns (as da casa):
- item não verificável SAI da conta (nunca vira zero);
- menos da metade dos itens verificáveis -> o escore inteiro é
  NÃO DIZ (算定不可);
- NÃO há nota geral.

Cada escore devolve {nome, valor (float|None), regra (texto JA da
regra, publicado na página), itens: [{rotulo, estado}]} — a
página mostra a conta, não só o número.
"""

import statistics


def _checklist(nome, itens, regra_base):
    """itens: [(rotulo_ja, True|False|None)]."""
    ver = [i for i in itens if i[1] is not None]
    if len(ver) < (len(itens) + 1) // 2:
        return {"nome": nome, "valor": None,
                "regra": regra_base + f" 確認できた項目が{len(ver)}/{len(itens)}"
                        "と半分未満のため算定不可。",
                "itens": itens}
    acertos = sum(1 for _, v in ver if v)
    valor = round(acertos / len(ver) * 50) / 10
    return {"nome": nome, "valor": valor,
            "regra": regra_base + f" 確認できた{len(ver)}項目中{acertos}項目が該当。",
            "itens": itens}


def _banda_preco(r):
    if r is None:
        return None
    if r <= 0.9:
        return 5.0
    if r <= 1.1:
        return 4.0
    if r <= 1.4:
        return 3.0
    if r <= 1.7:
        return 2.0
    return 1.0


def _custo(preco, banda, ajustes):
    """ajustes: [(rotulo_ja, True|None)] — só True soma +0.5."""
    if not preco or not banda or not banda.get("mediana"):
        return {"nome": "コストパフォーマンス", "valor": None,
                "regra": "価格比の材料（当宿の最安かエリア中央値）が確認できず算定不可。",
                "itens": []}
    r = preco / banda["mediana"]
    base = _banda_preco(r)
    soma = sum(0.5 for _, ok in ajustes if ok)
    valor = min(5.0, base + soma)
    det = "・".join(f"{rot}（+0.5）" for rot, ok in ajustes if ok) or "補正なし"
    regra = (f"価格比 r＝最安{preco:,}円 ÷ エリア中央値{banda['mediana']:,.0f}円"
             f"＝{r:.2f} → 基本{base}。補正：{det}。")
    return {"nome": "コストパフォーマンス", "valor": valor, "regra": regra,
            "itens": [], "r": round(r, 2)}


TATTOO_BANDAS = {
    "sem_condicao": (5.0, "公式に無条件で可"),
    "adesivo": (3.5, "カバーシール等を条件に大浴場可（公式明記）"),
    "so_kashikiri": (2.5, "貸切風呂・客室風呂でのみ可（大浴場は不可）"),
    "proibido": (1.0, "公式に不可と明記"),
}


def _tattoo(ficha):
    banda = (ficha or {}).get("tattoo_banda")
    if banda in TATTOO_BANDAS:
        valor, rot = TATTOO_BANDAS[banda]
        return {"nome": "タトゥー対応", "valor": valor,
                "regra": f"区分表「{rot}」= {valor}。根拠は公式発信の確認済み"
                         "フィールド（ficha）。",
                "itens": []}
    return {"nome": "タトゥー対応", "valor": None,
            "regra": "公式に記載が確認できず算定不可。",
            "itens": []}


def _familia(ficha, fatos):
    """Checklist de família: ficha guardada + FAQ/dados da OTA."""
    f = ficha or {}
    kids = (f.get("kids") or "")
    faq_txt = " ".join((fatos.get("rakuten") or {}).get("faq", {}).values())
    itens = [
        ("子供料金が公式に明記されている",
         True if (kids and ("¥" in kids or "円" in kids or "料金" in kids))
         else (True if "子供料金" in faq_txt else None)),
        ("年齢別の段階料金がある",
         True if (kids and ("小学生" in kids or "中学生" in kids
                            or "歳" in kids)) else None),
        ("0〜1歳が無料",
         True if (kids and ("0" in kids or "０" in kids) and "無料" in kids)
         else None),
        ("子供用浴衣などの用意がある",
         True if "子供用浴衣" in faq_txt or "子ども用浴衣" in faq_txt else None),
        ("離乳食まわりの補助（おかゆ・温め等）がある",
         True if ("おかゆ" in faq_txt or "温め" in faq_txt) else None),
        ("食事・布団なしの幼児が無料",
         True if (kids and "無料" in kids and ("食事" in kids or "布団" in kids))
         else None),
    ]
    return _checklist("家族対応", itens,
                      "ルール：6項目チェックリスト（該当数÷確認できた項目数×5.0）。")


def pontuar_hospedagem(ficha, fatos, banda):
    """Rubrica de hospedagem/banho (a da página-modelo)."""
    j = fatos.get("jalan") or {}
    b = j.get("banhos") or {}
    f = ficha or {}
    # 湯の実力
    tipos = b.get("tipos") or []
    itens_yu = [
        ("自家源泉・掛け流し",
         True if b.get("kakenagashi") else (True if f.get("kakenagashi") else None)),
        ("大浴場が国の登録有形文化財（または全国規模の選出）",
         True if fatos.get("cultural") else None),
        ("露天風呂がある", b.get("roten")),
        ("貸切風呂がある",
         b.get("kashikiri") if b.get("kashikiri") is not None
         else f.get("private_bath")),
        ("浴場が3種以上ある",
         (len(tipos) >= 3) if tipos else None),
        ("日帰り入浴を受け入れている",
         fatos.get("higaeri") if fatos.get("higaeri") is not None
         else (True if f.get("tipo") == "day_use" else None)),
    ]
    yu = _checklist("湯の実力", itens_yu,
                    "ルール：6項目チェックリスト（該当数÷確認できた項目数×5.0）。")
    tat = _tattoo(f)
    fam = _familia(f, fatos)
    preco = fatos.get("preco_min_pessoa")
    ajustes = [
        ("最安水準で2食付きが確認できる", True if j.get("plano_2shoku") else None),
        ("貸切風呂がある", itens_yu[3][1]),
        ("駐車場が無料",
         True if (j.get("estacionamento") or {}).get("gratis") else None),
    ]
    custo = _custo(preco, banda, ajustes)
    return [yu, tat, fam, custo]


def pontuar_hotel(fatos, banda, ficha=None):
    """Rubrica de hotel (escritor de hotéis): custo, localização,
    quarto & café, família; tatuagem SÓ entra se houver banho
    compartilhado com política publicada — senão o eixo não existe."""
    j = fatos.get("jalan") or {}
    scores = []
    preco = fatos.get("preco_min_pessoa")
    ajustes = [
        ("朝食付きプランが確認できる", True if fatos.get("cafe_incluso") else None),
        ("大浴場がある", True if fatos.get("tem_daiyokujo") else None),
        ("駐車場が無料",
         True if (j.get("estacionamento") or {}).get("gratis") else None),
    ]
    scores.append(_custo(preco, banda, ajustes))
    # 立地・アクセス
    est = j.get("estacao") or {}
    minutos = est.get("minutos")
    if minutos is None:
        loc = {"nome": "立地・アクセス", "valor": None,
               "regra": "最寄駅からの徒歩時間が公開情報で確認できず算定不可。",
               "itens": []}
    else:
        if minutos <= 3:
            v = 5.0
        elif minutos <= 5:
            v = 4.5
        elif minutos <= 10:
            v = 4.0
        elif minutos <= 15:
            v = 3.0
        elif minutos <= 20:
            v = 2.5
        else:
            v = 2.0
        loc = {"nome": "立地・アクセス", "valor": v,
               "regra": f"ルール：最寄駅（{est.get('nome', '')}）から徒歩{minutos}分"
                        f" → 区分表で{v}。",
               "itens": []}
    scores.append(loc)
    # 部屋・朝食： amenidades (núcleo) + notas por categoria
    # B22: a regra pública da casa é o portão da metade do
    # _checklist (≥ metade do núcleo verificável). Antes, sub1
    # OU sub2 sozinhos, sem mínimo, geravam nota — 1 amenidade
    # (só dryer) virava 5.0. Agora cada sub isolado só é aceito
    # se o seu núcleo passa no mesmo portão.
    amen = fatos.get("amenidades_canonicas") or {}
    nucleo = ["toothbrush", "bath_towel", "hand_towel", "yukata", "dryer",
              "shampoo", "rinse", "body_soap", "washlet", "duvet",
              "comb_brush", "razor"]
    ver = [k for k in nucleo if k in amen]
    sub1 = None
    if len(ver) >= (len(nucleo) + 1) // 2:
        sub1 = sum(1 for k in ver if amen[k]["tem"]) / len(ver) * 2.5
    cats = j.get("categorias") or {}
    cats_nucleo = ("部屋", "料理（朝食）")
    notas = [cats[c] for c in cats_nucleo if c in cats]
    sub2 = None
    if len(notas) >= (len(cats_nucleo) + 1) // 2 and notas:
        sub2 = (sum(notas) / len(notas) / 5 * 2.5)
    if sub1 is not None and sub2 is not None:
        v = round((sub1 + sub2) * 2) / 2
        regra = (f"ルール：アメニティ充足{sub1:.1f}/2.5（確認できた{len(ver)}項目）"
                 f"＋カテゴリ評価（部屋・朝食）{sub2:.1f}/2.5。")
    elif sub1 is not None:
        v = round(sub1 * 2 * 2) / 2
        regra = f"ルール：アメニティ充足のみで算定（確認できた{len(ver)}項目）→ {v}。"
    elif sub2 is not None:
        v = round(sub2 * 2 * 2) / 2
        regra = "ルール：カテゴリ評価（部屋・朝食）のみで算定。"
    else:
        v = None
        if ver or notas:
            regra = (f"確認できた材料が半分未満のため算定不可"
                     f"（アメニティ核{len(ver)}/{len(nucleo)}項目、"
                     f"カテゴリ{len(notas)}/{len(cats_nucleo)}項目）。")
        else:
            regra = "材料が確認できず算定不可。"
    scores.append({"nome": "部屋・朝食", "valor": v, "regra": regra, "itens": []})
    scores.append(_familia(ficha, fatos))
    # tatuagem: só com banho compartilhado + política publicada
    if ficha and ficha.get("tattoo_banda"):
        scores.append(_tattoo(ficha))
    return scores


def mediana_banda(itens_ranking, top=10):
    """Mediana dos preços mínimos das `top` hospedagens mais
    vendidas da área (o método da página-modelo)."""
    precos = [i["preco_min_pessoa"] for i in itens_ranking[:top]
              if i.get("preco_min_pessoa")]
    if len(precos) < 5:
        return None
    return {"mediana": statistics.median(precos), "n": len(precos),
            "precos": precos}

