#!/usr/bin/env python3
"""CAN MY DOG COME? (sala pet) nativo JP/EN a partir da mesma fonte PT.

Dado/função idênticos nas três línguas; só a moldura escrita é nativa
por língua (rascunho de olho gratuito da frota, revisado — 12/12/2026).
Vereditos/citações oficiais idênticos; selos EN CAN/CAN'T/NOT STATED,
JP できる/できない/記載なし. NÃO DIZ continua NÃO DIZ.
Uso: python3 casa/pet_linguas.py [--check]
--check falha se a fonte PT mudou sem regenerar (vigia de versão velha).
"""
import hashlib, json, os, re, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
import pwa_salas  # noqa: E402  versão do ícone mora lá (VERSAO_ICONE)
ESTADO = os.path.join(RAIZ, "casa", "pet-linguas-estado.json")
FONTE = "casa/pet/index.html"

def header(lang):
    if lang == "en":
        links = ('<a href="../">Home</a><a href="../#salas">Rooms</a>'
                 '<a class="on" aria-current="page" href="./">Pet</a>'
                 '<a href="../cards/">Cards</a><a href="../contador/">Count It</a>'
                 '<a href="../timer/">Time It</a>'
                 '<a href="../../../diretorio/en/michi-no-eki.html">Stations</a>'
                 '<a href="../../../diretorio/en/banhos.html">Baths</a>'
                 '<a href="../placar/">Scoreboard</a>'
                 '<a class="emp" href="../../../empresa/" title="For companies">Companies ↗</a>')
        sel = ('<span class="langsel"><a href="../../pet/">PT</a>'
               '<a class="on" aria-current="true" href="./">EN</a>'
               '<a href="../../ja/pet/">日本語</a></span>')
        aria = "AGAINDEX navigation"
    else:
        links = ('<a href="../">ホーム</a><a href="../#salas">部屋</a>'
                 '<a class="on" aria-current="page" href="./">ペット</a>'
                 '<a href="../cards/">カード</a><a href="../contador/">COUNT IT</a>'
                 '<a href="../timer/">TIME IT</a>'
                 '<a href="../../../diretorio/ja/michi-no-eki.html">道の駅</a>'
                 '<a href="../../../diretorio/ja/banhos.html">お風呂</a>'
                 '<a href="../placar/">スコア</a>'
                 '<a class="emp" href="../../../empresa/ja/" title="企業向け">企業向け ↗</a>')
        sel = ('<span class="langsel"><a href="../../pet/">PT</a>'
               '<a href="../../en/pet/">EN</a>'
               '<a class="on" aria-current="true" href="./">日本語</a></span>')
        aria = "AGAINDEX ナビゲーション"
    return ('<header class="top"><div class="topin">\n'
            '<a class="logo" href="../">AGAINDEX<b>.</b></a>\n'
            f'<nav aria-label="{aria}">{links}</nav>\n{sel}\n</div></header>')

def footnav(lang):
    if lang == "en":
        return ('<div class="footnav"><a href="../">← Back home</a>'
                '<a href="../cards/">COLLECT IT</a><a href="../contador/">COUNT IT</a>'
                '<a href="../timer/">TIME IT</a>'
                '<a href="../../../diretorio/en/michi-no-eki.html">Stations</a>'
                '<a href="../../../diretorio/en/banhos.html">Baths</a></div>')
    return ('<div class="footnav"><a href="../">← ホームへ戻る</a>'
            '<a href="../cards/">COLLECT IT</a><a href="../contador/">COUNT IT</a>'
            '<a href="../timer/">TIME IT</a>'
            '<a href="../../../diretorio/ja/michi-no-eki.html">道の駅</a>'
            '<a href="../../../diretorio/ja/banhos.html">お風呂</a></div>')

