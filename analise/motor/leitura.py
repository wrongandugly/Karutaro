#!/usr/bin/env python3
"""NOSSA LEITURA — a camada de ANÁLISE (leitura dos números).

Os escritores já publicavam ficha, agregados e notas por rubrica.
Esta camada adiciona o que faltava: CONCLUSÕES — julgamento
computado deterministicamente A PARTIR dos números que já estão
na página, nunca impressão sem lastro.

Regras duras (as da casa, aplicadas à leitura):
- cada conclusão aponta para um número ou fato verificado da
  própria página (posição, preço, campo da ficha);
- palavra de impressão sem dado ("aconchegante", "delicioso")
  não existe aqui — conclusão é conta, não sensação;
- posição no campo só sai quando o conjunto de comparação
  EXISTE nos dados gravados (outros lugares do mesmo escritor,
  a banda de preços da área, os outros veículos gravados);
  sem conjunto, sem frase — nunca se inventa um campo;
- norma de atenção (ex.: check-out padrão da área) só é
  calculada de dados gravados, com pelo menos 3 observações;
- se os dados sustentam menos de 2 conclusões, o bloco NÃO
  nasce e a página fica como estava.

O bloco é rotulado na página como a leitura da casa sobre os
números: "NOSSA LEITURA — 当サイトの読み".
"""

import html as _h
import re
from collections import Counter

TITULO_BLOCO = "NOSSA LEITURA — 当サイトの読み"
INTRO_BLOCO = ("このブロックの結論はすべて、このページに載せた数字と"
               "出典確認済みの事実だけから、公開ルールで導いた"
               "AGAINDEXの読みです。泊まった・乗った感想ではありません。")


def _e(s):
    return _h.escape(str(s if s is not None else ""), quote=True)


def _minutos(txt):
    """'～10:00' / '15:00～' -> minutos desde 0:00 (ou None)."""
    if not txt:
        return None
    m = re.search(r"(\d{1,2}):(\d{2})", str(txt))
    if not m:
        return None
    return int(m.group(1)) * 60 + int(m.group(2))


def _nota_principal(ota):
    """(avaliacao, fonte_rotulo, n) da fonte com MAIS avaliações
    — a média mais sustentada é a que entra na comparação."""
    melhor = (None, None, 0)
    for rotulo, dados in (("じゃらん", (ota or {}).get("jalan")),
                          ("楽天トラベル", (ota or {}).get("rakuten"))):
        if dados and dados.get("avaliacao") and dados.get("avaliacoes_n"):
            if dados["avaliacoes_n"] > melhor[2]:
                melhor = (dados["avaliacao"], rotulo, dados["avaliacoes_n"])
    return melhor


def resumo_de_auditoria(aud):
    """Resumo comparável de um lugar a partir da auditoria
    gravada (analise/fatos/<fatia>/<id>.json)."""
    if not aud:
        return None
    ota = aud.get("ota") or {}
    nota, fonte, n = _nota_principal(ota)
    j = ota.get("jalan") or {}
    est = j.get("estacionamento") or {}
    return {"id": aud.get("id"), "nota": nota, "nota_fonte": fonte,
            "nota_n": n, "preco": aud.get("preco_min_pessoa"),
            "checkout_min": _minutos(j.get("checkout")),
            "estac_tem": est.get("tem"), "estac_gratis": est.get("gratis")}


def _resumo_proprio(lugar, fatos, preco):
    nota, fonte, n = _nota_principal(
        {"jalan": fatos.get("jalan"), "rakuten": fatos.get("rakuten")})
    j = fatos.get("jalan") or {}
    est = j.get("estacionamento") or {}
    return {"id": lugar["id"], "nota": nota, "nota_fonte": fonte,
            "nota_n": n, "preco": preco,
            "checkout_min": _minutos(j.get("checkout")),
            "estac_tem": est.get("tem"), "estac_gratis": est.get("gratis")}


