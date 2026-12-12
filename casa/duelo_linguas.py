#!/usr/bin/env python3
"""BATTLE DRAW (DUELO) nativo EN/JP a partir da mesma fonte PT.

Função/dado idênticos nas três línguas; textos do jogo reescritos
nativamente por língua (rascunho de olho gratuito da frota, revisado
em tom/verdade — 12/12/2026, 2 chamadas: 1 EN + 1 JP).
Uso: python3 casa/duelo_linguas.py [--check]
--check falha se a fonte PT mudou sem regenerar (vigia de versão velha;
nunca traduz sozinho — quem revisa é gente).
"""
import hashlib, json, os, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTE = os.path.join(RAIZ, "casa", "duelo.html")
ESTADO = os.path.join(RAIZ, "casa", "duelo-linguas-estado.json")

# moldura nativa: (texto PT exato, EN, JP) — frases longas primeiro,
# pra botões curtos não comerem pedaço das frases do anfitrião.
TEXTOS = [
 ('<html lang="pt-BR">', '<html lang="en">', '<html lang="ja">'),
 ('<title>DUELO — BATTLE DRAW · AGAINDEX</title>',
  '<title>BATTLE DRAW · AGAINDEX</title>',
  '<title>BATTLE DRAW · AGAINDEX</title>'),
 ('<div class="brand"><b>AGAINDEX</b><span>sala · DUELO</span>'
  '<nav class="agxlang" aria-label="Língua"><a href="./duelo.html" aria-current="true">PT</a>'
  '<a href="en/duelo/">EN</a><a href="ja/duelo/">日本語</a></nav></div>',
  '<div class="brand"><b>AGAINDEX</b><span>room · BATTLE DRAW</span>'
  '<nav class="agxlang" aria-label="Language"><a href="../../duelo.html">PT</a>'
  '<a href="./" aria-current="true">EN</a><a href="../../ja/duelo/">日本語</a></nav></div>',
  '<div class="brand"><b>AGAINDEX</b><span>部屋 · BATTLE DRAW</span>'
  '<nav class="agxlang" aria-label="言語"><a href="../../duelo.html">PT</a>'
  '<a href="../../en/duelo/">EN</a><a href="./" aria-current="true">日本語</a></nav></div>'),
 ('<h1>DUELO<span class="en">PAINT. FIGHT. WATCH.</span></h1>',
  '<h1>BATTLE DRAW<span class="en">DRAW. DEPLOY. CRASH.</span></h1>',
  '<h1>BATTLE DRAW<span class="en">描いて、戦って、眺める。</span></h1>'),
 ('Escolha o time e a tropa e <b>pinte o exército no mapa de papel</b> — eles <b>ficam onde você pintar</b>, em pé igual peão de tabuleiro: dá pra reconhecer cada um. A forma que você desenha é a formação que luta, e a física continua real: massa, empurrão, gente voando e girando pelo mapa.',
  'Pick a side and a unit, then <b>paint your army straight onto the paper map</b> — they <b>stay exactly where you paint them</b>, standing like board-game pawns, each one easy to recognise. The shape you draw is the formation that fights, and the physics is real: mass, shoving, bodies flying and tumbling across the map.',
  '陣営と兵科を選んで、<b>紙のマップに軍隊を描こう</b>。描いた場所に、ボードゲームの駒みたいに立ったまま<b>そのまま残ります</b>。描いた形がそのまま戦う陣形になって、質量も押し合いも、吹き飛んで転がるのも、物理は本物です。'),
 ('Sem ideia? Toca em <b>⚔️ Exemplo</b>: 1 gorila contra 14 soldados — e só assiste.',
  'No idea where to start? Tap <b>⚔️ Demo</b>: 1 gorilla against 14 soldiers — then just watch.',
  '迷ったら<b>⚔️ お手本</b>をタップ。ゴリラ1頭 vs 兵士14人、あとは眺めるだけ。'),
 ("document.getElementById('hostLine').innerHTML = 'Gorila 🔴 contra 14 soldados 🔵, no mapa. Aperta <b>LUTAR</b> — repara: a formação que eu desenhei <b>fica</b>. Quem sobra?';",
  "document.getElementById('hostLine').innerHTML = 'One red gorilla 🔴 against 14 blue soldiers 🔵, on the map. Hit <b>FIGHT</b> — notice: the formation I drew <b>stays</b>. Who is left standing?';",
  "document.getElementById('hostLine').innerHTML = '赤のゴリラ🔴 vs 青の兵士14人🔵、マップの上です。<b>たたかう</b>を押して見て。描いた陣形がそのまま<b>残ります</b>。最後に立っているのはどっち？';"),
 ("document.getElementById('hostLine').innerHTML = 'Fim de batalha. Limpa e monta a revanche — tenta <b>cercar</b> a fera da próxima vez.';",
  "document.getElementById('hostLine').innerHTML = 'Battle over. Clear the map and set up the rematch — next time, try <b>surrounding</b> the beast.';",
  "document.getElementById('hostLine').innerHTML = '勝負あり。クリアしてリベンジ戦を組もう。今度は獣を<b>包囲する</b>作戦で。';"),
 ("winner === 'red' ? '🔴 VERMELHO VENCEU!' : '🔵 AZUL VENCEU!'",
  "winner === 'red' ? '🔴 RED WINS!' : '🔵 BLUE WINS!'",
  "winner === 'red' ? '🔴 赤の勝ち！' : '🔵 青の勝ち！'"),
 ('DUELO — peões no mapa de papel, com física de verdade. Elenco: gorila, urso, elefante, soldado, arqueiro, cavaleiro, pistoleiro, espingardeiro, metralhadora, canhão, catapulta. A pedra da catapulta explode em área — inclusive nos seus, cuidado onde mira a formação. Números de dano/vida são de teste.',
  'BATTLE DRAW — pawns on a paper map, with real physics. The cast: gorilla, bear, elephant, soldier, archer, knight, gunslinger, shotgunner, machine gun, cannon, catapult. The catapult rock bursts over an area — your own troops included, so mind where your formation stands. Damage and health numbers are test values.',
  'BATTLE DRAW — 紙のマップの駒たち、物理は本物。登場するのはゴリラ、クマ、ゾウ、兵士、弓兵、騎士、ガンマン、散弾銃、機関銃、大砲、投石機。投石機の岩は範囲で爆発して、自分の味方も巻き込みます。陣形の置き場所に気をつけて。ダメージと体力の数値はテスト中です。'),
 ('<span class="k">TIME</span>', '<span class="k">TEAM</span>', '<span class="k">陣営</span>'),
 ('🔴 Vermelho', '🔴 Red', '🔴 赤軍'),
 ('🔵 Azul', '🔵 Blue', '🔵 青軍'),
 ("label:'Gorila'", "label:'Gorilla'", "label:'ゴリラ'"),
 ("label:'Urso'", "label:'Bear'", "label:'クマ'"),
 ("label:'Elefante'", "label:'Elephant'", "label:'ゾウ'"),
 ("label:'Soldado'", "label:'Soldier'", "label:'兵士'"),
 ("label:'Arqueiro'", "label:'Archer'", "label:'弓兵'"),
 ("label:'Cavaleiro'", "label:'Knight'", "label:'騎士'"),
 ("label:'Pistoleiro'", "label:'Gunslinger'", "label:'ガンマン'"),
 ("label:'Espingarda'", "label:'Shotgun'", "label:'散弾銃'"),
 ("label:'Metralhadora'", "label:'Machine Gun'", "label:'機関銃'"),
 ("label:'Canhão'", "label:'Cannon'", "label:'大砲'"),
 ("label:'Catapulta'", "label:'Catapult'", "label:'投石機'"),
 ("cat:'FERA'", "cat:'BEAST'", "cat:'獣'"),
 ("cat:'HUMANO'", "cat:'HUMAN'", "cat:'人'"),
 ("cat:'FOGO'", "cat:'FIRE'", "cat:'銃'"),
 ("cat:'ARMA'", "cat:'SIEGE'", "cat:'兵器'"),
 ('⚔️ Exemplo', '⚔️ Demo', '⚔️ お手本'),
 ('>Limpar<', '>Clear<', '>クリア<'),
 ('■ PARAR', '■ STOP', '■ とめる'),
 ('▶ LUTAR', '▶ FIGHT', '▶ たたかう'),
]

