#!/usr/bin/env python3
"""THE SKY NOW (O CÉU AGORA) nativo EN/JP a partir da mesma fonte PT.

Dado/função idênticos: robô lê a cada ~20 min, página busca a cada
5 min, idade real da leitura escrita; nenhum número vem da moldura.
Só a moldura escrita é nativa (rascunho de olho gratuito da frota,
revisado em tom/verdade — 12/12/2026, 2 chamadas: 1 EN + 1 JP).
Uso: python3 casa/ceu_linguas.py [--check]
--check falha se a fonte PT mudou sem regenerar (vigia de versão velha;
nunca traduz sozinho — quem revisa é gente).
"""
import hashlib, json, os, re, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTE = os.path.join(RAIZ, "casa", "ceu-cenas.html")
ESTADO = os.path.join(RAIZ, "casa", "ceu-linguas-estado.json")

TEXTOS = [
 ('<html lang="pt-BR">', '<html lang="en">', '<html lang="ja">'),
 ('<title>O CÉU AGORA — AGAINDEX</title>',
  '<title>THE SKY NOW — AGAINDEX</title>', '<title>THE SKY NOW いまの空 — AGAINDEX</title>'),
 ('<nav class="agxnav" aria-label="Navegação Againdex"><a class="agxlogo" href="../casa/">AGAINDEX</a><span class="agxlang" aria-label="Língua"><a href="./ceu-cenas.html" aria-current="true" lang="pt">PT</a><a href="en/the-sky-now/" lang="en">EN</a><a href="ja/the-sky-now/" lang="ja">日本語</a></span><span class="agxlinks"><a href="../casa/">Casa</a><a href="../casa/#salas">Salas</a><a href="../diretorio/michi-no-eki.html">Estações</a><a href="../diretorio/banhos.html">Banhos</a><a href="../jvgt/placar.html">Placar</a><a class="agxemp" href="../empresa/" title="Para empresas">Empresas ↗</a></span></nav>',
  '<nav class="agxnav" aria-label="AGAINDEX navigation"><a class="agxlogo" href="../">AGAINDEX</a><span class="agxlang" aria-label="Language"><a href="../../ceu-cenas.html" lang="pt">PT</a><a href="./" aria-current="true" lang="en">EN</a><a href="../../ja/the-sky-now/" lang="ja">日本語</a></span><span class="agxlinks"><a href="../">Home</a><a href="../#salas">Rooms</a><a href="../../../diretorio/en/michi-no-eki.html">Stations</a><a href="../../../diretorio/en/banhos.html">Baths</a><a href="../../../jvgt/placar.html">Scoreboard · PT</a><a class="agxemp" href="../../../empresa/" title="For companies">Companies ↗</a></span></nav>',
  '<nav class="agxnav" aria-label="AGAINDEX ナビゲーション"><a class="agxlogo" href="../">AGAINDEX</a><span class="agxlang" aria-label="言語"><a href="../../ceu-cenas.html" lang="pt">PT</a><a href="../../en/the-sky-now/" lang="en">EN</a><a href="./" aria-current="true" lang="ja">日本語</a></span><span class="agxlinks"><a href="../">ホーム</a><a href="../#salas">部屋</a><a href="../../../diretorio/ja/michi-no-eki.html">道の駅</a><a href="../../../diretorio/ja/banhos.html">お風呂</a><a href="../../../jvgt/placar.html">スコア · PT</a><a class="agxemp" href="../../../empresa/ja/" title="企業向け">企業向け ↗</a></span></nav>'),
 ('AGAINDEX · SALA DO CÉU', 'AGAINDEX · THE SKY ROOM', 'AGAINDEX · 空の部屋'),
 ('<h1>O CÉU AGORA</h1>', '<h1>THE SKY NOW</h1>', '<h1>いまの空</h1>'),
 ('Quatro espetáculos ao vivo sobre a sua cabeça. Um de cada vez — é só rolar. Em cada mapa: arraste, aproxime com dois dedos e <b>toque num ponto</b> pra abrir a ficha dele.',
  'Four live shows over your head. One at a time — just scroll. On each map: drag, pinch to zoom and <b>tap a point</b> to open its file.',
  '頭の上で起きている、4つのライブな景色。ひとつずつ、スクロールするだけ。各地図では、ドラッグして、二本指で拡大して、<b>点をタップ</b>すると、そのカードが開きます。'),
 ('🔥 FOCOS', '🔥 HEAT SPOTS', '🔥 熱源'),
 ('✈️ AVIÕES', '✈️ PLANES', '✈️ 飛行機'),
 ('🌍 TREMOTOS', '🌍 QUAKES', '🌍 地震'),
 ('lendo o céu…', 'reading the sky…', '空を読んでいます…'),
 # cena 1
 ('CENA 1 · FOCOS DE CALOR', 'SCENE 1 · HEAT SPOTS', 'シーン1 · 熱源'),
 ('<h2>O planeta esquentando</h2>', '<h2>The planet heating up</h2>', '<h2>熱くなる惑星</h2>'),
 ('</span> focos</div>', '</span> heat spots</div>', '</span> 件の熱源</div>'),
 ('id="d-fogos">de calor detectados por satélite nas últimas 24 horas',
  'id="d-fogos">detected by satellite in the last 24 hours',
  'id="d-fogos">過去24時間に衛星が見つけた熱です'),
 ('Toque num foco pra ver a ficha dele: hora em que o satélite viu, força do calor e confiança. O satélite enxerga <b>calor</b>, não a palavra "incêndio": entra queimada de lavoura, calor de fábrica e vulcão. Nuvem esconde fogo, e o satélite passa algumas vezes por dia — é uma foto do céu, não um censo. O mapa mostra os 4.000 focos mais fortes. Fonte:',
  'Tap a spot to see its file: when the satellite saw it, the heat’s strength and confidence. The satellite sees <b>heat</b>, not the word “fire”: crop burning, factory heat and volcanoes all enter. Cloud hides fire, and the satellite passes a few times a day — this is a photo of the sky, not a census. The map shows the 4,000 strongest spots. Source:',
  '点をタップするとカードが見えます。衛星が見た時刻、熱の強さ、確からしさ。衛星が見ているのは<b>熱</b>で、「火事」という言葉ではありません。野焼きも、工場の熱も、火山も入ります。雲は火を隠し、衛星は1日に数回しか通りません。これは空の写真で、国勢調査ではありません。地図は最も強い4,000件を示します。出典：'),
 (', lido pelo robô a cada ~20 minutos.',
  ', read by the robot every ~20 minutes.',
  '、ロボットが約20分ごとに読みます。'),
 # cena 2
 ('CENA 2 · AVIÕES', 'SCENE 2 · PLANES', 'シーン2 · 飛行機'),
 ('<h2>O céu cheio de gente</h2>', '<h2>A sky full of people</h2>', '<h2>人でいっぱいの空</h2>'),
 ('</span> aviões</div>', '</span> planes</div>', '</span> 機の飛行機</div>'),
 ('id="d-avioes">voando neste momento', 'id="d-avioes">flying right now', 'id="d-avioes">いま飛んでいます'),
 ('A cena abre no Japão. Aproxime e toque num aviãozinho: a ficha traz voo, país, altitude, velocidade e se ele está subindo ou descendo. As posições deslizam na rota de cada um — <b>estimadas</b> entre leituras, porque o robô lê o céu a cada ~20 minutos. Fonte: OpenSky.',
  'The scene opens on Japan. Zoom in and tap a little plane: its file brings flight, country, altitude, speed and whether it is climbing or descending. Positions slide along each route — <b>estimated</b> between readings, because the robot reads the sky every ~20 minutes. Source: OpenSky.',
  'シーンは日本から開きます。拡大して、小さな飛行機をタップしてください。カードには便名、国、高度、速度、上昇中か下降中かが出ます。位置は各ルートに沿って滑ります。読み取りと読み取りの間は<b>推定</b>です。ロボットが空を読むのは約20分ごとだからです。出典：OpenSky。'),
 # cena 3
 ('CENA 3 · TERREMOTOS', 'SCENE 3 · EARTHQUAKES', 'シーン3 · 地震'),
 ('<h2>A terra tremeu</h2>', '<h2>The earth shook</h2>', '<h2>大地が揺れた</h2>'),
 ('</span> tremores</div>', '</span> quakes</div>', '</span> 件の地震</div>'),
 ('de magnitude 4,5 ou mais nas últimas 24 horas',
  'of magnitude 4.5 or more in the last 24 hours',
  '過去24時間のマグニチュード4.5以上です'),
 ('▶ Rever o dia em 10 segundos', '▶ Replay the day in 10 seconds', '▶ 今日を10秒で見直す'),
 ('Cada tremor vira anéis de sonar, do tamanho da magnitude. Toque num tremor pra ver lugar, hora e profundidade. Fonte: USGS.',
  'Each quake becomes sonar rings, sized by magnitude. Tap a quake to see place, time and depth. Source: USGS.',
  '各地震は、マグニチュードの大きさのソナーの輪になります。地震をタップすると、場所と時刻と深さが見えます。出典：USGS。'),
 # cena 4
 ('CENA 4 · ESTAÇÃO ESPACIAL', 'SCENE 4 · SPACE STATION', 'シーン4 · 宇宙ステーション'),
 ('<h2>A ISS passando</h2>', '<h2>The ISS passing by</h2>', '<h2>ISSが通っていく</h2>'),
 ('procurando a estação…', 'looking for the station…', 'ステーションを探しています…'),
 ('A linha é a órbita aproximada (uma volta a cada ~93 minutos), calculada da última leitura. O círculo ao redor dela é o pedaço da Terra que a tripulação enxerga. Fonte: wheretheiss.at.',
  'The line is the approximate orbit (one lap every ~93 minutes), calculated from the last reading. The circle around it is the piece of Earth the crew can see. Source: wheretheiss.at.',
  '線はおよその軌道です（約93分で1周）。最後の読み取りから計算しています。周りの円は、乗組員が見える地球のかけらです。出典：wheretheiss.at。'),
 ('AGAINDEX · O CÉU AGORA — o robô lê quatro fontes abertas (NASA, OpenSky, USGS, wheretheiss.at) a cada ~20 minutos e anota tudo. Nada aqui é chute: sem leitura, a cena avisa.',
  'AGAINDEX · THE SKY NOW — the robot reads four open sources (NASA, OpenSky, USGS, wheretheiss.at) every ~20 minutes and writes it all down. Nothing here is a guess: with no reading, the scene says so.',
  'AGAINDEX · いまの空 — ロボットは4つの公開出典（NASA、OpenSky、USGS、wheretheiss.at）を約20分ごとに読み、すべて書き留めます。ここに当てずっぽうはありません。読み取りがなければ、シーンがそう言います。'),
 # JS: formato e onde
 ("toLocaleString('pt-BR')", "toLocaleString('en-US')", "toLocaleString('ja-JP')"),
 ("toLocaleTimeString('pt-BR'", "toLocaleTimeString('en-US'", "toLocaleTimeString('ja-JP'"),
 ("return 'sobre ' + (PT[n] || n);", "return 'over ' + (PT[n] || n);",
  "return (PT[n] || n) + 'の上';"),
 ("return 'sobre o Ártico';", "return 'over the Arctic';", "return '北極の上';"),
 ("return 'sobre o oceano Austral';", "return 'over the Southern Ocean';", "return '南極海の上';"),
 ("return 'sobre o oceano Pacífico';", "return 'over the Pacific Ocean';", "return '太平洋の上';"),
 ("return 'sobre o oceano Atlântico';", "return 'over the Atlantic Ocean';", "return '大西洋の上';"),
 ("return 'sobre o oceano Índico';", "return 'over the Indian Ocean';", "return 'インド洋の上';"),
 # JS: foco
 ("const CONFP = {'h':'alta','n':'média','l':'baixa'};",
  "const CONFP = {'h':'high','n':'medium','l':'low'};",
  "const CONFP = {'h':'高い','n':'中くらい','l':'低い'};"),
 ("'foco pequeno'", "'small spot'", "'小さな熱源'"),
 ("'queimada comum'", "'ordinary burning'", "'ふつうの野焼き'"),
 ("'foco forte'", "'strong spot'", "'強い熱源'"),
 ("'foco MUITO forte'", "'VERY strong spot'", "'とても強い熱源'"),
 ("' — o dia de hoje, em 10 segundos'", "' — today, in 10 seconds'", "' — 今日を10秒で'"),
 # JS: ISS
 ("'<br>🗾 Passa sobre o Japão por volta das <b>'",
  "'<br>🗾 It passes over Japan at about <b>'",
  "'<br>🗾 日本の上を通るのはおよそ <b>'"),
 ("'</b> (estimativa).'", "'</b> (estimate).'", "'</b>（推定）。'"),
 ("'<br>🗾 Nas próximas ~3 horas ela não passa sobre o Japão.'",
  "'<br>🗾 In the next ~3 hours it does not pass over Japan.'",
  "'<br>🗾 次の約3時間、日本の上は通りません。'"),
 ("const txt='Agora a ISS está <b>'",
  "const txt='Right now the ISS is <b>'",
  "const txt='いまISSは <b>'"),
 ("'</b> — a <b>'+fmt(iss.alt_km)+' km</b> de altura, voando a <b>'+fmt(iss.vel_kmh)+' km/h</b>.'",
  "'</b> — <b>'+fmt(iss.alt_km)+' km</b> up, flying at <b>'+fmt(iss.vel_kmh)+' km/h</b>.'",
  "'</b> — 高さ <b>'+fmt(iss.alt_km)+' km</b>、速度 <b>'+fmt(iss.vel_kmh)+' km/h</b> で飛んでいます。'"),
 # JS: fichas
 ("'🔥 <b>Foco de calor</b> — '", "'🔥 <b>Heat spot</b> — '", "'🔥 <b>熱源</b> — '"),
 ("'<div class=\"linha\">visto pelo satélite às <b>'",
  "'<div class=\"linha\">seen by the satellite at <b>'",
  "'<div class=\"linha\">衛星が見た時刻 <b>'"),
 ("'</b> · força: <b>'", "'</b> · strength: <b>'", "'</b> · 強さ：<b>'"),
 ("' · confiança do satélite: <b>'",
  "' · satellite confidence: <b>'", "' · 衛星の確からしさ：<b>'"),
 ("(CONFP[p[3]]||'média')", "(CONFP[p[3]]||'medium')", "(CONFP[p[3]]||'中くらい')"),
 ("'<div class=\"linha\">Calor visto do espaço: pode ser incêndio, queimada, fábrica ou vulcão.</div>'",
  "'<div class=\"linha\">Heat seen from space: it may be a fire, crop burning, a factory or a volcano.</div>'",
  "'<div class=\"linha\">宇宙から見た熱です。火事か、野焼きか、工場か、火山かもしれません。</div>'"),
 ("'✈️ <b>Voo sem nome no rádio</b>'",
  "'✈️ <b>Flight with no name on the radio</b>'",
  "'✈️ <b>無線で名前のない便</b>'"),
 ("' · <b>subindo ↑</b>'", "' · <b>climbing ↑</b>'", "' · <b>上昇中 ↑</b>'"),
 ("' · <b>descendo ↓</b>'", "' · <b>descending ↓</b>'", "' · <b>下降中 ↓</b>'"),
 ("' · nivelado'", "' · level'", "' · 水平飛行'"),
 ("'<div class=\"linha\">altitude <b>'",
  "'<div class=\"linha\">altitude <b>'", "'<div class=\"linha\">高度 <b>'"),
 ("'</b> · velocidade <b>'", "'</b> · speed <b>'", "'</b> · 速度 <b>'"),
 ("'</b> · rumo <b>'", "'</b> · heading <b>'", "'</b> · 方位 <b>'"),
 ("'<div class=\"linha\">Posição estimada entre leituras do robô (OpenSky).</div>'",
  "'<div class=\"linha\">Position estimated between the robot’s readings (OpenSky).</div>'",
  "'<div class=\"linha\">位置はロボットの読み取りの間の推定です（OpenSky）。</div>'"),
 ("'<div class=\"linha\">às <b>'", "'<div class=\"linha\">at <b>'", "'<div class=\"linha\">時刻 <b>'"),
 ("'</b> · profundidade: <b>'", "'</b> · depth: <b>'", "'</b> · 深さ：<b>'"),
 # JS: preenche (idade real da leitura intacta)
 ("'Última leitura do robô: '+(A.gerado_em||'—')+' · o robô relê o céu a cada ~20 minutos e esta página busca a leitura nova a cada 5 minutos'",
  "'Robot’s last reading: '+(A.gerado_em||'—')+' · the robot re-reads the sky every ~20 minutes and this page fetches the new reading every 5 minutes'",
  "'ロボットの最後の読み取り：'+(A.gerado_em||'—')+' · ロボットは約20分ごとに空を読み直し、このページは5分ごとに新しい読み取りを取りに行きます'"),
 ("let d='de calor detectados por satélite nas últimas 24 horas · no Japão: '",
  "let d='detected by satellite in the last 24 hours · in Japan: '",
  "let d='過去24時間に衛星が見つけた熱です · 日本では：'"),
 ("d+=' · o mais forte agora solta ~'",
  "d+=' · the strongest right now releases ~'",
  "d+=' · いま最も強いものは約'"),
 ("' MW de calor'", "' MW of heat'", "' MWの熱を出しています'"),
 ("'voando neste momento · sobre o Japão: '",
  "'flying right now · over Japan: '", "'いま飛んでいます · 日本の上：'"),
 ("'de magnitude 4,5+ nas últimas 24 horas · o maior: M'",
  "'of magnitude 4.5+ in the last 24 hours · the largest: M'",
  "'過去24時間のマグニチュード4.5以上です · 最大は M'"),
]