# moldura nativa: (texto PT exato, EN, JP) — JP escrito primeiro
TABELA = [
 ('<html lang="pt-BR">', '<html lang="en">', '<html lang="ja">'),
 ('<title>CAN MY DOG COME? · VAI COMIGO? — a sala pet · AGAINDEX</title>',
  '<title>CAN MY DOG COME? — the pet room · AGAINDEX</title>',
  '<title>CAN MY DOG COME? 一緒に行ける？ — ペットの部屋 · AGAINDEX</title>'),
 ('content="Onde o seu cachorro pode entrar no Japão — PODE, NÃO PODE ou NÃO DIZ, provado na página oficial de cada lugar, com citação e data. Mapa, bolso, ano do bicho e carteirinha só no seu aparelho."',
  'content="Where your dog can go in Japan — CAN, CAN’T or NOT STATED, proven on each place’s official page with quote and date. Map, wallet, the dog’s year and a pet card that lives only on your device."',
  'content="日本のどこに犬と入れるか — できる・できない・記載なし。各場所の公式ページの引用と日付で証明します。地図、お財布、犬の一年、端末の中だけの手帳。"'),
 ('og:title" content="CAN MY DOG COME? · VAI COMIGO? — a sala pet · AGAINDEX"',
  'og:title" content="CAN MY DOG COME? — the pet room · AGAINDEX"',
  'og:title" content="CAN MY DOG COME? 一緒に行ける？ — ペットの部屋 · AGAINDEX"'),
 # hero
 ('A SALA DE QUEM TEM BICHO · PORTA Nº 12',
  'THE ROOM FOR PEOPLE WITH PETS · DOOR No. 12',
  'ペットと暮らす人の部屋 · 12番の扉'),
 ('<h1>VAI COMIGO?</h1>', '<h1>CAN MY DOG COME?</h1>', '<h1>一緒に行ける？</h1>'),
 ('Onde o seu cachorro pode entrar — provado na página oficial de cada\n  lugar, com a citação do lado. O que a página oficial não diz, a sala\n  marca <b>NÃO DIZ</b>. Nunca chuta.',
  'Where your dog can actually go in — proven on each place’s official page, with the quote right beside it. What the official page doesn’t say, this room marks <b>NOT STATED</b>. It never guesses.',
  '愛犬と入れる場所を、各場所の公式ページで証明します。引用はすぐ横に。公式ページに書かれていないことは、この部屋は<b>記載なし</b>と印します。当てずっぽうはしません。'),
 ('estações perguntadas sobre cachorro', 'stations asked about dogs', '犬について聞いた道の駅'),
 ('PODE provados', 'proven CAN', 'できる（証明済み）'),
 ('<b id="c-naopode">0</b> NÃO PODE', '<b id="c-naopode">0</b> CAN’T', '<b id="c-naopode">0</b> できない'),
 ('o resto: <b>NÃO DIZ</b>', 'the rest: <b>NOT STATED</b>', '残りは<b>記載なし</b>'),
 ('aria-label="Nesta sala"', 'aria-label="In this room"', 'aria-label="この部屋の中"'),
 ('1 · O mapa', '1 · The map', '1 · 地図'),
 ('2 · O bolso', '2 · The wallet', '2 · お財布'),
 ('<a href="#pode-ir">3 · Pode ir comigo?</a>', '<a href="#pode-ir">3 · Can my dog come?</a>', '<a href="#pode-ir">3 · 一緒に行ける？</a>'),
 ('4 · O ano do bicho', '4 · The dog’s year', '4 · 犬の一年'),
 ('5 · A carteirinha', '5 · The pet card', '5 · うちの子の手帳'),
 ('7 · As listas', '7 · The lists', '7 · リスト'),
 ('alt="O mascote da casa segurando a guia do cachorro diante de um dog run numa estação de estrada, com a placa CAN MY DOG COME?"',
  'alt="The house mascot holding a dog’s leash in front of a dog run at a roadside station, with a CAN MY DOG COME? sign"',
  'alt="道の駅のドッグランの前で犬のリードを持つ家のマスコット。CAN MY DOG COME? の看板"'),
 # 1 mapa
 ('<span class="n">1</span>O MAPA', '<span class="n">1</span>THE MAP', '<span class="n">1</span>地図'),
 ('Arraste, aproxime e toque num ponto. Verde = o oficial\n  diz que pode (com a prova). Vermelho = o oficial diz que não pode.\n  Cinza = a gente perguntou e a página oficial não diz. O robô lê estações\n  novas toda semana — o que ele acabou de ler entra aqui sozinho, com selo\n  NOVO. Posição aproximada: o município.',
  'Drag, zoom and tap a point. Green = the official page says dogs can come (with the proof). Red = it says they can’t. Grey = we asked and the official page doesn’t say. The robot reads new stations every week — what it just read appears here by itself, marked NEW. Position is approximate: the municipality.',
  'ドラッグして、拡大して、点をタップ。緑＝公式ページが「できる」と言っている（証明つき）。赤＝「できない」。灰色＝聞いてみたけれど、公式ページに書かれていない。ロボットは毎週新しい道の駅を読み、読んだばかりのものは「新着」の印つきでここに現れます。位置はおよそ自治体です。'),
 ('Chegou estação nova!', 'A new station just landed!', '新しい道の駅が来たよ！'),
 ('aria-label="Aproximar o mapa"', 'aria-label="Zoom the map in"', 'aria-label="地図を拡大"'),
 ('aria-label="Afastar o mapa"', 'aria-label="Zoom the map out"', 'aria-label="地図を縮小"'),
 ('<button id="zreset">Voltar</button>', '<button id="zreset">Reset</button>', '<button id="zreset">戻す</button>'),
 ('aria-label="Filtrar pontos do mapa"', 'aria-label="Filter map points"', 'aria-label="地図の点を絞り込む"'),
 ('<button data-filtro="todos" class="on">Todos</button>',
  '<button data-filtro="todos" class="on">All</button>',
  '<button data-filtro="todos" class="on">すべて</button>'),
 ('<button data-filtro="pode">PODE</button>',
  '<button data-filtro="pode">CAN</button>',
  '<button data-filtro="pode">できる</button>'),
 ('<button data-filtro="naopode" class="np">NÃO PODE</button>',
  '<button data-filtro="naopode" class="np">CAN’T</button>',
  '<button data-filtro="naopode" class="np">できない</button>'),
 ('<button data-filtro="naodiz" class="nd">NÃO DIZ</button>',
  '<button data-filtro="naodiz" class="nd">NOT STATED</button>',
  '<button data-filtro="naodiz" class="nd">記載なし</button>'),
 ('></span>PODE', '></span>CAN', '></span>できる'),
 ('></span>NÃO PODE', '></span>CAN’T', '></span>できない'),
 ('></span>NÃO DIZ</span>', '></span>NOT STATED</span>', '></span>記載なし</span>'),
 # 2 bolso
 ('<span class="n">2</span>O BOLSO', '<span class="n">2</span>THE WALLET', '<span class="n">2</span>お財布'),
 ('Quanto custa um cachorro — a vida inteira dele. Número\n  de estimativa do setor, com a fonte do lado; a sala não inventa custo.',
  'What a dog costs — its whole life. An industry estimate, with the source beside it; this room doesn’t invent costs.',
  '犬にいくらかかるか — 一生分です。業界の推計で、出典はすぐ横に。この部屋は費用を作り話しません。'),
 ('QUANTO CUSTA UM CACHORRO? · A VIDA INTEIRA',
  'WHAT DOES A DOG COST? · A WHOLE LIFE',
  '犬の一生にいくらかかる？'),
 ('<div class="num">¥2.780.000</div>', '<div class="num">¥2,780,000</div>', '<div class="num">¥278万</div>'),
 ('Estimativa média do setor (¥278万) para um cão, do primeiro dia ao último —\nconta da pesquisa da casa, rotulada como estimativa.\nUm gato sai por ≈ ¥1.800.000 (¥180万), na mesma estimativa. É a conta que ninguém faz antes de pegar —\n    a sala faz.',
  'The industry’s average estimate (¥2.78 million) for a dog, from the first day to the last — labelled as an estimate. A cat comes to ≈ ¥1,800,000 in the same estimate. It’s the bill nobody adds up before getting one — this room does.',
  '業界の平均推計で、犬は最初から最後まで約278万円（推計と明記）。猫は同じ推計で約180万円。お迎えする前に誰も計算しない請求書を、この部屋が計算します。'),
 ('¥5.257<span style="font-size:14px">/mês</span>',
  '¥5,257<span style="font-size:14px">/month</span>',
  '¥5,257<span style="font-size:14px">/月</span>'),
 ('Comida e petisco de um cão, média nacional.\n      Gato: ¥4.233/mês. (Pet Food Association, pesquisa 2025)',
  'Food and treats for a dog, national average. Cat: ¥4,233/month. (Pet Food Association, 2025 survey)',
  '犬のフードとおやつ、全国平均。猫は月¥4,233。（ペットフード協会、2025年調査）'),
 ('15,67 milhões', '15.67 million', '1,567万頭'),
 ('Cães e gatos no Japão em 2025 — mais pets do que\n      crianças de até 15 anos. Mercado de ¥1,95 trilhão/ano.',
  'Dogs and cats in Japan in 2025 — more pets than children up to 15. A ¥1.95 trillion-a-year market.',
  '2025年の日本の犬と猫 — 15歳までの子どもよりペットのほうが多い。市場は年1.95兆円。'),
 ('Quanto custa o SEU?', 'What does YOURS cost?', 'うちの子はいくら？'),
 ('Digita a raça: a sala traz a foto de referência e a\n    ficha da raça — peso típico e vida média de verdade, de dado de\n    seguro — e a conta nasce daí, item por item, com os valores abertos\n    pra você mexer. Se a carteirinha (seção 5) tiver a raça do seu bicho,\n    a conta já abre com ela.',
  'Type the breed: the room brings a reference photo and the breed file — typical weight and real average lifespan, from insurance data — and the bill is built from there, item by item, with open values you can change. If the pet card (section 5) has your pet’s breed, the bill opens with it.',
  '犬種・猫種を入力すると、参考写真と品種カードが出ます。標準体重と、本当の平均寿命（保険データから）。請求はそこから項目ごとに生まれ、数字は自由に変えられます。手帳（5番）にうちの子の品種があれば、最初からその子の計算が開きます。'),
 ('<span>É um:</span>', '<span>It’s a:</span>', '<span>うちの子は：</span>'),
 ('<button class="seg on" id="sp-cao">Cachorro</button>',
  '<button class="seg on" id="sp-cao">Dog</button>',
  '<button class="seg on" id="sp-cao">犬</button>'),
 ('<button class="seg" id="sp-gato">Gato</button>',
  '<button class="seg" id="sp-gato">Cat</button>',
  '<button class="seg" id="sp-gato">猫</button>'),
 ('<label class="calclabel">Raça</label>', '<label class="calclabel">Breed</label>', '<label class="calclabel">品種</label>'),
 ('placeholder="Ex.: Shiba Inu, Toy Poodle, vira-lata…"',
  'placeholder="E.g. Shiba Inu, Toy Poodle, mixed breed…"',
  'placeholder="例：柴、トイ・プードル、混血犬…"'),
 ('alt="Foto de referência da raça"', 'alt="Breed reference photo"', 'alt="品種の参考写真"'),
 ('FOTO DE REFERÊNCIA — um exemplar da raça,\n        não é o seu bicho.',
  'REFERENCE PHOTO — one example of the breed, not your pet.',
  '参考写真 — その品種の一例です。うちの子ではありません。'),
 ('Peso dele (kg) — vem da raça, pode ajustar',
  'Its weight (kg) — comes from the breed, adjust freely',
  '体重（kg）— 品種から入ります。調整できます'),
 ('<span>Comida (¥/mês)</span>', '<span>Food (¥/month)</span>', '<span>フード（¥/月）</span>'),
 ('<span>Saúde: vacinas, check-up, prevenção (¥/ano)</span>',
  '<span>Health: vaccines, check-ups, prevention (¥/year)</span>',
  '<span>健康：ワクチン・健診・予防（¥/年）</span>'),
 ('<span>Tosa e banho (¥/mês)</span>', '<span>Grooming and baths (¥/month)</span>', '<span>トリミングとシャンプー（¥/月）</span>'),
 ('<span>Hotel/pet-sitter quando você viaja (¥/ano)</span>',
  '<span>Boarding / pet sitter when you travel (¥/year)</span>',
  '<span>旅行中のペットホテル・シッター（¥/年）</span>'),
 ('<span id="lbl-itens">Itens e brinquedos (¥/mês)</span>', '<span id="lbl-itens">Supplies and toys (¥/month)</span>', '<span id="lbl-itens">用品とおもちゃ（¥/月）</span>'),
 ('<div class="out-l">por mês</div>', '<div class="out-l">per month</div>', '<div class="out-l">月あたり</div>'),
 ('<div class="out-l">por ano</div>', '<div class="out-l">per year</div>', '<div class="out-l">年あたり</div>'),
 ('id="out-vida-l">na vida toda</div>', 'id="out-vida-l">over a whole life</div>', 'id="out-vida-l">一生で</div>'),
 ('Gerar o cartão pra postar (PNG)', 'Make the card to post (PNG)', '投稿用カードを作る（PNG）'),
 ('O cartão sai com o nome da carteirinha (se tiver),\n    a raça e a conta daqui — fundo verde da sala, pronto pra postar.',
  'The card comes out with the pet-card name (if there is one), the breed and this bill — the room’s green background, ready to post.',
  'カードには手帳の名前（あれば）と品種、ここの計算が入ります。部屋の緑の背景で、投稿の準備完了。'),
 ('As fontes: vida média por raça = Anicom, a maior\n    seguradora pet do Japão (dado real de seguro, centenas de milhares\n    de animais — 『家庭どうぶつ白書』2025 pros cães, 2024 pros gatos);\n    peso típico = padrão da raça (JKC/AKC/FCI); comida parte da média\n    nacional (Pet Food Association 2025: ¥5.257/mês o cão, ¥4.233 o\n    gato) escalada pelo peso — a média equivale a um cão de ±7 kg e um\n    gato de ±4 kg. Os valores das linhas são pontos de partida típicos:\n    mexeu, a conta é sua. Fotos: Wikimedia Commons (licenças livres).',
  'The sources: average lifespan by breed = Anicom, Japan’s biggest pet insurer (real insurance data, hundreds of thousands of animals — 『家庭どうぶつ白書』2025 for dogs, 2024 for cats); typical weight = breed standard (JKC/AKC/FCI); food starts from the national average (Pet Food Association 2025: ¥5,257/month for a dog, ¥4,233 for a cat) scaled by weight — the average equals a ±7 kg dog and a ±4 kg cat. The line values are typical starting points: change them and the bill is yours. Photos: Wikimedia Commons (free licences).',
  '出典：品種ごとの平均寿命＝アニコム（日本最大のペット保険、数十万頭の実データ — 犬は『家庭どうぶつ白書』2025、猫は2024）。標準体重＝品種標準（JKC/AKC/FCI）。フードは全国平均（ペットフード協会2025：犬 月¥5,257、猫 ¥4,233）を体重で調整 — 平均は約7kgの犬と約4kgの猫に相当します。各項目の数字は典型的な出発点。変えれば、計算はあなたのもの。写真：Wikimedia Commons（自由ライセンス）。'),
 ('Próxima camada do Bolso: as tabelas\n  oficiais de clínicas e salões, coletadas pelo robô — a sala abre com o\n  que está provado e cresce com a coleta.',
  'The wallet’s next layer: official clinic and salon price tables, collected by the robot — the room opens with what’s proven and grows with the collecting.',
  'お財布の次の層：病院とサロンの公式料金表をロボットが集めます。部屋は証明できたものから開き、収集と一緒に育ちます。'),
 # 3 pode ir
 ('<span class="n">3</span>PODE IR COMIGO?', '<span class="n">3</span>CAN MY DOG COME?', '<span class="n">3</span>一緒に行ける？'),
 ('A pergunta da sala, em três toques — a resposta vem só\n  do banco de leituras do robô (páginas oficiais lidas, com citação).\n  O que o robô ainda não leu, a sala não finge que sabe.',
  'The room’s question, in three taps — the answer comes only from the robot’s readings (official pages read, with quotes). What the robot hasn’t read yet, the room doesn’t pretend to know.',
  'この部屋の問いを、3タップで。答えはロボットの読み取り（公式ページ＋引用）からだけ来ます。ロボットがまだ読んでいないことを、部屋は知ったかぶりしません。'),
 ('TOQUE 1 · TIPO DE LUGAR', 'TAP 1 · TYPE OF PLACE', 'タップ1 · 場所の種類'),
 ('Estação de estrada (道の駅) — lidas pelo robô',
  'Roadside station (道の駅) — read by the robot',
  '道の駅 — ロボットが読みました'),
 ('Onsen / banho — o robô ainda não leu (NÃO DIZ)',
  'Onsen / bath — robot hasn’t read yet (NOT STATED)',
  '温泉・お風呂 — ロボットはまだ読んでいません（記載なし）'),
 ('Café / restaurante — o robô ainda não leu (NÃO DIZ)',
  'Café / restaurant — robot hasn’t read yet (NOT STATED)',
  'カフェ・レストラン — ロボットはまだ読んでいません（記載なし）'),
 ('Hospedagem — o robô ainda não leu (NÃO DIZ)',
  'Places to stay — robot hasn’t read yet (NOT STATED)',
  '宿泊 — ロボットはまだ読んでいません（記載なし）'),
 ('TOQUE 2 · PORTE DO SEU CACHORRO', 'TAP 2 · YOUR DOG’S SIZE', 'タップ2 · 犬の大きさ'),
 ('Pequeno (até 10 kg)', 'Small (up to 10 kg)', '小型（10kgまで）'),
 ('Médio (10–25 kg)', 'Medium (10–25 kg)', '中型（10〜25kg）'),
 ('Grande (mais de 25 kg)', 'Large (over 25 kg)', '大型（25kg超）'),
 ('TOQUE 3 · Pode ir comigo?', 'TAP 3 · Can my dog come?', 'タップ3 · 一緒に行ける？'),
 # 4 ano
 ('<span class="n">4</span>O ANO DO BICHO', '<span class="n">4</span>THE DOG’S YEAR', '<span class="n">4</span>犬の一年'),
 ('O calendário que manda em quem tem cachorro no Japão —\n  deveres da lei e temporadas da natureza. Sem conselho de saúde:\n  a sala mostra o calendário; quem cuida é o veterinário.',
  'The calendar that rules dog owners in Japan — legal duties and the seasons of nature. No health advice: the room shows the calendar; the vet does the caring.',
  '日本で犬と暮らす人を動かすカレンダー — 法律の義務と、自然の季節。健康の助言はしません。部屋はカレンダーを見せ、ケアは獣医師の仕事です。'),
 ('TERMÔMETRO DO ASFALTO · AGORA', 'ASPHALT THERMOMETER · NOW', 'アスファルト温度計 · いま'),
 ('ar agora ·', 'air now ·', 'いまの気温 ·'),
 ('asfalto estimado (premissa abaixo)', 'estimated asphalt (premise below)', 'アスファルト推定（前提は下に）'),
 ('lendo o tempo…', 'reading the weather…', '天気を読んでいます…'),
 ('Fonte: Open-Meteo (tempo real, sem chave).',
  'Source: Open-Meteo (real time, no key).',
  '出典：Open-Meteo（リアルタイム、キー不要）。'),
 ('<b>Premissa declarada:</b> em sol forte, o asfalto\n    esquenta ≈ <b>15°C acima do ar</b> (regra prática dos guias de passeio);\n    com sol entre nuvens ≈ +10°C, nublado ≈ +6°C, chuva ou noite ≈ +2°C.\n    É estimativa — quem manda é o <b>teste da mão</b>: costas da mão no\n    asfalto por 7 segundos; se você não aguenta, a pata também não.',
  '<b>Declared premise:</b> in strong sun, asphalt heats to ≈ <b>15°C above the air</b> (the walking guides’ rule of thumb); sun through clouds ≈ +10°C, cloudy ≈ +6°C, rain or night ≈ +2°C. It’s an estimate — the <b>hand test</b> rules: back of your hand on the asphalt for 7 seconds; if you can’t stand it, the paw can’t either.',
  '<b>前提を明記します：</b>強い日差しでは、アスファルトは気温より約<b>15℃</b>高くなります（散歩ガイドの目安）。薄日は約+10℃、曇りは約+6℃、雨や夜は約+2℃。推定です — 決めるのは<b>手のテスト</b>。手の甲をアスファルトに7秒。あなたが耐えられなければ、肉球も耐えられません。'),
 ('Usar minha localização', 'Use my location', '現在地を使う'),
 ('ABR — JUN', 'APR — JUN', '4月 — 6月'),
 ('Vacina antirrábica', 'Rabies shot', '狂犬病予防注射'),
 ('Dever anual de todo cão, por lei (Lei de Prevenção\n      da Raiva). É a época das campanhas de vacinação dos municípios.',
  'A yearly duty for every dog, by law (Rabies Prevention Act). This is when municipalities run their vaccination campaigns.',
  'すべての犬の年1回の義務、法律で決まっています（狂犬病予防法）。自治体の集合注射の季節です。'),
 ('MAR — NOV', 'MAR — NOV', '3月 — 11月'),
 ('Carrapatos ativos', 'Ticks are active', 'マダニの季節'),
 ('A temporada dos carrapatos vai do calor da primavera\n      ao fim do outono — mato e parque pedem olho na volta pra casa.',
  'Tick season runs from the spring warmth to late autumn — grass and parks ask for a check when you get home.',
  'マダニの季節は春の暖かさから秋の終わりまで。草むらや公園のあとは、帰宅時のチェックを。'),
 ('JUN — SET', 'JUN — SEP', '6月 — 9月'),
 ('Calor no asfalto', 'Hot asphalt', '熱いアスファルト'),
 ('No verão, o asfalto do meio-dia queima a pata.\n      Passeio cedo ou no fim da tarde é o costume de quem tem cachorro aqui.',
  'In summer, midday asphalt burns paws. Early-morning or evening walks are the custom of dog owners here.',
  '夏の昼のアスファルトは肉球を焼きます。朝早いか夕方の散歩が、ここで犬と暮らす人の習慣です。'),
 ('O ANO TODO', 'ALL YEAR', '一年中'),
 ('Registro do cão', 'Registering your dog', '犬の登録'),
 ('Cachorro se registra no município (cadastro + plaquinha\n      na coleira). Mudou de cidade ou de dono? O registro muda junto.',
  'Dogs are registered with the municipality (record + tag on the collar). Moved town or changed owner? The registration moves too.',
  '犬は自治体に登録します（登録＋首輪の鑑札）。引っ越しや飼い主が変わったら、登録も一緒に変わります。'),
 # 5 carteirinha
 ('<span class="n">5</span>A CARTEIRINHA', '<span class="n">5</span>THE PET CARD', '<span class="n">5</span>うちの子の手帳'),
 ('O calendário de cima, virado pro seu cachorro. Cadastra\n  uma vez: a sala guarda <b>neste aparelho</b> (sem conta, sem sair daqui),\n  calcula a idade e te lembra da antirrábica — que é dever anual por lei.\n  Com raça e peso, ela acorda a sala inteira: o Bolso já abre com a conta\n  do seu bicho e o mapa destaca onde ele pode ir.\n  A sala lembra datas; quem decide vacina é o veterinário.',
  'The calendar above, turned toward your dog. Register once: the room keeps it <b>on this device</b> (no account, nothing leaves here), works out the age and reminds you about the rabies shot — a yearly legal duty. With breed and weight, it wakes the whole room: the wallet opens with your pet’s bill and the map highlights where it can go. The room remembers dates; the vet decides vaccines.',
  '上のカレンダーを、うちの子向けに。一度登録すれば、部屋は<b>この端末の中</b>に保存します（アカウントなし、外に出ません）。年齢を計算し、年1回の法律の義務である狂犬病注射を思い出させます。品種と体重があると部屋全体が目覚めます。お財布はうちの子の計算で開き、地図は行ける場所を目立たせます。部屋は日付を覚え、ワクチンを決めるのは獣医師です。'),
 ('Carteirinha do meu bicho', 'My pet’s card', 'うちの子の手帳'),
 ('<label>Nome do cachorro</label>', '<label>Dog’s name</label>', '<label>犬の名前</label>'),
 ('placeholder="Ex.: Mochi"', 'placeholder="E.g. Mochi"', 'placeholder="例：モチ"'),
 ('Raça (opcional — acorda a conta do Bolso)',
  'Breed (optional — wakes the wallet bill)',
  '品種（任意 — お財布の計算が目覚めます）'),
 ('placeholder="Ex.: Shiba Inu"', 'placeholder="E.g. Shiba Inu"', 'placeholder="例：柴"'),
 ('Peso dele (kg, opcional)', 'Its weight (kg, optional)', '体重（kg、任意）'),
 ('placeholder="Ex.: 10"', 'placeholder="E.g. 10"', 'placeholder="例：10"'),
 ('Aniversário (data de nascimento)', 'Birthday (date of birth)', '誕生日（生年月日）'),
 ('Última vacina antirrábica', 'Last rabies shot', '最後の狂犬病注射'),
 ('Outras vacinas (nome e data — ficam registradas)',
  'Other vaccines (name and date — kept on record)',
  'その他のワクチン（名前と日付 — 記録に残ります）'),
 ('placeholder="Ex.: Vacina múltipla (8種)"',
  'placeholder="E.g. Combination vaccine (8種)"',
  'placeholder="例：混合ワクチン（8種）"'),
 ('Baixar cópia de segurança', 'Download a backup copy', 'バックアップをダウンロード'),
 ('Restaurar cópia', 'Restore a copy', 'バックアップを復元'),
 ('A cópia de segurança é um arquivinho que você guarda\n    onde quiser (e-mail, nuvem): se trocar de celular ou limpar o\n    navegador, restaura a carteirinha por ele. Sem cópia, os dados vivem\n    só neste aparelho.',
  'The backup is a small file you keep wherever you like (email, cloud): change phones or clear the browser and you restore the card from it. Without a copy, the data lives only on this device.',
  'バックアップは小さなファイルです。好きな場所（メール、クラウド）に保管してください。機種変更やブラウザの消去のあと、それで手帳を復元できます。コピーがなければ、データはこの端末の中だけに生きています。'),
 # 6 pergunte
 ('<span class="n">6</span>PERGUNTE AO ROBÔ', '<span class="n">6</span>ASK THE ROBOT', '<span class="n">6</span>ロボットに聞く'),
 ('Não achou o lugar no mapa? Escreve aqui que o Karutaro\n  sai pra caçar: ele lê a página oficial do lugar e responde “cachorro\n  pode? tem dog run?” com a citação do lado. O pedido fica guardado\n  neste aparelho e a resposta aparece aqui sozinha — sem login.',
  'Didn’t find the place on the map? Write it here and Karutaro goes hunting: he reads the place’s official page and answers “can dogs come? is there a dog run?” with the quote beside it. The request stays on this device and the answer appears here by itself — no login.',
  '地図に場所が見つかりませんか？ここに書けば、Karutaroが狩りに出ます。その場所の公式ページを読み、「犬は入れる？ドッグランはある？」に引用つきで答えます。リクエストはこの端末に残り、答えはここにひとりでに現れます。ログイン不要。'),
 ('Mandar o Karutaro caçar', 'Send Karutaro hunting', 'Karutaroを狩りに出す'),
 ('O pedido vai direto pro robô pelo banco\n    da casa (sem conta, sem login). Lugar fácil ele responde em minutos;\n    lugar difícil entra na próxima onda.',
  'The request goes straight to the robot through the house bank (no account, no login). An easy place he answers in minutes; a hard one joins the next wave.',
  'リクエストは家のバンクを通ってロボットへ直接届きます（アカウントなし、ログインなし）。簡単な場所は数分で、難しい場所は次の波に入ります。'),
 # 7 listas + rodape
 ('<span class="n">7</span>AS LISTAS', '<span class="n">7</span>THE LISTS', '<span class="n">7</span>リスト'),
 ('Os provados, em lista — a mesma verdade do mapa,\n  sem mapa. Cada item carrega a fonte.',
  'The proven ones, in a list — the same truth as the map, without the map. Every item carries its source.',
  '証明済みのものをリストで — 地図なしで、地図と同じ真実。どの項目も出典を持っています。'),
 ('PODE — provado na página oficial', 'CAN — proven on the official page', 'できる — 公式ページで証明済み'),
 ('NÃO PODE — o oficial diz que não', 'CAN’T — the official page says no', 'できない — 公式ページが「だめ」と言っています'),
 ('<b>Fontes desta sala:</b> páginas oficiais de cada estação e espaço,\n  lidas e citadas pelo Karutaro (robô da casa) — a sala confere o caderno\n  público do robô a cada abertura e funde as leituras novas · registro\n  oficial de estações (MLIT / Kantō) · tempo ao vivo: Open-Meteo ·\n  Pet Food Association — Pesquisa Nacional de Criação de Cães e Gatos\n  2025 · estimativa de mercado: Yano Research Institute.<br>',
  '<b>This room’s sources:</b> official pages of each station and place, read and quoted by Karutaro (the house robot) — the room checks the robot’s public notebook at every opening and merges the new readings · official station registry (MLIT / Kantō) · live weather: Open-Meteo · Pet Food Association — National Dog and Cat Ownership Survey 2025 · market estimate: Yano Research Institute.<br>',
  '<b>この部屋の出典：</b>各道の駅・場所の公式ページを、家のロボットKarutaroが読み、引用しています。部屋は開くたびにロボットの公開ノートを確認し、新しい読み取りを取り込みます · 道の駅の公式登録（国土交通省・関東）· ライブ天気：Open-Meteo · ペットフード協会 全国犬猫飼育実態調査2025 · 市場推計：矢野経済研究所。<br>'),
 ('<b>Como a sala cresce:</b> toda estação nova que o robô lê responde\n  também “cachorro pode? tem dog run?” — cada onda acende pontos novos\n  neste mapa. Hospedagem que aceita pet (inclusive cachorro grande) e\n  dog runs de SA/PA de expresso são as próximas camadas do mapa.<br>\n  AGAINDEX · a casa dos dados provados.',
  '<b>How the room grows:</b> every new station the robot reads also answers “can dogs come? is there a dog run?” — each wave lights new points on this map. Pet-friendly stays (big dogs included) and expressway SA/PA dog runs are the map’s next layers.<br>\n  AGAINDEX · the house of proven data.',
  '<b>部屋の育ち方：</b>ロボットが読む新しい道の駅は、どれも「犬は入れる？ドッグランはある？」にも答えます。波のたびに、この地図に新しい点が灯ります。ペット可の宿（大型犬も）と高速道路SA・PAのドッグランが、地図の次の層です。<br>\n  AGAINDEX · 証明されたデータの家。'),
]

