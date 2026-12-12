#!/usr/bin/env python3
"""WEEKLY LISTS (LISTAS) nativo EN/JP a partir da mesma fonte PT.

Itens, citações, fonte e data idênticos nas três línguas; só a moldura
escrita é nativa por língua (rascunho de olho gratuito da frota,
revisado em tom/verdade — 12/12/2026, 2 chamadas: 1 EN + 1 JP).
NÃO DIZ vira NOT STATED / 記載なし, nunca "não tem".
Uso: python3 casa/listas_linguas.py [--check]
--check falha se a fonte PT mudou sem regenerar (vigia de versão velha;
nunca traduz sozinho — quem revisa é gente).
"""
import hashlib, json, os, re, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTE = os.path.join(RAIZ, "casa", "lista-mock.html")
ESTADO = os.path.join(RAIZ, "casa", "listas-linguas-estado.json")

# moldura nativa: (texto PT exato, EN, JP) — frases longas primeiro
TEXTOS = [
 ('<html lang="pt-BR">', '<html lang="en">', '<html lang="ja">'),
 ('<title>WEEKLY LISTS — listas do banco provado | AGAINDEX</title>',
  '<title>WEEKLY LISTS — lists from the proven bank | AGAINDEX</title>',
  '<title>WEEKLY LISTS — 証明済みバンクのリスト | AGAINDEX</title>'),
 ('content="Listas geradas das fichas provadas da Againdex: onsen com banho privativo, tatuagem com adesivo, cafés com chuveiro grátis, banho até ¥650 e banho fora de hora. Cada item com fonte e data."',
  'content="Lists cut from Againdex proven files: onsen with private baths, tattoos with a cover sticker, free-shower cafes, baths up to ¥650 and off-hours baths. Every item with source and date."',
  'content="AGAINDEXの証明済みカードから切り取ったリスト：貸切風呂のある温泉、シールで隠せるタトゥー、無料シャワーのカフェ、650円以下の入浴、早朝・深夜の風呂。すべての項目に出典と日付つき。"'),
 # nav + seletor
 ('<nav class="agxnav" aria-label="Navegação Againdex"><a class="agxlogo" href="../casa/">AGAINDEX</a><span class="agxlang" aria-label="Língua"><a href="./lista-mock.html" aria-current="true" lang="pt">PT</a><a href="en/weekly-lists/" lang="en">EN</a><a href="ja/weekly-lists/" lang="ja">日本語</a></span><span class="agxlinks"><a href="../casa/">Casa</a><a href="../casa/#salas">Salas</a><a href="../diretorio/michi-no-eki.html">Estações</a><a href="../diretorio/banhos.html">Banhos</a><a href="../jvgt/placar.html">Placar</a><a class="agxemp" href="../empresa/" title="Para empresas">Empresas ↗</a></span></nav>',
  '<nav class="agxnav" aria-label="AGAINDEX navigation"><a class="agxlogo" href="../">AGAINDEX</a><span class="agxlang" aria-label="Language"><a href="../../lista-mock.html" lang="pt">PT</a><a href="./" aria-current="true" lang="en">EN</a><a href="../../ja/weekly-lists/" lang="ja">日本語</a></span><span class="agxlinks"><a href="../">Home</a><a href="../#salas">Rooms</a><a href="../../../diretorio/en/michi-no-eki.html">Stations</a><a href="../../../diretorio/en/banhos.html">Baths</a><a href="../../../jvgt/placar.html">Scoreboard · PT</a><a class="agxemp" href="../../../empresa/" title="For companies">Companies ↗</a></span></nav>',
  '<nav class="agxnav" aria-label="AGAINDEX ナビゲーション"><a class="agxlogo" href="../">AGAINDEX</a><span class="agxlang" aria-label="言語"><a href="../../lista-mock.html" lang="pt">PT</a><a href="../../en/weekly-lists/" lang="en">EN</a><a href="./" aria-current="true" lang="ja">日本語</a></span><span class="agxlinks"><a href="../">ホーム</a><a href="../#salas">部屋</a><a href="../../../diretorio/ja/michi-no-eki.html">道の駅</a><a href="../../../diretorio/ja/banhos.html">お風呂</a><a href="../../../jvgt/placar.html">スコア · PT</a><a class="agxemp" href="../../../empresa/ja/" title="企業向け">企業向け ↗</a></span></nav>'),
 # hero
 ('SALA DAS LISTAS · WEEKLY LISTS', 'THE LISTS ROOM · WEEKLY LISTS', 'リストの部屋 · WEEKLY LISTS'),
 ('<h1>Listas que nascem do banco provado</h1>',
  '<h1>Lists born from the proven bank</h1>',
  '<h1>証明済みバンクから生まれるリスト</h1>'),
 ('Nada aqui é opinião nem preço de memória. Cada lista é gerada das\n    <b>132 fichas de banho</b> que os robôs da casa leram nas páginas oficiais\n    (118 onsen e 14 cafés com chuveiro, em Fukushima, Ishikawa, Nagano, Niigata, Toyama, Yamagata), e cada item carrega\n    o trecho que prova o fato, a camada da fonte e a data da leitura.',
  'Nothing here is opinion, and no price comes from memory. Each list is cut from the <b>132 bath files</b> the house robots read on official pages (118 onsen and 14 shower cafes, in Fukushima, Ishikawa, Nagano, Niigata, Toyama and Yamagata), and every item carries the quote that proves the fact, the source layer and the reading date.',
  'ここにあるのは意見でも、記憶の値段でもありません。各リストは、家のロボットが公式ページで読んだ<b>132件のお風呂カード</b>（温泉118軒とシャワー付きカフェ14軒、福島・石川・長野・新潟・富山・山形）から切り取られ、すべての項目に、事実を証明する引用文と、出典の層と、読んだ日付がついています。'),
 ('<b>Estado vivo:</b> fichas lidas de 7 de dez de 2026 a 10 de dez de 2026;\n    página gerada em 11 de dez de 2026 com 52 itens em 5 listas. Quando uma ficha nova\n    prova um fato, o item entra na próxima geração — e quando o trecho não prova,\n    o item fica fora, com o motivo escrito.',
  '<b>Live state:</b> files read from Dec 7 to Dec 10, 2026; page generated on Dec 11, 2026 with 52 items in 5 lists. When a new file proves a fact, the item joins the next generation — and when the quote does not prove it, the item stays out, with the reason written down.',
  '<b>いまの状態：</b>カードは2026年12月7日から12月10日に読まれ、このページは2026年12月11日に、5つのリスト・52項目で生成されました。新しいカードが事実を証明すれば、項目は次の生成で入ります。引用文が証明しなければ、理由を書いたうえで外に残ります。'),
 ('aria-label="As listas desta página"', 'aria-label="The lists on this page"', 'aria-label="このページのリスト"'),
 ('01 · Banho privativo (10)', '01 · Private bath (10)', '01 · 貸切風呂（10）'),
 ('02 · Tatuagem e adesivo (2 + 6 proibidos)', '02 · Tattoo & sticker (2 + 6 banned)', '02 · タトゥーとシール（2＋禁止6）'),
 ('03 · Café com chuveiro grátis (14)', '03 · Free-shower cafe (14)', '03 · 無料シャワーのカフェ（14）'),
 ('04 · Banho até ¥650 (13)', '04 · Bath up to ¥650 (13)', '04 · 650円以下の入浴（13）'),
 ('05 · Fora de hora (7)', '05 · Off hours (7)', '05 · 早朝・深夜（7）'),
 ('alt="Capa da sala WEEKLY LISTS"', 'alt="WEEKLY LISTS room cover"', 'alt="WEEKLY LISTS の部屋のカバー"'),
 # 01
 ('<h2>Onsen com banho privativo</h2>',
  '<h2>Onsen with a private bath</h2>', '<h2>貸切風呂のある温泉</h2>'),
 ('Banho que dá pra reservar só pra você e quem for junto (貸切風呂) — a saída pra quem tem tatuagem grande ou quer privacidade. Entram só as casas cuja página prova que o banho privativo existe: <b>10 de 118 onsen lidos</b>. Nas outras, a fonte não diz — e a gente escreve NÃO DIZ, não chuta que não tem.',
  'A bath you can book just for yourself and whoever comes with you (貸切風呂) — the way out if your tattoo is too big for a sticker, or you simply want privacy. Only houses whose page proves the private bath exists get in: <b>10 of 118 onsen read</b>. For the rest, the source does not say — and we write NOT STATED, never guess that they do not have one.',
  '自分と一緒に行く人だけで予約できるお風呂（貸切風呂）です。大きなタトゥーの人や、プライバシーがほしい人の出口になります。入るのは、公式ページが貸切風呂の存在を証明している家だけ：<b>読んだ温泉118軒のうち10軒</b>。残りは出典が言っていないので、<b>記載なし</b>と書きます。「ない」と当てずっぽうはしません。'),
 ('Quatro fichas marcadas “tem” no banco ficaram fora desta lista porque o trecho citado provava outra coisa (alugar a pousada inteira, sala privativa, dia de funcionamento reservado). Se a releitura provar o banho, elas entram. Preço e horário do privativo quase nunca estão na página — confira na ficha e na fonte antes de ir.',
  'Four files marked “has one” in the bank stayed out of this list because the quoted passage proved something else (renting the whole inn, a private room, a reserved operating day). If a re-reading proves the bath, they join. The private bath’s price and hours are almost never on the page — check the file and the source before you go.',
  'バンクで「ある」と印されていた4件は、引用文が別のこと（旅館まるごと貸し、個室、予約制の営業日）を証明していたため、このリストの外に残りました。再読でお風呂が証明されれば入ります。貸切風呂の値段と時間はページにほとんど書かれていません。行く前にカードと出典を確認してください。'),
 # 02
 ('<h2>Tatuagem: onde o adesivo resolve — e onde não entra</h2>',
  '<h2>Tattoos: where a sticker works — and where you cannot enter</h2>',
  '<h2>タトゥー：シールで入れる場所と、入れない場所</h2>'),
 ('Só vale o que está escrito na página da casa. De 118 onsen lidos, <b>2 aceitam tatuagem coberta com adesivo</b>, <b>6 proíbem por escrito</b> e 109 não dizem nada sobre tatuagem (NÃO DIZ não é “pode”). Uma ficha a mais parecia aceitar, mas o trecho era ambíguo — ficou fora até a releitura provar.',
  'Only what is written on the house’s page counts. Of 118 onsen read, <b>2 accept tattoos covered with a sticker</b>, <b>6 ban them in writing</b> and 109 say nothing about tattoos (NOT STATED is not a “yes”). One more file seemed to accept them, but the passage was ambiguous — it stays out until a re-reading proves it.',
  '効くのは、家のページに書かれていることだけです。読んだ温泉118軒のうち、<b>シールで隠したタトゥーを受け入れるのは2軒</b>、<b>文言で禁止しているのは6軒</b>、109軒はタトゥーについて何も言っていません（記載なしは「入れる」ではありません）。もう1件、受け入れているように見えたカードがありましたが、引用文があいまいだったため、再読で証明されるまで外に残ります。'),
 ('E onde é proibido por escrito', 'And where it is banned in writing', 'そして、文言で禁止されている場所'),
 ('Pra tatuagem grande demais pro adesivo, a rota provada é a lista 01: banho privativo, sem dividir com ninguém.',
  'For a tattoo too big for a sticker, the proven route is list 01: a private bath, shared with no one.',
  'シールでは隠しきれない大きなタトゥーには、証明済みの道はリスト01です。誰とも分け合わない貸切風呂。'),
 # 03
 ('<h2>Café com chuveiro grátis (pra quem dorme no carro)</h2>',
  '<h2>Free-shower cafes (for people sleeping in the car)</h2>',
  '<h2>無料シャワーのカフェ（車で寝る人のために）</h2>'),
 ('Internet café com chuveiro é banho no sentido prático: entra, toma banho, dorme na sala privativa. As <b>14 lojas lidas</b> (todas da rede 快活CLUB, em Nagano e Niigata) provam chuveiro grátis e sala com chave. Se funcionam 24 horas, a página lida <b>não diz</b> em nenhuma das 14 — então a lista não afirma.',
  'An internet cafe with a shower is a bath in the practical sense: walk in, shower, sleep in the private room. The <b>14 shops read</b> (all Kaikatsu CLUB 快活CLUB, in Nagano and Niigata) prove a free shower and a lockable room. Whether they run 24 hours, the page read <b>does not say</b> for any of the 14 — so the list does not claim it.',
  'シャワーのあるネットカフェは、実用的な意味でのお風呂です。入って、シャワーを浴びて、個室で寝る。読んだ<b>14店舗</b>（すべて快活CLUB、長野と新潟）は、無料シャワーと鍵つき個室を証明しています。24時間営業かどうかは、読んだページが14店舗のどれについても<b>言っていない</b>ので、リストは断言しません。'),
 ('Ordenado pelo pacote de 3 horas mais barato. O chuveiro é grátis dentro do tempo pago do café — não é banho avulso.',
  'Sorted by the cheapest 3-hour pack. The shower is free inside the cafe’s paid time — it is not a stand-alone bath.',
  '3時間パックの安い順です。シャワーはカフェの有料時間の中で無料です。単品のお風呂ではありません。'),
 # 04
 ('<h2>Banho de um dia por até ¥650</h2>',
  '<h2>A day bath for up to ¥650</h2>', '<h2>650円以下の日帰り入浴</h2>'),
 ('Ranking pelo preço de adulto provado na página da casa. Só <b>28 de 118 onsen</b> têm preço provado na ficha — o resto é NÃO DIZ, não é caro nem barato. Aqui vão os 13 que custam ¥650 ou menos.',
  'Ranked by the adult price proven on the house’s page. Only <b>28 of 118 onsen</b> have a proven price in their file — the rest is NOT STATED, neither expensive nor cheap. Here are the 13 that cost ¥650 or less.',
  '家のページで証明された大人料金の順です。価格がカードで証明されているのは<b>温泉118軒のうち28軒</b>だけ。残りは記載なしで、高いとも安いとも言えません。ここにあるのは650円以下の13軒です。'),
 ('Três preços do banco ficaram fora: um era adicional noturno, outro era golfe de sócio e outro era passe de teleférico. Preço de banho só entra quando o trecho prova que é preço de banho.',
  'Three prices from the bank stayed out: one was a night surcharge, one was member golf and one was a ropeway pass. A bath price only gets in when the quote proves it is a bath price.',
  'バンクの価格3件は外に残りました。深夜料金、会員ゴルフ、ロープウェイのパスでした。入浴価格が入るのは、引用文が入浴価格だと証明しているときだけです。'),
 # 05
 ('<h2>Banho fora de hora: abre cedo ou fecha tarde</h2>',
  '<h2>Off-hours baths: opens early or closes late</h2>',
  '<h2>早朝・深夜のお風呂：早く開くか、遅く閉まるか</h2>'),
 ('Pra quem sai da estrada de madrugada ou chega de noite. Só <b>40 de 118 onsen</b> têm horário provado na ficha; desses, 7 abrem até às 7h ou fecham às 22h ou depois.',
  'For leaving the road at dawn or arriving at night. Only <b>40 of 118 onsen</b> have proven hours in their file; of those, 7 open by 7:00 or close at 22:00 or later.',
  '明け方に道を出る人、夜に着く人のために。時間がカードで証明されているのは<b>温泉118軒のうち40軒</b>だけ。そのうち7軒が7時までに開くか、22時以降に閉まります。'),
 ('Última entrada costuma ser antes do fechamento — o trecho de cada item mostra quando a casa publica. Dia de folga não está nesta lista: confira na fonte.',
  'Last entry is usually before closing — each item’s quote shows it when the house publishes it. Closed days are not in this list: check the source.',
  '最終入館はたいてい閉館より前です。各項目の引用文が、家が公表しているときはそれを示します。定休日はこのリストにありません。出典を確認してください。'),
 # regra + rodape
 ('<b>A regra da sala:</b> lista só com item sustentado por ficha com\nfonte e data. O que a fonte não diz, a gente escreve NÃO DIZ — ausência de prova não\nvira “não tem”, e preço só entra quando o trecho prova que é preço de banho. As fichas\ncompletas, com todos os campos PODE / NÃO PODE / NÃO DIZ, moram no\n<a href="../diretorio/banhos.html">diretório de banhos</a>.',
  '<b>The room’s rule:</b> a list only with items backed by a file with source and date. What the source does not say, we write NOT STATED — absence of proof never becomes “doesn’t have”, and a price only gets in when the quote proves it is a bath price. The full files, with every CAN / CAN’T / NOT STATED field, live in the <a href="../../../diretorio/en/banhos.html">baths directory</a>.',
  '<b>部屋のルール：</b>リストに入るのは、出典と日付のあるカードに支えられた項目だけ。出典が言っていないことは記載なしと書きます。証明がないことは「ない」にはなりません。価格が入るのは、引用文が入浴価格だと証明しているときだけ。できる／できない／記載なしの全項目がある完全なカードは、<a href="../../../diretorio/ja/banhos.html">お風呂ディレクトリ</a>にあります。'),
 # itens: moldura repetida (citação/fonte/data intactas)
 ('Tem banho privativo (貸切風呂), provado no trecho abaixo.',
  'Has a private bath (貸切風呂), proven in the quote below.',
  '貸切風呂があります。下の引用文で証明されています。'),
 ('Tatuagem pode entrar <b>coberta com adesivo</b> — a condição está escrita na página da casa, no trecho abaixo.',
  'Tattoos can enter <b>covered with a sticker</b> — the condition is written on the house’s page, in the quote below.',
  'タトゥーは<b>シールで隠せば</b>入れます。その条件が家のページに、下の引用文で書かれています。'),
 ('Tatuagem <b>não entra</b> — proibição escrita na página da casa.',
  'Tattoos <b>cannot enter</b> — a ban written on the house’s page.',
  'タトゥーは<b>入れません</b>。家のページに書かれた禁止です。'),
 ('Chuveiro <b>grátis</b> pra quem está usando o café, sala privativa com chave, e o pacote de 3 horas sai por',
  '<b>Free</b> shower for cafe users, a lockable private room, and the 3-hour pack costs',
  'カフェ利用者はシャワー<b>無料</b>、鍵つき個室つき。3時間パックは'),
 ('(tabela oficial da rede).', '(the chain’s official price table).', '（チェーンの公式料金表）。'),
 ('Entrada de adulto por', 'Adult entry for', '大人入浴は'),
 ('. Preço de dia de semana — fim de semana pode custar mais (ver trecho).',
  '. Weekday price — weekends may cost more (see quote).',
  '。平日価格です。週末はもっとかかる場合があります（引用文を見てください）。'),
 ('Banho que abre cedo, às', 'A bath that opens early, at', '早く開くお風呂、開館'),
 ('Banho que fecha tarde, às', 'A bath that closes late, at', '遅く閉まるお風呂、閉館'),
 ('e fecha tarde, às', 'and closes late, at', '、閉館'),
 ('<b>meia-noite</b>', '<b>midnight</b>', '<b>真夜中</b>'),
 ('(horário da visita de um dia).', '(day-visit hours).', '（日帰り入浴の時間）。'),
 ('aceita visita de um dia', 'day visit welcome', '日帰り入浴可'),
 ('entrada adulto ¥', 'adult entry ¥', '大人入浴 ¥'),
 ('horário ', 'hours ', '時間 '),
 ('fonte oficial da casa · lido em', 'house’s official source · read on', '家の公式出典 · 読んだ日'),
 ('segundo a fonte citada · lido em', 'according to the cited source · read on', '引用出典によると · 読んだ日'),
 ('ver a ficha no diretório de banhos →', 'see the file in the baths directory →', 'お風呂ディレクトリでカードを見る →'),
 ('>fonte</a>', '>source</a>', '>出典</a>'),
]