# nomes de país em japonês (EN usa o nome do dado, que já é inglês)
PAISES_JP = {
 'Japan':'日本','Brazil':'ブラジル','United States of America':'アメリカ合衆国',
 'Russia':'ロシア','China':'中国','Kazakhstan':'カザフスタン','Australia':'オーストラリア',
 'Canada':'カナダ','India':'インド','Indonesia':'インドネシア','Mongolia':'モンゴル',
 'Argentina':'アルゼンチン','Chile':'チリ','Peru':'ペルー','Mexico':'メキシコ',
 'Spain':'スペイン','France':'フランス','Germany':'ドイツ','United Kingdom':'イギリス',
 'Italy':'イタリア','Turkey':'トルコ','Iran':'イラン','Iraq':'イラク',
 'Saudi Arabia':'サウジアラビア','Egypt':'エジプト','South Africa':'南アフリカ',
 'Nigeria':'ナイジェリア','Ethiopia':'エチオピア','Kenya':'ケニア','Ukraine':'ウクライナ',
 'Poland':'ポーランド','Thailand':'タイ','Vietnam':'ベトナム','Philippines':'フィリピン',
 'Malaysia':'マレーシア','New Zealand':'ニュージーランド','South Korea':'韓国',
 'North Korea':'北朝鮮','Pakistan':'パキスタン','Bangladesh':'バングラデシュ',
 'Myanmar':'ミャンマー','Colombia':'コロンビア','Venezuela':'ベネズエラ',
 'Bolivia':'ボリビア','Paraguay':'パラグアイ','Uruguay':'ウルグアイ','Algeria':'アルジェリア',
 'Libya':'リビア','Sudan':'スーダン','Mali':'マリ','Niger':'ニジェール','Chad':'チャド',
 'Angola':'アンゴラ','Zambia':'ザンビア','Zimbabwe':'ジンバブエ','Mozambique':'モザンビーク',
 'Madagascar':'マダガスカル','Namibia':'ナミビア','Botswana':'ボツワナ','Tanzania':'タンザニア',
 'Uganda':'ウガンダ','Morocco':'モロッコ','Greenland':'グリーンランド','Iceland':'アイスランド',
 'Norway':'ノルウェー','Sweden':'スウェーデン','Finland':'フィンランド',
 'Uzbekistan':'ウズベキスタン','Turkmenistan':'トルクメニスタン','Afghanistan':'アフガニスタン',
 'Nepal':'ネパール','Sri Lanka':'スリランカ','Cambodia':'カンボジア','Laos':'ラオス',
 'Papua New Guinea':'パプアニューギニア','Antarctica':'南極大陸'}

