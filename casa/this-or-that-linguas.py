#!/usr/bin/env python3
"""THIS OR THAT? nativo EN/JP a partir da mesma fonte PT.

Função/dado idênticos nas três línguas (mesmos temas, glifos, traços e
pontuação); perguntas, escolhas, perfil e card escritos nativamente por
língua (rascunho de olho gratuito da frota, revisado — 12/12/2026).
Uso: python3 casa/this-or-that-linguas.py [--check]
--check falha se a fonte PT mudou sem regenerar (vigia de versão velha;
nunca traduz sozinho — frase PT nova faz o gerador parar e pedir revisão).
"""
import hashlib, json, os, re, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESTADO = os.path.join(RAIZ, "casa", "this-or-that-linguas-estado.json")
FONTE = os.path.join(RAIZ, "casa", "this-or-that", "index.html")

NAV = {
 "en": ('<nav class="agxnav" aria-label="AGAINDEX navigation"><span class="linha1">'
        '<a class="agxlogo" href="../">AGAINDEX</a>'
        '<span class="agxlang"><a href="../../this-or-that/">PT</a>'
        '<a href="./" aria-current="true">EN</a><a href="../../ja/this-or-that/">日本語</a></span></span>'
        '<span class="agxlinks"><a href="../">Home</a><a href="../#salas">Rooms</a>'
        '<a href="./" aria-current="page">This or That?</a>'
        '<a href="../cards/">Cards</a><a href="../contador/">Count It</a>'
        '<a href="../timer/">Time It</a>'
        '<a href="../../../diretorio/en/michi-no-eki.html">Stations</a>'
        '<a href="../../../diretorio/en/banhos.html">Baths</a>'
        '<a href="../placar/">Scoreboard</a>'
        '<a class="agxemp" href="../../../empresa/" title="For companies">Companies ↗</a></span></nav>'),
 "ja": ('<nav class="agxnav" aria-label="AGAINDEX ナビゲーション"><span class="linha1">'
        '<a class="agxlogo" href="../">AGAINDEX</a>'
        '<span class="agxlang"><a href="../../this-or-that/">PT</a>'
        '<a href="../../en/this-or-that/">EN</a><a href="./" aria-current="true">日本語</a></span></span>'
        '<span class="agxlinks"><a href="../">ホーム</a><a href="../#salas">部屋</a>'
        '<a href="./" aria-current="page">THIS OR THAT?</a>'
        '<a href="../cards/">カード</a><a href="../contador/">COUNT IT</a>'
        '<a href="../timer/">TIME IT</a>'
        '<a href="../../../diretorio/ja/michi-no-eki.html">道の駅</a>'
        '<a href="../../../diretorio/ja/banhos.html">お風呂</a>'
        '<a href="../placar/">スコア</a>'
        '<a class="agxemp" href="../../../empresa/ja/" title="企業向け">企業向け ↗</a></span></nav>'),
}
FOOT = {
 "en": ('<footer class="agxfoot"><a href="../">Home</a><a href="../#salas">Rooms</a>'
        '<a href="./">This or That?</a><a href="../cards/">Cards</a>'
        '<a href="../contador/">Count It</a><a href="../timer/">Time It</a>'
        '<a href="../../../diretorio/en/michi-no-eki.html">Stations</a>'
        '<a href="../../../diretorio/en/banhos.html">Baths</a>'
        '<a href="../../../empresa/">For companies</a>'
        '<div>AGAINDEX — THIS OR THAT? · {linha}</div></footer>'),
 "ja": ('<footer class="agxfoot"><a href="../">ホーム</a><a href="../#salas">部屋</a>'
        '<a href="./">THIS OR THAT?</a><a href="../cards/">カード</a>'
        '<a href="../contador/">COUNT IT</a><a href="../timer/">TIME IT</a>'
        '<a href="../../../diretorio/ja/michi-no-eki.html">道の駅</a>'
        '<a href="../../../diretorio/ja/banhos.html">お風呂</a>'
        '<a href="../../../empresa/ja/">企業向け</a>'
        '<div>AGAINDEX — THIS OR THAT? · {linha}</div></footer>'),
}