def _ganhos(ficha, fatos, modo):
    """O que a ficha PROVA que o lugar entrega (rótulos JA) —
    a matéria-prima da frase de troca (preço × entrega)."""
    j = fatos.get("jalan") or {}
    b = j.get("banhos") or {}
    f = ficha or {}
    ganhos = []
    if modo == "hotel":
        if fatos.get("cafe_incluso"):
            ganhos.append("朝食付きプラン")
        if fatos.get("tem_daiyokujo"):
            ganhos.append("大浴場")
    else:
        if b.get("kakenagashi") or f.get("kakenagashi"):
            ganhos.append("源泉掛け流し")
        if fatos.get("cultural"):
            ganhos.append("登録有形文化財の大浴場")
        if b.get("roten"):
            ganhos.append("露天風呂")
        if b.get("kashikiri") or f.get("private_bath"):
            ganhos.append("貸切風呂")
    if (j.get("estacionamento") or {}).get("gratis"):
        ganhos.append("無料駐車場")
    if fatos.get("higaeri") is True:
        ganhos.append("日帰り入浴")
    return ganhos


def _score(scores, nome):
    return next((s for s in scores if s["nome"] == nome), {})


def gerar(lugar, ficha, fatos, scores, banda, conjunto=None,
          modo="hospedagem"):
    """Devolve a lista de itens da leitura:
    [{"tipo": posicao|troca|perfil|atencao, "texto": JA,
      "perfil": JA (só em perfil), "conclusao": JA (só em perfil)}]
    Lista vazia = bloco não nasce (menos de 2 conclusões)."""
    f = ficha or {}
    itens = []
    eu = _resumo_proprio(lugar, fatos, fatos.get("preco_min_pessoa"))
    outros = [c for c in (conjunto or []) if c and c.get("id") != lugar["id"]]
    todos = outros + [eu]

    # ---- posição: nota agregada dentro do conjunto gravado ----
    com_nota = [t for t in todos if t.get("nota")]
    if eu.get("nota") and len(com_nota) >= 3:
        rank = 1 + sum(1 for t in com_nota if t["nota"] > eu["nota"])
        tipo_txt = "ホテル" if modo == "hotel" else "宿"
        itens.append({
            "tipo": "posicao",
            "texto": (f"集計値の位置づけ：当サイトが収録した{tipo_txt}"
                      f"{len(com_nota)}軒の中で、{eu['nota_fonte']}の集計値"
                      f"{eu['nota']}は{rank}位（{eu['nota_n']:,}件の評価に"
                      "基づく）。順位は平均点だけの話で、件数の多い宿ほど"
                      "平均は動きにくい。")})
    # ---- posição: preço dentro da banda da área ----
    if (banda and banda.get("precos") and eu.get("preco")
            and len(banda["precos"]) >= 5):
        precos = banda["precos"]
        abaixo = sum(1 for p in precos if p < eu["preco"])
        itens.append({
            "tipo": "posicao",
            "texto": (f"料金の位置づけ：最安{eu['preco']:,}円は、エリアの"
                      f"売れ筋上位{len(precos)}軒の最安価格と並べると、"
                      f"安い方から{abaixo + 1}番目にあたる。")})
    # ---- a troca: preço × o que a ficha prova ----
    custo = _score(scores, "コストパフォーマンス")
    r = custo.get("r")
    if r and banda and banda.get("mediana"):
        ganhos = _ganhos(ficha, fatos, modo)
        med = int(banda["mediana"])
        base = f"最安はエリア中央値（{med:,}円）の約{r}倍。"
        if ganhos:
            entrega = "確認できる対価は、" + "・".join(ganhos[:3]) + "。"
        else:
            entrega = ("価格差を説明する追加の確認材料は、今回の収録では"
                       "見つからなかった。")
        if r >= 1.4:
            fecha = ("料金の安さが最優先なら、中央値前後の宿が同じエリアに"
                     "ある（ランキング出典は料金欄）。ここは「何に払うか」が"
                     "はっきりしている人向けの価格帯。")
        elif r <= 0.9:
            fecha = ("中央値以下でありながら上記の対価が確認できる——"
                     "価格の位置づけとしては、このエリアでは強い側。")
        else:
            fecha = "価格はほぼ中央値圏で、判断は対価の中身で決まる。"
        itens.append({"tipo": "troca", "texto": base + entrega + fecha})
    # ---- vereditos por perfil ----
    itens += _perfis(lugar, ficha, fatos, scores, modo, eu)
    # ---- atenção: desvios da norma gravada ----
    itens += _atencoes(eu, todos)
    if len(itens) < 2:
        return []
    return itens