# strings do JS (exibição; valores internos PODE/NÃO PODE/NÃO DIZ intactos)
JS = [
 ('return isNaN(d) ? "29/11/2026" : d.toLocaleDateString("pt-BR");',
  'return isNaN(d) ? "11/29/2026" : d.toLocaleDateString("en-US");',
  'return isNaN(d) ? "2026/11/29" : d.toLocaleDateString("ja-JP");'),
 ('if (!iso) return "29/11/2026";', 'if (!iso) return "11/29/2026";', 'if (!iso) return "2026/11/29";'),
 ('<span class="badge novo">NOVO · lido pelo robô</span>',
  '<span class="badge novo">NEW · read by the robot</span>',
  '<span class="badge novo">新着 · ロボットが読みました</span>'),
 ('<span class="badge nd">NÃO DIZ</span>', '<span class="badge nd">NOT STATED</span>', '<span class="badge nd">記載なし</span>'),
 ('<span class="badge">PODE</span>', '<span class="badge">CAN</span>', '<span class="badge">できる</span>'),
 ('<span class="badge np">NÃO PODE</span>', '<span class="badge np">CAN’T</span>', '<span class="badge np">できない</span>'),
 ("(p.n > 1 ? ' estações lidas' : ' estação lida')",
  "(p.n > 1 ? ' stations read' : ' station read')",
  "' か所の道の駅を読みました'"),
 ("'<div class=\"meta\">O robô perguntou “cachorro pode? tem dog run?” às páginas ' +\n      'oficiais daqui — e elas não dizem. NÃO DIZ não é não: é silêncio oficial. ' +\n      'A sala segue vigiando; se a página mudar, o ponto acende.</div>'",
  "'<div class=\"meta\">The robot asked the official pages here “can dogs come? is there a dog run?” — and they don’t say. NOT STATED is not a no: it’s official silence. The room keeps watching; if the page changes, the point lights up.</div>'",
  "'<div class=\"meta\">ロボットはここの公式ページに「犬は入れる？ドッグランはある？」と聞きました — 書かれていません。記載なしは「だめ」ではなく、公式の沈黙です。部屋は見守り続け、ページが変われば点が灯ります。</div>'"),
 ("'<div class=\"meta\">Fonte: ' + esc(p.fonte)", "'<div class=\"meta\">Source: ' + esc(p.fonte)", "'<div class=\"meta\">出典：' + esc(p.fonte)"),
 ("' · lido em ' + fmtData(p.read_at)", "' · read on ' + fmtData(p.read_at)", "' · 読んだ日 ' + fmtData(p.read_at)"),
 ('>Abrir a fonte</a>', '>Open the source</a>', '>出典を開く</a>'),
 ("' · posição aproximada (município)'", "' · approximate position (municipality)'", "' · 位置はおよそ（自治体）'"),
 ("' · posição aproximada (município)</div>'", "' · approximate position (municipality)</div>'", "' · 位置はおよそ（自治体）</div>'"),
 ("'<br>Pro seu bicho: está entre os PODE — a página oficial não limita por porte (sobre tamanho, NÃO DIZ).'",
  "'<br>For your pet: it’s among the CANs — the official page sets no size limit (on size, NOT STATED).'",
  "'<br>うちの子へ：「できる」の中に入っています — 公式ページは大きさを制限していません（大きさについては記載なし）。'"),
 ("'<div class=\"meta\">O robô perguntou “cachorro pode? tem dog run?” à página ' +\n      'oficial — e ela não diz. NÃO DIZ não é não: é silêncio oficial. ' +\n      'Lido em ' + fmtData(p.read_at) + '; a sala segue vigiando.</div>'",
  "'<div class=\"meta\">The robot asked the official page “can dogs come? is there a dog run?” — and it doesn’t say. NOT STATED is not a no: it’s official silence. Read on ' + fmtData(p.read_at) + '; the room keeps watching.</div>'",
  "'<div class=\"meta\">ロボットは公式ページに「犬は入れる？ドッグランはある？」と聞きました — 書かれていません。記載なしは「だめ」ではなく、公式の沈黙です。読んだ日 ' + fmtData(p.read_at) + '。部屋は見守り続けます。</div>'"),
 ('<span class="stchip cac">NOVO</span>', '<span class="stchip cac">NEW</span>', '<span class="stchip cac">新着</span>'),
 ('>Fonte oficial</a>', '>Official source</a>', '>公式出典</a>'), ("? ' leitura nova do robô já entrou' : ' leituras novas do robô já entraram'",
  "? ' new robot reading already in' : ' new robot readings already in'",
  "? ' 件の新しい読み取りが入りました' : ' 件の新しい読み取りが入りました'"),
 ("tipo: 'Cachorro pode / dog run — lido pelo robô'",
  "tipo: 'Dogs can come / dog run — read by the robot'",
  "tipo: '犬同伴可／ドッグラン — ロボットが読みました'"),
 ("fonte: 'Página oficial, lida pelo Karutaro'",
  "fonte: 'Official page, read by Karutaro'",
  "fonte: '公式ページ、Karutaroが読みました'"),
 ("tipo: 'A página oficial diz que não pode'",
  "tipo: 'The official page says dogs can’t come'",
  "tipo: '公式ページが「できない」と言っています'"),
 # dados embutidos: tipo/fonte (citação japonesa intacta)
 ('"tipo": "Cachorro pode entrar (com regras)"',
  '"tipo": "Dogs can come in (with rules)"',
  '"tipo": "ペット同伴可（ルールあり）"'),
 ('"fonte": "Página do espaço (operador), lida pelo Karutaro"',
  '"fonte": "The place’s page (operator), read by Karutaro"',
  '"fonte": "施設のページ（運営者）、Karutaroが読みました"'),
 ('"tipo": "Dog run no parque vizinho"',
  '"tipo": "Dog run in the neighbouring park"',
  '"tipo": "隣の公園にドッグラン"'),
 ('"fonte": "Associação de turismo de Minakami, lida pelo Karutaro"',
  '"fonte": "Minakami tourism association, read by Karutaro"',
  '"fonte": "みなかみ町観光協会、Karutaroが読みました"'),
 ('"tipo": "Dog run no onsen da estação"',
  '"tipo": "Dog run at the station onsen"',
  '"tipo": "道の駅の温泉にドッグラン"'),
 ('"fonte": "Página do 望郷の湯 (dan-b), lida pelo Karutaro"',
  '"fonte": "望郷の湯 page (dan-b), read by Karutaro"',
  '"fonte": "望郷の湯のページ（dan-b）、Karutaroが読みました"'),
 ('"tipo": "Dog run na lista oficial de instalações"',
  '"tipo": "Dog run on the official facilities list"',
  '"tipo": "公式の設備一覧にドッグラン"'),
 ('"fonte": "Site oficial da estação (lista de instalações)"',
  '"fonte": "Station’s official site (facilities list)"',
  '"fonte": "道の駅公式サイト（設備一覧）"'),
 ('"tipo": "Dog run nas instalações oficiais"',
  '"tipo": "Dog run among the official facilities"',
  '"tipo": "公式設備にドッグラン"'),
 ('"fonte": "Site oficial da estação"',
  '"fonte": "Station’s official site"',
  '"fonte": "道の駅公式サイト"'),
 # calculadora
 ("function fmt(n){ return '¥' + Math.round(n).toLocaleString('pt-BR'); }",
  "function fmt(n){ return '¥' + Math.round(n).toLocaleString('en-US'); }",
  "function fmt(n){ return '¥' + Math.round(n).toLocaleString('ja-JP'); }"),
 ("'Peso típico: <b>'", "'Typical weight: <b>'", "'標準体重：<b>'"),
 ("' kg</b> · vida média: <b>' + r.vida + ' anos</b>' +\n    ' (dado de seguro, Anicom)'",
  "' kg</b> · average lifespan: <b>' + r.vida + ' years</b>' +\n    ' (insurance data, Anicom)'",
  "' kg</b> · 平均寿命：<b>' + r.vida + ' 年</b>' +\n    '（保険データ、アニコム）'"),
 ("? 'Itens e brinquedos (¥/mês)' : 'Areia e itens (¥/mês)'",
  "? 'Supplies and toys (¥/month)' : 'Litter and supplies (¥/month)'",
  "? '用品とおもちゃ（¥/月）' : '猫砂と用品（¥/月）'"),
 ("'na vida toda (' + r.vida + ' anos)'",
  "'over a whole life (' + r.vida + ' years)'",
  "'一生で（' + r.vida + ' 年）'"),
 ("$('calc-titulo').textContent = 'Quanto custa o ' + salvo.nome + '?';",
  "$('calc-titulo').textContent = 'What does ' + salvo.nome + ' cost?';",
  "$('calc-titulo').textContent = salvo.nome + 'はいくら？';"),
 ("extra = '<br>Pela carteirinha, ' + salvo.nome + ' tem ' +",
  "extra = '<br>By the pet card, ' + salvo.nome + ' is ' +",
  "extra = '<br>手帳によると、' + salvo.nome + 'は ' +"),
 ("' anos: daqui pra frente, ' +", "' years old: from here on, ' +", "' 歳。ここからは約 ' +"),
 ("' anos pela média da raça).'", "' years by the breed average).'", "' 年、品種の平均で）。'"),
 ("resto.innerHTML = 'Conta feita com o peso de <b>' +",
  "resto.innerHTML = 'Bill built with a weight of <b>' +",
  "resto.innerHTML = '体重 <b>' +"),
 ("(+$('in-peso').value) + ' kg</b> e a vida média da raça.' + extra;",
  "(+$('in-peso').value) + ' kg</b> and the breed’s average lifespan.' + extra;",
  "(+$('in-peso').value) + ' kg</b> と品種の平均寿命で計算しました。' + extra;"),
 ("$('out-vida-l').textContent = 'na vida toda';",
  "$('out-vida-l').textContent = 'over a whole life';",
  "$('out-vida-l').textContent = '一生で';"),
 ("resto.textContent = 'Escolhe a raça que a sala completa com peso, vida média e foto.';",
  "resto.textContent = 'Pick the breed and the room fills in weight, average lifespan and photo.';",
  "resto.textContent = '品種を選ぶと、部屋が体重・平均寿命・写真を埋めます。';"),
 # cartão postável
 ("(calcState.sp === 'cao' ? 'meu cachorro' : 'meu gato')",
  "(calcState.sp === 'cao' ? 'my dog' : 'my cat')",
  "(calcState.sp === 'cao' ? 'うちの犬' : 'うちの猫')"),
 ("g.fillText('SALA PET', 1010, 104);", "g.fillText('PET ROOM', 1010, 104);", "g.fillText('ペットの部屋', 1010, 104);"),
 ("g.fillText('QUANTO CUSTA O', 70, 218);", "g.fillText('WHAT DOES', 70, 218);", "g.fillText('いくらかかる？', 70, 218);"),
 ("g.fillText('na vida toda · ≈ ' + fmt(t.mes) + ' por mês', 540, 934);",
  "g.fillText('over a whole life · ≈ ' + fmt(t.mes) + ' a month', 540, 934);",
  "g.fillText('一生で · 月約 ' + fmt(t.mes), 540, 934);"),
 ("g.fillText('VAI COMIGO? — a sala de quem tem bicho', 70, 1096);",
  "g.fillText('CAN MY DOG COME? — the room for people with pets', 70, 1096);",
  "g.fillText('一緒に行ける？ — ペットと暮らす人の部屋', 70, 1096);"),
 ("g.fillText('Conta da Sala Pet · vida média da raça: Anicom (dado de seguro)', 70, 1160);",
  "g.fillText('Pet room bill · breed lifespan: Anicom (insurance data)', 70, 1160);",
  "g.fillText('ペットの部屋の計算 · 品種の平均寿命：アニコム（保険データ）', 70, 1160);"),
 ("g.fillText('Comida: Pet Food Association 2025 · feito em ' +\n    new Date().toLocaleDateString('pt-BR'), 70, 1206);",
  "g.fillText('Food: Pet Food Association 2025 · made on ' +\n    new Date().toLocaleDateString('en-US'), 70, 1206);",
  "g.fillText('フード：ペットフード協会2025 · 作成日 ' +\n    new Date().toLocaleDateString('ja-JP'), 70, 1206);"),
 ("$('calc-resto').textContent = 'Escolhe a raça primeiro — o cartão nasce da conta dela.';",
  "$('calc-resto').textContent = 'Pick the breed first — the card is born from its bill.';",
  "$('calc-resto').textContent = 'まず品種を選んでください — カードはその計算から生まれます。';"),
 ("a.download = 'quanto-custa-'", "a.download = 'what-it-costs-'", "a.download = 'ikura-'"),
 # três toques
 ("const rotTipo = {onsen: 'Onsen / banho', cafe: 'Café / restaurante',\n      hospedagem: 'Hospedagem (inclusive cachorro grande)'}[tipo];",
  "const rotTipo = {onsen: 'Onsen / bath', cafe: 'Café / restaurant',\n      hospedagem: 'Places to stay (big dogs included)'}[tipo];",
  "const rotTipo = {onsen: '温泉・お風呂', cafe: 'カフェ・レストラン',\n      hospedagem: '宿泊（大型犬も）'}[tipo];"),
 ("'O robô ainda não leu as páginas oficiais desta camada — então a sala ' +\n      'não finge que sabe. É a próxima camada do mapa, junto com dog runs ' +\n      'de SA/PA de expresso. Quer um lugar específico? ' +\n      '<a href=\"#pergunte\">Manda o Karutaro caçar</a> que ele lê a página ' +\n      'oficial e responde com a citação.</div></div>'",
  "'The robot hasn’t read this layer’s official pages yet — so the room doesn’t pretend to know. It’s the map’s next layer, together with expressway SA/PA dog runs. Want a specific place? ' +\n      '<a href=\"#pergunte\">Send Karutaro hunting</a> and he reads the official page and answers with the quote.</div></div>'",
  "'ロボットはこの層の公式ページをまだ読んでいません — だから部屋は知ったかぶりをしません。高速道路SA・PAのドッグランと一緒に、地図の次の層です。特定の場所が知りたいですか？' +\n      '<a href=\"#pergunte\">Karutaroを狩りに出してください</a>。公式ページを読み、引用つきで答えます。</div></div>'"),
 ("const rot = {pequeno: 'pequeno (até 10 kg)', medio: 'médio (10–25 kg)',\n               grande: 'grande (+25 kg)'}[porte];",
  "const rot = {pequeno: 'small (up to 10 kg)', medio: 'medium (10–25 kg)',\n               grande: 'large (+25 kg)'}[porte];",
  "const rot = {pequeno: '小型（10kgまで）', medio: '中型（10〜25kg）',\n               grande: '大型（25kg超）'}[porte];"),
 ("let h = '<p class=\"calclinhas\">' + ind.length + ' estações lidas pelo robô: ' +",
  "let h = '<p class=\"calclinhas\">' + ind.length + ' stations read by the robot: ' +",
  "let h = '<p class=\"calclinhas\">ロボットが読んだ道の駅 ' + ind.length + ' か所：' +"),
 ("'<b>' + BANCO.pode.length + ' PODE</b> · <b>' + BANCO.naopode.length +\n    ' NÃO PODE</b> · <b>' + nNaoDiz + ' NÃO DIZ</b>' +",
  "'<b>' + BANCO.pode.length + ' CAN</b> · <b>' + BANCO.naopode.length +\n    ' CAN’T</b> · <b>' + nNaoDiz + ' NOT STATED</b>' +",
  "'<b>できる ' + BANCO.pode.length + '</b> · <b>できない ' + BANCO.naopode.length +\n    '</b> · <b>記載なし ' + nNaoDiz + '</b>' +"),
 ("(nAgg ? ' — e mais ' + nAgg + ' estações de Gunma nos municípios cinza ' +\n    'do mapa, todas NÃO DIZ.' : '')",
  "(nAgg ? ' — plus ' + nAgg + ' more Gunma stations in the map’s grey municipalities, all NOT STATED.' : '')",
  "(nAgg ? ' — さらに地図の灰色の自治体に群馬の道の駅が ' + nAgg + ' か所、すべて記載なし。' : '')"),
 ("'<br>Sobre porte ' + rot + ': a página oficial <b>NÃO DIZ</b> restrição de tamanho.' +",
  "'<br>On size ' + rot + ': the official page <b>does NOT STATE</b> any size restriction.' +",
  "'<br>大きさ（' + rot + '）について：公式ページに大きさの制限は<b>記載なし</b>。' +"), # termômetro
 ("cond = 'chuva'", "cond = 'rain'", "cond = '雨'"),
 ("cond = 'noite'", "cond = 'night'", "cond = '夜'"),
 ("cond = 'sol forte'", "cond = 'strong sun'", "cond = '強い日差し'"),
 ("cond = 'sol entre nuvens'", "cond = 'sun through clouds'", "cond = '薄日'"),
 ("cond = 'nublado'", "cond = 'cloudy'", "cond = '曇り'"),
 ("v.textContent = 'PODE PASSEAR'", "v.textContent = 'GOOD TO WALK'", "v.textContent = '散歩OK'"),
 ("v.textContent = 'SÓ NA GRAMA — passeio curto, na sombra'",
  "v.textContent = 'GRASS ONLY — short walk, in the shade'",
  "v.textContent = '草の上だけ — 短く、日陰で'"),
 ("v.textContent = 'NEM SAI — o asfalto queima a pata'",
  "v.textContent = 'DON’T GO OUT — asphalt burns paws'",
  "v.textContent = '出ないで — アスファルトが肉球を焼きます'"),
 ("$('termo-fonte').textContent = 'Fonte: Open-Meteo · ' + nome + ' · lido às ' +\n      new Date().toLocaleTimeString('pt-BR', {hour: '2-digit', minute: '2-digit'}) +\n      ' · céu: ' + cond + ' (+' + acres + '°C na premissa).';",
  "$('termo-fonte').textContent = 'Source: Open-Meteo · ' + nome + ' · read at ' +\n      new Date().toLocaleTimeString('en-US', {hour: '2-digit', minute: '2-digit'}) +\n      ' · sky: ' + cond + ' (+' + acres + '°C in the premise).';",
  "$('termo-fonte').textContent = '出典：Open-Meteo · ' + nome + ' · 読んだ時刻 ' +\n      new Date().toLocaleTimeString('ja-JP', {hour: '2-digit', minute: '2-digit'}) +\n      ' · 空：' + cond + '（前提で+' + acres + '℃）。';"),
 ("$('termo-veredito').textContent = 'termômetro fora do ar agora';",
  "$('termo-veredito').textContent = 'thermometer offline right now';",
  "$('termo-veredito').textContent = '温度計はいま止まっています';"),
 ("$('termo-fonte').textContent = 'Sem dado ao vivo, a sala não estima — vale o teste da mão (7 segundos).';",
  "$('termo-fonte').textContent = 'With no live data, the room doesn’t estimate — the hand test rules (7 seconds).';",
  "$('termo-fonte').textContent = 'ライブデータがないとき、部屋は推定しません — 手のテスト（7秒）が決めます。';"),
 ("$('termo-fonte').textContent = 'Este aparelho não oferece localização — o termômetro segue em Gyoda.';",
  "$('termo-fonte').textContent = 'This device offers no location — the thermometer stays in Gyoda.';",
  "$('termo-fonte').textContent = 'この端末は位置情報を提供しません — 温度計は行田のままです。';"),
 ("pos => termo(pos.coords.latitude.toFixed(4), pos.coords.longitude.toFixed(4), 'onde você está')",
  "pos => termo(pos.coords.latitude.toFixed(4), pos.coords.longitude.toFixed(4), 'where you are')",
  "pos => termo(pos.coords.latitude.toFixed(4), pos.coords.longitude.toFixed(4), '現在地')"),
 ("$('termo-fonte').textContent = 'Localização não liberada — o termômetro segue em Gyoda, Saitama.';",
  "$('termo-fonte').textContent = 'Location not allowed — the thermometer stays in Gyoda, Saitama.';",
  "$('termo-fonte').textContent = '位置情報が許可されていません — 温度計は埼玉・行田のままです。';"),
 # relógios do ano
 ("return d.toLocaleDateString('pt-BR', {day: 'numeric', month: 'short'});",
  "return d.toLocaleDateString('en-US', {day: 'numeric', month: 'short'});",
  "return d.toLocaleDateString('ja-JP', {day: 'numeric', month: 'short'});"),
 ("nome: 'Campanha da antirrábica'", "nome: 'Rabies campaign'", "nome: '狂犬病予防注射の集合注射'"),
 ("nome: 'Temporada de carrapato'", "nome: 'Tick season'", "nome: 'マダニの季節'"),
 ("nome: 'Calor forte no asfalto'", "nome: 'Strong heat on the asphalt'", "nome: 'アスファルトの強い熱'"),
 ("? '● acontecendo agora — termina em ' + j.dias + (j.dias === 1 ? ' dia' : ' dias') + ' (' + fmtDia(j.alvo) + ')'",
  "? '● happening now — ends in ' + j.dias + (j.dias === 1 ? ' day' : ' days') + ' (' + fmtDia(j.alvo) + ')'",
  "? '● いま進行中 — あと ' + j.dias + ' 日で終わります（' + fmtDia(j.alvo) + '）'"),
 (": 'começa em ' + j.dias + (j.dias === 1 ? ' dia' : ' dias') + ' (' + fmtDia(j.alvo) + ')'",
  ": 'starts in ' + j.dias + (j.dias === 1 ? ' day' : ' days') + ' (' + fmtDia(j.alvo) + ')'",
  ": 'あと ' + j.dias + ' 日で始まります（' + fmtDia(j.alvo) + '）'"),
 ("const nome = cart.nome || 'seu cachorro';",
  "const nome = cart.nome || 'your dog';",
  "const nome = cart.nome || 'うちの子';"),
 ("? '<b>Pro ' + esc(nome) + ':</b> a antirrábica venceu em ' +\n      vence.toLocaleDateString('pt-BR') + ' (há ' + (-dv) + ' dias) — é dever anual por lei.'",
  "? '<b>For ' + esc(nome) + ':</b> the rabies shot expired on ' +\n      vence.toLocaleDateString('en-US') + ' (' + (-dv) + ' days ago) — it’s a yearly legal duty.'",
  "? '<b>' + esc(nome) + 'へ：</b>狂犬病注射は ' +\n      vence.toLocaleDateString('ja-JP') + ' に期限切れです（' + (-dv) + ' 日前）— 年1回の法律の義務です。'"),
 (": '<b>Pro ' + esc(nome) + ':</b> a próxima antirrábica vence em ' +\n      vence.toLocaleDateString('pt-BR') + ' — faltam <b>' + dv + ' dias</b>.';",
  ": '<b>For ' + esc(nome) + ':</b> the next rabies shot is due on ' +\n      vence.toLocaleDateString('en-US') + ' — <b>' + dv + ' days</b> to go.';",
  ": '<b>' + esc(nome) + 'へ：</b>次の狂犬病注射の期限は ' +\n      vence.toLocaleDateString('ja-JP') + ' — あと <b>' + dv + ' 日</b>。';"),
 # pergunte ao robô (detalhes ao robô ficam em PT: é o caderno dele)
 ("return '<div class=\"st\">O robô leu a página oficial: sobre cachorro e ' +\n      'dog run, ela <b>NÃO DIZ</b>. NÃO DIZ não é não — é silêncio oficial.</div>';",
  "return '<div class=\"st\">The robot read the official page: about dogs and dog runs, it <b>does NOT SAY</b>. NOT STATED is not a no — it’s official silence.</div>';",
  "return '<div class=\"st\">ロボットは公式ページを読みました。犬とドッグランについて、<b>記載なし</b>です。記載なしは「だめ」ではなく、公式の沈黙です。</div>';"),
 ("return '<div class=\"st\">Veredito do robô: <b>' + pet.v + '</b></div>' +",
  "return '<div class=\"st\">Robot’s verdict: <b>' + (pet.v === 'PODE' ? 'CAN' : 'CAN’T') + '</b></div>' +",
  "return '<div class=\"st\">ロボットの判定：<b>' + (pet.v === 'PODE' ? 'できる' : 'できない') + '</b></div>' +"),
 ('>Abrir a fonte oficial</a>', '>Open the official source</a>', '>公式出典を開く</a>'),
 ('<span class="stchip">NA FILA DO ROBÔ</span>',
  '<span class="stchip">IN THE ROBOT’S QUEUE</span>',
  '<span class="stchip">ロボットの列の中</span>'),
 ("chip = '<span class=\"stchip cac\">CAÇANDO · QUERO Nº ' + st.numero + '</span>';",
  "chip = '<span class=\"stchip cac\">HUNTING · WANT No. ' + st.numero + '</span>';",
  "chip = '<span class=\"stchip cac\">狩りの最中 · QUERO Nº ' + st.numero + '</span>';"),
 ('chip = \'<span class="stchip ent">RESPONDIDO</span>\';',
  'chip = \'<span class="stchip ent">ANSWERED</span>\';',
  'chip = \'<span class="stchip ent">答えました</span>\';'),
 ("corpo = st.pet ? petHtml(st.pet)\n          : '<div class=\"st\">A resposta chegou — abrindo a ficha…</div>';",
  "corpo = st.pet ? petHtml(st.pet)\n          : '<div class=\"st\">The answer arrived — opening the file…</div>';",
  "corpo = st.pet ? petHtml(st.pet)\n          : '<div class=\"st\">答えが届きました — カードを開いています…</div>';"),
 ('chip = \'<span class="stchip">O ROBÔ JÁ ESTAVA CAÇANDO ISSO</span>\';',
  'chip = \'<span class="stchip">THE ROBOT WAS ALREADY HUNTING THIS</span>\';',
  'chip = \'<span class="stchip">ロボットはすでに狩っていました</span>\';'),
 ("nota.textContent = 'Escreve o nome do lugar primeiro — pode ser em japonês, do jeito que aparece no mapa.';",
  "nota.textContent = 'Write the place’s name first — Japanese is fine, just as it appears on the map.';",
  "nota.textContent = 'まず場所の名前を書いてください — 地図に出る通りの日本語で大丈夫です。';"),
 ("btn.disabled = true; btn.textContent = 'Anotando…';",
  "btn.disabled = true; btn.textContent = 'Noting it down…';",
  "btn.disabled = true; btn.textContent = 'メモしています…';"),
 ("nota.textContent = 'Pedido anotado! O Karutaro já saiu pra caçar — a resposta aparece aqui embaixo sozinha, pode fechar e voltar depois.';",
  "nota.textContent = 'Request noted! Karutaro is already out hunting — the answer appears down here by itself; you can close and come back later.';",
  "nota.textContent = 'リクエストを受けました！Karutaroはもう狩りに出ています — 答えは下にひとりでに現れます。閉じて、あとで戻ってきても大丈夫です。';"),
 ("nota.textContent = 'O banco não respondeu agora — abri a rota reserva do GitHub pra você confirmar o envio. O robô pega de lá do mesmo jeito.';",
  "nota.textContent = 'The bank didn’t answer just now — I opened the GitHub backup route for you to confirm sending. The robot picks it up from there just the same.';",
  "nota.textContent = 'バンクがいま答えませんでした — 送信を確認できるよう、GitHubの予備ルートを開きました。ロボットはそこから同じように受け取ります。';"), ('Pergunta da Sala Pet (VAI COMIGO?)', 'Pergunta da Sala Pet (CAN MY DOG COME?)', 'Pergunta da Sala Pet (CAN MY DOG COME?)'),
 # carteirinha JS
 ("(anos > 0 ? anos + (anos === 1 ? ' ano' : ' anos') + ' e ' : '') +\n      meses + (meses === 1 ? ' mês' : ' meses') + '</div>é a idade' +\n      (cart.nome ? ' de ' + cart.nome : '') + ' hoje.<br>';",
  "(anos > 0 ? anos + (anos === 1 ? ' year' : ' years') + ' and ' : '') +\n      meses + (meses === 1 ? ' month' : ' months') + '</div>is the age' +\n      (cart.nome ? ' of ' + cart.nome : '') + ' today.<br>';",
  "(anos > 0 ? anos + ' 歳 ' : '') +\n      meses + ' か月</div>が' +\n      (cart.nome ? cart.nome + 'の' : '') + '今日の年齢です。<br>';"),
 ("const dataFmt = vence.toLocaleDateString('pt-BR');",
  "const dataFmt = vence.toLocaleDateString('en-US');",
  "const dataFmt = vence.toLocaleDateString('ja-JP');"),
 ("html += '<b>Antirrábica VENCIDA há ' + (-dv) + ' dias</b> (venceu em ' +\n        dataFmt + '). É dever anual por lei — vale resolver na próxima ' +\n        'ida ao veterinário.';",
  "html += '<b>Rabies shot EXPIRED ' + (-dv) + ' days ago</b> (expired on ' +\n        dataFmt + '). It’s a yearly legal duty — worth sorting on the next ' +\n        'vet visit.';",
  "html += '<b>狂犬病注射は ' + (-dv) + ' 日前に期限切れ</b>（期限は ' +\n        dataFmt + '）。年1回の法律の義務です — 次の' +\n        '獣医師訪問で済ませましょう。';"),
 ("html += '<b>Antirrábica vence em ' + dv + ' dias</b> (' + dataFmt + ').' +\n        (naCampanha ? ' Cai bem na campanha do município (abr–jun).' : '');",
  "html += '<b>Rabies shot due in ' + dv + ' days</b> (' + dataFmt + ').' +\n        (naCampanha ? ' It lands right in the municipal campaign (Apr–Jun).' : '');",
  "html += '<b>狂犬病注射の期限まであと ' + dv + ' 日</b>（' + dataFmt + '）。' +\n        (naCampanha ? '自治体の集合注射（4〜6月）にちょうど重なります。' : '');"),
 ("html += '<b>Antirrábica EM DIA</b> — a próxima vence em ' + dv +\n        ' dias (' + dataFmt + ').' +\n        (naCampanha ? ' Cai na campanha do município (abr–jun).' : '');",
  "html += '<b>Rabies shot UP TO DATE</b> — the next one is due in ' + dv +\n        ' days (' + dataFmt + ').' +\n        (naCampanha ? ' It lands in the municipal campaign (Apr–Jun).' : '');",
  "html += '<b>狂犬病注射は期限内</b> — 次の期限まであと ' + dv +\n        ' 日（' + dataFmt + '）。' +\n        (naCampanha ? '自治体の集合注射（4〜6月）に重なります。' : '');"),
 ("html += 'Cadastra a data da última antirrábica que a sala passa a ' +\n      'te lembrar do vencimento — ela é anual e obrigatória por lei.';",
  "html += 'Register the date of the last rabies shot and the room starts ' +\n      'reminding you of the due date — it’s yearly and required by law.';",
  "html += '最後の狂犬病注射の日付を登録すると、部屋が期限を' +\n      '思い出させ始めます — 年1回、法律で義務です。';"),
 ("a.download = 'carteirinha-' + (cart.nome || 'meu-bicho') + '.json';",
  "a.download = 'pet-card-' + (cart.nome || 'my-pet') + '.json';",
  "a.download = 'pet-card-' + (cart.nome || 'uchi-no-ko') + '.json';"),
]

