#!/usr/bin/env python3
"""SURVIVE TOKYO nativo EN/JP a partir da mesma fonte PT.

Função/dado/preço idênticos nas três línguas; textos e escolhas
reescritos nativamente por língua (rascunho de olho gratuito da frota,
revisado — 12/12/2026). Números e fontes vêm só da sala PT.
Uso: python3 casa/survive_tokyo_linguas.py [--check]
--check falha se a fonte PT mudou sem regenerar (vigia de versão velha;
nunca traduz sozinho).
"""
import hashlib, json, os, re, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESTADO = os.path.join(RAIZ, "casa", "survive-tokyo-linguas-estado.json")
FONTE = "casa/survive-tokyo/index.html"

def nav(lang):
    cur = {"en": ('../../survive-tokyo/', './', '../../ja/survive-tokyo/'),
           "ja": ('../../survive-tokyo/', '../../en/survive-tokyo/', './')}[lang]
    langsel = ('<span class="agxlang"><a href="%s">PT</a>'
               '<a href="%s"%s>EN</a><a href="%s"%s>日本語</a></span>'
               % (cur[0], cur[1], ' aria-current="true"' if lang == "en" else "",
                  cur[2], ' aria-current="true"' if lang == "ja" else ""))
    if lang == "en":
        links = ('<a href="../">Home</a><a href="../#salas">Rooms</a>'
                 '<a href="../../cards/">Cards · PT</a>'
                 '<a href="./" aria-current="page">Survive Tokyo</a>'
                 '<a href="../contador/">Count It</a><a href="../timer/">Time It</a>'
                 '<a href="../../../diretorio/en/michi-no-eki.html">Stations</a>'
                 '<a href="../../../diretorio/en/banhos.html">Baths</a>'
                 '<a href="../../../jvgt/placar.html">Scoreboard · PT</a>'
                 '<a class="agxemp" href="../../../empresa/" title="For companies">Companies ↗</a>')
        return ('<nav class="agxnav" aria-label="AGAINDEX navigation"><span class="linha1">'
                '<a class="agxlogo" href="../">AGAINDEX</a>' + langsel + '</span>'
                '<span class="agxlinks">' + links + '</span></nav>')
    links = ('<a href="../">ホーム</a><a href="../#salas">部屋</a>'
             '<a href="../../cards/">カード · PT</a>'
             '<a href="./" aria-current="page">SURVIVE TOKYO</a>'
             '<a href="../contador/">COUNT IT</a><a href="../timer/">TIME IT</a>'
             '<a href="../../../diretorio/ja/michi-no-eki.html">道の駅</a>'
             '<a href="../../../diretorio/ja/banhos.html">お風呂</a>'
             '<a href="../../../jvgt/placar.html">スコア · PT</a>'
             '<a class="agxemp" href="../../../empresa/ja/" title="企業向け">企業向け ↗</a>')
    return ('<nav class="agxnav" aria-label="AGAINDEX ナビゲーション"><span class="linha1">'
            '<a class="agxlogo" href="../">AGAINDEX</a>' + langsel + '</span>'
            '<span class="agxlinks">' + links + '</span></nav>')

FOOT = {
 "en": ('<div class="agxfoot"><a href="../">Home</a><a href="../#salas">Rooms</a>'
        '<a href="../../cards/">Cards · PT</a><a href="./">Survive Tokyo</a>'
        '<a href="../contador/">Count It</a><a href="../timer/">Time It</a>'
        '<a href="../../../diretorio/en/michi-no-eki.html">Stations</a>'
        '<a href="../../../diretorio/en/banhos.html">Baths</a>'
        '<a href="../../../jvgt/placar.html">Scoreboard · PT</a>'
        '<a href="../../../empresa/">For companies</a>'
        '<a href="../../../empresa/terms.html">Terms</a>'
        '<a href="../../../empresa/privacy.html">Privacy</a>'
        '<a href="../../../empresa/legal.html">Legal</a></div>'),
 "ja": ('<div class="agxfoot"><a href="../">ホーム</a><a href="../#salas">部屋</a>'
        '<a href="../../cards/">カード · PT</a><a href="./">SURVIVE TOKYO</a>'
        '<a href="../contador/">COUNT IT</a><a href="../timer/">TIME IT</a>'
        '<a href="../../../diretorio/ja/michi-no-eki.html">道の駅</a>'
        '<a href="../../../diretorio/ja/banhos.html">お風呂</a>'
        '<a href="../../../jvgt/placar.html">スコア · PT</a>'
        '<a href="../../../empresa/ja/">企業向け</a>'
        '<a href="../../../empresa/terms.html">規約</a>'
        '<a href="../../../empresa/privacy.html">プライバシー</a>'
        '<a href="../../../empresa/legal.html">法務</a></div>'),
}