def gerar(lang):
    html = open(FONTE, encoding="utf-8").read()
    idx = 1 if lang == "en" else 2
    faltando = []
    for linha in TEXTOS:
        if linha[0] not in html:
            faltando.append(linha[0][:70])
        html = html.replace(linha[0], linha[idx])
    if faltando:
        raise SystemExit(f"ceu/{lang}: frases PT não encontradas: {faltando}")
    paises = {} if lang == "en" else PAISES_JP
    novo = "const PT = " + json.dumps(paises, ensure_ascii=False) + ";"
    html, n = re.subn(r"const PT = \{.*?\};", lambda m: novo, html, count=1, flags=re.S)
    assert n == 1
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
                        '<meta name="agx-build" content="2026-12-12-ceu">\n</head>', 1)
    destino = os.path.join(RAIZ, "casa", lang, "the-sky-now", "index.html")
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    open(destino, "w", encoding="utf-8").write(html)
    return destino

def hash_fonte():
    return {"ceu": hashlib.sha256(open(FONTE, "rb").read()).hexdigest()}

if __name__ == "__main__":
    if "--check" in sys.argv:
        estado = json.load(open(ESTADO, encoding="utf-8"))
        if estado.get("ceu") != hash_fonte()["ceu"]:
            print("VERSÃO VELHA: ceu — rode casa/ceu_linguas.py e revise JP/EN")
            sys.exit(1)
        print("ceu JP/EN em dia com a fonte PT")
    else:
        for lang in ("ja", "en"):  # japonês primeiro
            print("gerado", gerar(lang))
        json.dump(hash_fonte(), open(ESTADO, "w", encoding="utf-8"), indent=1)
        print("estado gravado", ESTADO)