# texto nativo revisado: traits/decks/mix/ui por língua.
# duelo = [rótulo, sub, rótulo, sub]; glifo e traço vêm da fonte PT.
DADOS = {'en': {'traits': {'raiz': {'nome': 'Rooted',
                            'titulo': 'The Root Keeper',
                            'frase': 'You trust what has history: the familiar place, the repeated ritual, '
                                     'the flavor that never changes.'},
                   'rua': {'nome': 'Street',
                           'titulo': 'The Asphalt Child',
                           'frase': 'You feed on people, motion and a brand-new corner. Standing still is '
                                    "the one thing you don't do."},
                   'calma': {'nome': 'Slow tide',
                             'titulo': 'The Calm Tide',
                             'frase': 'You guard your pace like a treasure: no rush, no noise, no guilt.'},
                   'fome': {'nome': 'Appetite',
                            'titulo': 'The Hearty Eater',
                            'frase': "You decide with your stomach and you're usually right: real pleasure, "
                                     'right now, no apologies.'},
                   'bolso': {'nome': 'Wallet',
                             'titulo': 'The Smart Wallet',
                             'frase': 'You make money stretch without serving it: every coin knows where '
                                      "it's going."},
                   'estrada': {'nome': 'Road',
                               'titulo': 'The Wanderer',
                               'frase': 'You belong to the road: head out, look around, stop wherever you '
                                        'feel like it. The destination can wait.'}},
        'decks': [{'id': 'comida',
                   'nome': 'Real Food',
                   'desc': 'Ramen, konbini runs, street markets, and 3 PM treats.',
                   'duelos': [['Corner ramen', 'broth that hugs you', 'Soft udon', 'light, direct, no fuss'],
                              ['Konbini onigiri',
                               'done in one minute',
                               'Full bento box',
                               'set table, take your time'],
                              ['Counter sushi',
                               'one by one, watching the chef',
                               'Kaiten-zushi',
                               "plates spinning, you're the boss"],
                              ['Sizzling takoyaki',
                               'burns your tongue, totally worth it',
                               'Sweet taiyaki',
                               'crispy on the outside'],
                              ['Hotel breakfast',
                               'bread, eggs, zero dishes',
                               'Rice and miso at home',
                               'the day starts right'],
                              ['Korean BBQ',
                               'smoke, chatter, seconds',
                               'Shabu-shabu',
                               'clean broth, steady hands'],
                              ['Matcha ice cream',
                               'just enough bitterness',
                               'Vanilla soft serve',
                               'an absolute classic'],
                              ['Spicy curry', 'sweaty forehead, want more', 'Mild curry', 'pure comfort'],
                              ['Morning market',
                               'taste everything as you walk',
                               'Market with a list',
                               'focus, price, done'],
                              ['Crispy karaage', 'juicy on the inside', 'Light tempura', 'almost a cloud'],
                              ['Konbini sweet',
                               'pocket-sized happiness',
                               'Fancy bakery sweet',
                               'pretty box, special occasion'],
                              ['Eating on the go',
                               'the street is your table',
                               'Sit down and linger',
                               'a proper meal']]},
                  {'id': 'cidade',
                   'nome': 'City & Street',
                   'desc': 'Trains, alleyways, neon lights, and heading home.',
                   'duelos': [['On-time train',
                               'down to the exact minute',
                               'Car with a playlist',
                               'you drive the route'],
                              ['Narrow alley',
                               'hidden little shops',
                               'Wide avenue',
                               'everything in plain sight'],
                              ['24h konbini',
                               'always a light on',
                               'Neighborhood shop',
                               'the owner knows your name'],
                              ['High viewpoint',
                               'the whole city at once',
                               'Street-level view',
                               'detail by detail'],
                              ['Riverside bike',
                               'wind in your face',
                               'Walking with no plan',
                               'getting lost on purpose'],
                              ['Shiny glass tower',
                               'future reflections',
                               'Old wooden house',
                               'smell of history'],
                              ['Lunchtime park', 'bench, shade, silence', 'Crowded plaza', 'good energy'],
                              ['Phone map', 'the perfect route', 'Ask a local', 'people helping people'],
                              ['City rain',
                               'umbrella and neon',
                               'Crisp winter sky',
                               'sharp air, harsh light'],
                              ['Your home turf',
                               'shortcuts memorized',
                               'New neighborhood, weekly',
                               'never gets old'],
                              ['Giant station',
                               'everything in one place',
                               'Tiny station',
                               'one train, one bench'],
                              ['Home early',
                               'night is for resting',
                               'City till late',
                               'the streets light up']]},
                  {'id': 'fds',
                   'nome': 'Weekend Mode',
                   'desc': 'Sleeping in, onsen trips, cleaning, or escaping.',
                   'duelos': [['Sleep in late',
                               'no alarm clocks',
                               'Sunrise wakeup',
                               'make the most of the day'],
                              ['Morning onsen',
                               'steam and silence',
                               'Sauna and cold plunge',
                               'the good kind of shock'],
                              ['BBQ with friends',
                               'smoke and laughter',
                               'Movie under a blanket',
                               'popcorn and pause'],
                              ['Cleaning with music',
                               'house smells brand new',
                               'Creative mess',
                               'deal with it Monday'],
                              ['Flea market',
                               'hunting for treasure',
                               'Brand new, still sealed',
                               'that fresh-box smell'],
                              ['Light hike',
                               'greenery and views',
                               'Air-conditioned mall',
                               'strolling without sweat'],
                              ['Cook a new recipe',
                               'the kitchen is a lab',
                               'Order the usual',
                               'zero risk, pure joy'],
                              ['Family game night',
                               'revenge is the rule',
                               'Read till the end',
                               'blissful silence'],
                              ['Head out, no plan',
                               'the day decides',
                               'Plan locked in',
                               'every hour in its place'],
                              ['Off-season beach', 'empty and gorgeous', 'City pool', 'close and simple'],
                              ['Big family table',
                               'everyone together',
                               'A day just for you',
                               'recharge on your own'],
                              ['Sunday: plan the week',
                               'everything under control',
                               'Sunday: forget it all',
                               'Monday can fend for itself']]},
                  {'id': 'dinheiro',
                   'nome': 'Money, No Drama',
                   'desc': 'Saving, spending, bargaining, and dreaming.',
                   'duelos': [['Save first',
                               'pay yourself before anything',
                               'Enjoy now',
                               'life is happening today'],
                              ['Good used find', 'half the price', 'New with warranty', 'sleep easy'],
                              ['Cheap annual plan',
                               'commitment that pays off',
                               'Month-to-month freedom',
                               'no ties attached'],
                              ['Unforgettable experience',
                               'a memory for life',
                               'A thing built to last',
                               "it's there every day"],
                              ['Haggle always',
                               'the discount is the game',
                               'Fair price, no fuss',
                               'your time is worth more'],
                              ['Points card',
                               'every purchase gives back',
                               'Cash in hand',
                               'see the money leave'],
                              ['Small home, big life',
                               'room left over to live',
                               'Big home, everything in it',
                               'comfort at home'],
                              ['Fix the old one', 'the story continues', 'Trade for new', 'turning the page'],
                              ['Invest and forget',
                               'time does the work',
                               'Savings, guaranteed',
                               'sleep without thinking'],
                              ['Splurge on someone you love',
                               'their face is worth it all',
                               'Handmade gift',
                               'your time is the gift'],
                              ['Work more, earn more',
                               'a clear target',
                               'Work less, live more',
                               'time is a salary too'],
                              ['Big, distant dream',
                               'one day it lands',
                               'Small pleasure today',
                               'happiness in installments']]},
                  {'id': 'viagem',
                   'nome': 'Road Trip',
                   'desc': 'Open roads, michi-no-eki, snow, and heading back.',
                   'duelos': [['Backroads, no tolls',
                               'slow down, see it all',
                               'Expressway',
                               'get there fast and enjoy'],
                              ['Sleep in the car',
                               'wake up at the destination',
                               'Inn with futon',
                               'real bath and bed'],
                              ['Morning michi-no-eki',
                               'local goods and coffee',
                               'Roadside konbini',
                               'fast and guaranteed'],
                              ['Snow and snowboarding',
                               'fall down and get back up',
                               'Onsen with a view',
                               'steam against the cold'],
                              ['Paper map', 'folding is a ritual', 'GPS voice', 'never miss a turn'],
                              ['Famous city',
                               'see the postcard',
                               'Village with no tourists',
                               'just you and the silence'],
                              ['Light backpack',
                               'only the essentials',
                               'Full suitcase',
                               'prepared for anything'],
                              ['Strange local food',
                               'try it without knowing',
                               'Familiar food',
                               'peace of mind'],
                              ['Photo of everything', 'memories kept', 'Eyes, no phone', 'memories lived'],
                              ['Sunrise wake-up', 'sky on fire', 'Starry night', 'giant silence'],
                              ['Stop at every viewpoint',
                               'the journey is the trip',
                               'Straight to destination',
                               'total focus'],
                              ['Return the same way',
                               'the familiar comforts',
                               'Loop back another way',
                               'a new trip on the way back']]}],
        'mix': {'nome': 'House Mix', 'desc': 'Twelve duels drawn from every theme.'},
        'ui': {'title_suffix': 'choice duel',
               'meta_desc': 'Twelve quick duels, one simple gesture: tap what feels most like you. At the '
                            'end, get a shareable profile card. All on-device, no login.',
               'og_desc': '12 quick duels, one tap — and a shareable profile card at the end.',
               'kicker': 'Choice Room · 12 duels · 1 minute',
               'sub_html': "Two sides, one gesture: <b>tap what fits you best</b> — don't overthink it, your "
                           'first impulse is right. In the end, your profile builds into a card you can '
                           'share.',
               'how1': 'Tap or swipe to choose',
               'how2': 'On PC: ← → or 1 · 2',
               'how3': 'No login, everything stays on your device',
               'aria_home': 'Choose theme',
               'aria_game': 'Duel',
               'aria_end': 'Your profile',
               'aria_traits': 'Your profile taking shape',
               'aria_card': 'THIS OR THAT? profile card',
               'undo': '↩ Go back',
               'quit': 'Switch theme',
               'game_hint': 'There are no right answers — only yours. Swiping works too.',
               'rkicker': 'Your profile',
               'download': 'Download card (PNG)',
               'share': 'Share',
               'copy': 'Copy text',
               'again': 'Play again',
               'newtheme': 'Another theme',
               'end_hint': 'Your profile is built entirely from your 12 choices — nothing leaves your '
                           'device.',
               'footer_line': 'your choices stay on your device',
               'duels_arrow': '12 duels →',
               'choose_aria': 'Choose: {rotulo} — {sub}',
               'forming': 'Your profile is shaping up here…',
               'toast_no_undo': 'No previous choice to go back to.',
               'lastchip': 'Your last profile: {titulo} · code {codigo} — beat this?',
               'lastchip_times': "you've played {vezes} times on this device",
               'end_phrase_suffix': "And you've got a strong lean toward {segundo} ({pct}% of your choices) "
                                    '— that blend is totally you.',
               'your_picks': 'Your 12 choices:',
               'card_choices': '12 choices',
               'card_cta': 'play and compare →',
               'toast_download': 'Card downloaded. Post it and tag whoever will disagree.',
               'toast_copy_ok': 'Text copied — paste it anywhere.',
               'toast_copy_fail': "Couldn't copy automatically — use the download button.",
               'share_profile': 'My profile: {titulo} ({pct}%) leaning toward {segundo} ({pct2}%).',
               'share_picks': 'My choices: {lista}',
               'share_code': 'Code {codigo} — play and compare with me: AGAINDEX'}},
 'ja': {'traits': {'raiz': {'nome': '根っこ',
                            'titulo': '根っこの守り人',
                            'frase': '歴史のあるものを信じる人。慣れた場所、繰り返しの所作、いつもの味が一番落ち着く。'},
                   'rua': {'nome': '街', 'titulo': '街の子', 'frase': '人と動きと新しい角が栄養源。じっとしているのだけは、どうも苦手。'},
                   'calma': {'nome': '凪', 'titulo': '凪のひと', 'frase': '自分のペースを宝物みたいに守る人。急がない、騒がない、罪悪感もない。'},
                   'fome': {'nome': '食欲', 'titulo': '食欲に正直な人', 'frase': 'お腹の声で決めて、だいたい当たる人。具体的な快楽を、今、遠慮なく。'},
                   'bolso': {'nome': 'やりくり', 'titulo': 'やりくり上手', 'frase': 'お金に使われず、お金を働かせる人。どの硬貨も行き先を知っている。'},
                   'estrada': {'nome': '旅路',
                               'titulo': '風まかせの旅人',
                               'frase': '道そのものが居場所の人。出かけて、眺めて、気が向いたら止まる。目的地は少し待ってて。'}},
        'decks': [{'id': 'comida',
                   'nome': '美味しいごはん',
                   'glifo': '食',
                   'cor': '#bb141d',
                   'desc': 'ラーメン、コンビニ、市場、そして15時の甘いもの。',
                   'duelos': [['街のラーメン', '心にしみるスープ', '柔らかうどん', 'やさしく直球'],
                              ['コンビニのおにぎり', 'サクッとすぐ片付く', 'ちゃんとした弁当', '座ってのんびり'],
                              ['カウンターの寿司', '職人と向き合う一貫', '回転寿司', 'お皿が回る楽しさ'],
                              ['アツアツのたこ焼き', 'ベロを火傷しても最高', 'たい焼き', '外はカリッと'],
                              ['ホテルの朝食', '洗い物ゼロの幸せ', '家で味噌汁ごはん', '一日が正しく始まる'],
                              ['韓国焼肉', '煙と賑やかな会話', 'しゃぶしゃぶ', '透き通るスープ'],
                              ['抹茶アイス', '絶妙な苦味', 'バニラソフト', '王道の美味しさ'],
                              ['辛口カレー', '汗をかいてまた一口', '甘口カレー', '安心の味わい'],
                              ['朝の市場', '歩きながら味見', 'リスト通りのスーパー', '目的買いでスッキリ'],
                              ['サクサク唐揚げ', '中から肉汁じゅわ', '軽い天ぷら', '雲みたいに軽い'],
                              ['コンビニスイーツ', 'ちょっとしたご褒美', '専門店のケーキ', '特別な日に'],
                              ['歩き食い', '街がそのまま食堂', '店でゆっくり', '食事は立派な予定']]},
                  {'id': 'cidade',
                   'nome': '街と暮らし',
                   'glifo': '街',
                   'cor': '#1d4ed8',
                   'desc': '電車、路地、コンビニ、そして家路へ。',
                   'duelos': [['時間通りの電車', '一分の狂いもない', '車でプレイリスト', '道は自分で決める'],
                              ['狭い路地裏', '隠れた名店がある', '広い大通り', '見通しが良くて安心'],
                              ['24時間コンビニ', 'いつだって明るい', '近所の個人商店', '店主が顔を覚えてる'],
                              ['高台の展望台', '街を一望できる', '目線の高さの街', '一つずつ眺める'],
                              ['川沿いの自転車', '風を切る気持ちよさ', 'あてもなく歩く', 'あえて迷子になる'],
                              ['ガラス張りの新ビル', '未来的な輝き', '古い木造建築', '歴史を感じる匂い'],
                              ['昼休みの公園', '木陰の静けさ', '賑やかな広場', '活気をもらう'],
                              ['スマホの地図', '完璧な最短ルート', '道行く人に聞く', '人の温かさに触れる'],
                              ['街の雨', '傘に当たるネオン', '冬の晴れ空', 'キリッとした冷気'],
                              ['勝手を知った街', '裏道まで完璧', '初めての街', 'いつ来ても新鮮'],
                              ['巨大ターミナル駅', '何でも揃う便利さ', '小さな地元の駅', '電車とベンチだけ'],
                              ['早めに帰宅', '夜はゆっくり休む', '夜遅くまでの街', '街が活気づく時間']]},
                  {'id': 'fds',
                   'nome': '週末の過ごし方',
                   'glifo': '休',
                   'cor': '#0e7a4f',
                   'desc': '寝る、温泉、大掃除、あるいはどこかへ逃避。',
                   'duelos': [['寝坊する朝', '目覚まし時計なし', '朝日で起きる', '得した気分になる'],
                              ['朝風呂の温泉', '湯気と静寂', 'サウナと水風呂', '最高のトトノイ'],
                              ['友人とのバーベキュー', '煙と笑い声', '布団で映画鑑賞', 'ポップコーンとダラダラ'],
                              ['音楽かけながら大掃除', '部屋が生まれ変わる', '散らかったまま', '片付けは月曜に'],
                              ['フリーマーケット', '掘り出し物を探す', '新品、未開封', '箱を開けるワクワク'],
                              ['軽いハイキング', '緑と開けた景色', '冷えたショッピングモール', '汗をかかない快適さ'],
                              ['新しいレシピに挑戦', 'キッチンは実験室', 'いつもの定番を頼む', '失敗ゼロの安心感'],
                              ['家族でボードゲーム', 'リベンジは必須', '読書で一日を終える', '静かな贅沢時間'],
                              ['ノープランのお出かけ', '行き先は気分次第', 'ガチガチのスケジュール', '時間を無駄にしない'],
                              ['オフシーズンの海', '静かで美しい砂浜', '街の市民プール', '近くて手軽'],
                              ['家族みんなで食卓', '全員集合のごはん', '一人の完全な休日', '誰にも邪魔されない'],
                              ['日曜の夜：来週の準備', 'すべてを完璧に把握', '日曜の夜：現実逃避', '月曜日のことは忘れる']]},
                  {'id': 'dinheiro',
                   'nome': 'お財布事情',
                   'glifo': '円',
                   'cor': '#b8860b',
                   'desc': '貯める、使う、値切る、そして夢を見る。',
                   'duelos': [['先取り貯金', '自分への支払いが先', '今を楽しむ', '人生は一度きり'],
                              ['状態の良い中古', '半額で手に入る', '保証付きの新品', '安心して眠れる'],
                              ['お得な年払い', '長い目でお得', '月々払いでのびのび', 'いつでも辞められる'],
                              ['忘れられない体験', '思い出は一生もの', '長く使えるモノ', 'ずっと手元に残る'],
                              ['値切り交渉', 'ディスカウントの駆け引き', '適正価格で円満に', '時間と平和が大事'],
                              ['ポイント還元', '少しずつ戻ってくる', '現金払い', '使った実感がわく'],
                              ['小さな家、大きな暮らし', '余白は遊びに', 'ゆったり広い家', '家の中での快適さ'],
                              ['古くなったものを直す', '歴史をつなぐ', '新しく買い替える', '新しいページを開く'],
                              ['投資して寝かせる', '時間がお金を増やす', '確実に貯める', '眠れる安心感'],
                              ['大切な人へ奮発', '喜ぶ顔が見たい', '手作りのプレゼント', '時間をかけた贈り物'],
                              ['働いてしっかり稼ぐ', '目標がクリア', 'ほどほどに働いて暮らす', '時間も立派な給料'],
                              ['大きな夢を見る', 'いつか絶対に', '今の小さな贅沢', '小さな幸せをコツコツ']]},
                  {'id': 'viagem',
                   'nome': 'ドライブの旅',
                   'glifo': '旅',
                   'cor': '#7c3aed',
                   'desc': '一般道、道の駅、雪景色、そして帰り道。',
                   'duelos': [['一般道でトコトコ', '景色を楽しみながら', '高速道路でビュン', 'サクッと到着して遊ぶ'],
                              ['車中泊で寝起き', '起きたら目的地', '布団のある宿', 'お風呂と本物のベッド'],
                              ['朝の道の駅', '地元の名産とコーヒー', '道のコンビニ', '速くて確実'],
                              ['雪とスノーボード', '転んで笑って', '雪見露天風呂', '冷えた体に温泉がしみる'],
                              ['紙のロードマップ', '折りたたむ儀式', 'カーナビの案内', '絶対に道を間違えない'],
                              ['有名な観光地', '一度は見ておきたい', '観光客のいない村', '静けさを独り占め'],
                              ['軽いバックパック', '身軽でフットワーク軽く', '大きなスーツケース', '何があっても大丈夫'],
                              ['謎のローカルフード', 'とりあえず食べてみる', '知ってる味の安心感', 'お腹も心も平和'],
                              ['何でも写真に撮る', '思い出を切り取る', 'スマホなしで見る', '記憶に焼き付ける'],
                              ['ご来光を拝む', '空の色が変わる瞬間', '満天の星空', '巨大な静けさの中へ'],
                              ['展望台に全部寄る', '寄り道こそが旅', '目的地へ直行', '無駄なくスマートに'],
                              ['行きと同じ道で帰る', '見慣れた景色にホッとする', '違う道から帰る', '帰り道も新しい冒険']]}],
        'mix': {'nome': '家のミックス', 'desc': '全テーマからランダムに選んだ二択12問。'},
        'ui': {'title_suffix': 'どっち派？',
               'meta_desc': '直感で選ぶ二択12問。タップするだけで、あなたのタイプがカードになります。ログイン不要、端末の中だけで完結。',
               'og_desc': '12の直感二択、タップするだけ。最後にあなたのプロフィールカードが完成！',
               'kicker': '直感の二択 · 12問 · 1分',
               'sub_html': '2つの選択肢、迷わず<b>「自分っぽい方」をタップ</b>するだけ。深く考えず、最初の直感でどうぞ。最後にあなた専用のプロフカードが完成します。',
               'how1': 'タップまたはスワイプで選択',
               'how2': 'PCなら ← → キーか 1 · 2',
               'how3': 'ログイン不要、端末だけで完結',
               'aria_home': 'テーマを選ぶ',
               'aria_game': '二択',
               'aria_end': 'あなたの結果',
               'aria_traits': 'プロフィール集計中',
               'aria_card': '結果シェア用カード',
               'undo': '↩ 一つ戻る',
               'quit': 'テーマを変える',
               'game_hint': '正解はありません、あなたの気分が答えです。横スワイプでも選べます。',
               'rkicker': 'あなたのタイプ',
               'download': 'カードを保存 (PNG)',
               'share': 'シェアする',
               'copy': 'テキストをコピー',
               'again': 'もう一度遊ぶ',
               'newtheme': '別のテーマへ',
               'end_hint': 'この結果はあなたの12回の選択から作られています。データは端末内だけに残ります。',
               'footer_line': '選択データはあなたの端末内だけに保存されます',
               'duels_arrow': '二択12問 →',
               'choose_aria': '選ぶ: {rotulo} — {sub}',
               'forming': 'あなたのタイプを分析中…',
               'toast_no_undo': 'これ以上戻れません。',
               'lastchip': '前回の結果は「{titulo}」（{codigo}）。超えられる？',
               'lastchip_times': 'この端末で{vezes}回プレイ済み',
               'end_phrase_suffix': 'さらに「{segundo}」の要素も{pct}%入っている。この混ざり具合が、あなたらしさ。',
               'your_picks': 'あなたの12の選択：',
               'card_choices': '12の選択',
               'card_cta': '遊んで比べてみて →',
               'toast_download': 'カードを保存しました。友達にシェアしてどっち派か聞いてみよう！',
               'toast_copy_ok': 'テキストをコピーしました。好きなところに貼り付けてね。',
               'toast_copy_fail': 'コピーできませんでした。カードの保存ボタンをお試しください。',
               'share_profile': '私のタイプは「{titulo}」({pct}%)、隠し味は「{segundo}」({pct2}%)でした。',
               'share_picks': '私の選択：{lista}',
               'share_code': '診断コード {codigo} — あなたもやってみて結果を比べてみよう！ AGAINDEX'}}}