# nomes de raça em inglês (os demais já são o nome inglês padrão);
# em JP o nome exibido vira o campo jp dos mesmos dados.
RACAS_EN = {
 "Dachshund Miniatura": "Miniature Dachshund",
 "Dachshund Kaninchen": "Kaninchen Dachshund",
 "Pomeranian (Lulu da Pomerânia)": "Pomeranian",
 "Schnauzer Miniatura": "Miniature Schnauzer",
 "Bulldog Francês": "French Bulldog",
 "Maltês": "Maltese",
 "Pequinês": "Pekingese",
 "Husky Siberiano": "Siberian Husky",
 "Bulldog Inglês": "English Bulldog",
 "Poodle Standard": "Standard Poodle",
 "Galgo Italiano": "Italian Greyhound",
 "Corgi Pembroke": "Pembroke Welsh Corgi",
 "Pinscher Miniatura": "Miniature Pinscher",
 "Spitz Japonês": "Japanese Spitz",
 "Sheltie": "Shetland Sheepdog",
 "Cocker Americano": "American Cocker Spaniel",
 "Cocker Inglês": "English Cocker Spaniel",
 "Westie": "West Highland White Terrier",
 "Vira-lata (até 10 kg)": "Mixed breed (under 10 kg)",
 "Vira-lata (10–20 kg)": "Mixed breed (10–20 kg)",
 "Vira-lata (20–30 kg)": "Mixed breed (20–30 kg)",
 "Vira-lata / gato japonês": "Mixed / Japanese cat",
 "Norueguês da Floresta": "Norwegian Forest Cat",
 "Persa": "Persian",
}