# moldura nativa: (texto PT exato, EN, JP) — preços/datas idênticos
T = [
 ('<html lang="pt-BR">', '<html lang="en">', '<html lang="ja">'),
 ('<title>Sobreviva a Tóquio — SURVIVE TOKYO · AGAINDEX</title>',
  '<title>Survive Tokyo on a tight budget — SURVIVE TOKYO · AGAINDEX</title>',
  '<title>東京を生き抜く — SURVIVE TOKYO · AGAINDEX</title>'),
 ('content="Uma semana em Tóquio com o bolso apertado: dormir, comer, andar, tomar banho. Preços reais do banco da casa com fonte e data; o resto, estimativa declarada."',
  'content="A week in Tokyo on a tight budget: sleep, eat, move, bathe. Real prices from the house bank with source and date; the rest is a declared estimate."',
  'content="所持金カツカツで東京の1週間。寝る・食べる・移動する・風呂に入る。家のデータにある実価格は出典と日付つき、それ以外は明記した推定値です。"'),
 ('AGAINDEX · SALA DE SOBREVIVÊNCIA', 'AGAINDEX · THE SURVIVAL ROOM', 'AGAINDEX · サバイバルの部屋'),
 ('Você desembarca em Tóquio com o bolso apertado e precisa atravessar os dias: <b>dormir, comer, andar, tomar banho</b> — cada escolha cobra em iene ou em energia. Sem login, tudo neste aparelho.',
  'You land in Tokyo on a tight budget and have to get through the days: <b>sleep, eat, move, bathe</b> — every choice charges you in yen or in energy. No login, everything on this device.',
  '所持金はカツカツ。寝る・食べる・移動する・風呂に入る——すべての選択が、円か体力で請求してきます。ログイン不要、すべてこの端末の中で完結します。'),
 ('preço real do banco da casa, com fonte e data',
  'real price from the house bank, with source and date',
  '家のデータの実価格（出典と日付つき）'),
 ('estimativa declarada do jogo', 'declared estimate of the game', 'ゲームの推定値（明記）'),
 ('aria-label="Escolha o desafio"', 'aria-label="Choose your challenge"', 'aria-label="挑戦を選ぶ"'),
 ('<div class="m-nome">Um dia só</div>', '<div class="m-nome">One day only</div>', '<div class="m-nome">1日だけ</div>'),
 ('24 horas em Tóquio. Dormir bem ou comer bem: os dois, não dá.',
  '24 hours in Tokyo. Sleep well or eat well — pick one, both won’t fit.',
  '東京で24時間。ぐっすり寝るか、ちゃんと食べるか。両方は無理。'),
 ('<div class="m-nome">A semana apertada</div>', '<div class="m-nome">The tight week</div>', '<div class="m-nome">カツカツの1週間</div>'),
 ('7 dias. Hotel toda noite estoura o bolso — vai ter que inventar.',
  '7 days. A hotel every night busts the budget — you’ll have to improvise.',
  '7日間。毎晩ホテルに泊まったら予算が破裂します。知恵と工夫で生き抜いて。'),
 ('<div class="m-nome">Semana com folga</div>', '<div class="m-nome">Week with breathing room</div>', '<div class="m-nome">少し余裕のある1週間</div>'),
 ('7 dias respirando. O desafio é terminar com estilo, não só vivo.',
  '7 days with room to breathe. The challenge is finishing with style, not just alive.',
  '少しだけ余裕のある7日間。ただ生き延びるだけじゃなく、粋にフィニッシュしよう。'),
 ('>DINHEIRO<', '>MONEY<', '>所持金<'),
 ('>ENERGIA<', '>ENERGY<', '>体力<'),
 ('DIÁRIO DE BORDO', 'LOGBOOK', '記録ノート'),
 ('DE ONDE VÊM OS PREÇOS ●', 'WHERE THE PRICES COME FROM ●', '価格の出典 ●'),
 ('<b>Ovos ¥314 · Leite ¥248</b> — varejo oficial do governo (総務省統計局, via e-Stat), cidade de Saitama, outubro/2026; coletado pela casa em 30/11/2026. É a cidade vizinha, não Tóquio — por isso o selo diz a cidade.',
  '<b>Eggs ¥314 · Milk ¥248</b> — official government retail prices (総務省統計局, via e-Stat), Saitama City, October 2026; collected by the house on 30/11/2026. It’s the neighboring city, not Tokyo — that’s why the label names the city.',
  '<b>卵 ¥314 · 牛乳 ¥248</b> — 政府の公式小売価格（総務省統計局、e-Stat経由）、さいたま市、2026年10月。家が2026/11/30に収集。東京ではなく隣の市なので、ラベルに市名を書いています。'),
 ('<b>Arroz 5 kg ¥2.740</b> — Ministério da Agricultura (農林水産省 KSP-POS, nacional, semanal), semana de 23–29/11/2026; coletado em 07/12/2026. Mora na <a href="../../cesta/">cesta da casa</a>.',
  '<b>Rice 5 kg ¥2,740</b> — Ministry of Agriculture (農林水産省 KSP-POS, nationwide, weekly), week of 23–29/11/2026; collected on 07/12/2026. It lives in the <a href="../../../cesta/">house basket · PT</a>.',
  '<b>米 5 kg ¥2,740</b> — 農林水産省（KSP-POS、全国・週次）、2026/11/23–29の週。2026/12/07収集。<a href="../../../cesta/">家のバスケット · PT</a>にあります。'),
 ('<b>Sentō ¥550</b> — tarifa oficial com teto por lei provincial (統制額） de Saitama, valendo desde 01/04/2026, lida no <a href="../../casa/banho.html">diretório de banhos</a>. Tóquio tem tarifa própria; o jogo usa a lida e diz isso.',
  '<b>Sentō ¥550</b> — official price-capped fare （統制額） of Saitama, in force since 01/04/2026, read in the <a href="../../../diretorio/en/banhos.html">baths directory</a>. Tokyo has its own fare; the game uses the one it read, and says so.',
  '<b>銭湯 ¥550</b> — 埼玉県の統制額（公定の上限料金）、2026/04/01から有効。<a href="../../../diretorio/ja/banhos.html">お風呂ディレクトリ</a>で読みました。東京には東京の料金があります。ゲームは読んだ料金を使い、それを明記します。'),
 ('<b>Café com chuveiro: pacote ¥590, chuveiro grátis, sala privativa</b> — lojas 快活CLUB lidas na página oficial em 09/12/2026 (Nagano/Niigata) no <a href="../../diretorio/banhos.html">diretório de banhos e cafés</a>. A noite inteira no café é estimativa ○; o chuveiro grátis é fato ●.',
  '<b>Shower cafe: ¥590 pack, free shower, private booth</b> — 快活CLUB shops read on the official page on 09/12/2026 (Nagano/Niigata) in the <a href="../../../diretorio/en/banhos.html">baths and cafes directory</a>. The whole night at the cafe is an estimate ○; the free shower is fact ●.',
  '<b>シャワーカフェ：パック ¥590、シャワー無料、個室あり</b> — 快活CLUBの店舗を2026/12/09に公式ページで確認（長野・新潟）、<a href="../../../diretorio/ja/banhos.html">お風呂とカフェのディレクトリ</a>に記録。カフェで一晩は推定値○、シャワー無料は事実●です。'),
 ('Todo o resto — trem, onigiri, cápsula, hostel, bico — é <b>estimativa declarada ○</b>: número redondo do jogo, nunca apresentado como preço conferido.',
  'Everything else — train, onigiri, capsule, hostel, side gig — is a <b>declared estimate ○</b>: a round number from the game, never presented as a checked price.',
  'それ以外——電車、おにぎり、カプセル、ホステル、バイト——はすべて<b>明記した推定値○</b>です。ゲームの丸い数字で、確認済み価格として出すことはありません。'),
 ('A cidade sorteia imprevistos honestos: chuva, desconto, moeda no chão. Energia zerada cobra pedágio no dia seguinte. Termine no vermelho e a semana acaba mais cedo.',
  'The city deals out honest mishaps: rain, a discount, a coin on the ground. Zero energy charges a toll the next day. Finish in the red and the week ends early.',
  '街は正直なハプニングを配ります。雨、割引、道端の小銭。体力がゼロになれば、翌日にツケが回ります。赤字で終われば、1週間はそこで終了です。'),
 # JS: modos
 ('nome: "Um dia só"', 'nome: "One day only"', 'nome: "1日だけ"'),
 ('nome: "A semana apertada"', 'nome: "The tight week"', 'nome: "カツカツの1週間"'),
 ('nome: "Semana com folga"', 'nome: "Week with breathing room"', 'nome: "少し余裕のある1週間"'),
 # JS: manhã
 ('rotulo:"manhã", titulo:"Acordou. E o café da manhã?"',
  'rotulo:"morning", titulo:"You’re up. Breakfast?"',
  'rotulo:"朝", titulo:"起きた。朝ごはんはどうする？"'),
 ('texto:"A cidade já está de pé. O estômago também. Comer bem agora segura a energia até a noite — pular cobra depois."',
  'texto:"The city is already on its feet. So is your stomach. Eating well now holds your energy until night — skipping charges interest later."',
  'texto:"東京はもう起きています。胃袋も起きています。朝しっかり食べれば夜まで体力がもちます。抜けば、ツケは後で請求されます。"'),
 ('nome:"Mercado: ovos + leite", desc:"Pacote de ovos e caixa de leite. Rende 3 manhãs na despensa."',
  'nome:"Supermarket: eggs + milk", desc:"A pack of eggs and a carton of milk. Covers 3 mornings from the pantry."',
  'nome:"スーパー：卵と牛乳", desc:"卵のパックと牛乳1本。備蓄で朝3回分まかなえます。"'),
 ('fonteTxt:"● ovos ¥314 + leite ¥248 — varejo oficial e-Stat, Saitama, out/2026"',
  'fonteTxt:"● eggs ¥314 + milk ¥248 — official e-Stat retail, Saitama, Oct 2026"',
  'fonteTxt:"● 卵 ¥314 + 牛乳 ¥248 — e-Stat公式小売、さいたま市、2026年10月"'),
 ('nome:"Onigiri da loja de conveniência", desc:"Um triângulo de arroz, comido andando."',
  'nome:"Convenience-store onigiri", desc:"One rice triangle, eaten on the move."',
  'nome:"コンビニのおにぎり", desc:"おにぎりひとつ、歩きながら胃袋へ。"'),
 ('nome:"Pular o café", desc:"Água da torneira e coragem. A energia sente."',
  'nome:"Skip breakfast", desc:"Tap water and sheer willpower. Your energy has opinions about this."',
  'nome:"朝食はスキップ", desc:"水と気合。体力が心配そうに見ています。"'),
 ('fonteTxt:"○ grátis, e o corpo sabe"', 'fonteTxt:"○ free, and the body knows"', 'fonteTxt:"○ 無料、でも体は知っている"'),
 # JS: andar
 ('rotulo:"deslocamento", titulo:"Atravessar a cidade"',
  'rotulo:"getting around", titulo:"Crossing the city"',
  'rotulo:"移動", titulo:"東京を横断する"'),
 ('texto:"O compromisso é do outro lado de Tóquio. Trem é rápido e cobra; a pé é grátis e cobra de outro jeito."',
  'texto:"Your errand is across Tokyo. The train is fast and charges; walking is free and bills your legs instead."',
  'texto:"用事は東京の反対側。電車は早いがお金が減ります。歩きは無料だが、体力が請求されます。"'),
 ('nome:"Trem, um trecho", desc:"Senta, olha a cidade passar, chega inteiro."',
  'nome:"Train, one ride", desc:"Sit back, watch the city slide by, arrive in one piece."',
  'nome:"電車ひと乗り", desc:"座って流れる街を眺める。無事に到着。"'),
 ('nome:"A pé, vendo a cidade", desc:"Uma hora de rua, vitrine e desvio bonito. As pernas pagam."',
  'nome:"Walk, seeing the city", desc:"An hour of streets, shop windows and pretty detours. Your legs foot the bill."',
  'nome:"街を見ながら歩く", desc:"1時間の通りと寄り道。足が代金を支払います。"'),
 ('nome:"Passe do dia", desc:"Trem o dia todo sem pensar. Sobra fôlego pra noite."',
  'nome:"Day pass", desc:"Trains all day without thinking twice. Energy left for the night."',
  'nome:"1日乗車券", desc:"一日中乗り降り自由。夜の体力を温存できます。"'),
 # JS: tarde
 ('rotulo:"tarde", titulo:"A tarde é sua. E agora?"',
  'rotulo:"afternoon", titulo:"The afternoon is yours. Now what?"',
  'rotulo:"午後", titulo:"午後は自由。さて、どうする？"'),
 ('texto:"Diversão, descanso ou um bico pra reforçar o bolso. A semana inteira é feita dessas tardes."',
  'texto:"Fun, rest, or a side gig to refill the wallet. The whole week is built out of afternoons like this."',
  'texto:"遊び、休息、あるいは財布を補うバイト。1週間は、こういう午後の積み重ねでできています。"'),
 ('nome:"Bico: entregar panfletos", desc:"Três horas na esquina movimentada. O bolso agradece, o corpo nem tanto."',
  'nome:"Side gig: handing out flyers", desc:"Three hours on a busy corner. Your wallet is grateful; your body, less so."',
  'nome:"バイト：チラシ配り", desc:"忙しい交差点で3時間。財布は潤うが、体はすり減ります。"'),
 ('fonteTxt:"○ ganho estimado"', 'fonteTxt:"○ estimated earnings"', 'fonteTxt:"○ 推定の稼ぎ"'),
 ('nome:"Parque e banco na sombra", desc:"Deita, olha o céu entre os prédios, recarrega de graça."',
  'nome:"Park bench in the shade", desc:"Lie back, frame the sky between the buildings, recharge for free."',
  'nome:"木陰の公園ベンチ", desc:"横になれば、ビルの間の空。無料で急速チャージ。"'),
 ('nome:"Museu pequeno", desc:"Uma exposição, ar-condicionado e cabeça cheia de ideia boa."',
  'nome:"Small museum", desc:"An exhibition, air-conditioning, and a head full of good ideas."',
  'nome:"小さな美術館", desc:"展示とエアコン。頭の中だけ、いいアイデアでいっぱいに。"'),
 ('nome:"Fliperama", desc:"Fichas, luz neon e a ilusão de que a próxima é a boa."',
  'nome:"Arcade", desc:"Coins, neon light, and the comforting illusion that the next one is the good one."',
  'nome:"ゲームセンター", desc:"コインとネオン。次こそ当たりだという心地よい幻想。"'),
 # JS: noite
 ('rotulo:"noite", titulo:"Banho e cama: onde a noite acontece?"',
  'rotulo:"night", titulo:"Bath and bed: where does the night happen?"',
  'rotulo:"夜", titulo:"風呂とベッド：今夜はどこで？"'),
 ('texto:"A decisão que manda no orçamento. Banho de verdade e cama de verdade custam; improviso cobra em energia."',
  'texto:"The decision that rules the budget. A real bath and a real bed cost real money; improvising charges your energy instead."',
  'texto:"予算を左右する最大の決断。まともな風呂とベッドは高くつきます。即興で済ませれば、体力が請求されます。"'),
 ('nome:"Hostel, cama em dormitório", desc:"Banho, cama e gente do mundo inteiro roncando junto."',
  'nome:"Hostel dorm bed", desc:"A bath, a bed, and a symphony of snoring from all over the world."',
  'nome:"ホステルのドミトリーベッド", desc:"風呂、ベッド、そして世界中から集まった人々のいびき合唱団。"'),
 ('nome:"Hotel cápsula", desc:"Uma gaveta com luz, TV e silêncio. Dorme como astronauta pobre."',
  'nome:"Capsule hotel", desc:"A drawer with light, TV and silence. Sleep like a broke astronaut."',
  'nome:"カプセルホテル", desc:"光る引き出し、テレビ、そして静寂。金欠の宇宙飛行士のように眠る。"'),
 ('nome:"Noite no café com chuveiro", desc:"Sala privativa, chuveiro grátis, poltrona que reclina. O clássico de quem mora na cidade sem morar."',
  'nome:"Night at the shower cafe", desc:"Private booth, free shower, reclining seat. The classic of living in the city without living there."',
  'nome:"シャワーカフェで一晩", desc:"個室、無料シャワー、リクライニングシート。住んでないのに住んでる風——東京の定番。"'),
 ('fonteTxt:"○ noite estimada · ● chuveiro grátis e privativa lidos em 09/12/2026"',
  'fonteTxt:"○ night estimated · ● free shower and private booth read on 09/12/2026"',
  'fonteTxt:"○ 一晩は推定 · ● シャワー無料と個室は2026/12/09に確認"'),
 ('nome:"Sentō + banco do parque", desc:"Banho de verdade na casa de banho pública, depois o banco mais honesto do bairro."',
  'nome:"Sentō + park bench", desc:"A proper bath at the public bathhouse, then the most honest bench in the neighborhood."',
  'nome:"銭湯＋公園ベンチ", desc:"銭湯で本物の湯に浸かり、あとは街でいちばん正直なベンチへ。"'),
 ('fonteTxt:"● sentō ¥550 — tarifa oficial de Saitama desde 01/04/2026 (diretório da casa)"',
  'fonteTxt:"● sentō ¥550 — official Saitama fare since 01/04/2026 (house directory)"',
  'fonteTxt:"● 銭湯 ¥550 — 埼玉の公定料金、2026/04/01から（家のディレクトリ）"'),
 ('nome:"Só o banco do parque", desc:"Sem banho, sem cama. A cidade empresta o banco e cobra o resto."',
  'nome:"Park bench only", desc:"No bath, no bed. The city lends you the bench and charges for the rest."',
  'nome:"公園ベンチのみ", desc:"風呂もベッドもなし。街がベンチを貸して、残りは体力で回収します。"'),
 ('fonteTxt:"○ grátis, e amanhã você sente"', 'fonteTxt:"○ free, and tomorrow you’ll feel it"', 'fonteTxt:"○ 無料、でも明日こたえる"'),
 ('fonteTxt:"○ estimativa declarada"', 'fonteTxt:"○ declared estimate"', 'fonteTxt:"○ 明記した推定値"'),
 ('fonteTxt:"○ grátis"', 'fonteTxt:"○ free"', 'fonteTxt:"○ 無料"'),
 # JS: eventos
 ('nome:"Chuva de repente", texto:"O céu fecha sem avisar. Quem andou a pé chega molhado; quem tinha passe, só olha."',
  'nome:"Sudden rain", texto:"The sky closes without warning. Whoever walked arrives soaked; whoever had a pass just watches."',
  'nome:"突然の雨", texto:"予報なしに空が閉じます。歩いた人はずぶ濡れ、乗車券の人は眺めるだけ。"'),
 ('return "Energia −10: roupa molhada, humor idem."',
  'return "Energy −10: wet clothes, damp mood."',
  'return "体力 −10：濡れた服、湿った気分。"'),
 ('return "Você estava coberto. A chuva virou paisagem."',
  'return "You were covered. The rain became scenery."',
  'return "屋根の下でした。雨はただの景色に。"'),
 ('nome:"Moeda no chão", texto:"Brilho no asfalto perto da estação: uma moeda de ¥100 esperando dono."',
  'nome:"Coin on the ground", texto:"A glint on the asphalt near the station: a ¥100 coin waiting for an owner."',
  'nome:"道端の小銭", texto:"駅近くの舗装の上で光るもの。持ち主を待つ¥100硬貨です。"'),
 ('return "+¥100 no bolso."', 'return "+¥100 in your pocket."', 'return "+¥100、ポケットへ。"'),
 ('nome:"Bentō com desconto", texto:"A loja marca o bentō da noite com etiqueta de desconto. Jantar resolvido por metade do caminho."',
  'nome:"Discounted bentō", texto:"The shop marks tonight’s bentō down. Dinner solved halfway."',
  'nome:"割引弁当", texto:"店が今夜の弁当に値下げシールを貼りました。夕食の半分が解決。"'),
 ('return "−¥200, energia +10. Etiqueta salvadora."',
  'return "−¥200, energy +10. The saving label."',
  'return "−¥200、体力 +10。救いの値下げシール。"'),
 ('return "Sem nem ¥200 pra etiqueta. A vitrine fica pra outro dia."',
  'return "Not even ¥200 for the label. The window waits for another day."',
  'return "¥200の値下げ分すら足りません。ショーケースはまた今度。"'),
 ('nome:"Trem atrasado", texto:"Anúncio na plataforma, todo mundo suspira junto. Vinte minutos parados."',
  'nome:"Delayed train", texto:"A platform announcement, everyone sighs together. Twenty minutes standing still."',
  'nome:"電車の遅延", texto:"ホームのアナウンス、みんなでため息。20分立ちっぱなし。"'),
 ('return "Energia −6 de espera em pé."',
  'return "Energy −6 from the standing wait."',
  'return "体力 −6：立ち待ちの代金。"'),
 ('nome:"Arroz em oferta no mercado", texto:"Saco de 5 kg na prateleira da entrada, preço da cesta da casa. Pra quem tem onde cozinhar, é ouro; pra você, é peso."',
  'nome:"Rice on offer at the market", texto:"A 5 kg bag on the entrance shelf, at the house-basket price. Gold if you have somewhere to cook; for you, it’s just weight."',
  'nome:"スーパーで米が特売", texto:"入口の棚に5 kgの袋、家のバスケットの価格。自炊できる人には金、あなたにはただの重り。"'),
 ('return "Você olha, faz a conta e segue. Sem cozinha, o saco é só bonito."',
  'return "You look, do the math and move on. No kitchen, the bag is just pretty."',
  'return "見て、計算して、立ち去ります。キッチンがなければ、袋はただ綺麗なだけ。"'),
 ('nome:"Convite inesperado", texto:"Um conhecido de conhecido chama pra um chá no parque. Conversa boa não custa nada."',
  'nome:"Surprise invitation", texto:"A friend of a friend invites you for tea in the park. Good conversation costs nothing."',
  'nome:"突然のお誘い", texto:"友だちの友だちが公園のお茶に誘ってくれました。いいおしゃべりはタダ。"'),
 ('return "Energia +8. Gente também alimenta."',
  'return "Energy +8. People feed you too."',
  'return "体力 +8。人も栄養になります。"'),
 ('nome:"Dor nas costas", texto:"A noite mal dormida cobra no meio da tarde, sem desconto."',
  'nome:"Back pain", texto:"The badly slept night charges you mid-afternoon, no discount."',
  'nome:"腰の痛み", texto:"昨夜の寝床のツケが午後に請求書を持ってきました。割引なし。"'),
 ('return "Energia −8. O banco de ontem mandou lembranças."',
  'return "Energy −8. Yesterday’s bench sends its regards."',
  'return "体力 −8。昨日のベンチからよろしくとのことです。"'),
 ('return "Você alonga, respira e segue. Dessa vez passou."',
  'return "You stretch, breathe and move on. This time it passed."',
  'return "伸びをして、深呼吸して、出発。今回はうまく逃げ切りました。"'),
 # JS: opções condicionais
 ('nome:"Procurar bico e não achar", desc:"Hoje a esquina já tem gente demais. Volta de mão vazia."',
  'nome:"Hunt for a gig, find none", desc:"The corner already has too many people today. You come back empty-handed."',
  'nome:"バイトを探すが、見つからない", desc:"今日は交差点に人が多すぎます。手ぶらで引き返します。"'),
 ('fonteTxt:"○ bico não é todo dia"', 'fonteTxt:"○ gigs aren’t every day"', 'fonteTxt:"○ バイトは毎日あるわけじゃない"'),
 ('nome:"Ovos e leite da despensa", desc:"Já está pago. Cozinha, come sentado, sai gente."',
  'nome:"Pantry eggs and milk", desc:"Already paid for. Cook, eat sitting down, leave human."',
  'nome:"備蓄の卵と牛乳", desc:"支払い済み。作って、座って食べて、人間に戻って出発。"'),
 ('fonteTxt:"● já pago: ovos ¥314 + leite ¥248 (e-Stat, Saitama, out/2026)"',
  'fonteTxt:"● already paid: eggs ¥314 + milk ¥248 (e-Stat, Saitama, Oct 2026)"',
  'fonteTxt:"● 支払い済み：卵 ¥314 + 牛乳 ¥248（e-Stat、さいたま市、2026年10月）"'),
 ('fase:"imprevisto"', 'fase:"mishap"', 'fase:"ハプニング"'),
 ('fase:"manhã", nome:"Corpo cobrou: acordou quebrado e perdeu a manhã"',
  'fase:"morning", nome:"The body charged: woke up broken and lost the morning"',
  'fase:"朝", nome:"体が請求：起き上がれず、朝を失った"'),
 # JS: estilos
 ('cafe:"Morador de café com chuveiro"', 'cafe:"Shower-Cafe Dweller"', 'cafe:"シャワーカフェ住人"'),
 ('banco:"Filósofo do banco de parque"', 'banco:"Park-Bench Philosopher"', 'banco:"公園ベンチの哲学者"'),
 ('sento:"Devoto do sentō"', 'sento:"Sentō Devotee"', 'sento:"銭湯信者"'),
 ('hostel:"Cidadão do dormitório"', 'hostel:"Dorm Citizen"', 'hostel:"ドミトリーの住人"'),
 ('capsula:"Astronauta de gaveta"', 'capsula:"Drawer Astronaut"', 'capsula:"引き出し宇宙飛行士"'),
 ('bico:"Panfleteiro profissional"', 'bico:"Professional Flyer-Hander"', 'bico:"プロのチラシ配り"'),
 ('andarilho:"Andarilho de Tóquio"', 'andarilho:"Tokyo Walker"', 'andarilho:"東京ウォーカー"'),
 ('mercado:"Economista da despensa"', 'mercado:"Pantry Economist"', 'mercado:"備蓄の経済学者"'),
 ('despensa:"Economista da despensa"', 'despensa:"Pantry Economist"', 'despensa:"備蓄の経済学者"'),
 ('cultura:"Turista de museu pequeno"', 'cultura:"Small-Museum Tourist"', 'cultura:"小さな美術館の観光客"'),
 ('fliperama:"Caçador de ficha"', 'fliperama:"Coin Hunter"', 'fliperama:"コインハンター"'),
 ('parque:"Sócio do banco na sombra"', 'parque:"Shade-Bench Member"', 'parque:"木陰ベンチの常連"'),
 ('passe:"Dono do passe do dia"', 'passe:"Day-Pass Owner"', 'passe:"1日乗車券オーナー"'),
 ('trem:"Passageiro exemplar"', 'trem:"Exemplary Passenger"', 'trem:"模範的乗客"'),
 ('konbini:"Cliente fiel da conveniência"', 'konbini:"Convenience-Store Loyal"', 'konbini:"コンビニ愛好家"'),
 ('jejum:"Monge do jejum urbano"', 'jejum:"Urban Fasting Monk"', 'jejum:"都会の断食僧"'),
 ('return mapa[topo] || "Sobrevivente discreto";',
  'return mapa[topo] || "Discreet Survivor";',
  'return mapa[topo] || "慎ましきサバイバー";'),
 # JS: veredito
 ('titulo:"A cidade venceu no dia "+s.dia',
  'titulo:"The city won on day "+s.dia',
  'titulo:"東京の勝ち（"+s.dia+"日目）"'),
 ('texto:"O bolso zerou e passou do zero. Tóquio não perdoa quem dorme em cama cara com orçamento de banco de parque. Tenta de novo: café com chuveiro e sentō são seus amigos."',
  'texto:"The wallet hit zero and kept going. Tokyo doesn’t forgive an expensive bed on a park-bench budget. Try again: the shower cafe and the sentō are your friends."',
  'texto:"所持金がゼロを通り過ぎました。ベンチ暮らしの予算で高いベッドに泊まる贅沢を、東京は許してくれません。もう一度挑戦を。シャワーカフェと銭湯が味方です。"'),
 ('var nota = sobrou >= s.granaInicial*0.35 ? "e ainda sobrou pra comemorar" : sobrou >= 500 ? "com o bolso respirando" : "no fio da navalha, mas de pé";',
  'var nota = sobrou >= s.granaInicial*0.35 ? "with money left to celebrate" : sobrou >= 500 ? "with the wallet still breathing" : "on a knife edge, but standing";',
  'var nota = sobrou >= s.granaInicial*0.35 ? "祝杯の分まで残して" : sobrou >= 500 ? "財布がかすかに呼吸しながら" : "ギリギリ、でも立ったまま";'),
 ('titulo:"Sobreviveu "+(s.diasTotal===1?"ao dia":"à semana")+" "+nota',
  'titulo:"Survived the "+(s.diasTotal===1?"day":"week")+" "+nota',
  'titulo:(s.diasTotal===1?"1日":"1週間")+"を生き抜いた、"+nota'),
 ('texto:"Terminou com ¥"+sobrou.toLocaleString("ja-JP")+" de ¥"+s.granaInicial.toLocaleString("ja-JP")+" e energia "+s.energia+"/100. Estilo de sobrevivência: "+estilo.toLowerCase()+"."',
  'texto:"Finished with ¥"+sobrou.toLocaleString("ja-JP")+" of ¥"+s.granaInicial.toLocaleString("ja-JP")+" and energy "+s.energia+"/100. Survival style: "+estilo+"."',
  'texto:"¥"+s.granaInicial.toLocaleString("ja-JP")+"のうち¥"+sobrou.toLocaleString("ja-JP")+"を残し、体力"+s.energia+"/100でフィニッシュ。生き抜き方は「"+estilo+"」。"'),
 # JS: tela
 ('"Dia " + jogo.dia + " de " + jogo.diasTotal',
  '"Day " + jogo.dia + " of " + jogo.diasTotal',
  'jogo.dia + "日目 / 全" + jogo.diasTotal + "日"'),
 ('" de " + yen(jogo.granaInicial)', '" of " + yen(jogo.granaInicial)', '" / " + yen(jogo.granaInicial)'),
 ('"Despensa: <b>" + jogo.despensa + " manhã(s)</b> de ovos e leite já pagas."',
  '"Pantry: <b>" + jogo.despensa + " morning(s)</b> of eggs and milk already paid for."',
  '"備蓄：卵と牛乳の朝食 <b>" + jogo.despensa + "回分</b>、支払い済み。"'),
 ('<b>Dia "+d.dia+" · "+d.fase+"</b>',
  '<b>Day "+d.dia+" · "+d.fase+"</b>',
  '<b>"+d.dia+"日目 · "+d.fase+"</b>'),
 (">DIA '+jogo.dia", ">DAY '+jogo.dia", ">'+jogo.dia+'日目'"),
 ('(op.energia>0?"energia +"+op.energia:op.energia<0?"energia "+op.energia:"energia ±0") + (semGrana?" · não cabe no bolso":"")',
  '(op.energia>0?"energy +"+op.energia:op.energia<0?"energy "+op.energia:"energy ±0") + (semGrana?" · doesn’t fit the wallet":"")',
  '(op.energia>0?"体力 +"+op.energia:op.energia<0?"体力 "+op.energia:"体力 ±0") + (semGrana?" · 予算オーバー":"")'),
 (">IMPREVISTO · '+", ">MISHAP · '+", ">ハプニング · '+"),
 ('"\\nSobrou " + yen(jogo.grana) + " de " + yen(jogo.granaInicial) + " · energia " + jogo.energia + "/100\\nEstilo: " + v.estilo',
  '"\\nLeft " + yen(jogo.grana) + " of " + yen(jogo.granaInicial) + " · energy " + jogo.energia + "/100\\nStyle: " + v.estilo',
  '"\\n残金 " + yen(jogo.grana) + " / " + yen(jogo.granaInicial) + " · 体力 " + jogo.energia + "/100\\n生き抜き方：" + v.estilo'),
 (">VEREDITO · '+", ">VERDICT · '+", ">判定 · '+"),
 ('>SOBROU<', '>LEFT<', '>残金<'),
 ('>DIAS<', '>DAYS<', '>日数<'),
 ('id="btnDeNovo">Jogar de novo<', 'id="btnDeNovo">Play again<', 'id="btnDeNovo">もう一度遊ぶ<'),
 ('id="btnCopiar">Copiar veredito<', 'id="btnCopiar">Copy verdict<', 'id="btnCopiar">判定をコピー<'),
 ('id="btnCompartilhar">Compartilhar<', 'id="btnCompartilhar">Share<', 'id="btnCompartilhar">シェア<'),
 ('recado("Veredito copiado. Cola onde quiser.")',
  'recado("Verdict copied. Paste it anywhere.")',
  'recado("判定をコピーしました。好きなところに貼ってください。")'),
 ('recado("Sem compartilhamento neste aparelho — veredito copiado.")',
  'recado("No sharing on this device — verdict copied instead.")',
  'recado("この端末ではシェアできないので、判定をコピーしました。")'),
 ('"Seu melhor até agora: sobrou <b>"+yen(m.grana)+"</b> em “"+m.modo+"” — "+m.estilo+"."',
  '"Your best so far: <b>"+yen(m.grana)+"</b> left in “"+m.modo+"” — "+m.estilo+"."',
  '"これまでのベスト：「"+m.modo+"」で残金 <b>"+yen(m.grana)+"</b> — "+m.estilo+"。"'),
]