# moldura: (trecho PT exato, chave em ui) — {chave} vira o texto nativo
MOLDURA = [
 ('<title>THIS OR THAT? — duelo de escolhas · AGAINDEX</title>',
  '<title>THIS OR THAT? — {title_suffix} · AGAINDEX</title>'),
 ('content="Doze duelos rápidos, um gesto só: toque no que é mais você. No fim, um perfil postável com a sua cara. Tudo no seu aparelho, sem login."',
  'content="{meta_desc}"'),
 ('content="Doze duelos rápidos, um gesto só: toque no que é mais você. No fim, um perfil postável com a sua cara. Tudo no seu aparelho, sem login."',
  'content="{og_desc}"'),
 ('<div class="kicker">Sala de escolhas · 12 duelos · 1 minuto</div>',
  '<div class="kicker">{kicker}</div>'),
 ('<p class="sub">Dois lados, um gesto: <b>toque no que é mais você</b> — sem pensar muito, o primeiro impulso é o certo. No fim, seu perfil se forma e vira um card pra postar.</p>',
  '<p class="sub">{sub_html}</p>'),
 ('aria-label="Escolher tema"', 'aria-label="{aria_home}"'),
 ('aria-label="Duelo"', 'aria-label="{aria_game}"'),
 ('aria-label="Seu perfil se formando"', 'aria-label="{aria_traits}"'),
 ('aria-label="Seu perfil"', 'aria-label="{aria_end}"'),
 ('alt="Card do seu perfil THIS OR THAT?"', 'alt="{aria_card}"'),
 ('<span>Toque ou deslize pro lado</span>', '<span>{how1}</span>'),
 ('<span>No PC: ← → ou 1 · 2</span>', '<span>{how2}</span>'),
 ('<span>Sem login, tudo no seu aparelho</span>', '<span>{how3}</span>'),
 ('>↩ Voltar uma<', '>{undo}<'),
 ('>Trocar de tema<', '>{quit}<'),
 ('<p class="hint">Não tem resposta certa — tem a sua. Deslizar o dedo pro lado também escolhe.</p>',
  '<p class="hint">{game_hint}</p>'),
 ('<div class="rkicker" id="r-kicker">Seu perfil</div>',
  '<div class="rkicker" id="r-kicker">{rkicker}</div>'),
 ('>Baixar o card (PNG)<', '>{download}<'),
 ('>Compartilhar<', '>{share}<'),
 ('>Copiar texto<', '>{copy}<'),
 ('>Jogar de novo<', '>{again}<'),
 ('>Outro tema<', '>{newtheme}<'),
 ('O perfil é uma brincadeira montada só das suas 12 escolhas — nada sai do seu aparelho.',
  '{end_hint}'),
 ('<span class="n">12 duelos →</span>', '<span class="n">{duels_arrow}</span>'),
 ('\'<span class="trait">Seu perfil vai se formando aqui…</span>\'',
  '\'<span class="trait">{forming}</span>\''),
 ('toast("Ainda não há escolha pra voltar.")', 'toast("{toast_no_undo}")'),
 ('toast("Card baixado. Posta e marca quem vai discordar.")', 'toast("{toast_download}")'),
 ('function ok(){toast("Texto copiado — cola onde quiser.");}',
  'function ok(){toast("{toast_copy_ok}");}'),
 ('toast("Não deu pra copiar aqui — usa o botão de baixar o card.")',
  'toast("{toast_copy_fail}")'),
 ('ctx.fillText(jogo.tema.nome+" · 12 escolhas",72,382);',
  'ctx.fillText(jogo.tema.nome+" · {card_choices}",72,382);'),
 ('ctx.fillText("joga e compara →",W-72,H-84);',
  'ctx.fillText("{card_cta}",W-72,H-84);'),
 ('/* ===== dados: preferência pura, nenhum fato — só gosto ===== */',
  '/* ===== data: pure preference, no facts — just taste ===== */'),
 ('/* duelo: [rótulo, glifo, sub, traço,  rótulo, glifo, sub, traço] */',
  '/* duel: [label, glyph, sub, trait,  label, glyph, sub, trait] */'),
 ('/* ===== lógica pura (testável) ===== */', '/* ===== pure logic (testable) ===== */'),
 ('/* lado sorteado: metade das vezes espelha, pra não viciar a mão */',
  '/* side is drawn: mirrored half the time, so the hand does not learn */'),
 ('/* ===== interface ===== */', '/* ===== interface ===== */'),
 ('/* temas */', '/* themes */'),
 ('/* deslize: arrastar pro lado escolhe aquele lado */',
  '/* swipe: dragging sideways picks that side */'),
 ('/* ===== fim + card ===== */', '/* ===== end + card ===== */'),
 ('/* olho oval de rabisco, centro branco; dentes do lado direito */',
  '/* scribbled oval eye, white centre; teeth on the right side */'),
]

