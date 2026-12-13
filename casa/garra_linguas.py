#!/usr/bin/env python3
"""GARRA SEM ILUSÃO — sala de algoritmo puro, PT/EN/JP nativos.

Uma fonte só: textos nativos por língua + CSS/JS compartilhados.
A matemática roda no aparelho (probabilidade declarada, garantia/pity,
soft pity, custo esperado/mediano, risco de gastar o dobro e sair vazio,
simulação visual). Nenhuma taxa de jogo é afirmada: os presets são
formatos de exemplo, editáveis, rotulados como exemplo na página.

Uso: python3 casa/garra_linguas.py          # gera as 3 páginas
     python3 casa/garra_linguas.py --check  # falha se página divergir
O bloco SEO/menu/GEO entra pelo seo.py na própria geração, então a
página gerada já é a final e o --check compara byte a byte.
"""
import json
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
import seo as _seo  # noqa: E402

CAMINHOS = {
    "pt": "casa/garra/index.html",
    "en": "casa/en/garra/index.html",
    "ja": "casa/ja/garra/index.html",
}

TEXTOS = {
    "pt": {
        "lang": "pt-BR",
        "titulo": "Máquina de garra sem ilusão — a chance real e o custo real · AGAINDEX",
        "desc": "Quanto sai o bicho da máquina de garra de verdade: chance de pegar em 5, 10 e 20 jogadas, custo esperado e mediano, o teto escondido declarado como estimativa e o ponto em que vale comprar na loja. Matemática no aparelho, sem IA.",
        "brand": "AGAINDEX · FERRAMENTA",
        "h1a": "MÁQUINA DE GARRA", "h1b": "SEM ILUSÃO",
        "sub": "Você gira, a garra desce, o bicho escorrega. Aqui a conta aparece antes da ficha: quantas jogadas em média, quanto sai o bicho no fim e quando vale mais comprar na loja. Tudo no seu aparelho, sem IA.",
        "presets_titulo": "TIPOS DE MÁQUINA — EXEMPLOS, TOQUE E AJUSTE",
        "presets_nota": "São exemplos pra começar, não a taxa da sua máquina: ninguém publica a força da garra. Ajuste a chance pelo que você vê — bicho bem posicionado e garra firme sobem a chance; bicho enterrado derruba.",
        "preset1": "Pelúcia comum · ¥100",
        "preset2": "Figura grande · ¥200",
        "preset3": "Mini pelúcia · fácil",
        "preset4": "Prêmio caro · ¥500",
        "preset5": "Bicho na beirinha · quase lá",
        "campos_titulo": "OS NÚMEROS DA SUA MÁQUINA",
        "rot_p": "Chance de pegar em cada jogada (%) — sua estimativa",
        "rot_preco": "Preço por jogada",
        "rot_moeda": "Moeda",
        "rot_pity": "Teto escondido (payout): a garra firma no máximo na jogada nº — estimativa",
        "pity_off": "sem teto conhecido",
        "rot_soft": "A garra começa a firmar a partir da jogada nº",
        "rot_softinc": "sobe quantos pontos % por jogada",
        "rot_orc": "Seu orçamento pra esse bicho (opcional)",
        "rot_loja": "Preço do bicho na loja (opcional)",
        "veredito_titulo": "O VEREDITO",
        "chance_titulo": "CHANCE DE CONSEGUIR",
        "em10": "em 5 jogadas", "em50": "em 10 jogadas",
        "em100": "em 20 jogadas", "em_orc": "com seu orçamento",
        "custo_titulo": "QUANTO CUSTA DE VERDADE",
        "esperado": "Custo esperado (média)",
        "mediano": "Custo mediano (metade paga até aqui)",
        "p90": "9 em cada 10 pagam até",
        "teto": "Teto se o payout existir",
        "sem_teto": "sem teto conhecido — pode escorregar pra sempre",
        "dobro": "Gastar o dobro do esperado e sair sem o bicho",
        "tentativas": "jogadas",
        "grafico_titulo": "A CHANCE ACUMULANDO, JOGADA A JOGADA",
        "sim_titulo": "100 PESSOAS TENTANDO",
        "sim_sub": "Cada ponto é uma pessoa na sua máquina. Verde: pegou em até 5. Amarelo: até 10. Laranja: até 20. Cinza: 20 jogadas e nada.",
        "sim_btn": "Sortear outras 100 pessoas",
        "girar_titulo": "JOGUE VOCÊ",
        "girar_sub": "Uma jogada por toque, com a sua chance estimada. Sinta quantas fichas a média esconde.",
        "girar_btn": "Descer a garra",
        "girar10_btn": "Jogar 10 vezes",
        "girar_reset": "Recomeçar",
        "compartilhar": "Compartilhar resultado",
        "copiar": "Copiar resultado",
        "baixar": "Baixar cartão (PNG)",
        "copiado": "Copiado!",
        "metodo_titulo": "COMO A CONTA É FEITA",
        "metodo": "Cada jogada é tratada como independente com a chance que você estimou, exceto quando você declara um teto escondido (payout): muitas máquinas são programadas pra firmar a garra depois de certo valor gasto, mas isso é estimativa sua, nunca fato desta máquina — nenhuma loja publica o ajuste. A chance em N jogadas é 1 menos a probabilidade de escorregar todas. Custo esperado é a média; mediano é onde metade já pegou. Compare com o preço do bicho na loja: se o custo esperado passa do preço da loja, comprar é a jogada certa — a diversão é que pode valer a diferença, declarada.",
        "falacia": "E o aviso que importa: o bicho que escorregou na última jogada não está “quase seu” por pena da máquina. Sem teto programado, a próxima jogada tem a mesma chance da primeira. O “agora vai” é a ilusão; o número acima é o antídoto.",
        "rodape_nota": "Ferramenta de matemática, não incentivo a jogar. Decida o orçamento antes da primeira ficha — depois dela, quem decide é a ilusão.",
        "js": {
            "veredito": "Com {p}% por tentativa a {preco}, metade das pessoas consegue até a tentativa {med} ({medcusto}). A média é {esp} tentativas ({espcusto}) — e {vazio100}% de quem joga 20 vezes sai sem o bicho.",
            "veredito_pity": "Com {p}% por tentativa a {preco} e garantia na {pity}ª, metade consegue até a tentativa {med} ({medcusto}), a média é {esp} ({espcusto}) e ninguém passa de {teto}.",
            "em_n": "em {n} tentativas",
            "custa": "custa {v}",
            "giro_vazio": "nada…",
            "giro_veio": "VEIO!",
            "giro_resumo": "{n} giradas · {gasto} gastos",
            "giro_veio_resumo": "Veio na girada {n} · {gasto} no total. A média prometia {esp} tentativas.",
            "share": "MÁQUINA DE GARRA SEM ILUSÃO: {p}% por jogada a {preco}. Chance em 20 jogadas: {c100}%. Custo esperado {espcusto}, mediano {medcusto}. {vazio100}% saem sem o bicho em 20 jogadas. Calcule o seu:",
            "orc_tent": "{n} jogadas cabem",
            "loja": "Na loja custa {loja}. Custo esperado aqui: {esp}. {veredito_loja}",
            "loja_melhor": "Comprar sai mais barato que a média da garra.",
            "loja_pior": "A garra sai mais barata que a loja, na média — se a chance estimada estiver certa.",
        },
    },
    "en": {
        "lang": "en",
        "titulo": "Claw machine, no illusion — what the plush really costs · AGAINDEX",
        "desc": "What the claw-machine plush really costs: your chance in 5, 10 and 20 plays, expected and median cost, the hidden payout ceiling declared as an estimate, and the point where buying it in a shop wins. Math on your device, no AI.",
        "brand": "AGAINDEX · TOOL",
        "h1a": "CLAW MACHINE,", "h1b": "NO ILLUSION",
        "sub": "You drop the claw, it grabs, the plush slips. Here the math shows up before the coin: how many plays on average, what the plush ends up costing, and when buying it in a shop is the smarter play. All on your device, no AI.",
        "presets_titulo": "MACHINE TYPES — EXAMPLES, TAP AND ADJUST",
        "presets_nota": "Examples to start from, not your machine's rate: nobody publishes claw strength. Adjust the chance by what you see — a well-placed plush and a firm claw raise it; a buried one sinks it.",
        "preset1": "Regular plush · ¥100",
        "preset2": "Big figure · ¥200",
        "preset3": "Mini plush · easy",
        "preset4": "Pricey prize · ¥500",
        "preset5": "Plush on the edge · almost there",
        "campos_titulo": "YOUR MACHINE'S NUMBERS",
        "rot_p": "Chance of grabbing it per play (%) — your estimate",
        "rot_preco": "Price per play",
        "rot_moeda": "Currency",
        "rot_pity": "Hidden ceiling (payout): claw firms up by play number — estimate",
        "pity_off": "no known ceiling",
        "rot_soft": "Claw starts firming up at play number",
        "rot_softinc": "rising how many % points per play",
        "rot_orc": "Your budget for this plush (optional)",
        "rot_loja": "Shop price of the plush (optional)",
        "veredito_titulo": "THE VERDICT",
        "chance_titulo": "CHANCE OF GETTING IT",
        "em10": "in 5 plays", "em50": "in 10 plays",
        "em100": "in 20 plays", "em_orc": "within your budget",
        "custo_titulo": "WHAT IT REALLY COSTS",
        "esperado": "Expected cost (average)",
        "mediano": "Median cost (half pay up to here)",
        "p90": "9 in 10 pay up to",
        "teto": "Ceiling if payout exists",
        "sem_teto": "no known ceiling — it may slip forever",
        "dobro": "Spend double the expected and leave without it",
        "tentativas": "plays",
        "grafico_titulo": "THE CHANCE PILING UP, PLAY BY PLAY",
        "sim_titulo": "100 PEOPLE PLAYING",
        "sim_sub": "Each dot is one person on your machine. Green: grabbed it within 5. Yellow: within 10. Orange: within 20. Grey: 20 plays and nothing.",
        "sim_btn": "Draw 100 other people",
        "girar_titulo": "PLAY IT YOURSELF",
        "girar_sub": "One play per tap, at your estimated chance. Feel how many coins the average hides.",
        "girar_btn": "Drop the claw",
        "girar10_btn": "Play 10 times",
        "girar_reset": "Start over",
        "compartilhar": "Share result",
        "copiar": "Copy result",
        "baixar": "Download card (PNG)",
        "copiado": "Copied!",
        "metodo_titulo": "HOW THE MATH WORKS",
        "metodo": "Every play is treated as independent at the chance you estimated, except when you declare a hidden ceiling (payout): many machines are set to firm the claw after a certain amount spent, but that is your estimate, never a fact about this machine — no arcade publishes the setting. The chance in N plays is 1 minus slipping every time. Expected cost is the average; median is where half have already grabbed it. Compare with the shop price: if expected cost passes it, buying is the smart play — the fun may be worth the difference, declared.",
        "falacia": "And the warning that matters: the plush that slipped last play is not almost yours out of pity. Without a programmed ceiling, the next play has the same chance as the first. “Now it has to come” is the illusion; the number above is the antidote.",
        "rodape_nota": "A math tool, not an invitation to play. Decide the budget before the first coin — after it, the illusion decides.",
        "js": {
            "veredito": "At {p}% per play for {preco}, half of all people grab it by play {med} ({medcusto}). The average is {esp} plays ({espcusto}) — and {vazio100}% of those who play 20 times leave without it.",
            "veredito_pity": "At {p}% per play for {preco} with a ceiling at play {pity}, half grab it by play {med} ({medcusto}), the average is {esp} ({espcusto}), and nobody goes past {teto}.",
            "em_n": "in {n} plays",
            "custa": "costs {v}",
            "giro_vazio": "nothing…",
            "giro_veio": "GOT IT!",
            "giro_resumo": "{n} plays · {gasto} spent",
            "giro_veio_resumo": "Grabbed it on play {n} · {gasto} total. The average promised {esp} plays.",
            "share": "CLAW MACHINE, NO ILLUSION: {p}% per play at {preco}. Chance in 20 plays: {c100}%. Expected cost {espcusto}, median {medcusto}. {vazio100}% leave without it in 20 plays. Run your numbers:",
            "orc_tent": "{n} plays fit",
            "loja": "In a shop it costs {loja}. Expected cost here: {esp}. {veredito_loja}",
            "loja_melhor": "Buying is cheaper than the claw average.",
            "loja_pior": "The claw beats the shop on average — if your estimated chance is right.",
        },
    },
    "ja": {
        "lang": "ja",
        "titulo": "クレーンゲームの現実 — ぬいぐるみは本当はいくら · AGAINDEX",
        "desc": "クレーンゲームのぬいぐるみは本当はいくらか。5回・10回・20回で取れる確率、期待値と中央値の費用、推定として明示する隠れた天井、そしてお店で買う方が得な境目。計算は端末の中だけ、AIなし。",
        "brand": "AGAINDEX · ツール",
        "h1a": "クレーンゲームの", "h1b": "現実",
        "sub": "アームが下りて、つかんで、ぬいぐるみが滑り落ちる。ここではコインの前に計算が見えます。平均何回かかるのか、結局いくらになるのか、お店で買う方が得なのはいつか。計算はすべて端末の中で、AIなし。",
        "presets_titulo": "台の種類 — 例です、タップして調整",
        "presets_nota": "出発点の例で、この台の確率ではありません。アームの強さは誰も公表しません。見た目で合わせてください。取りやすい位置と強いアームは確率を上げ、埋もれた景品は下げます。",
        "preset1": "普通のぬいぐるみ · ¥100",
        "preset2": "大きいフィギュア · ¥200",
        "preset3": "ミニぬいぐるみ · 簡単",
        "preset4": "高い景品 · ¥500",
        "preset5": "端っこの景品 · あと少し",
        "campos_titulo": "あなたの台の数字",
        "rot_p": "1回で取れる確率（%）— あなたの推定",
        "rot_preco": "1回の料金",
        "rot_moeda": "通貨",
        "rot_pity": "隠れた天井：遅くとも何回目でアームが強くなる — 推定",
        "pity_off": "天井不明",
        "rot_soft": "アームが強くなり始める回数",
        "rot_softinc": "1回ごとに何ポイント上がる",
        "rot_orc": "この景品への予算（任意）",
        "rot_loja": "お店での値段（任意）",
        "veredito_titulo": "判定",
        "chance_titulo": "当たる確率",
        "em10": "5回で", "em50": "10回で",
        "em100": "20回で", "em_orc": "予算の範囲で",
        "custo_titulo": "本当の費用",
        "esperado": "期待値（平均）",
        "mediano": "中央値（半分の人はここまで）",
        "p90": "10人中9人はここまで",
        "teto": "天井がある場合の上限",
        "sem_teto": "天井不明 — 永遠に滑ることも",
        "dobro": "期待値の倍を払って取れない確率",
        "tentativas": "回",
        "grafico_titulo": "確率が積み上がる様子、1回ごとに",
        "sim_titulo": "100人が挑戦したら",
        "sim_sub": "点ひとつが、あなたの台に挑戦する一人です。緑：5回以内。黄：10回以内。橙：20回以内。灰：20回挑戦して取れず。",
        "sim_btn": "別の100人を引く",
        "girar_titulo": "自分で挑戦",
        "girar_sub": "タップごとに1回、あなたの推定確率で。平均が隠しているコインの枚数を体感してください。",
        "girar_btn": "アームを下ろす",
        "girar10_btn": "10回挑戦",
        "girar_reset": "最初から",
        "compartilhar": "結果を共有",
        "copiar": "結果をコピー",
        "baixar": "カードを保存（PNG）",
        "copiado": "コピーしました！",
        "metodo_titulo": "計算の仕組み",
        "metodo": "各回は、あなたが推定した確率で独立として扱います。隠れた天井を宣言した場合だけ例外です。多くの台は一定額を使った後にアームが強くなる設定だと言われますが、それはあなたの推定で、この台の事実ではありません。設定を公表する店はありません。N回で取れる確率は、全部滑る確率を1から引いたものです。期待値は平均、中央値は半分の人がすでに取れている地点です。お店の値段と比べてください。期待値がそれを超えたら、買う方が賢い一手です。楽しさの差額は、明示した上でならありです。",
        "falacia": "そして大事な注意：さっき滑った景品は、同情で「もう少しであなたのもの」にはなりません。設定された天井がなければ、次も1回目と同じ確率です。「そろそろ来る」という感覚が幻想で、上の数字がその解毒剤です。",
        "rodape_nota": "これは数学の道具で、挑戦を勧めるものではありません。予算は最初の一枚の前に決めてください。その後は幻想が決めます。",
        "js": {
            "veredito": "1回{p}%・{preco}では、半分の人が{med}回目（{medcusto}）までに取れます。平均は{esp}回（{espcusto}）。20回挑戦した人の{vazio100}%は取れずに終わります。",
            "veredito_pity": "1回{p}%・{preco}、天井{pity}回では、半分の人が{med}回目（{medcusto}）までに取り、平均は{esp}回（{espcusto}）、誰も{teto}を超えません。",
            "em_n": "{n}回で",
            "custa": "{v}",
            "giro_vazio": "滑った…",
            "giro_veio": "取れた！",
            "giro_resumo": "{n}回 · {gasto}使用",
            "giro_veio_resumo": "{n}回目で獲得 · 合計{gasto}。平均は{esp}回の約束でした。",
            "share": "クレーンゲームの現実：1回{p}%・{preco}。20回で取れる確率{c100}%。期待値{espcusto}、中央値{medcusto}。20回で{vazio100}%が取れず。あなたの数字で計算：",
            "orc_tent": "{n}回分",
            "loja": "お店では{loja}。ここの期待値は{esp}。{veredito_loja}",
            "loja_melhor": "買う方がアームの平均より安いです。",
            "loja_pior": "推定確率が正しければ、アームの方がお店より安いです。",
        },
    },
}

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Hiragino Sans","Noto Sans JP",sans-serif;background:#f7f3f8;color:#16121a;-webkit-font-smoothing:antialiased}
.wrap{max-width:860px;margin:0 auto;padding:0 14px 44px}
header{padding:26px 2px 4px}
.brand{font-size:11px;font-weight:700;letter-spacing:.22em;color:#8d8296}
h1{font-size:clamp(34px,8vw,52px);font-weight:900;letter-spacing:-.02em;line-height:1.05;margin-top:6px}
h1 .cor{color:#0e7ea8}
.sub{font-size:14.5px;color:#5d5468;margin-top:10px;max-width:56ch;line-height:1.6}
.capa{width:100%;border-radius:18px;border:2px solid #16121a;margin-top:18px;display:block}
h2{font-size:12px;font-weight:800;letter-spacing:.18em;color:#8d8296;margin:30px 0 12px}
.nota{font-size:12.5px;color:#8d8296;margin-top:8px;line-height:1.55}
.presets{display:flex;gap:8px;flex-wrap:wrap}
.btn{border:2px solid #16121a;background:#fff;border-radius:22px;padding:10px 16px;font:inherit;font-size:13.5px;font-weight:800;cursor:pointer;min-height:44px;transition:transform .12s ease,background .15s ease,color .15s ease}
.btn:active{transform:scale(.96)}
.btn.preto{background:#16121a;color:#fff}
.btn.rosa{background:#0e7ea8;border-color:#0e7ea8;color:#fff}
.btn.ativo{background:#0e7ea8;border-color:#0e7ea8;color:#fff}
.campos{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px}
.campo{background:#fff;border:1.5px solid #e4dcea;border-radius:16px;padding:12px 14px}
.campo label{display:block;font-size:12px;font-weight:800;color:#5d5468;line-height:1.45;min-height:2.6em}
.campo .linha{display:flex;align-items:center;gap:6px;margin-top:6px}
.campo input,.campo select{width:100%;font:inherit;font-size:20px;font-weight:900;border:0;border-bottom:2px solid #e4dcea;background:transparent;padding:4px 0;color:#16121a;font-variant-numeric:tabular-nums}
.campo input:focus,.campo select:focus{outline:none;border-bottom-color:#0e7ea8}
.campo .un{font-size:14px;font-weight:800;color:#8d8296}
.chips{display:flex;gap:6px;margin-top:10px;flex-wrap:wrap}
.chip{border:1.5px solid #d8cde2;background:#fff;border-radius:999px;padding:6px 12px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;min-height:36px}
.chip:active{transform:scale(.95)}
.veredito{background:#16121a;color:#fff;border-radius:20px;padding:22px;margin-top:14px}
.veredito .grande{font-size:clamp(44px,11vw,76px);font-weight:900;letter-spacing:-.03em;line-height:1;color:#22c3ee;font-variant-numeric:tabular-nums}
.veredito .rot{font-size:12px;font-weight:800;letter-spacing:.16em;color:#cbbfd6;margin-bottom:8px}
.veredito p{font-size:15.5px;line-height:1.65;margin-top:12px;max-width:58ch}
.grade{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}
.stat{background:#fff;border:1.5px solid #e4dcea;border-radius:16px;padding:14px}
.stat .v{font-size:27px;font-weight:900;letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.stat .v.rosa{color:#0e7ea8}
.stat .r{font-size:12.5px;font-weight:700;color:#5d5468;margin-top:4px;line-height:1.45}
.stat .s{font-size:12px;color:#8d8296;margin-top:2px}
.barra{height:8px;background:#efe8f3;border-radius:99px;margin-top:10px;overflow:hidden}
.barra i{display:block;height:100%;background:#0e7ea8;border-radius:99px;transition:width .35s ease}
.grafico{background:#fff;border:1.5px solid #e4dcea;border-radius:16px;padding:14px}
.grafico svg{width:100%;height:auto;display:block}
.pontos{display:grid;grid-template-columns:repeat(20,1fr);gap:5px;background:#fff;border:1.5px solid #e4dcea;border-radius:16px;padding:16px}
.ponto{aspect-ratio:1;border-radius:50%;background:#d9d2e0;transition:background .3s ease,transform .3s ease}
.ponto.g10{background:#1d7a3a}.ponto.g50{background:#d9a400}.ponto.g100{background:#e06a00}.ponto.vazio{background:#c9c2d4}
.legenda{display:flex;gap:14px;flex-wrap:wrap;font-size:12.5px;font-weight:700;color:#5d5468;margin-top:10px}
.legenda i{display:inline-block;width:11px;height:11px;border-radius:50%;margin-right:5px;vertical-align:-1px}
.acoes{display:flex;gap:8px;margin-top:14px;flex-wrap:wrap}
.maquina{background:#fff;border:2px solid #16121a;border-radius:20px;padding:20px;text-align:center}
.capsula{font-size:64px;line-height:1.15;min-height:76px}
.capsula.girando{animation:treme .45s ease}
@keyframes treme{0%,100%{transform:rotate(0)}25%{transform:rotate(-7deg) scale(1.06)}75%{transform:rotate(7deg) scale(1.06)}}
#giroMsg{font-size:17px;font-weight:900;min-height:1.5em}
#giroResumo{font-size:13.5px;color:#5d5468;font-weight:700;margin-top:4px}
.historico{display:flex;gap:4px;flex-wrap:wrap;justify-content:center;margin-top:14px;min-height:14px}
.historico i{width:12px;height:12px;border-radius:50%;background:#d9d2e0}
.historico i.veio{background:#0e7ea8;box-shadow:0 0 0 3px rgba(161,18,125,.25)}
.metodo{background:#fff;border:1.5px solid #e4dcea;border-radius:16px;padding:18px;font-size:14px;line-height:1.7;color:#3d3549}
.metodo p+p{margin-top:10px}
.metodo .falacia{font-weight:800;color:#0e7ea8}
.agxfoot{display:flex;gap:16px;flex-wrap:wrap;justify-content:center;padding:26px 10px 8px;font-size:13px;font-weight:600}
.agxfoot a{color:#8d8296;text-decoration:none}
.agxfoot a:hover{color:#16121a}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
"""

JS = r"""
"use strict";
var T = %%JS_TEXTOS%%;
var $ = function(id){ return document.getElementById(id); };
var cfg = { p: 1, preco: 300, moeda: "¥", pity: 0, soft: 0, softinc: 0, orc: 0 };

function probTentativa(i, c){
  if (c.pity > 0 && i >= c.pity) return 1;
  var p = c.p / 100;
  if (c.soft > 0 && c.softinc > 0 && i >= c.soft)
    p = Math.min(1, p + (i - c.soft + 1) * c.softinc / 100);
  return Math.min(1, Math.max(0, p));
}
function sobrevivencia(n, c){
  if (n <= 0) return 1;
  if (c.pity > 0 && n >= c.pity) return 0;
  if (!(c.soft > 0 && c.softinc > 0))
    return Math.pow(1 - Math.min(1, c.p / 100), n);
  var s = 1;
  for (var i = 1; i <= n; i++){ s *= 1 - probTentativa(i, c); if (s < 1e-15) return 0; }
  return s;
}
function chance(n, c){ return 1 - sobrevivencia(n, c); }
function esperado(c){
  if (!(c.pity > 0) && !(c.soft > 0 && c.softinc > 0))
    return c.p > 0 ? 100 / c.p : Infinity;
  var soma = 0, s = 1, i = 0;
  while (s > 1e-12 && i < 2000000){ soma += s; i++; s *= 1 - probTentativa(i, c); }
  return soma;
}
function quantil(q, c){
  if (c.p <= 0 && !(c.pity > 0)) return Infinity;
  var hi = c.pity > 0 ? c.pity : 1;
  if (!(c.pity > 0)){ while (sobrevivencia(hi, c) > 1 - q && hi < 1e9) hi *= 2; }
  var lo = 1;
  while (lo < hi){ var mid = Math.floor((lo + hi) / 2);
    if (sobrevivencia(mid, c) <= 1 - q) hi = mid; else lo = mid + 1; }
  return lo;
}
function fmtPct(x){
  var v = x * 100;
  if (v >= 99.95) return "≈100";
  if (v > 0 && v < 0.01) return "<0,01".replace(",", T.decimal);
  var s = v >= 10 ? v.toFixed(1) : v.toFixed(2);
  s = s.replace(/\.?0+$/, "");
  return s.replace(".", T.decimal);
}
function fmtNum(x){
  if (!isFinite(x)) return "∞";
  return Math.round(x).toLocaleString(T.locale);
}
function fmtDin(x){
  if (!isFinite(x)) return "∞";
  var v = Math.round(x);
  return cfg.moeda + v.toLocaleString(T.locale);
}
function troca(tpl, mapa){
  return tpl.replace(/\{(\w+)\}/g, function(m, k){ return mapa[k] !== undefined ? mapa[k] : m; });
}
function lerCampos(){
  cfg.p = Math.min(100, Math.max(0, parseFloat($("inP").value) || 0));
  cfg.preco = Math.max(0, parseFloat($("inPreco").value) || 0);
  cfg.moeda = $("inMoeda").value;
  cfg.pity = Math.max(0, Math.floor(parseFloat($("inPity").value) || 0));
  cfg.soft = Math.max(0, Math.floor(parseFloat($("inSoft").value) || 0));
  cfg.softinc = Math.max(0, parseFloat($("inSoftInc").value) || 0);
  cfg.orc = Math.max(0, parseFloat($("inOrc").value) || 0);
  cfg.loja = Math.max(0, parseFloat($("inLoja").value) || 0);
}
function gravarUrl(){
  var q = new URLSearchParams();
  q.set("p", cfg.p); q.set("preco", cfg.preco); q.set("moeda", cfg.moeda);
  if (cfg.pity) q.set("pity", cfg.pity);
  if (cfg.soft) { q.set("soft", cfg.soft); q.set("softinc", cfg.softinc); }
  if (cfg.orc) q.set("orc", cfg.orc);
  if (cfg.loja) q.set("loja", cfg.loja);
  history.replaceState(null, "", location.pathname + "?" + q.toString());
  try { localStorage.setItem("againdex-garra", q.toString()); } catch(e){}
}
var ultimo = {};
function calcular(){
  lerCampos(); gravarUrl();
  var esp = esperado(cfg), med = quantil(0.5, cfg), p90 = quantil(0.9, cfg);
  var c10 = chance(5, cfg), c50 = chance(10, cfg), c100 = chance(20, cfg);
  var nDobro = isFinite(esp) ? Math.max(1, Math.floor(2 * esp)) : Infinity;
  var vazioDobro = isFinite(nDobro) ? sobrevivencia(nDobro, cfg) : 1;
  ultimo = { esp: esp, med: med, p90: p90, c10: c10, c50: c50, c100: c100,
             vazio100: 1 - c100, vazioDobro: vazioDobro };
  $("grande").textContent = fmtPct(c100) + "%";
  var mapa = { p: String(cfg.p).replace(".", T.decimal), preco: fmtDin(cfg.preco),
    med: fmtNum(med), medcusto: fmtDin(med * cfg.preco),
    esp: fmtNum(esp), espcusto: fmtDin(esp * cfg.preco),
    vazio100: fmtPct(1 - c100), pity: fmtNum(cfg.pity),
    teto: fmtDin(cfg.pity * cfg.preco) };
  $("vereditoTxt").textContent = troca(cfg.pity > 0 ? T.veredito_pity : T.veredito, mapa);
  $("lojaTxt").textContent = cfg.loja > 0 ? troca(T.loja, { loja: fmtDin(cfg.loja), esp: fmtDin(esp * cfg.preco), veredito_loja: esp * cfg.preco > cfg.loja ? T.loja_melhor : T.loja_pior }) : "";
  var pares = [["c10", c10, 5], ["c50", c50, 10], ["c100", c100, 20]];
  pares.forEach(function(par){
    $(par[0]).textContent = fmtPct(par[1]) + "%";
    $(par[0] + "barra").style.width = (par[1] * 100) + "%";
    $(par[0] + "custo").textContent = troca(T.custa, { v: fmtDin(par[2] * cfg.preco) });
  });
  var cardOrc = $("cardOrc");
  if (cfg.orc > 0 && cfg.preco > 0){
    var nOrc = Math.floor(cfg.orc / cfg.preco);
    cardOrc.style.display = "";
    $("cOrc").textContent = fmtPct(chance(nOrc, cfg)) + "%";
    $("cOrcbarra").style.width = (chance(nOrc, cfg) * 100) + "%";
    $("cOrccusto").textContent = troca(T.orc_tent, { n: fmtNum(nOrc) });
  } else cardOrc.style.display = "none";
  $("vEsp").textContent = fmtDin(esp * cfg.preco);
  $("vEspSub").textContent = fmtNum(esp) + " " + T.tentativas;
  $("vMed").textContent = fmtDin(med * cfg.preco);
  $("vMedSub").textContent = fmtNum(med) + " " + T.tentativas;
  $("vP90").textContent = fmtDin(p90 * cfg.preco);
  $("vP90Sub").textContent = fmtNum(p90) + " " + T.tentativas;
  $("vTeto").textContent = cfg.pity > 0 ? fmtDin(cfg.pity * cfg.preco) : "∞";
  $("vTetoSub").textContent = cfg.pity > 0 ? fmtNum(cfg.pity) + " " + T.tentativas : T.sem_teto;
  $("vDobro").textContent = fmtPct(vazioDobro) + "%";
  $("vDobroSub").textContent = isFinite(nDobro)
    ? fmtNum(nDobro) + " " + T.tentativas + " · " + fmtDin(nDobro * cfg.preco) : "∞";
  desenharGrafico();
}
function desenharGrafico(){
  var nMax = cfg.pity > 0 ? cfg.pity : Math.min(400, Math.max(20, quantil(0.99, cfg)));
  if (!isFinite(nMax)) nMax = 400;
  var W = 800, H = 260, pad = 34, pts = [];
  for (var i = 0; i <= 80; i++){
    var n = Math.round(i / 80 * nMax);
    var x = pad + (W - pad - 10) * i / 80;
    var y = H - 26 - (H - 56) * chance(n, cfg);
    pts.push(x.toFixed(1) + "," + y.toFixed(1));
  }
  var grade = "";
  [0, 25, 50, 75, 100].forEach(function(v){
    var y = H - 26 - (H - 56) * v / 100;
    grade += '<line x1="' + pad + '" y1="' + y + '" x2="' + (W - 10) + '" y2="' + y +
      '" stroke="#e4dcea" stroke-width="1"/><text x="2" y="' + (y + 4) +
      '" font-size="12" fill="#8d8296" font-weight="700">' + v + '%</text>';
  });
  $("grafico").innerHTML = '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img">' + grade +
    '<polyline points="' + pts.join(" ") + '" fill="none" stroke="#0e7ea8" stroke-width="3.5" stroke-linejoin="round"/>' +
    '<text x="' + (W - 12) + '" y="' + (H - 6) + '" font-size="12.5" fill="#8d8296" font-weight="700" text-anchor="end">' +
    troca(T.em_n, { n: fmtNum(nMax) }) + "</text></svg>";
}
function simularUm(teto){
  for (var i = 1; i <= teto; i++)
    if (Math.random() < probTentativa(i, cfg)) return i;
  return 0;
}
function simular100(){
  var caixa = $("pontos"); caixa.innerHTML = "";
  for (var k = 0; k < 100; k++){
    var r = simularUm(20), d = document.createElement("div");
    d.className = "ponto " + (r === 0 ? "vazio" : r <= 5 ? "g10" : r <= 10 ? "g50" : "g100");
    caixa.appendChild(d);
  }
}
var giros = 0, veio = false;
function girar(vezes){
  if (veio) return;
  var capsula = $("capsula");
  capsula.classList.remove("girando"); void capsula.offsetWidth;
  capsula.classList.add("girando");
  for (var k = 0; k < vezes && !veio; k++){
    giros++;
    var ok = Math.random() < probTentativa(giros, cfg);
    var i = document.createElement("i"); if (ok) i.className = "veio";
    $("historico").appendChild(i);
    if (ok) veio = true;
  }
  capsula.textContent = veio ? "🧸" : "🪝";
  $("giroMsg").textContent = veio ? T.giro_veio : T.giro_vazio;
  $("giroResumo").textContent = veio
    ? troca(T.giro_veio_resumo, { n: fmtNum(giros), gasto: fmtDin(giros * cfg.preco), esp: fmtNum(ultimo.esp) })
    : troca(T.giro_resumo, { n: fmtNum(giros), gasto: fmtDin(giros * cfg.preco) });
}
function textoShare(){
  return troca(T.share, { p: String(cfg.p).replace(".", T.decimal),
    preco: fmtDin(cfg.preco), c100: fmtPct(ultimo.c100),
    espcusto: fmtDin(ultimo.esp * cfg.preco), medcusto: fmtDin(ultimo.med * cfg.preco),
    vazio100: fmtPct(ultimo.vazio100) }) + " " + location.href;
}
function baixarCartao(){
  var c = document.createElement("canvas"); c.width = 1080; c.height = 1350;
  var x = c.getContext("2d");
  x.fillStyle = "#16121a"; x.fillRect(0, 0, 1080, 1350);
  x.fillStyle = "#22c3ee"; x.font = "900 92px sans-serif"; x.textAlign = "center";
  x.fillText("CLAW MACHINE", 540, 170);
  x.font = "900 300px sans-serif";
  x.fillText(fmtPct(ultimo.c100) + "%", 540, 560);
  x.fillStyle = "#ffffff"; x.font = "700 44px sans-serif";
  var linhas = [troca(T.em_n, { n: 20 }),
    T.esperado + ": " + fmtDin(ultimo.esp * cfg.preco),
    T.mediano + ": " + fmtDin(ultimo.med * cfg.preco),
    "AGAINDEX"];
  linhas.forEach(function(l, i){ x.fillText(l, 540, 700 + i * 110); });
  var a = document.createElement("a");
  a.download = "claw-machine.png"; a.href = c.toDataURL("image/png"); a.click();
}
function aplicarPreset(d){
  $("inP").value = d.p; $("inPreco").value = d.preco;
  $("inPity").value = d.pity || ""; $("inSoft").value = d.soft || "";
  $("inSoftInc").value = d.softinc || "";
  document.querySelectorAll(".presets .btn").forEach(function(b){ b.classList.remove("ativo"); });
  calcular(); simular100(); reiniciarGiro();
}
function reiniciarGiro(){
  giros = 0; veio = false;
  $("historico").innerHTML = ""; $("capsula").textContent = "🪝";
  $("giroMsg").textContent = ""; $("giroResumo").textContent = "";
}
function iniciar(){
  var q = new URLSearchParams(location.search);
  if (!q.has("p")){
    try { q = new URLSearchParams(localStorage.getItem("againdex-garra") || ""); } catch(e){}
  }
  if (q.has("p")) $("inP").value = q.get("p");
  if (q.has("preco")) $("inPreco").value = q.get("preco");
  if (q.has("moeda")) $("inMoeda").value = q.get("moeda");
  if (q.has("pity")) $("inPity").value = q.get("pity");
  if (q.has("soft")) $("inSoft").value = q.get("soft");
  if (q.has("softinc")) $("inSoftInc").value = q.get("softinc");
  if (q.has("orc")) $("inOrc").value = q.get("orc");
  if (q.has("loja")) $("inLoja").value = q.get("loja");
  ["inP","inPreco","inMoeda","inPity","inSoft","inSoftInc","inOrc","inLoja"].forEach(function(id){
    $(id).addEventListener("input", function(){ calcular(); });
    $(id).addEventListener("change", function(){ calcular(); simular100(); });
  });
  document.querySelectorAll("[data-preset]").forEach(function(b){
    b.addEventListener("click", function(){
      aplicarPreset(JSON.parse(b.getAttribute("data-preset")));
      b.classList.add("ativo");
    });
  });
  document.querySelectorAll("[data-chip]").forEach(function(b){
    b.addEventListener("click", function(){
      $("inP").value = b.getAttribute("data-chip"); calcular(); simular100();
    });
  });
  $("simBtn").addEventListener("click", simular100);
  $("girarBtn").addEventListener("click", function(){ girar(1); });
  $("girar10Btn").addEventListener("click", function(){ girar(10); });
  $("girarReset").addEventListener("click", reiniciarGiro);
  $("copiarBtn").addEventListener("click", function(){
    var b = this;
    if (navigator.clipboard) navigator.clipboard.writeText(textoShare()).then(function(){
      b.textContent = T.copiado; setTimeout(function(){ b.textContent = T.copiar; }, 1600);
    });
  });
  $("shareBtn").addEventListener("click", function(){
    if (navigator.share) navigator.share({ title: document.title, text: textoShare(), url: location.href });
    else $("copiarBtn").click();
  });
  $("baixarBtn").addEventListener("click", baixarCartao);
  calcular(); simular100();
}
document.addEventListener("DOMContentLoaded", iniciar);
"""

# prefixos por língua: raiz do repo, casa da língua, capa, empresa, diretório
PREFIXO = {
    "pt": {"raiz": "../../", "casa": "../../casa/", "capa": "../capas/claw-machine.webp",
           "empresa": "../../empresa/", "dir": "../../diretorio/",
           "lang": [("./", "PT", True), ("../en/garra/", "EN", False),
                    ("../ja/garra/", "日本語", False)]},
    "en": {"raiz": "../../../", "casa": "../", "capa": "../../capas/claw-machine.webp",
           "empresa": "../../../empresa/", "dir": "../../../diretorio/en/",
           "lang": [("../../garra/", "PT", False), ("./", "EN", True),
                    ("../../ja/garra/", "日本語", False)]},
    "ja": {"raiz": "../../../", "casa": "../", "capa": "../../capas/claw-machine.webp",
           "empresa": "../../../empresa/ja/", "dir": "../../../diretorio/ja/",
           "lang": [("../../garra/", "PT", False), ("../../en/garra/", "EN", False),
                    ("./", "日本語", True)]},
}
RODAPE = {
    "pt": [("Casa", "{casa}"), ("Salas", "{casa}#salas"), ("Cards", "../cards/"),
           ("Contador", "../contador/"), ("Timer", "../timer/"),
           ("Estações", "{dir}michi-no-eki.html"), ("Banhos", "{dir}banhos.html"),
           ("Placar", "../../jvgt/placar.html"), ("Para empresas", "{empresa}"),
           ("Termos", "{empresa}terms.html"), ("Privacidade", "{empresa}privacy.html"),
           ("Legal", "{empresa}legal.html")],
    "en": [("Home", "{casa}"), ("Rooms", "{casa}#salas"), ("Cards", "../cards/"),
           ("Count It", "../contador/"), ("Time It", "../timer/"),
           ("Stations", "{dir}michi-no-eki.html"), ("Baths", "{dir}banhos.html"),
           ("Scoreboard", "../placar/"), ("For companies", "{empresa}"),
           ("Terms", "{empresa}terms.html"), ("Privacy", "{empresa}privacy.html"),
           ("Legal", "{empresa}legal.html")],
    "ja": [("ホーム", "{casa}"), ("部屋", "{casa}#salas"), ("カード", "../cards/"),
           ("COUNT IT", "../contador/"), ("TIME IT", "../timer/"),
           ("道の駅", "{dir}michi-no-eki.html"), ("お風呂", "{dir}banhos.html"),
           ("スコア", "../placar/"), ("企業向け", "{empresa}"),
           ("規約", "{empresa}terms.html"), ("プライバシー", "{empresa}privacy.html"),
           ("法務", "{empresa}legal.html")],
}
PRESETS = [
    ("preset1", {"p": 8, "preco": 100, "pity": 30}),
    ("preset2", {"p": 5, "preco": 200, "pity": 40}),
    ("preset3", {"p": 15, "preco": 100}),
    ("preset4", {"p": 3, "preco": 500, "pity": 20}),
    ("preset5", {"p": 25, "preco": 100}),
]

MODELO = """<!DOCTYPE html>
<html lang="%%lang%%">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="manifest" href="%%raiz%%manifest.webmanifest"><meta name="theme-color" content="#f7f3f8"><link rel="apple-touch-icon" href="%%raiz%%icons/apple-touch-icon.png"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="AGAINDEX"><script>if(navigator.serviceWorker){navigator.serviceWorker.register('%%raiz%%sw.js',{updateViaCache:'none'}).then(function(r){r.update();}).catch(function(){});var agxRecarregou=false;navigator.serviceWorker.addEventListener('controllerchange',function(){if(agxRecarregou||sessionStorage.getItem('agx-sw-v2'))return;agxRecarregou=true;sessionStorage.setItem('agx-sw-v2','1');location.reload();});}</script>
<title>%%titulo%%</title>
<meta name="description" content="%%desc%%">
<style>%%CSS%%</style>
</head>
<body>
<div style="max-width:1120px;margin:0 auto;padding:0 14px">%%NAV%%</div>
<div class="wrap">
<header>
<div class="brand">%%brand%%</div>
<h1>%%h1a%% <span class="cor">%%h1b%%</span></h1>
<p class="sub">%%sub%%</p>
<img class="capa" src="%%capa%%" alt="CLAW MACHINE" width="900" height="450">
</header>

<h2>%%presets_titulo%%</h2>
<div class="presets">%%PRESETS%%</div>
<p class="nota">%%presets_nota%%</p>

<h2>%%campos_titulo%%</h2>
<div class="campos">
<div class="campo"><label for="inP">%%rot_p%%</label>
<div class="linha"><input id="inP" type="number" inputmode="decimal" min="0" max="100" step="any" value="8"><span class="un">%</span></div>
<div class="chips"><button class="chip" type="button" data-chip="0.1">0,1%</button><button class="chip" type="button" data-chip="0.5">0,5%</button><button class="chip" type="button" data-chip="1">1%</button><button class="chip" type="button" data-chip="3">3%</button><button class="chip" type="button" data-chip="10">10%</button></div></div>
<div class="campo"><label for="inPreco">%%rot_preco%%</label>
<div class="linha"><input id="inPreco" type="number" inputmode="decimal" min="0" step="any" value="100"></div>
<div class="linha"><select id="inMoeda" aria-label="%%rot_moeda%%"><option value="¥">¥</option><option value="$">$</option><option value="€">€</option><option value="R$">R$</option></select></div></div>
<div class="campo"><label for="inPity">%%rot_pity%%</label>
<div class="linha"><input id="inPity" type="number" inputmode="numeric" min="0" step="1" placeholder="%%pity_off%%"></div></div>
<div class="campo"><label for="inSoft">%%rot_soft%%</label>
<div class="linha"><input id="inSoft" type="number" inputmode="numeric" min="0" step="1" placeholder="—"></div>
<label for="inSoftInc" style="min-height:0;margin-top:8px">%%rot_softinc%%</label>
<div class="linha"><input id="inSoftInc" type="number" inputmode="decimal" min="0" step="any" placeholder="0"><span class="un">%</span></div></div>
<div class="campo"><label for="inOrc">%%rot_orc%%</label>
<div class="linha"><input id="inOrc" type="number" inputmode="decimal" min="0" step="any" placeholder="—"></div></div>
<div class="campo"><label for="inLoja">%%rot_loja%%</label>
<div class="linha"><input id="inLoja" type="number" inputmode="decimal" min="0" step="any" placeholder="—"></div></div>
</div>

<h2>%%veredito_titulo%%</h2>
<div class="veredito" aria-live="polite">
<div class="rot">%%em100%%</div>
<div class="grande" id="grande">—</div>
<p id="vereditoTxt"></p><p id="lojaTxt" style="font-weight:800;margin-top:8px"></p>
</div>

<h2>%%chance_titulo%%</h2>
<div class="grade">
<div class="stat"><div class="v" id="c10">—</div><div class="r">%%em10%%</div><div class="s" id="c10custo"></div><div class="barra"><i id="c10barra"></i></div></div>
<div class="stat"><div class="v" id="c50">—</div><div class="r">%%em50%%</div><div class="s" id="c50custo"></div><div class="barra"><i id="c50barra"></i></div></div>
<div class="stat"><div class="v rosa" id="c100">—</div><div class="r">%%em100%%</div><div class="s" id="c100custo"></div><div class="barra"><i id="c100barra"></i></div></div>
<div class="stat" id="cardOrc" style="display:none"><div class="v" id="cOrc">—</div><div class="r">%%em_orc%%</div><div class="s" id="cOrccusto"></div><div class="barra"><i id="cOrcbarra"></i></div></div>
</div>

<h2>%%custo_titulo%%</h2>
<div class="grade">
<div class="stat"><div class="v" id="vEsp">—</div><div class="r">%%esperado%%</div><div class="s" id="vEspSub"></div></div>
<div class="stat"><div class="v" id="vMed">—</div><div class="r">%%mediano%%</div><div class="s" id="vMedSub"></div></div>
<div class="stat"><div class="v" id="vP90">—</div><div class="r">%%p90%%</div><div class="s" id="vP90Sub"></div></div>
<div class="stat"><div class="v" id="vTeto">—</div><div class="r">%%teto%%</div><div class="s" id="vTetoSub"></div></div>
<div class="stat"><div class="v rosa" id="vDobro">—</div><div class="r">%%dobro%%</div><div class="s" id="vDobroSub"></div></div>
</div>

<h2>%%grafico_titulo%%</h2>
<div class="grafico" id="grafico"></div>

<h2>%%sim_titulo%%</h2>
<p class="nota" style="margin:0 0 12px">%%sim_sub%%</p>
<div class="pontos" id="pontos"></div>
<div class="legenda"><span><i style="background:#1d7a3a"></i>≤10</span><span><i style="background:#d9a400"></i>≤50</span><span><i style="background:#e06a00"></i>≤100</span><span><i style="background:#c9c2d4"></i>100+</span></div>
<div class="acoes"><button class="btn" id="simBtn" type="button">%%sim_btn%%</button></div>

<h2>%%girar_titulo%%</h2>
<p class="nota" style="margin:0 0 12px">%%girar_sub%%</p>
<div class="maquina">
<div class="capsula" id="capsula">🎰</div>
<div id="giroMsg"></div>
<div id="giroResumo"></div>
<div class="historico" id="historico"></div>
<div class="acoes" style="justify-content:center">
<button class="btn rosa" id="girarBtn" type="button">%%girar_btn%%</button>
<button class="btn preto" id="girar10Btn" type="button">%%girar10_btn%%</button>
<button class="btn" id="girarReset" type="button">%%girar_reset%%</button>
</div>
</div>

<div class="acoes">
<button class="btn preto" id="shareBtn" type="button">%%compartilhar%%</button>
<button class="btn" id="copiarBtn" type="button">%%copiar%%</button>
<button class="btn" id="baixarBtn" type="button">%%baixar%%</button>
</div>

<h2>%%metodo_titulo%%</h2>
<div class="metodo"><p>%%metodo%%</p><p class="falacia">%%falacia%%</p><p>%%rodape_nota%%</p></div>

%%FOOT%%
</div>
<script>%%JS%%</script>
</body>
</html>
"""


def nav(lang):
    p = PREFIXO[lang]
    links = "".join(
        f'<a href="{href}"{" aria-current=\"true\"" if atual else ""}>{rot}</a>'
        for href, rot, atual in p["lang"])
    return ('<nav class="agxnav" aria-label="AGAINDEX">'
            f'<a class="agxlogo" href="{p["casa"]}">AGAINDEX</a>'
            f'<span class="agxlang">{links}</span>'
            f'<a class="agxemp" href="{p["empresa"]}">Empresas</a></nav>')


def foot(lang):
    p = PREFIXO[lang]
    links = "".join(
        f'<a href="{href.format(casa=p["casa"], dir=p["dir"], empresa=p["empresa"])}">{rot}</a>'
        for rot, href in RODAPE[lang])
    return f'<div class="agxfoot">{links}</div>'


def pagina(lang):
    t = TEXTOS[lang]
    p = PREFIXO[lang]
    js_textos = dict(t["js"])
    js_textos.update({
        "decimal": "," if lang == "pt" else ".",
        "locale": {"pt": "pt-BR", "en": "en-US", "ja": "ja-JP"}[lang],
        "tentativas": t["tentativas"], "sem_teto": t["sem_teto"],
        "esperado": t["esperado"], "mediano": t["mediano"],
        "copiar": t["copiar"],
    })
    presets = "".join(
        f'<button class="btn" type="button" data-preset=\'{json.dumps(dados)}\'>'
        f'{t[chave]}</button>' for chave, dados in PRESETS)
    html = MODELO
    html = html.replace("%%CSS%%", CSS)
    html = html.replace("%%JS%%", JS.replace(
        "%%JS_TEXTOS%%", json.dumps(js_textos, ensure_ascii=False)))
    html = html.replace("%%NAV%%", nav(lang)).replace("%%FOOT%%", foot(lang))
    html = html.replace("%%PRESETS%%", presets)
    html = html.replace("%%raiz%%", p["raiz"]).replace("%%capa%%", p["capa"])
    for chave, valor in t.items():
        if isinstance(valor, str):
            html = html.replace(f"%%{chave}%%", valor)
    if "%%" in html:
        raise ValueError(f"{lang}: marcador sem texto: "
                         + html[html.index('%%'):html.index('%%') + 40])
    # menu v3 + SEO + GEO canônicos, na própria geração
    return _seo.aplicar_html(html, CAMINHOS[lang])


def main():
    check = "--check" in sys.argv
    diverge = []
    for lang, caminho in CAMINHOS.items():
        novo = pagina(lang)
        full = os.path.join(RAIZ, caminho)
        atual = open(full, encoding="utf-8").read() if os.path.exists(full) else ""
        if novo != atual:
            diverge.append(caminho)
            if not check:
                os.makedirs(os.path.dirname(full), exist_ok=True)
                open(full, "w", encoding="utf-8").write(novo)
    if check and diverge:
        print("garra diverge:", ", ".join(diverge))
        sys.exit(1)
    print("garra em dia" if check else f"garra gerado: {len(diverge)} arquivo(s)")


if __name__ == "__main__":
    main()