def gerar(lang):
    html = open(FONTE, encoding="utf-8").read()
    idx = 1 if lang == "en" else 2
    faltando = []
    for linha in TEXTOS:
        if linha[0] not in html:
            faltando.append(linha[0][:60])
        html = html.replace(linha[0], linha[idx])
    if faltando:
        raise SystemExit(f"duelo/{lang}: frases PT não encontradas: {faltando}")
    html = html.replace("</head>", '<meta name="agx-build" content="2026-12-12">\n</head>', 1)
    destino = os.path.join(RAIZ, "casa", lang, "duelo", "index.html")
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    open(destino, "w", encoding="utf-8").write(html)
    return destino

def hash_fonte():
    return {"duelo": hashlib.sha256(open(FONTE, "rb").read()).hexdigest()}

if __name__ == "__main__":
    if "--check" in sys.argv:
        estado = json.load(open(ESTADO, encoding="utf-8"))
        if estado.get("duelo") != hash_fonte()["duelo"]:
            print("VERSÃO VELHA: duelo — rode casa/duelo_linguas.py e revise EN/JP (vigia nunca traduz sozinho)")
            sys.exit(1)
        print("BATTLE DRAW EN/JP em dia com a fonte PT")
    else:
        for lang in ("en", "ja"):
            print("gerado", gerar(lang))
        json.dump(hash_fonte(), open(ESTADO, "w", encoding="utf-8"), indent=1)
        print("estado gravado", ESTADO)