def js_str(s):
    return json.dumps(s, ensure_ascii=False)

def expr(template, **subs):
    """Template nativo com {x} -> expressão JS de concatenação."""
    partes = re.split(r"(\{\w+\})", template)
    out = []
    for p in partes:
        if p.startswith("{") and p.endswith("}"):
            out.append(subs[p[1:-1]])
        elif p:
            out.append(js_str(p))
    return "+".join(out) if out else '""'

def fonte_pt(html):
    """Temas/glifos/traços da fonte PT — a estrutura que EN/JP têm de espelhar."""
    metas = re.findall(r'\{id:"(\w+)",nome:"[^"]+",glifo:"([^"]+)",cor:"([^"]+)",desc:"[^"]+",duelos:\[', html)
    duelos = re.findall(r'^\s*\["[^"]+","([^"]+)","[^"]+","(\w+)",\s*"[^"]+","([^"]+)","[^"]+","(\w+)"\]', html, re.M)
    if len(metas) != 5 or len(duelos) != 60:
        raise SystemExit(f"fonte PT inesperada: {len(metas)} temas, {len(duelos)} duelos")
    return metas, duelos

def bloco_dados(lang, metas, duelos_pt):
    d = DADOS[lang]
    linhas = ["var TRAITS={"]
    for k, v in d["traits"].items():
        linhas.append(f' {k}:{{nome:{js_str(v["nome"])},titulo:{js_str(v["titulo"])},frase:{js_str(v["frase"])}}},')
    linhas[-1] = linhas[-1].rstrip(",")
    linhas.append("};")
    linhas.append("var TRAIT_KEYS=Object.keys(TRAITS);")
    linhas.append("/* duel: [label, glyph, sub, trait,  label, glyph, sub, trait] */")
    linhas.append("var DECKS=[")
    i = 0
    for (deck_id, glifo, cor), deck in zip(metas, d["decks"]):
        if deck["id"] != deck_id or len(deck["duelos"]) != 12:
            raise SystemExit(f"{lang}: tema {deck['id']} não espelha a fonte PT ({deck_id})")
        linhas.append(f'{{id:{js_str(deck_id)},nome:{js_str(deck["nome"])},glifo:{js_str(glifo)},'
                      f'cor:{js_str(cor)},desc:{js_str(deck["desc"])},duelos:[')
        for rot_l, sub_l, rot_r, sub_r in deck["duelos"]:
            g_l, t_l, g_r, t_r = duelos_pt[i]; i += 1
            linhas.append(f' [{js_str(rot_l)},{js_str(g_l)},{js_str(sub_l)},{js_str(t_l)},'
                          f' {js_str(rot_r)},{js_str(g_r)},{js_str(sub_r)},{js_str(t_r)}],')
        linhas[-1] = linhas[-1].rstrip(",")
        linhas.append("]},")
    linhas[-1] = linhas[-1].rstrip(",")
    linhas.append("];")
    return "\n".join(linhas)

