#!/usr/bin/env python3
"""MÁQUINA DE GARRA SEM ILUSÃO — sala de algoritmo puro, PT/EN/JP nativos.

Linguagem de leigo na cara: 3 perguntas grandes (que máquina é, qual o
prêmio, quanto custa a jogada), uma frase de resultado ("o prêmio
costuma sair depois de uns ¥X em jogadas"), dicas com ícone e a conta
detalhada escondida atrás de "ver a conta".

Dados (estimativa declarada, nunca fato da máquina): faixas típicas de
valor até sair em máquina de 3 garras publicadas por operadores e
fabricantes — mini ¥1.500–3.000, pelúcia/figura grande ¥3.500–6.000,
cápsula/prêmio caro ¥8.000–20.000 — conferidas em 14/12/2026. Máquina
de 2 garras é habilidade: chance estimada por tamanho do prêmio.
Nenhuma loja publica o ajuste da própria máquina; a página diz isso.

Uso: python3 casa/garra_linguas.py          # gera as 3 páginas
     python3 casa/garra_linguas.py --check  # falha se página divergir
O bloco SEO/menu/GEO entra pelo seo.py na própria geração.
"""
import json
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
import seo as _seo  # noqa: E402
import pwa_salas  # noqa: E402  versão do ícone mora lá (VERSAO_ICONE)

CAMINHOS = {
    "pt": "casa/garra/index.html",
    "en": "casa/en/garra/index.html",
    "ja": "casa/ja/garra/index.html",
}