MESES = {"jan":1,"fev":2,"mar":3,"abr":4,"mai":5,"jun":6,"jul":7,"ago":8,
         "set":9,"out":10,"nov":11,"dez":12}
MESES_EN = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]

def datas_nativas(html, lang):
    def troca(m):
        d, mes, ano = int(m.group(1)), MESES[m.group(2)], m.group(3)
        if lang == "en":
            return f"{MESES_EN[mes-1]} {d}, {ano}"
        return f"{ano}年{mes}月{d}日"
    return re.sub(r"(\d{1,2}) de (jan|fev|mar|abr|mai|jun|jul|ago|set|out|nov|dez) de (\d{4})",
                  troca, html)

def gerar(lang):
    html = open(FONTE, encoding="utf-8").read()
    idx = 1 if lang == "en" else 2
    faltando = []
    for linha in TEXTOS:
        if linha[0] not in html:
            faltando.append(linha[0][:70])
        html = html.replace(linha[0], linha[idx])
    if faltando:
        raise SystemExit(f"listas/{lang}: frases PT não encontradas: {faltando}")
    html = datas_nativas(html, lang)
    # valor igual, separador da língua: ¥1.100 -> ¥1,100
    html = re.sub(r"¥(\d)\.(\d{3})", r"¥\1,\2", html)
    # caminhos: casa/lista-mock.html -> casa/<lang>/weekly-lists/ (um nível a mais)
    html = html.replace('href="../manifest.webmanifest"', 'href="../../../manifest.webmanifest"')
    html = html.replace('href="../icons/', 'href="../../../icons/')
    html = html.replace("register('../sw.js'", "register('../../../sw.js'")
    html = html.replace('src="capas/', 'src="../../capas/')
    html = html.replace('href="../diretorio/banhos.html#',
                        f'href="../../../diretorio/{lang}/banhos.html#')
    # rodapé nativo
    if lang == "en":
        foot = ('<div class="agxfoot"><a href="../">Home</a><a href="../#salas">Rooms</a>'
                '<a href="../../../diretorio/en/michi-no-eki.html">Stations</a>'
                '<a href="../../../diretorio/en/banhos.html">Baths</a>'
                '<a href="../../../jvgt/placar.html">Scoreboard · PT</a>'
                '<a href="../../../dados/amostra-50.jsonl">Free sample</a>'
                '<a href="../../../empresa/">For companies</a>'
                '<a href="../../../empresa/terms.html">Terms</a>'
                '<a href="../../../empresa/privacy.html">Privacy</a>'
                '<a href="../../../empresa/legal.html">Legal</a></div>')
    else:
        foot = ('<div class="agxfoot"><a href="../">ホーム</a><a href="../#salas">部屋</a>'
                '<a href="../../../diretorio/ja/michi-no-eki.html">道の駅</a>'
                '<a href="../../../diretorio/ja/banhos.html">お風呂</a>'
                '<a href="../../../jvgt/placar.html">スコア · PT</a>'
                '<a href="../../../dados/amostra-50.jsonl">無料サンプル</a>'
                '<a href="../../../empresa/ja/">企業向け</a>'
                '<a href="../../../empresa/terms.html">規約</a>'
                '<a href="../../../empresa/privacy.html">プライバシー</a>'
                '<a href="../../../empresa/legal.html">法務</a></div>')
    html, n = re.subn(r'<div class="agxfoot">.*?</div>', foot, html, count=1, flags=re.S)
    assert n == 1
    html = html.replace("</head>",
                        '<meta name="agx-build" content="2026-12-12-listas">\n</head>', 1)
    destino = os.path.join(RAIZ, "casa", lang, "weekly-lists", "index.html")
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    open(destino, "w", encoding="utf-8").write(html)
    return destino

def hash_fonte():
    return {"listas": hashlib.sha256(open(FONTE, "rb").read()).hexdigest()}

if __name__ == "__main__":
    if "--check" in sys.argv:
        estado = json.load(open(ESTADO, encoding="utf-8"))
        if estado.get("listas") != hash_fonte()["listas"]:
            print("VERSÃO VELHA: listas — rode casa/listas_linguas.py e revise JP/EN")
            sys.exit(1)
        print("listas JP/EN em dia com a fonte PT")
    else:
        for lang in ("ja", "en"):  # japonês primeiro
            print("gerado", gerar(lang))
        json.dump(hash_fonte(), open(ESTADO, "w", encoding="utf-8"), indent=1)
        print("estado gravado", ESTADO)