def _perfis(lugar, ficha, fatos, scores, modo, eu):
    f = ficha or {}
    j = fatos.get("jalan") or {}
    out = []

    def add(perfil, conclusao, fato):
        out.append({"tipo": "perfil", "perfil": perfil,
                    "conclusao": conclusao, "texto": fato})

    # tatuagem — o fato decisivo é a banda oficial da ficha
    banda_t = f.get("tattoo_banda")
    if banda_t == "sem_condicao":
        add("タトゥーがある人", "向いている",
            "公式に無条件で可（ficha確認済み）。この条件では考えることがない。")
    elif banda_t == "adesivo":
        add("タトゥーがある人", "条件つきで向いている",
            "大浴場はカバーシール等の条件つきで可（公式明記）。覆えない"
            "大きさの場合は大浴場を使えない——そこは貸切の有無で判断が"
            "分かれる。")
    elif banda_t == "so_kashikiri":
        add("タトゥーがある人", "貸切なら向いている",
            "入れるのは貸切形式の浴場のみで、大浴場は対象外（公式確認"
            "済み）。「みんなと入る湯」はこの宿の売りではない。")
    elif banda_t == "proibido":
        add("タトゥーがある人", "向いていない",
            "公式に不可と明記されている。条件の解釈で入れる余地はない。")
    # família — nota da rubrica + fato decisivo
    fam = _score(scores, "家族対応")
    if fam.get("valor") is not None:
        itens_f = [rot for rot, est in fam.get("itens", []) if est is True]
        fato = ("根拠：" + "・".join(itens_f[:2]) + "。"
                if itens_f else "")
        if fam["valor"] >= 4.0:
            add("小さな子供連れ", "向いている",
                f"家族対応スコア{fam['valor']}。" + fato)
        elif fam["valor"] <= 2.5:
            add("小さな子供連れ", "強くはない",
                f"家族対応スコア{fam['valor']}。子供向けの確認材料が薄い。"
                + fato)
    # dia de uso (só hospedagem com banho)
    if modo != "hotel":
        if lugar.get("tipo") == "day_use":
            add("日帰りだけの人", "向いている",
                "この施設自体が日帰り入浴の施設。")
        elif fatos.get("higaeri") is True:
            add("日帰りだけの人", "向いている",
                "日帰り入浴を受け入れている（出典はficha欄）。")
        elif fatos.get("higaeri") is False:
            add("日帰りだけの人", "向いていない",
                "日帰り入浴は行っていない（宿泊者のみ）。湯だけが目的なら"
                "対象外。")
    # carro — estacionamento é fato, não impressão
    est = j.get("estacionamento") or {}
    if est.get("tem") and est.get("gratis"):
        add("車で行く人", "向いている", "駐車場は無料（じゃらん掲載）。")
    elif est.get("tem"):
        add("車で行く人", "駐車場はある",
            "駐車場はあるが、無料とは確認できていない。")
    elif est.get("tem") is False:
        add("車で行く人", "向いていない", "駐車場はない（じゃらん掲載）。")
    if modo == "hotel":
        # trem — minutos a pé da estação (rubrica de localização)
        loc = _score(scores, "立地・アクセス")
        est_min = (j.get("estacao") or {}).get("minutos")
        if loc.get("valor") is not None and est_min is not None:
            if loc["valor"] >= 4.0:
                add("電車で行く人", "向いている",
                    f"最寄駅から徒歩{est_min}分（立地スコア{loc['valor']}）。")
            elif loc["valor"] <= 2.5:
                add("電車で行く人", "駅からは遠い",
                    f"最寄駅から徒歩{est_min}分（立地スコア{loc['valor']}）。"
                    "車か送迎の前提で考えたい。")
    else:
        # o banho em si — nota 湯の実力 alta/baixa é conclusão de dado
        yu = _score(scores, "湯の実力")
        if yu.get("valor") is not None:
            itens_y = [rot for rot, est_ in yu.get("itens", [])
                       if est_ is True]
            if yu["valor"] >= 4.5:
                add("湯にこだわる人", "向いている",
                    f"湯の実力スコア{yu['valor']}。根拠："
                    + "・".join(itens_y[:2]) + "。")
            elif yu["valor"] <= 2.5:
                add("湯にこだわる人", "湯の材料は薄い",
                    f"湯の実力スコア{yu['valor']}。湯そのものを目当てに"
                    "選ぶ根拠は、今回の確認では薄い。")
    return out