# recorde salvo em outra língua (localStorage) é traduzido na exibição
BEST = {
 "en": {"Um dia só":"One day only","A semana apertada":"The tight week","Semana com folga":"Week with breathing room",
  "Morador de café com chuveiro":"Shower-Cafe Dweller","Filósofo do banco de parque":"Park-Bench Philosopher",
  "Devoto do sentō":"Sentō Devotee","Cidadão do dormitório":"Dorm Citizen","Astronauta de gaveta":"Drawer Astronaut",
  "Panfleteiro profissional":"Professional Flyer-Hander","Andarilho de Tóquio":"Tokyo Walker",
  "Economista da despensa":"Pantry Economist","Turista de museu pequeno":"Small-Museum Tourist",
  "Caçador de ficha":"Coin Hunter","Sócio do banco na sombra":"Shade-Bench Member",
  "Dono do passe do dia":"Day-Pass Owner","Passageiro exemplar":"Exemplary Passenger",
  "Cliente fiel da conveniência":"Convenience-Store Loyal","Monge do jejum urbano":"Urban Fasting Monk",
  "Sobrevivente discreto":"Discreet Survivor"},
 "ja": {"Um dia só":"1日だけ","A semana apertada":"カツカツの1週間","Semana com folga":"少し余裕のある1週間",
  "Morador de café com chuveiro":"シャワーカフェ住人","Filósofo do banco de parque":"公園ベンチの哲学者",
  "Devoto do sentō":"銭湯信者","Cidadão do dormitório":"ドミトリーの住人","Astronauta de gaveta":"引き出し宇宙飛行士",
  "Panfleteiro profissional":"プロのチラシ配り","Andarilho de Tóquio":"東京ウォーカー",
  "Economista da despensa":"備蓄の経済学者","Turista de museu pequeno":"小さな美術館の観光客",
  "Caçador de ficha":"コインハンター","Sócio do banco na sombra":"木陰ベンチの常連",
  "Dono do passe do dia":"1日乗車券オーナー","Passageiro exemplar":"模範的乗客",
  "Cliente fiel da conveniência":"コンビニ愛好家","Monge do jejum urbano":"都会の断食僧",
  "Sobrevivente discreto":"慎ましきサバイバー"},
}