def racas_nativas(html, lang):
    m = re.search(r'const RACAS = (\{.*?\});\n', html)
    if not m:
        raise SystemExit("RACAS não encontrado na fonte")
    dados = json.loads(m.group(1))
    for lista in dados.values():
        for r in lista:
            if lang == "ja":
                r["nome"] = r["jp"]
            elif r["nome"] in RACAS_EN:
                r["nome"] = RACAS_EN[r["nome"]]
    novo = "const RACAS = " + json.dumps(dados, ensure_ascii=False) + ";\n"
    return html[:m.start()] + novo + html[m.end():]

def gerar(lang):
    fonte = open(os.path.join(RAIZ, FONTE), encoding="utf-8").read()
    html = fonte
    idx = 1 if lang == "en" else 2
    faltando = []
    for linha in TABELA + JS:
        if linha[0] not in html:
            faltando.append(linha[0][:70])
        html = html.replace(linha[0], linha[idx])
    if faltando:
        raise SystemExit(f"pet/{lang}: frases PT não encontradas: {faltando}")
    html = racas_nativas(html, lang)
    if lang == "ja":
        # nome já é japonês: não repetir "柴 · 柴"
        alvo = "$('raca-nome').textContent = r.nome + ' · ' + r.jp;"
        assert alvo in html
        html = html.replace(alvo, "$('raca-nome').textContent = r.nome;")
    # decimal com ponto em EN/JP
    assert html.count(".replace('.', ',')") == 4, html.count(".replace('.', ',')")
    html = html.replace(".replace('.', ',')", "")
    # caminhos: casa/pet/ -> casa/<lang>/pet/ (um nível a mais)
    html = html.replace('src="../capas/', 'src="../../capas/')
    _v = pwa_salas.VERSAO_ICONE
    assert f"../../pwa/pet-pt.webmanifest?v={_v}" in html
    html = html.replace(f"../../pwa/pet-pt.webmanifest?v={_v}",
                        f"../../../pwa/pet-{lang}.webmanifest?v={_v}")
    html = html.replace("../../icons/", "../../../icons/")
    html = html.replace("register('../../sw.js')",
                        "register('../../../sw.js')")
    html = html.replace('apple-mobile-web-app-title" content="Vai Comigo?"',
                        'apple-mobile-web-app-title" content="'
                        + ("Can My Dog?" if lang == "en" else "一緒に行ける？")
                        + '"')
    # topo e rodapé nativos com seletor PT/EN/日本語
    html, n = re.subn(r'<header class="top">.*?</header>', header(lang), html, count=1, flags=re.S)
    assert n == 1
    html, n = re.subn(r'<div class="footnav">.*?</div>', footnav(lang), html, count=1, flags=re.S)
    assert n == 1
    html = html.replace("</head>", '<meta name="agx-build" content="2026-12-12-pet">\n</head>', 1)
    destino = os.path.join(RAIZ, "casa", lang, "pet", "index.html")
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    open(destino, "w", encoding="utf-8").write(html)
    return destino

def hash_fonte():
    return {"pet": hashlib.sha256(open(os.path.join(RAIZ, FONTE), "rb").read()).hexdigest()}

if __name__ == "__main__":
    if "--check" in sys.argv:
        estado = json.load(open(ESTADO, encoding="utf-8"))
        if estado.get("pet") != hash_fonte()["pet"]:
            print("VERSÃO VELHA: pet — rode casa/pet_linguas.py e revise JP/EN")
            sys.exit(1)
        print("pet JP/EN em dia com a fonte PT")
    else:
        for lang in ("ja", "en"):  # japonês primeiro
            print("gerado", gerar(lang))
        json.dump(hash_fonte(), open(ESTADO, "w", encoding="utf-8"), indent=1)
        print("estado gravado", ESTADO)