def _atencoes(eu, todos):
    out = []
    # check-out mais cedo que a norma do conjunto (norma = moda,
    # só com 3+ observações gravadas)
    valores = [t["checkout_min"] for t in todos
               if t.get("checkout_min") is not None]
    if eu.get("checkout_min") is not None and len(valores) >= 3:
        moda = Counter(valores).most_common(1)[0][0]
        if eu["checkout_min"] < moda:
            out.append({
                "tipo": "atencao",
                "texto": (f"チェックアウト{eu['checkout_min'] // 60}:"
                          f"{eu['checkout_min'] % 60:02d}は、収録した宿の"
                          f"標準（{moda // 60}:{moda % 60:02d}）より早い。"
                          "朝の湯や朝食の時間配分は、その前提で。")})
    # mãe pequena demais: a média se move fácil
    if eu.get("nota_n") and eu["nota_n"] < 50:
        out.append({
            "tipo": "atencao",
            "texto": (f"集計値の母数は{eu['nota_n']:,}件と小さい。平均点は"
                      "数件の評価で動きやすく、順位づけの材料としては"
                      "弱い。")})
    # estacionamento: a maioria do conjunto tem grátis, este não tem
    com_est = [t for t in todos if t.get("estac_tem") is not None]
    gratis = [t for t in com_est if t.get("estac_gratis")]
    if (eu.get("estac_tem") is False and len(com_est) >= 3
            and len(gratis) * 3 >= len(com_est) * 2):
        out.append({
            "tipo": "atencao",
            "texto": ("収録した宿の大半は駐車場が無料だが、ここには"
                      "駐車場がない。車の置き場は別に確保が要る。")})
    return out


# ------------------------------------------------------------------
# Transporte — a leitura dos duelos e das comparações de classe.
# O "campo" aqui são os veículos/classes gravados em
# analise/dados/transporte-*.json (o escritor monta as entradas).
# ------------------------------------------------------------------

def gerar_duelo(d, entradas):
    """d: dados do duelo (veiculos a/b + comparacao + precos +
    atencoes curadas com fonte). entradas: [{rotulo, pitch_mm}]
    de TODAS as classes/veículos gravados (só a posição usa)."""
    itens = []
    comp = d["comparacao"]
    va, vb = d["veiculos"]
    pa, pb = comp["a"].get("pitch_mm"), comp["b"].get("pitch_mm")
    pitches = [e["pitch_mm"] for e in entradas
               if e.get("pitch_mm") and e.get("classe") == "ordinario"]
    if pa and pb and len(pitches) >= 3:
        maior = max(pitches)
        if pa == pb:
            pos = (f"シートピッチは両形式とも{pa:,} mmで互角。これは"
                   f"当サイトが収録した普通車{len(pitches)}形式のうち"
                   "最も広いグループにあたる。"
                   if pa >= maior else
                   f"シートピッチは両形式とも{pa:,} mmで互角。収録した"
                   f"普通車{len(pitches)}形式の中では、最大{max(pitches):,} mm"
                   "との差がある。")
        else:
            largo, estreito = (va, vb) if pa > pb else (vb, va)
            dif = abs(pa - pb)
            pos = (f"シートピッチは{largo['nome']}が{max(pa, pb):,} mm、"
                   f"{estreito['nome']}が{min(pa, pb):,} mmで、差は{dif} mm。"
                   f"収録した普通車{len(pitches)}形式の最大は"
                   f"{max(pitches):,} mm——両形式ともその下にいる。")
        itens.append({"tipo": "posicao", "texto": pos})
    # a troca: contagem de itens numéricos vencidos + preços (se há)
    chaves = [("pitch_mm", "シートピッチ"), ("largura_mm", "座席幅"),
              ("susp_rank", "制振"), ("bagagem_rank", "荷物置場")]
    venc = {"a": [], "b": []}
    for chave, rotulo in chaves:
        xa, xb = comp["a"].get(chave), comp["b"].get(chave)
        if xa is not None and xb is not None and xa != xb:
            venc["a" if xa > xb else "b"].append(rotulo)
    precos = d.get("precos") or {}
    if precos.get("a") and precos.get("b"):
        itens.append({
            "tipo": "troca",
            "texto": (f"料金は行き先が違うため、安さの単純比較はしない。"
                      f"{va['nome']}の代表区間（{precos['a']['rota']}）は"
                      f"{precos['a']['total']:,}円、{vb['nome']}の代表区間"
                      f"（{precos['b']['rota']}）は{precos['b']['total']:,}円"
                      "（いずれも公式発表・取得日時点）。数字で勝る項目は"
                      f"{va['nome']}が{len(venc['a'])}（{'・'.join(venc['a']) or 'なし'}）、"
                      f"{vb['nome']}が{len(venc['b'])}（{'・'.join(venc['b']) or 'なし'}）。"
                      "どちらに乗るかは、行き先ではなく「何を買うか」で"
                      "決まる対決。")})
    elif venc["a"] or venc["b"]:
        itens.append({
            "tipo": "troca",
            "texto": ("料金は公式な一覧を取得できなかったため書かない"
                      "（公式情報なし）。数字で比べられる項目では、"
                      f"{va['nome']}が{len(venc['a'])}項目"
                      f"（{'・'.join(venc['a']) or 'なし'}）、"
                      f"{vb['nome']}が{len(venc['b'])}項目"
                      f"（{'・'.join(venc['b']) or 'なし'}）で上回る。"
                      "残りの項目は互角か、公開資料で確認できていない。")})
    for at in d.get("atencoes", []):
        itens.append({"tipo": "atencao", "texto": at})
    if len(itens) < 2:
        return []
    return itens