def gerar(lang):
    html = open(os.path.join(RAIZ, FONTE), encoding="utf-8").read()
    idx = 1 if lang == "en" else 2
    faltando = []
    for linha in sorted(T, key=lambda l: -len(l[0])):
        if linha[0] not in html:
            faltando.append(linha[0][:70])
        html = html.replace(linha[0], linha[idx])
    if faltando:
        raise SystemExit(f"survive-tokyo/{lang}: frases PT não encontradas: {faltando}")
    html = html.replace("function pintaMelhor(){",
        "var BEST=" + json.dumps(BEST[lang], ensure_ascii=False) + ";\nfunction pintaMelhor(){", 1)
    html = html.replace('"+m.modo+"', '"+(BEST[m.modo]||m.modo)+"')
    html = html.replace('"+m.estilo+"', '"+(BEST[m.estilo]||m.estilo)+"')
    html = re.sub(r'<nav class="agxnav".*?</nav>', nav(lang), html, count=1, flags=re.S)
    html = re.sub(r'<div class="agxfoot">.*?</div>', FOOT[lang], html, count=1, flags=re.S)
    html = html.replace("</head>", '<meta name="agx-build" content="2026-12-12">\n</head>', 1)
    destino = os.path.join(RAIZ, "casa", lang, "survive-tokyo", "index.html")
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    open(destino, "w", encoding="utf-8").write(html)
    return destino

def hash_fonte():
    return hashlib.sha256(open(os.path.join(RAIZ, FONTE), "rb").read()).hexdigest()

if __name__ == "__main__":
    if "--check" in sys.argv:
        estado = json.load(open(ESTADO, encoding="utf-8"))
        if estado.get("survive-tokyo") != hash_fonte():
            print("VERSÃO VELHA: survive-tokyo — rode casa/survive_tokyo_linguas.py e revise EN/JP")
            sys.exit(1)
        print("survive-tokyo EN/JP em dia com a fonte PT")
    else:
        for lang in ("en", "ja"):
            print("gerado", gerar(lang))
        json.dump({"survive-tokyo": hash_fonte()}, open(ESTADO, "w", encoding="utf-8"), indent=1)
        print("estado gravado", ESTADO)