def gerar(lang):
    fonte = open(FONTE, encoding="utf-8").read()
    metas, duelos_pt = fonte_pt(fonte)
    d, ui = DADOS[lang], DADOS[lang]["ui"]
    html = fonte
    faltando = []

    def troca(pt, novo):
        nonlocal html
        if pt not in html:
            faltando.append(pt[:70])
        html = html.replace(pt, novo)

    troca('<html lang="pt-BR">', f'<html lang="{lang}">')
    for pt, molde in MOLDURA:
        troca(pt, re.sub(r"\{(\w+)\}", lambda m: ui[m.group(1)], molde))
    # dados: TRAITS+DECKS inteiros, estrutura espelhada da fonte
    html, n = re.subn(r"var TRAITS=\{.*?\n\];", bloco_dados(lang, metas, duelos_pt),
                      html, count=1, flags=re.S)
    if n != 1:
        faltando.append("bloco TRAITS/DECKS")
    # mistura da casa (montarJogo + cartão de tema)
    troca('{id:"mix",nome:"Mistura da casa",cor:"#16130e"}',
          '{id:"mix",nome:%s,cor:"#16130e"}' % js_str(d["mix"]["nome"]))
    troca('{id:"mix",nome:"Mistura da casa",glifo:"混",cor:"#ffb3ab",'
          'desc:"Doze duelos sorteados de todos os temas.",mix:true}',
          '{id:"mix",nome:%s,glifo:"混",cor:"#ffb3ab",desc:%s,mix:true}'
          % (js_str(d["mix"]["nome"]), js_str(d["mix"]["desc"])))
    # frases montadas no JS
    troca('el.setAttribute("aria-label","Escolher: "+duelo[o]+" — "+duelo[o+2]);',
          'el.setAttribute("aria-label",%s);'
          % expr(ui["choose_aria"], rotulo="duelo[o]", sub="duelo[o+2]"))
    troca('c.innerHTML="Seu último perfil: <b></b> · código <b></b>"'
          '+(vezes>1?" · você já jogou "+vezes+" vezes neste aparelho":"")+" — bate esse?";\n'
          '  c.querySelectorAll("b")[0].textContent=ult.titulo;'
          'c.querySelectorAll("b")[1].textContent=ult.codigo;',
          'c.textContent=%s+(vezes>1?" ("+%s+")":"");'
          % (expr(ui["lastchip"], titulo="ult.titulo", codigo="ult.codigo"),
             expr(ui["lastchip_times"], vezes="vezes")))
    troca('$("r-kicker").textContent="Seu perfil · "+jogo.tema.nome+" · "'
          '+codigoPerfil(escolhas,jogo.tema.id);',
          '$("r-kicker").textContent=%s+" · "+jogo.tema.nome+" · "'
          '+codigoPerfil(escolhas,jogo.tema.id);' % js_str(ui["rkicker"]))
    sep = " " if lang == "en" else ""
    troca('$("r-phrase").textContent=t.frase+" E tem um pé firme em "'
          '+s.nome.toLowerCase()+" ("+perfilFinal.pct(perfilFinal.segundo)'
          '+"% das escolhas) — é essa mistura que é a sua cara.";',
          '$("r-phrase").textContent=t.frase+%s+%s;'
          % (js_str(sep), expr(ui["end_phrase_suffix"],
                               segundo="s.nome.toLowerCase()",
                               pct="perfilFinal.pct(perfilFinal.segundo)")))
    troca('"<b>Suas 12 escolhas:</b><br>"', js_str("<b>" + ui["your_picks"] + "</b><br>"))
    troca('return "THIS OR THAT? — "+tema.nome+"\\nMeu perfil: "+t.titulo+" ("'
          '+perfil.pct(perfil.topo)+"%) com um pé em "+s.nome+" ("'
          '+perfil.pct(perfil.segundo)+"%).\\n"+\n'
          '  "Minhas escolhas: "+escolhas.map(function(e){return e.rotulo;}).join(" · ")+"\\n"+\n'
          '  "Código "+codigoPerfil(escolhas,tema.id)+" — joga também e compara comigo: AGAINDEX";',
          'return "THIS OR THAT? — "+tema.nome+"\\n"+%s+"\\n"+%s+"\\n"+%s;'
          % (expr(ui["share_profile"], titulo="t.titulo", pct="perfil.pct(perfil.topo)",
                  segundo="s.nome", pct2="perfil.pct(perfil.segundo)"),
             expr(ui["share_picks"],
                  lista='escolhas.map(function(e){return e.rotulo;}).join(" · ")'),
             expr(ui["share_code"], codigo="codigoPerfil(escolhas,tema.id)")))
    # memória do aparelho por língua (título do último perfil não vaza de outra sala)
    html = html.replace('"tot-ultimo"', f'"tot-ultimo-{lang}"')
    html = html.replace('"tot-vezes"', f'"tot-vezes-{lang}"')
    # card: fonte com JP + quebra de linha por caractere no JP (sem espaços)
    html = html.replace("'-apple-system,'Segoe UI',sans-serif'",
                        "'-apple-system,'Segoe UI','Hiragino Sans','Noto Sans JP',sans-serif'")
    if lang == "ja":
        troca('var palavras=texto.split(" "),linha="",linhas=[];',
              'var palavras=/[぀-ヿ㐀-鿿]/.test(texto)?texto.split(""):texto.split(" "),linha="",linhas=[];')
        troca('var teste=linha?linha+" "+p:p;',
              'var teste=linha?linha+(/[぀-ヿ㐀-鿿]/.test(texto)?"":" ")+p:p;')
    # caminhos relativos: casa/this-or-that/ -> casa/<lang>/this-or-that/
    html = html.replace("../../manifest.webmanifest", "../../../manifest.webmanifest")
    html = html.replace("../../icons/", "../../../icons/")
    html = html.replace("register('../../sw.js')", "register('../../../sw.js')")
    html, n = re.subn(r'<nav class="agxnav[^"]*"[^>]*>.*?</nav>', NAV[lang], html, count=1, flags=re.S)
    if n != 1:
        faltando.append("nav")
    html, n = re.subn(r'<footer class="agxfoot">.*?</footer>',
                      FOOT[lang].format(linha=ui["footer_line"]), html, count=1, flags=re.S)
    if n != 1:
        faltando.append("footer")
    html = html.replace("</head>", '<meta name="agx-build" content="2026-12-12">\n</head>', 1)
    if faltando:
        raise SystemExit(f"{lang}: frases PT não encontradas (revisar, nunca traduzir sozinho): {faltando}")
    destino = os.path.join(RAIZ, "casa", lang, "this-or-that", "index.html")
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    open(destino, "w", encoding="utf-8").write(html)
    return destino

def hash_fonte():
    return {"this-or-that": hashlib.sha256(open(FONTE, "rb").read()).hexdigest()}

if __name__ == "__main__":
    if "--check" in sys.argv:
        estado = json.load(open(ESTADO, encoding="utf-8"))
        if estado != hash_fonte():
            print("VERSÃO VELHA: this-or-that — rode casa/this-or-that-linguas.py e revise EN/JP")
            sys.exit(1)
        print("THIS OR THAT? EN/JP em dia com a fonte PT")
    else:
        for lang in ("en", "ja"):
            print("gerado", gerar(lang))
        json.dump(hash_fonte(), open(ESTADO, "w", encoding="utf-8"), indent=1)
        print("estado gravado", ESTADO)