def gerar_classes(d, entradas):
    """Leitura da comparação de classes de UM trem (E7/W7):
    a posição sai do campo gravado (todas as classes/veículos)."""
    itens = []
    pitches = [e["pitch_mm"] for e in entradas if e.get("pitch_mm")]
    if len(pitches) >= 3:
        gran = d["classes"]["gran"]["pitch_mm"]
        if gran >= max(pitches):
            itens.append({
                "tipo": "posicao",
                "texto": (f"グランクラスのシートピッチ{gran:,} mmは、"
                          f"当サイトが収録した全形式・全クラス"
                          f"（{len(pitches)}区分）の中で最大。脚まわりの"
                          "数字だけなら、これ以上は今のところ収録範囲に"
                          "存在しない。")})
        ordp = d["classes"]["ordinario"]["pitch_mm"]
        ordinarios = [e for e in entradas
                      if e.get("classe") == "ordinario"
                      and e.get("pitch_mm")]
        if ordinarios and ordp >= max(e["pitch_mm"] for e in ordinarios):
            itens.append({
                "tipo": "posicao",
                "texto": (f"普通車の{ordp:,} mmも、収録した普通車"
                          f"{len(ordinarios)}形式の中では最も広いグループ"
                          "にあたる。普通車同士なら、ピッチでこの列車が"
                          "負ける相手は収録範囲にいない。")})
    if len(itens) < 2:
        return []
    return itens


def html(itens):
    """Renderiza o bloco NOSSA LEITURA (usado pelo molde de
    hospedagem e pelo escritor de transporte — a mesma cara)."""
    if not itens:
        return ""
    partes = [f'<section class="card"><h2><span class="tag">読み</span>'
              f'{TITULO_BLOCO}</h2><p class="small">{INTRO_BLOCO}</p>']
    for it in itens:
        if it["tipo"] in ("posicao", "troca"):
            partes.append(f"<p>{_e(it['texto'])}</p>")
        elif it["tipo"] == "perfil":
            partes.append(
                f'<div class="score"><div class="body">'
                f'<div class="name">{_e(it["perfil"])} → '
                f'{_e(it["conclusao"])}</div>'
                f'<div class="rule">{_e(it["texto"])}</div></div></div>')
        elif it["tipo"] == "atencao":
            partes.append(f'<p><b>注意：</b>{_e(it["texto"])}</p>')
    partes.append("</section>")
    return "\n".join(partes)

