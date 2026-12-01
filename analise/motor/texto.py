#!/usr/bin/env python3
"""Montagem do texto da ANÁLISE.

Frases-molde alimentadas SOMENTE por campos verificados (ficha
guardada + fatos da OTA). Se o fato não existe, a frase não
nasce — nada de experiência inventada, nada de adjetivo sem
lastro. Cada parágrafo devolvido é uma lista de frases completas.
"""


def _yen(v):
    return f"{v:,}円"


def montar(lugar, ficha, fatos, scores, banda):
    f = ficha or {}
    j = fatos.get("jalan") or {}
    r = fatos.get("rakuten") or {}
    b = j.get("banhos") or {}
    nome = lugar["nome_curto"]
    tipo_jp = {"ryokan": "旅館", "day_use": "日帰り温泉施設",
               "onsen_hotel": "温泉ホテル", "hotel": "ホテル"}.get(
                   lugar.get("tipo"), "宿泊施設")
    paras = []

    # P1 — identidade (fatos estruturais)
    frases = [f"{nome}は、{lugar.get('area', '')}の{tipo_jp}。"]
    if j.get("quartos"):
        frases.append(f"全{j['quartos']}室。")
    if b.get("tennen") and b.get("kakenagashi"):
        frases.append("湯は天然温泉の掛け流し。")
    elif b.get("tennen"):
        frases.append("天然温泉の湯を持つ。")
    if fatos.get("cultural"):
        frases.append("大浴場は国の登録有形文化財に指定されている。")
    if j.get("estacao"):
        frases.append(f"最寄りの{j['estacao']['nome']}からは徒歩"
                      f"{j['estacao']['minutos']}分。")
    if f.get("note_curta"):
        frases.append(f["note_curta"])
    paras.append("".join(frases))

    # P2 — os números agregados
    frases = []
    for rotulo, dados in (("じゃらん", j), ("楽天トラベル", r)):
        if dados.get("avaliacao") and dados.get("avaliacoes_n"):
            frases.append(f"{rotulo}の集計値は{dados['avaliacao']}"
                          f"（{dados['avaliacoes_n']:,}件）。")
    cats = j.get("categorias") or {}
    if cats:
        melhor = max(cats, key=cats.get)
        frases.append(f"じゃらんの部門別では「{melhor}」が{ cats[melhor]}で最も高い。")
    if frases:
        paras.append("".join(frases))

    # P3 — preço, com franqueza
    preco = fatos.get("preco_min_pessoa")
    custo = next((s for s in scores if s["nome"] == "コストパフォーマンス"), {})
    if preco and banda and banda.get("mediana") and custo.get("r"):
        paras.append(
            f"料金は、1名あたり最安{ _yen(preco) }〜（取得日時点）。"
            f"同じエリアの売れ筋上位{banda['n']}軒の最安の中央値"
            f"（{_yen(int(banda['mediana']))}）と比べると約{custo['r']}倍で、"
            "位置づけは価格比のとおり。安さで選ぶ場所かどうかは、"
            "この数字がそのまま答えになる。")
    elif preco:
        paras.append(f"料金の目安は1名あたり最安{_yen(preco)}〜（取得日時点）。")
    elif f.get("price"):
        paras.append(f"料金は確認済みフィールドによると「{f['price']}」"
                     "（確認日はficha参照）。")

    # P4 — pontos de atenção (só fatos)
    frases = []
    if fatos.get("higaeri") is False:
        frases.append("日帰り入浴は行っていない（宿泊者のみ）。")
    elif fatos.get("higaeri") is True and lugar.get("tipo") != "day_use":
        frases.append("日帰り入浴も受け入れている。")
    tat = (f.get("tattoo") or "")
    if f.get("tattoo_banda") == "proibido":
        frases.append("タトゥーは公式に不可と明記されている。")
    elif f.get("tattoo_banda") == "adesivo":
        frases.append("タトゥーはカバーシール等の条件付きで可（公式明記）。")
    elif f.get("tattoo_banda") == "so_kashikiri":
        frases.append("浴場は貸切形式のため、タトゥーの可否は貸切の"
                      "枠組みの中で扱われる。")
    elif tat:
        frases.append(f"タトゥーについては「{tat}」（ficha確認済み）。")
    est = j.get("estacionamento") or {}
    if est.get("tem"):
        frases.append("駐車場は" + ("無料。" if est.get("gratis") else "有り。"))
    elif est.get("tem") is False:
        frases.append("駐車場はない。")
    if j.get("checkout"):
        frases.append(f"チェックアウトは{j['checkout']}。")
    if frases:
        paras.append("".join(frases))
    return paras