TEXTOS = {
    "pt": {
        "lang": "pt-BR",
        "titulo": "Máquina de garra sem ilusão — depois de quanto o prêmio costuma sair · AGAINDEX",
        "desc": "Responde 3 perguntas e descobre depois de quanto o prêmio da máquina de garra costuma sair, com dicas pra aumentar sua chance. Faixa típica de operadores e fabricantes, estimativa declarada. Matemática no aparelho, sem IA.",
        "brand": "AGAINDEX · FERRAMENTA",
        "h1a": "MÁQUINA DE GARRA", "h1b": "SEM ILUSÃO",
        "sub": "Responde 3 perguntas e a sala diz depois de quanto o prêmio costuma sair — e como aumentar sua chance. Sem palavra difícil, sem IA.",
        "q1": "1 · Que máquina é?",
        "q1_2": "2 garras", "q1_2sub": "manda a sua mão",
        "q1_3": "3 garras", "q1_3sub": "manda quanto já entrou",
        "q2": "2 · Qual é o prêmio?",
        "q2_mini": "Mini ou chaveiro",
        "q2_grande": "Pelúcia ou figura grande",
        "q2_capsula": "Cápsula ou prêmio caro",
        "q3": "3 · Quanto custa a jogada?",
        "resultado_titulo": "QUANTO COSTUMA SAIR",
        "dicas_titulo": "COMO AUMENTAR SUA CHANCE",
        "dica1_t": "Prêmio na beirinha? Empurra, não levanta.",
        "dica1": "Perto da saída, arrastar e rolar sai mais barato que erguer.",
        "dica2_t": "Engancha a etiqueta ou o cordão.",
        "dica2": "Se a garra prender ali, o prêmio não cai nem quando a força corta no alto.",
        "dica3_t": "Alguém acabou de ganhar nela? Escolhe outra.",
        "dica3": "Depois de um prêmio, a máquina de 3 garras volta ao começo — a próxima sai cara.",
        "dica4_t": "2 garras é habilidade, 3 garras é espera.",
        "dica4": "Na de 2, mira e jeito mandam. Na de 3, quem manda é quanto já entrou nela.",
        "dica5_t": "Define seu limite antes da primeira ficha.",
        "dica5": "Passou do preço de comprar na loja? Comprar é a jogada certa.",
        "ver_conta": "Ver a conta — pra quem gosta de número",
        "campos_titulo": "AJUSTAR NA MÃO",
        "rot_p": "Chance de pegar em cada jogada (%) — sua estimativa",
        "rot_preco": "Preço por jogada",
        "rot_moeda": "Moeda",
        "rot_pity": "A garra firma no máximo na jogada nº — estimativa",
        "pity_off": "sem garantia conhecida",
        "rot_orc": "Seu orçamento pra esse prêmio (opcional)",
        "rot_loja": "Preço do prêmio na loja (opcional)",
        "chance_titulo": "CHANCE DE CONSEGUIR",
        "em10": "em 5 jogadas", "em50": "em 10 jogadas",
        "em100": "em 20 jogadas", "em_orc": "com seu orçamento",
        "custo_titulo": "QUANTO CUSTA DE VERDADE",
        "esperado": "Custo esperado (média)",
        "mediano": "Custo mediano (metade paga até aqui)",
        "p90": "9 em cada 10 pagam até",
        "teto": "Máximo, se a garantia existir",
        "sem_teto": "sem garantia conhecida — pode escorregar pra sempre",
        "dobro": "Gastar o dobro do esperado e sair sem o prêmio",
        "tentativas": "jogadas",
        "grafico_titulo": "A CHANCE ACUMULANDO, JOGADA A JOGADA",
        "sim_titulo": "100 PESSOAS TENTANDO",
        "sim_sub": "Cada ponto é uma pessoa nessa máquina. Verde: pegou em até 5. Amarelo: até 10. Laranja: até 20. Cinza: 20 jogadas e nada.",
        "sim_btn": "Sortear outras 100 pessoas",
        "girar_titulo": "JOGUE VOCÊ",
        "girar_sub": "Uma jogada por toque, com a chance estimada. Sinta quantas fichas a média esconde.",
        "girar_btn": "Descer a garra",
        "girar10_btn": "Jogar 10 vezes",
        "girar_reset": "Recomeçar",
        "compartilhar": "Compartilhar resultado",
        "copiar": "Copiar resultado",
        "baixar": "Baixar cartão (PNG)",
        "copiado": "Copiado!",
        "metodo_titulo": "COMO A GENTE SABE DISSO",
        "metodo": "Máquina de 3 garras conta quanto dinheiro já entrou nela. Enquanto não bate o valor que a loja ajustou, ela levanta o prêmio forte e solta no alto — de propósito, pra parecer que foi por pouco. Quando bate o valor, a garra segura até o fim. Esse valor ninguém publica, mas operadores e fabricantes publicam as faixas típicas: mini e chaveiro costumam sair depois de ¥1.500 a ¥3.000 em jogadas; pelúcia e figura grande, ¥3.500 a ¥6.000; cápsula e prêmio caro, ¥8.000 a ¥20.000. Faixas conferidas em 14/12/2026. Depois que alguém ganha, quando o funcionário mexe na máquina ou no dia seguinte, a conta volta ao começo. Máquina de 2 garras é outra história: não tem valor escondido, manda a mira — a chance aqui é estimativa pelo tamanho do prêmio.",
        "falacia": "E o aviso que importa: na máquina de 2 garras, o prêmio que escorregou não está “quase seu” — a próxima jogada tem a mesma chance da primeira. Na de 3, quem aproxima é o dinheiro que já entrou, não a sua sorte.",
        "rodape_nota": "Ferramenta de matemática, não incentivo a jogar. Decida o orçamento antes da primeira ficha — depois dela, quem decide é a ilusão.",
        "js": {
            "frase3": "Nessa máquina, o prêmio costuma sair depois de uns {mid} em jogadas.",
            "sub3": "Faixa típica: {lo} a {hi} — umas {nlo} a {nhi} jogadas de {preco}. Metade das pessoas pega até {medcusto}.",
            "frase2": "Nessa máquina manda a sua mão: mirando bem, o prêmio costuma sair em umas {esp} jogadas ({espcusto}).",
            "sub2": "Sem valor escondido: cada jogada vale por si. Metade pega até {medcusto}; 9 em cada 10, até {p90custo}.",
            "frase_manual": "Com {p}% por jogada a {preco}, o prêmio costuma sair em umas {esp} jogadas ({espcusto}).",
            "sub_manual": "Metade pega até {medcusto}; 9 em cada 10, até {p90custo}. {vazio100}% de quem joga 20 vezes sai sem o prêmio.",
            "selo": "ESTIMATIVA — faixa típica publicada por operadores e fabricantes, conferida em 14/12/2026. Não é fato desta máquina: nenhuma loja publica o ajuste dela.",
            "em_n": "em {n} jogadas",
            "custa": "custa {v}",
            "giro_vazio": "nada…",
            "giro_veio": "VEIO!",
            "giro_resumo": "{n} jogadas · {gasto} gastos",
            "giro_veio_resumo": "Veio na jogada {n} · {gasto} no total. A média prometia {esp} jogadas.",
            "share": "MÁQUINA DE GARRA SEM ILUSÃO: {frase} Calcule o seu:",
            "orc_tent": "{n} jogadas cabem",
            "loja": "Na loja custa {loja}. Custo esperado aqui: {esp}. {veredito_loja}",
            "loja_melhor": "Comprar sai mais barato que a média da garra.",
            "loja_pior": "A garra sai mais barata que a loja, na média — se a estimativa estiver certa.",
        },
    },
    "en": {
        "lang": "en",
        "titulo": "Claw machine, no illusion — how much until the prize usually drops · AGAINDEX",
        "desc": "Answer 3 questions and see how much money usually goes in before the claw-machine prize drops, plus tips that raise your chance. Typical ranges from operators and makers, declared as estimates. Math on your device, no AI.",
        "brand": "AGAINDEX · TOOL",
        "h1a": "CLAW MACHINE,", "h1b": "NO ILLUSION",
        "sub": "Answer 3 questions and the room tells you how much usually goes in before the prize drops — and how to raise your chance. No hard words, no AI.",
        "q1": "1 · Which machine is it?",
        "q1_2": "2 claws", "q1_2sub": "your hand decides",
        "q1_3": "3 claws", "q1_3sub": "money already in decides",
        "q2": "2 · What's the prize?",
        "q2_mini": "Mini or keychain",
        "q2_grande": "Big plush or figure",
        "q2_capsula": "Capsule or pricey prize",
        "q3": "3 · How much per play?",
        "resultado_titulo": "HOW MUCH IT USUALLY TAKES",
        "dicas_titulo": "HOW TO RAISE YOUR CHANCE",
        "dica1_t": "Prize on the edge? Push it, don't lift it.",
        "dica1": "Near the chute, dragging and rolling beats lifting.",
        "dica2_t": "Hook the tag or the string.",
        "dica2": "If the claw catches there, the prize stays even when the grip cuts at the top.",
        "dica3_t": "Someone just won on it? Pick another.",
        "dica3": "After a prize drops, a 3-claw machine starts over — the next one comes expensive.",
        "dica4_t": "2 claws is skill, 3 claws is waiting.",
        "dica4": "On a 2-claw, aim and touch decide. On a 3-claw, how much already went in decides.",
        "dica5_t": "Set your limit before the first coin.",
        "dica5": "Past the shop price? Buying it is the smart play.",
        "ver_conta": "See the math — for number lovers",
        "campos_titulo": "ADJUST BY HAND",
        "rot_p": "Chance of grabbing it per play (%) — your estimate",
        "rot_preco": "Price per play",
        "rot_moeda": "Currency",
        "rot_pity": "Claw firms up by play number at the latest — estimate",
        "pity_off": "no known guarantee",
        "rot_orc": "Your budget for this prize (optional)",
        "rot_loja": "Shop price of the prize (optional)",
        "chance_titulo": "CHANCE OF GETTING IT",
        "em10": "in 5 plays", "em50": "in 10 plays",
        "em100": "in 20 plays", "em_orc": "within your budget",
        "custo_titulo": "WHAT IT REALLY COSTS",
        "esperado": "Expected cost (average)",
        "mediano": "Median cost (half pay up to here)",
        "p90": "9 in 10 pay up to",
        "teto": "Maximum, if the guarantee exists",
        "sem_teto": "no known guarantee — it may slip forever",
        "dobro": "Spend double the expected and leave without it",
        "tentativas": "plays",
        "grafico_titulo": "THE CHANCE PILING UP, PLAY BY PLAY",
        "sim_titulo": "100 PEOPLE PLAYING",
        "sim_sub": "Each dot is one person on this machine. Green: grabbed it within 5. Yellow: within 10. Orange: within 20. Grey: 20 plays and nothing.",
        "sim_btn": "Draw 100 other people",
        "girar_titulo": "PLAY IT YOURSELF",
        "girar_sub": "One play per tap, at the estimated chance. Feel how many coins the average hides.",
        "girar_btn": "Drop the claw",
        "girar10_btn": "Play 10 times",
        "girar_reset": "Start over",
        "compartilhar": "Share result",
        "copiar": "Copy result",
        "baixar": "Download card (PNG)",
        "copiado": "Copied!",
        "metodo_titulo": "HOW WE KNOW THIS",
        "metodo": "A 3-claw machine counts how much money has gone into it. Until it reaches the amount the arcade set, it lifts the prize firmly and lets go at the top — on purpose, so it feels like you almost had it. Once the amount is reached, the claw holds all the way. Nobody publishes that amount, but operators and makers publish the typical ranges: minis and keychains usually drop after ¥1,500 to ¥3,000 in plays; big plushies and figures, ¥3,500 to ¥6,000; capsules and pricey prizes, ¥8,000 to ¥20,000. Ranges checked on Dec 14, 2026. After someone wins, when staff reset the machine, or the next day, the count starts over. A 2-claw machine is a different story: no hidden amount, aim decides — the chance here is an estimate by prize size.",
        "falacia": "And the warning that matters: on a 2-claw machine, the prize that slipped is not almost yours — the next play has the same chance as the first. On a 3-claw, what brings it closer is the money already in, not your luck.",
        "rodape_nota": "A math tool, not an invitation to play. Decide the budget before the first coin — after it, the illusion decides.",
        "js": {
            "frase3": "On this machine, the prize usually drops after about {mid} in plays.",
            "sub3": "Typical range: {lo} to {hi} — about {nlo} to {nhi} plays at {preco}. Half of all people grab it by {medcusto}.",
            "frase2": "On this machine your hand decides: with good aim, the prize usually drops in about {esp} plays ({espcusto}).",
            "sub2": "No hidden amount: every play stands on its own. Half grab it by {medcusto}; 9 in 10 by {p90custo}.",
            "frase_manual": "At {p}% per play for {preco}, the prize usually drops in about {esp} plays ({espcusto}).",
            "sub_manual": "Half grab it by {medcusto}; 9 in 10 by {p90custo}. {vazio100}% of those who play 20 times leave without it.",
            "selo": "ESTIMATE — typical range published by operators and makers, checked Dec 14, 2026. Not a fact about this machine: no arcade publishes its setting.",
            "em_n": "in {n} plays",
            "custa": "costs {v}",
            "giro_vazio": "nothing…",
            "giro_veio": "GOT IT!",
            "giro_resumo": "{n} plays · {gasto} spent",
            "giro_veio_resumo": "Grabbed it on play {n} · {gasto} total. The average promised {esp} plays.",
            "share": "CLAW MACHINE, NO ILLUSION: {frase} Run yours:",
            "orc_tent": "{n} plays fit",
            "loja": "In a shop it costs {loja}. Expected cost here: {esp}. {veredito_loja}",
            "loja_melhor": "Buying is cheaper than the claw average.",
            "loja_pior": "The claw beats the shop on average — if the estimate is right.",
        },
    },
    "ja": {
        "lang": "ja",
        "titulo": "クレーンゲームの現実 — 景品はだいたいいくらで取れる · AGAINDEX",
        "desc": "3つの質問に答えると、クレーンゲームの景品がだいたいいくら入れた頃に取れるかと、確率を上げるコツが分かります。運営者やメーカーが公表する目安の範囲で、推定として明示。計算は端末の中だけ、AIなし。",
        "brand": "AGAINDEX · ツール",
        "h1a": "クレーンゲームの", "h1b": "現実",
        "sub": "3つの質問に答えると、景品がだいたいいくら入れた頃に取れるかと、確率を上げるコツが見えます。難しい言葉なし、AIなし。",
        "q1": "1 · どんな台ですか？",
        "q1_2": "2本爪", "q1_2sub": "腕前で決まる",
        "q1_3": "3本爪", "q1_3sub": "入った金額で決まる",
        "q2": "2 · 景品は何ですか？",
        "q2_mini": "ミニ・キーホルダー",
        "q2_grande": "大きいぬいぐるみ・フィギュア",
        "q2_capsula": "カプセル・高い景品",
        "q3": "3 · 1回いくらですか？",
        "resultado_titulo": "だいたいいくらで取れるか",
        "dicas_titulo": "確率を上げるコツ",
        "dica1_t": "端っこの景品は、持ち上げずに押す。",
        "dica1": "出口の近くでは、引く・転がす方が持ち上げるより安く済みます。",
        "dica2_t": "タグや紐に引っ掛ける。",
        "dica2": "そこに爪が掛かれば、上で力が抜けても景品は落ちません。",
        "dica3_t": "誰かが取ったばかりの台は避ける。",
        "dica3": "景品が出た後、3本爪の台は最初に戻ります。次は高くつきます。",
        "dica4_t": "2本爪は腕前、3本爪は待ち。",
        "dica4": "2本爪は狙いと感覚。3本爪は、すでに入った金額がものを言います。",
        "dica5_t": "上限は最初の一枚の前に決める。",
        "dica5": "お店で買う値段を超えたら、買う方が賢い一手です。",
        "ver_conta": "計算を見る — 数字が好きな人へ",
        "campos_titulo": "手で調整",
        "rot_p": "1回で取れる確率（%）— あなたの推定",
        "rot_preco": "1回の料金",
        "rot_moeda": "通貨",
        "rot_pity": "遅くとも何回目でアームが強くなる — 推定",
        "pity_off": "保証は不明",
        "rot_orc": "この景品への予算（任意）",
        "rot_loja": "お店での値段（任意）",
        "chance_titulo": "当たる確率",
        "em10": "5回で", "em50": "10回で",
        "em100": "20回で", "em_orc": "予算の範囲で",
        "custo_titulo": "本当の費用",
        "esperado": "期待値（平均）",
        "mediano": "中央値（半分の人はここまで）",
        "p90": "10人中9人はここまで",
        "teto": "保証がある場合の上限",
        "sem_teto": "保証は不明 — 永遠に滑ることも",
        "dobro": "期待値の倍を払って取れない確率",
        "tentativas": "回",
        "grafico_titulo": "確率が積み上がる様子、1回ごとに",
        "sim_titulo": "100人が挑戦したら",
        "sim_sub": "点ひとつが、この台に挑戦する一人です。緑：5回以内。黄：10回以内。橙：20回以内。灰：20回挑戦して取れず。",
        "sim_btn": "別の100人を引く",
        "girar_titulo": "自分で挑戦",
        "girar_sub": "タップごとに1回、推定確率で。平均が隠しているコインの枚数を体感してください。",
        "girar_btn": "アームを下ろす",
        "girar10_btn": "10回挑戦",
        "girar_reset": "最初から",
        "compartilhar": "結果を共有",
        "copiar": "結果をコピー",
        "baixar": "カードを保存（PNG）",
        "copiado": "コピーしました！",
        "metodo_titulo": "どうして分かるのか",
        "metodo": "3本爪の台は、入った金額を数えています。店が設定した金額に届くまでは、景品をしっかり持ち上げて、一番上で離します。「あと少しだった」と感じさせるためです。金額に届くと、アームは最後まで離しません。その金額は誰も公表しませんが、運営者やメーカーは目安の範囲を公表しています。ミニやキーホルダーは¥1,500〜¥3,000、大きいぬいぐるみやフィギュアは¥3,500〜¥6,000、カプセルや高い景品は¥8,000〜¥20,000入れた頃です。範囲は2026年12月14日に確認。誰かが取った後、店員が台を直した時、翌日には、数え直しになります。2本爪の台は別です。隠れた金額はなく、狙いで決まります。ここの確率は景品の大きさによる推定です。",
        "falacia": "そして大事な注意：2本爪の台では、滑った景品は「もう少しであなたのもの」ではありません。次も1回目と同じ確率です。3本爪で近づくのは、運ではなく、すでに入った金額です。",
        "rodape_nota": "これは数学の道具で、挑戦を勧めるものではありません。予算は最初の一枚の前に決めてください。その後は幻想が決めます。",
        "js": {
            "frase3": "この台では、景品はだいたい{mid}入れた頃に取れます。",
            "sub3": "目安の範囲：{lo}〜{hi}（{preco}で約{nlo}〜{nhi}回）。半分の人は{medcusto}までに取れます。",
            "frase2": "この台は腕前次第。うまく狙えば、景品はだいたい{esp}回（{espcusto}）で取れます。",
            "sub2": "隠れた金額はありません。毎回が勝負です。半分の人は{medcusto}まで、10人中9人は{p90custo}まで。",
            "frase_manual": "1回{p}%・{preco}では、景品はだいたい{esp}回（{espcusto}）で取れます。",
            "sub_manual": "半分の人は{medcusto}まで、10人中9人は{p90custo}まで。20回挑戦した人の{vazio100}%は取れずに終わります。",
            "selo": "推定 — 運営者やメーカーが公表する目安の範囲（2026年12月14日確認）。この台の事実ではありません。設定を公表する店はありません。",
            "em_n": "{n}回で",
            "custa": "{v}",
            "giro_vazio": "滑った…",
            "giro_veio": "取れた！",
            "giro_resumo": "{n}回 · {gasto}使用",
            "giro_veio_resumo": "{n}回目で獲得 · 合計{gasto}。平均は{esp}回の約束でした。",
            "share": "クレーンゲームの現実：{frase} あなたの台で計算：",
            "orc_tent": "{n}回分",
            "loja": "お店では{loja}。ここの期待値は{esp}。{veredito_loja}",
            "loja_melhor": "買う方がアームの平均より安いです。",
            "loja_pior": "推定が正しければ、アームの方がお店より安いです。",
        },
    },
}

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Hiragino Sans","Noto Sans JP",sans-serif;background:#f7f3f8;color:#16121a;-webkit-font-smoothing:antialiased}
.wrap{max-width:780px;margin:0 auto;padding:0 18px 56px}
header{padding:36px 2px 4px}
.brand{font-size:11px;font-weight:700;letter-spacing:.22em;color:#8d8296}
h1{font-size:clamp(36px,8.5vw,56px);font-weight:900;letter-spacing:-.02em;line-height:1.08;margin-top:8px}
h1 .cor{color:#0e7ea8}
.sub{font-size:16.5px;color:#5d5468;margin-top:14px;max-width:52ch;line-height:1.65}
.capa{width:100%;border-radius:22px;border:2px solid #16121a;margin-top:26px;display:block}
h2{font-size:13px;font-weight:800;letter-spacing:.16em;color:#8d8296;margin:46px 0 16px}
.pergunta{font-size:21px;font-weight:900;margin:40px 0 14px;letter-spacing:-.01em}
.opcoes{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px}
.opcao{border:2px solid #e4dcea;background:#fff;border-radius:20px;padding:22px 16px;font:inherit;cursor:pointer;text-align:center;transition:transform .12s ease,border-color .15s ease,background .15s ease;min-height:118px}
.opcao:active{transform:scale(.97)}
.opcao .icone{font-size:38px;line-height:1.2;display:block}
.opcao .nome{font-size:17px;font-weight:900;display:block;margin-top:8px;line-height:1.35}
.opcao .desc{font-size:13px;font-weight:700;color:#8d8296;display:block;margin-top:4px;line-height:1.45}
.opcao.ativo{border-color:#0e7ea8;background:#e8f6fb;box-shadow:0 0 0 2px #0e7ea8 inset}
.opcao.ativo .desc{color:#0e7ea8}
.precos{display:flex;gap:12px;flex-wrap:wrap}
.preco{border:2px solid #e4dcea;background:#fff;border-radius:999px;padding:14px 26px;font:inherit;font-size:18px;font-weight:900;cursor:pointer;min-height:56px;transition:transform .12s ease,border-color .15s ease,background .15s ease}
.preco:active{transform:scale(.96)}
.preco.ativo{border-color:#0e7ea8;background:#0e7ea8;color:#fff}
.resultado{background:#16121a;color:#fff;border-radius:26px;padding:34px 30px;margin-top:18px}
.resultado .rot{font-size:12px;font-weight:800;letter-spacing:.18em;color:#cbbfd6;margin-bottom:14px}
.resultado .frase{font-size:clamp(27px,6.2vw,40px);font-weight:900;letter-spacing:-.02em;line-height:1.25}
.resultado .frase b{color:#22c3ee}
.resultado .detalhe{font-size:16px;line-height:1.65;margin-top:16px;color:#e8e0f0;max-width:54ch}
.resultado .loja{font-size:15.5px;font-weight:800;line-height:1.6;margin-top:12px;color:#ffd166}
.resultado .selo{font-size:12.5px;line-height:1.6;margin-top:20px;color:#a99bb8;border-top:1px solid #3a3049;padding-top:16px}
.dicas{display:grid;gap:14px}
.dica{display:flex;gap:18px;background:#fff;border:1.5px solid #e4dcea;border-radius:20px;padding:22px}
.dica .icone{font-size:34px;line-height:1.25;flex:0 0 auto}
.dica .t{font-size:17.5px;font-weight:900;line-height:1.4}
.dica .d{font-size:15px;color:#5d5468;line-height:1.6;margin-top:5px}
details.conta{margin-top:46px;background:#fff;border:1.5px solid #e4dcea;border-radius:22px;padding:6px 22px 26px}
details.conta summary{font-size:17px;font-weight:900;cursor:pointer;padding:20px 0 6px;list-style:none}
details.conta summary::-webkit-details-marker{display:none}
details.conta summary::after{content:" ▾";color:#0e7ea8}
details.conta[open] summary::after{content:" ▴"}
.btn{border:2px solid #16121a;background:#fff;border-radius:22px;padding:12px 18px;font:inherit;font-size:14px;font-weight:800;cursor:pointer;min-height:48px;transition:transform .12s ease,background .15s ease,color .15s ease}
.btn:active{transform:scale(.96)}
.btn.preto{background:#16121a;color:#fff}
.btn.rosa{background:#0e7ea8;border-color:#0e7ea8;color:#fff}
.campos{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px}
.campo{background:#fbf9fc;border:1.5px solid #e4dcea;border-radius:16px;padding:16px}
.campo label{display:block;font-size:12.5px;font-weight:800;color:#5d5468;line-height:1.5;min-height:2.8em}
.campo .linha{display:flex;align-items:center;gap:6px;margin-top:8px}
.campo input,.campo select{width:100%;font:inherit;font-size:20px;font-weight:900;border:0;border-bottom:2px solid #e4dcea;background:transparent;padding:5px 0;color:#16121a;font-variant-numeric:tabular-nums}
.campo input:focus,.campo select:focus{outline:none;border-bottom-color:#0e7ea8}
.campo .un{font-size:14px;font-weight:800;color:#8d8296}
.grade{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:14px}
.stat{background:#fbf9fc;border:1.5px solid #e4dcea;border-radius:16px;padding:18px}
.stat .v{font-size:28px;font-weight:900;letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.stat .v.rosa{color:#0e7ea8}
.stat .r{font-size:13px;font-weight:700;color:#5d5468;margin-top:5px;line-height:1.5}
.stat .s{font-size:12.5px;color:#8d8296;margin-top:3px;line-height:1.5}
.barra{height:8px;background:#efe8f3;border-radius:99px;margin-top:12px;overflow:hidden}
.barra i{display:block;height:100%;background:#0e7ea8;border-radius:99px;transition:width .35s ease}
.grafico{background:#fbf9fc;border:1.5px solid #e4dcea;border-radius:16px;padding:18px}
.grafico svg{width:100%;height:auto;display:block}
.pontos{display:grid;grid-template-columns:repeat(20,1fr);gap:6px;background:#fbf9fc;border:1.5px solid #e4dcea;border-radius:16px;padding:20px}
.ponto{aspect-ratio:1;border-radius:50%;background:#d9d2e0;transition:background .3s ease,transform .3s ease}
.ponto.g10{background:#1d7a3a}.ponto.g50{background:#d9a400}.ponto.g100{background:#e06a00}.ponto.vazio{background:#c9c2d4}
.legenda{display:flex;gap:16px;flex-wrap:wrap;font-size:13px;font-weight:700;color:#5d5468;margin-top:12px}
.legenda i{display:inline-block;width:11px;height:11px;border-radius:50%;margin-right:5px;vertical-align:-1px}
.nota{font-size:14px;color:#8d8296;line-height:1.6}
.acoes{display:flex;gap:10px;margin-top:18px;flex-wrap:wrap}
.maquina{background:#fbf9fc;border:2px solid #16121a;border-radius:22px;padding:26px;text-align:center}
.capsula{font-size:64px;line-height:1.15;min-height:76px}
.capsula.girando{animation:treme .45s ease}
@keyframes treme{0%,100%{transform:rotate(0)}25%{transform:rotate(-7deg) scale(1.06)}75%{transform:rotate(7deg) scale(1.06)}}
#giroMsg{font-size:18px;font-weight:900;min-height:1.5em}
#giroResumo{font-size:14px;color:#5d5468;font-weight:700;margin-top:5px}
.historico{display:flex;gap:5px;flex-wrap:wrap;justify-content:center;margin-top:16px;min-height:14px}
.historico i{width:12px;height:12px;border-radius:50%;background:#d9d2e0}
.historico i.veio{background:#0e7ea8;box-shadow:0 0 0 3px rgba(14,126,168,.25)}
.metodo{background:#fff;border:1.5px solid #e4dcea;border-radius:22px;padding:26px;font-size:15.5px;line-height:1.75;color:#3d3549}
.metodo p+p{margin-top:14px}
.metodo .falacia{font-weight:800;color:#0e7ea8}
.agxfoot{display:flex;gap:16px;flex-wrap:wrap;justify-content:center;padding:34px 10px 8px;font-size:13px;font-weight:600}
.agxfoot a{color:#8d8296;text-decoration:none}
.agxfoot a:hover{color:#16121a}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
"""

JS = r"""
"use strict";
var T = %%JS_TEXTOS%%;
var $ = function(id){ return document.getElementById(id); };
/* Faixas típicas publicadas por operadores/fabricantes (estimativa):
   valor em ¥ que costuma entrar antes do prêmio sair, máquina 3 garras. */
var FAIXAS = { mini: [1500, 3000], grande: [3500, 6000], capsula: [8000, 20000] };
/* Máquina 2 garras (habilidade): chance estimada por tamanho do prêmio. */
var CHANCE_MAO = { mini: 15, grande: 8, capsula: 4 };
var escolha = { tipo: "3", premio: "grande", preco: 100, manual: false };
var cfg = { p: 2, preco: 100, moeda: "¥", pity: 60, soft: 0, softinc: 0, orc: 0, loja: 0 };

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
  return cfg.moeda + Math.round(x).toLocaleString(T.locale);
}
function troca(tpl, mapa){
  return tpl.replace(/\{(\w+)\}/g, function(m, k){ return mapa[k] !== undefined ? mapa[k] : m; });
}
/* Das 3 respostas pros números da conta. */
function derivar(){
  var preco = Math.max(1, escolha.preco);
  if (escolha.tipo === "3"){
    var faixa = FAIXAS[escolha.premio], meio = (faixa[0] + faixa[1]) / 2;
    cfg.p = Math.min(40, Math.round(100 * preco / meio * 10) / 10);
    cfg.pity = Math.max(1, Math.ceil(faixa[1] / preco));
  } else {
    cfg.p = CHANCE_MAO[escolha.premio];
    cfg.pity = 0;
  }
  cfg.preco = preco; cfg.moeda = "¥";
  $("inP").value = cfg.p; $("inPreco").value = cfg.preco;
  $("inMoeda").value = cfg.moeda;
  $("inPity").value = cfg.pity || "";
}
function lerCampos(){
  cfg.p = Math.min(100, Math.max(0, parseFloat($("inP").value) || 0));
  cfg.preco = Math.max(0, parseFloat($("inPreco").value) || 0);
  cfg.moeda = $("inMoeda").value;
  cfg.pity = Math.max(0, Math.floor(parseFloat($("inPity").value) || 0));
  cfg.orc = Math.max(0, parseFloat($("inOrc").value) || 0);
  cfg.loja = Math.max(0, parseFloat($("inLoja").value) || 0);
}
function gravarUrl(){
  var q = new URLSearchParams();
  q.set("tipo", escolha.tipo); q.set("premio", escolha.premio);
  q.set("preco", escolha.preco);
  if (escolha.manual){ q.set("p", cfg.p); if (cfg.pity) q.set("pity", cfg.pity); }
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
  /* a frase grande, em linguagem de leigo */
  var faixa = FAIXAS[escolha.premio];
  var mapa = { p: String(cfg.p).replace(".", T.decimal), preco: fmtDin(cfg.preco),
    esp: fmtNum(esp), espcusto: fmtDin(esp * cfg.preco),
    medcusto: fmtDin(med * cfg.preco), p90custo: fmtDin(p90 * cfg.preco),
    vazio100: fmtPct(1 - c100),
    lo: fmtDin(faixa[0]), hi: fmtDin(faixa[1]),
    mid: fmtDin(Math.round((faixa[0] + faixa[1]) / 2 / 100) * 100),
    nlo: fmtNum(faixa[0] / Math.max(1, cfg.preco)),
    nhi: fmtNum(faixa[1] / Math.max(1, cfg.preco)) };
  var frase, detalhe;
  if (escolha.manual){ frase = troca(T.frase_manual, mapa); detalhe = troca(T.sub_manual, mapa); }
  else if (escolha.tipo === "3"){ frase = troca(T.frase3, mapa); detalhe = troca(T.sub3, mapa); }
  else { frase = troca(T.frase2, mapa); detalhe = troca(T.sub2, mapa); }
  ultimo.frase = frase;
  $("frase").innerHTML = frase.replace(/(¥[\d.,]+|\d+ (?:jogadas|plays|回))/g, "<b>$1</b>");
  $("detalhe").textContent = detalhe;
  $("selo").textContent = T.selo;
  $("lojaTxt").textContent = cfg.loja > 0 ? troca(T.loja, { loja: fmtDin(cfg.loja), esp: fmtDin(esp * cfg.preco), veredito_loja: esp * cfg.preco > cfg.loja ? T.loja_melhor : T.loja_pior }) : "";
  /* a conta escondida */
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
function reiniciarGiro(){
  giros = 0; veio = false;
  $("historico").innerHTML = ""; $("capsula").textContent = "🪝";
  $("giroMsg").textContent = ""; $("giroResumo").textContent = "";
}
function textoShare(){
  return troca(T.share, { frase: ultimo.frase }) + " " + location.href;
}
function baixarCartao(){
  var c = document.createElement("canvas"); c.width = 1080; c.height = 1350;
  var x = c.getContext("2d");
  x.fillStyle = "#16121a"; x.fillRect(0, 0, 1080, 1350);
  x.fillStyle = "#22c3ee"; x.font = "900 92px sans-serif"; x.textAlign = "center";
  x.fillText("CLAW MACHINE", 540, 170);
  x.fillStyle = "#ffffff"; x.font = "900 64px sans-serif";
  var palavras = ultimo.frase.split(" "), linhas = [], linha = "";
  palavras.forEach(function(p){
    if ((linha + " " + p).length > 26){ linhas.push(linha); linha = p; }
    else linha = linha ? linha + " " + p : p;
  });
  if (linha) linhas.push(linha);
  linhas.slice(0, 7).forEach(function(l, i){ x.fillText(l, 540, 420 + i * 96); });
  x.font = "700 44px sans-serif"; x.fillStyle = "#22c3ee";
  x.fillText("AGAINDEX", 540, 1240);
  var a = document.createElement("a");
  a.download = "claw-machine.png"; a.href = c.toDataURL("image/png"); a.click();
}
function marcarAtivos(){
  document.querySelectorAll("[data-tipo]").forEach(function(b){
    b.classList.toggle("ativo", b.getAttribute("data-tipo") === escolha.tipo);
    b.setAttribute("aria-pressed", b.getAttribute("data-tipo") === escolha.tipo);
  });
  document.querySelectorAll("[data-premio]").forEach(function(b){
    b.classList.toggle("ativo", b.getAttribute("data-premio") === escolha.premio);
    b.setAttribute("aria-pressed", b.getAttribute("data-premio") === escolha.premio);
  });
  document.querySelectorAll("[data-preco]").forEach(function(b){
    b.classList.toggle("ativo", Number(b.getAttribute("data-preco")) === Number(escolha.preco));
    b.setAttribute("aria-pressed", Number(b.getAttribute("data-preco")) === Number(escolha.preco));
  });
}
function responder(){
  escolha.manual = false;
  derivar(); marcarAtivos(); calcular(); simular100(); reiniciarGiro();
}
function iniciar(){
  var q = new URLSearchParams(location.search);
  if (!q.has("tipo") && !q.has("p")){
    try { q = new URLSearchParams(localStorage.getItem("againdex-garra") || ""); } catch(e){}
  }
  if (q.get("tipo") === "2" || q.get("tipo") === "3") escolha.tipo = q.get("tipo");
  if (FAIXAS[q.get("premio")]) escolha.premio = q.get("premio");
  if (q.has("preco")) escolha.preco = Math.max(1, parseFloat(q.get("preco")) || 100);
  document.querySelectorAll("[data-tipo]").forEach(function(b){
    b.addEventListener("click", function(){ escolha.tipo = b.getAttribute("data-tipo"); responder(); });
  });
  document.querySelectorAll("[data-premio]").forEach(function(b){
    b.addEventListener("click", function(){ escolha.premio = b.getAttribute("data-premio"); responder(); });
  });
  document.querySelectorAll("[data-preco]").forEach(function(b){
    b.addEventListener("click", function(){ escolha.preco = Number(b.getAttribute("data-preco")); responder(); });
  });
  ["inP","inPreco","inMoeda","inPity","inOrc","inLoja"].forEach(function(id){
    $(id).addEventListener("input", function(){
      if (id === "inP" || id === "inPity" || id === "inMoeda") escolha.manual = true;
      if (id === "inPreco") escolha.preco = Math.max(1, parseFloat($(id).value) || 1);
      calcular();
    });
    $(id).addEventListener("change", function(){ calcular(); simular100(); });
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
  derivar(); marcarAtivos();
  if (q.has("p")){ /* link antigo ou ajuste manual */
    escolha.manual = true;
    $("inP").value = q.get("p");
    if (q.has("pity")) $("inPity").value = q.get("pity");
  }
  if (q.has("orc")) $("inOrc").value = q.get("orc");
  if (q.has("loja")) $("inLoja").value = q.get("loja");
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

MODELO = """<!DOCTYPE html>
<html lang="%%lang%%">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="manifest" href="%%raiz%%pwa/garra-%%pwa_lang%%.webmanifest?v=%%versao_icone%%"><meta name="theme-color" content="#7b2d8b"><link rel="apple-touch-icon" href="%%raiz%%icons/salas/garra-apple-%%versao_icone%%.png"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="%%pwa_titulo%%"><script>if(navigator.serviceWorker){navigator.serviceWorker.register('%%raiz%%sw.js',{updateViaCache:'none'}).then(function(r){r.update();}).catch(function(){});var agxRecarregou=false;navigator.serviceWorker.addEventListener('controllerchange',function(){if(agxRecarregou||sessionStorage.getItem('agx-sw-v2'))return;agxRecarregou=true;sessionStorage.setItem('agx-sw-v2','1');location.reload();});}</script>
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

<p class="pergunta">%%q1%%</p>
<div class="opcoes">
<button class="opcao" type="button" data-tipo="2"><span class="icone">🪝🪝</span><span class="nome">%%q1_2%%</span><span class="desc">%%q1_2sub%%</span></button>
<button class="opcao" type="button" data-tipo="3"><span class="icone">🪝🪝🪝</span><span class="nome">%%q1_3%%</span><span class="desc">%%q1_3sub%%</span></button>
</div>

<p class="pergunta">%%q2%%</p>
<div class="opcoes">
<button class="opcao" type="button" data-premio="mini"><span class="icone">🧸</span><span class="nome">%%q2_mini%%</span></button>
<button class="opcao" type="button" data-premio="grande"><span class="icone">🐻</span><span class="nome">%%q2_grande%%</span></button>
<button class="opcao" type="button" data-premio="capsula"><span class="icone">🎁</span><span class="nome">%%q2_capsula%%</span></button>
</div>

<p class="pergunta">%%q3%%</p>
<div class="precos">
<button class="preco" type="button" data-preco="100">¥100</button>
<button class="preco" type="button" data-preco="200">¥200</button>
<button class="preco" type="button" data-preco="300">¥300</button>
<button class="preco" type="button" data-preco="500">¥500</button>
</div>

<h2>%%resultado_titulo%%</h2>
<div class="resultado" aria-live="polite">
<div class="rot">%%resultado_titulo%%</div>
<div class="frase" id="frase">—</div>
<p class="detalhe" id="detalhe"></p>
<p class="loja" id="lojaTxt"></p>
<p class="selo" id="selo"></p>
</div>

<h2>%%dicas_titulo%%</h2>
<div class="dicas">
<div class="dica"><span class="icone">🎯</span><div><div class="t">%%dica1_t%%</div><div class="d">%%dica1%%</div></div></div>
<div class="dica"><span class="icone">🏷️</span><div><div class="t">%%dica2_t%%</div><div class="d">%%dica2%%</div></div></div>
<div class="dica"><span class="icone">👀</span><div><div class="t">%%dica3_t%%</div><div class="d">%%dica3%%</div></div></div>
<div class="dica"><span class="icone">🪝</span><div><div class="t">%%dica4_t%%</div><div class="d">%%dica4%%</div></div></div>
<div class="dica"><span class="icone">🛑</span><div><div class="t">%%dica5_t%%</div><div class="d">%%dica5%%</div></div></div>
</div>

<details class="conta">
<summary>%%ver_conta%%</summary>

<h2>%%campos_titulo%%</h2>
<div class="campos">
<div class="campo"><label for="inP">%%rot_p%%</label>
<div class="linha"><input id="inP" type="number" inputmode="decimal" min="0" max="100" step="any" value="2"><span class="un">%</span></div></div>
<div class="campo"><label for="inPreco">%%rot_preco%%</label>
<div class="linha"><input id="inPreco" type="number" inputmode="decimal" min="0" step="any" value="100"></div>
<div class="linha"><select id="inMoeda" aria-label="%%rot_moeda%%"><option value="¥">¥</option><option value="$">$</option><option value="€">€</option><option value="R$">R$</option></select></div></div>
<div class="campo"><label for="inPity">%%rot_pity%%</label>
<div class="linha"><input id="inPity" type="number" inputmode="numeric" min="0" step="1" placeholder="%%pity_off%%"></div></div>
<div class="campo"><label for="inOrc">%%rot_orc%%</label>
<div class="linha"><input id="inOrc" type="number" inputmode="decimal" min="0" step="any" placeholder="—"></div></div>
<div class="campo"><label for="inLoja">%%rot_loja%%</label>
<div class="linha"><input id="inLoja" type="number" inputmode="decimal" min="0" step="any" placeholder="—"></div></div>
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
<p class="nota" style="margin:0 0 14px">%%sim_sub%%</p>
<div class="pontos" id="pontos"></div>
<div class="legenda"><span><i style="background:#1d7a3a"></i>≤5</span><span><i style="background:#d9a400"></i>≤10</span><span><i style="background:#e06a00"></i>≤20</span><span><i style="background:#c9c2d4"></i>20+</span></div>
<div class="acoes"><button class="btn" id="simBtn" type="button">%%sim_btn%%</button></div>

<h2>%%girar_titulo%%</h2>
<p class="nota" style="margin:0 0 14px">%%girar_sub%%</p>
<div class="maquina">
<div class="capsula" id="capsula">🪝</div>
<div id="giroMsg"></div>
<div id="giroResumo"></div>
<div class="historico" id="historico"></div>
<div class="acoes" style="justify-content:center">
<button class="btn rosa" id="girarBtn" type="button">%%girar_btn%%</button>
<button class="btn preto" id="girar10Btn" type="button">%%girar10_btn%%</button>
<button class="btn" id="girarReset" type="button">%%girar_reset%%</button>
</div>
</div>
</details>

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
""".replace("%%versao_icone%%", pwa_salas.VERSAO_ICONE)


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
        "copiar": t["copiar"],
    })
    html = MODELO
    html = html.replace("%%CSS%%", CSS)
    html = html.replace("%%JS%%", JS.replace(
        "%%JS_TEXTOS%%", json.dumps(js_textos, ensure_ascii=False)))
    html = html.replace("%%NAV%%", nav(lang)).replace("%%FOOT%%", foot(lang))
    html = html.replace("%%raiz%%", p["raiz"]).replace("%%capa%%", p["capa"])
    html = html.replace("%%pwa_lang%%", lang).replace(
        "%%pwa_titulo%%", {"pt": "Garra", "en": "Claw Machine",
                           "ja": "クレーンゲーム"}[lang])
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
