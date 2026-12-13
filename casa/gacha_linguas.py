#!/usr/bin/env python3
"""GACHA SEM ILUSÃO — sala de algoritmo puro, PT/EN/JP nativos.

Uma fonte só: textos nativos por língua + CSS/JS compartilhados.
A matemática roda no aparelho (probabilidade declarada, garantia/pity,
soft pity, custo esperado/mediano, risco de gastar o dobro e sair vazio,
simulação visual). Nenhuma taxa de jogo é afirmada: os presets são
formatos de exemplo, editáveis, rotulados como exemplo na página.

Uso: python3 casa/gacha_linguas.py          # gera as 3 páginas
     python3 casa/gacha_linguas.py --check  # falha se página divergir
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
    "pt": "casa/gacha/index.html",
    "en": "casa/en/gacha/index.html",
    "ja": "casa/ja/gacha/index.html",
}

TEXTOS = {
    "pt": {
        "lang": "pt-BR",
        "titulo": "Gacha sem ilusão — a chance real e o custo real · AGAINDEX",
        "desc": "A probabilidade declarada vira número frio: chance em 10, 50 e 100 tentativas, custo esperado e mediano, garantia e o risco de gastar o dobro e sair de mãos vazias. Matemática no seu aparelho, sem IA.",
        "brand": "AGAINDEX · FERRAMENTA",
        "h1a": "GACHA", "h1b": "SEM ILUSÃO",
        "sub": "O jogo declara uma probabilidade. Aqui ela vira número frio: quanto custa de verdade, qual é a chance de verdade e quantas pessoas saem de mãos vazias. Tudo calculado no seu aparelho, sem IA e sem chute.",
        "presets_titulo": "FORMATOS DE EXEMPLO — TOQUE E AJUSTE",
        "presets_nota": "São formatos, não taxas de jogo nenhum: confira a probabilidade declarada do seu jogo e ajuste os números.",
        "preset1": "Gacha clássico · 1%",
        "preset2": "Com garantia na 90ª",
        "preset3": "Pacote de cartas · 3%",
        "preset4": "Cápsula · 1 em 12",
        "preset5": "Quase loteria · 0,1%",
        "campos_titulo": "OS NÚMEROS DO SEU JOGO",
        "rot_p": "Probabilidade por tentativa (%)",
        "rot_preco": "Preço por tentativa",
        "rot_moeda": "Moeda",
        "rot_pity": "Garantia (pity): sai no máximo na tentativa nº",
        "pity_off": "sem garantia",
        "rot_soft": "Soft pity: a chance sobe a partir da tentativa nº",
        "rot_softinc": "sobe quantos pontos % por tentativa",
        "rot_orc": "Seu orçamento (opcional)",
        "veredito_titulo": "O VEREDITO",
        "chance_titulo": "CHANCE DE CONSEGUIR",
        "em10": "em 10 tentativas", "em50": "em 50 tentativas",
        "em100": "em 100 tentativas", "em_orc": "com seu orçamento",
        "custo_titulo": "QUANTO CUSTA DE VERDADE",
        "esperado": "Custo esperado (média)",
        "mediano": "Custo mediano (metade paga até aqui)",
        "p90": "9 em cada 10 pagam até",
        "teto": "Teto com a garantia",
        "sem_teto": "sem teto — pode não vir nunca",
        "dobro": "Gastar o dobro do esperado e sair vazio",
        "tentativas": "tentativas",
        "grafico_titulo": "A CHANCE ACUMULANDO, TENTATIVA A TENTATIVA",
        "sim_titulo": "100 PESSOAS TENTANDO",
        "sim_sub": "Cada ponto é uma pessoa com os seus números. Verde: conseguiu em até 10. Amarelo: até 50. Laranja: até 100. Cinza: 100 tentativas e nada.",
        "sim_btn": "Sortear outras 100 pessoas",
        "girar_titulo": "GIRE VOCÊ",
        "girar_sub": "Uma tentativa por toque, com a sua probabilidade. Sinta quantas giradas a média esconde.",
        "girar_btn": "Girar uma vez",
        "girar10_btn": "Girar 10 vezes",
        "girar_reset": "Recomeçar",
        "compartilhar": "Compartilhar resultado",
        "copiar": "Copiar resultado",
        "baixar": "Baixar cartão (PNG)",
        "copiado": "Copiado!",
        "metodo_titulo": "COMO A CONTA É FEITA",
        "metodo": "Cada tentativa é independente: a anterior não muda a próxima, exceto quando existe garantia ou soft pity, que entram na conta tentativa a tentativa. A chance em N tentativas é 1 menos a probabilidade de errar todas. O custo esperado é a média de longo prazo; o mediano é o ponto onde metade das pessoas já conseguiu. A conta supõe que a probabilidade declarada é a real e igual em toda tentativa — se o jogo não declara, aqui não se inventa: ajuste com o que ele declara.",
        "falacia": "E o aviso que importa: depois de 99 tentativas vazias sem garantia, a próxima continua com a mesma probabilidade da primeira. A sensação de “agora vai” é a ilusão; o número acima é o antídoto.",
        "rodape_nota": "Ferramenta de matemática, não incentivo a jogar. Se o gasto deixou de ser diversão, pare — o número frio também serve pra isso.",
        "js": {
            "veredito": "Com {p}% por tentativa a {preco}, metade das pessoas consegue até a tentativa {med} ({medcusto}). A média é {esp} tentativas ({espcusto}) — e {vazio100}% de quem tenta 100 vezes sai de mãos vazias.",
            "veredito_pity": "Com {p}% por tentativa a {preco} e garantia na {pity}ª, metade consegue até a tentativa {med} ({medcusto}), a média é {esp} ({espcusto}) e ninguém passa de {teto}.",
            "em_n": "em {n} tentativas",
            "custa": "custa {v}",
            "giro_vazio": "nada…",
            "giro_veio": "VEIO!",
            "giro_resumo": "{n} giradas · {gasto} gastos",
            "giro_veio_resumo": "Veio na girada {n} · {gasto} no total. A média prometia {esp} tentativas.",
            "share": "GACHA SEM ILUSÃO: {p}% por tentativa a {preco}. Chance em 100: {c100}%. Custo esperado {espcusto}, mediano {medcusto}. {vazio100}% saem vazios em 100 tentativas. Calcule o seu:",
            "orc_tent": "{n} tentativas cabem",
        },
    },
    "en": {
        "lang": "en",
        "titulo": "Gacha, no illusion — the real chance and the real cost · AGAINDEX",
        "desc": "The declared probability becomes a cold number: your chance in 10, 50 and 100 pulls, expected and median cost, pity, and the risk of spending double and walking away empty. Math on your device, no AI.",
        "brand": "AGAINDEX · TOOL",
        "h1a": "GACHA,", "h1b": "NO ILLUSION",
        "sub": "The game declares a probability. Here it becomes a cold number: what it really costs, what the chance really is, and how many people walk away empty-handed. All calculated on your device, no AI, no guessing.",
        "presets_titulo": "EXAMPLE FORMATS — TAP AND ADJUST",
        "presets_nota": "These are formats, not any game's rates: check your game's declared probability and adjust the numbers.",
        "preset1": "Classic gacha · 1%",
        "preset2": "Pity guaranteed at 90",
        "preset3": "Card pack · 3%",
        "preset4": "Capsule · 1 in 12",
        "preset5": "Near-lottery · 0.1%",
        "campos_titulo": "YOUR GAME'S NUMBERS",
        "rot_p": "Probability per pull (%)",
        "rot_preco": "Price per pull",
        "rot_moeda": "Currency",
        "rot_pity": "Pity: guaranteed by pull number",
        "pity_off": "no pity",
        "rot_soft": "Soft pity: odds rise starting at pull number",
        "rot_softinc": "rising how many % points per pull",
        "rot_orc": "Your budget (optional)",
        "veredito_titulo": "THE VERDICT",
        "chance_titulo": "CHANCE OF GETTING IT",
        "em10": "in 10 pulls", "em50": "in 50 pulls",
        "em100": "in 100 pulls", "em_orc": "within your budget",
        "custo_titulo": "WHAT IT REALLY COSTS",
        "esperado": "Expected cost (average)",
        "mediano": "Median cost (half pay up to here)",
        "p90": "9 in 10 pay up to",
        "teto": "Ceiling with pity",
        "sem_teto": "no ceiling — it may never come",
        "dobro": "Spend double the expected and walk away empty",
        "tentativas": "pulls",
        "grafico_titulo": "THE CHANCE PILING UP, PULL BY PULL",
        "sim_titulo": "100 PEOPLE PULLING",
        "sim_sub": "Each dot is one person with your numbers. Green: got it within 10. Yellow: within 50. Orange: within 100. Grey: 100 pulls and nothing.",
        "sim_btn": "Draw 100 other people",
        "girar_titulo": "PULL IT YOURSELF",
        "girar_sub": "One pull per tap, at your probability. Feel how many pulls the average hides.",
        "girar_btn": "Pull once",
        "girar10_btn": "Pull 10 times",
        "girar_reset": "Start over",
        "compartilhar": "Share result",
        "copiar": "Copy result",
        "baixar": "Download card (PNG)",
        "copiado": "Copied!",
        "metodo_titulo": "HOW THE MATH WORKS",
        "metodo": "Every pull is independent: the last one doesn't change the next, except when pity or soft pity exists, which enter the math pull by pull. The chance in N pulls is 1 minus the probability of missing them all. Expected cost is the long-run average; the median is where half of all people have already got it. The math assumes the declared probability is real and the same on every pull — if the game doesn't declare one, nothing is invented here: adjust with what it declares.",
        "falacia": "And the warning that matters: after 99 empty pulls with no pity, the next one still has the same probability as the first. The feeling of “now it has to come” is the illusion; the number above is the antidote.",
        "rodape_nota": "A math tool, not an invitation to play. If the spending stopped being fun, stop — the cold number is good for that too.",
        "js": {
            "veredito": "At {p}% per pull for {preco}, half of all people get it by pull {med} ({medcusto}). The average is {esp} pulls ({espcusto}) — and {vazio100}% of those who pull 100 times walk away empty.",
            "veredito_pity": "At {p}% per pull for {preco} with pity at pull {pity}, half get it by pull {med} ({medcusto}), the average is {esp} ({espcusto}), and nobody goes past {teto}.",
            "em_n": "in {n} pulls",
            "custa": "costs {v}",
            "giro_vazio": "nothing…",
            "giro_veio": "GOT IT!",
            "giro_resumo": "{n} pulls · {gasto} spent",
            "giro_veio_resumo": "Got it on pull {n} · {gasto} total. The average promised {esp} pulls.",
            "share": "GACHA, NO ILLUSION: {p}% per pull at {preco}. Chance in 100: {c100}%. Expected cost {espcusto}, median {medcusto}. {vazio100}% walk away empty in 100 pulls. Run your numbers:",
            "orc_tent": "{n} pulls fit",
        },
    },
    "ja": {
        "lang": "ja",
        "titulo": "ガチャの現実 — 本当の確率と本当の値段 · AGAINDEX",
        "desc": "公表された確率を冷たい数字に変えます。10回・50回・100回で当たる確率、期待値と中央値の費用、天井、そして倍払って空振りするリスク。計算は端末の中だけ、AIなし。",
        "brand": "AGAINDEX · ツール",
        "h1a": "ガチャの", "h1b": "現実",
        "sub": "ゲームは確率を公表します。ここではそれを冷たい数字に変えます。本当はいくらかかるのか、本当の確率はどれくらいか、何人が空振りで終わるのか。計算はすべて端末の中で、AIも推測もありません。",
        "presets_titulo": "形式の例 — タップして調整",
        "presets_nota": "これは形式の例で、どのゲームの確率でもありません。あなたのゲームが公表する確率を確認して数字を合わせてください。",
        "preset1": "定番ガチャ · 1%",
        "preset2": "90回で天井保証",
        "preset3": "カードパック · 3%",
        "preset4": "カプセル · 12分の1",
        "preset5": "ほぼ宝くじ · 0.1%",
        "campos_titulo": "あなたのゲームの数字",
        "rot_p": "1回あたりの確率（%）",
        "rot_preco": "1回の値段",
        "rot_moeda": "通貨",
        "rot_pity": "天井：遅くとも何回目で確定",
        "pity_off": "天井なし",
        "rot_soft": "確率アップ開始：何回目から",
        "rot_softinc": "1回ごとに何ポイント上がる",
        "rot_orc": "予算（任意）",
        "veredito_titulo": "判定",
        "chance_titulo": "当たる確率",
        "em10": "10回で", "em50": "50回で",
        "em100": "100回で", "em_orc": "予算の範囲で",
        "custo_titulo": "本当の費用",
        "esperado": "期待値（平均）",
        "mediano": "中央値（半分の人はここまで）",
        "p90": "10人中9人はここまで",
        "teto": "天井での上限",
        "sem_teto": "上限なし — 永遠に来ないことも",
        "dobro": "期待値の倍を払って空振りする確率",
        "tentativas": "回",
        "grafico_titulo": "確率が積み上がる様子、1回ごとに",
        "sim_titulo": "100人が回したら",
        "sim_sub": "点ひとつが、あなたの数字で回す一人です。緑：10回以内。黄：50回以内。橙：100回以内。灰：100回回して空振り。",
        "sim_btn": "別の100人を引く",
        "girar_titulo": "自分で回す",
        "girar_sub": "タップごとに1回、あなたの確率で。平均が隠している回数を体感してください。",
        "girar_btn": "1回回す",
        "girar10_btn": "10回回す",
        "girar_reset": "最初から",
        "compartilhar": "結果を共有",
        "copiar": "結果をコピー",
        "baixar": "カードを保存（PNG）",
        "copiado": "コピーしました！",
        "metodo_titulo": "計算の仕組み",
        "metodo": "各回は独立です。前の結果は次を変えません。天井や確率アップがある場合だけ、それを1回ごとに計算に入れます。N回で当たる確率は、全部外れる確率を1から引いたものです。期待値は長期の平均、中央値は半分の人がすでに当てている地点です。この計算は、公表された確率が本物で毎回同じである前提です。ゲームが公表していないなら、ここでは作りません。公表値に合わせてください。",
        "falacia": "そして大事な注意：天井なしで99回空振りした後でも、次は1回目と同じ確率です。「そろそろ来る」という感覚が幻想で、上の数字がその解毒剤です。",
        "rodape_nota": "これは数学の道具で、回すことを勧めるものではありません。支出が楽しさを超えたら止めてください。冷たい数字はそのためにも役立ちます。",
        "js": {
            "veredito": "1回{p}%・{preco}では、半分の人が{med}回目（{medcusto}）までに当てます。平均は{esp}回（{espcusto}）。100回回した人の{vazio100}%は空振りで終わります。",
            "veredito_pity": "1回{p}%・{preco}、天井{pity}回では、半分の人が{med}回目（{medcusto}）までに当て、平均は{esp}回（{espcusto}）、誰も{teto}を超えません。",
            "em_n": "{n}回で",
            "custa": "{v}",
            "giro_vazio": "はずれ…",
            "giro_veio": "当たった！",
            "giro_resumo": "{n}回 · {gasto}使用",
            "giro_veio_resumo": "{n}回目で当選 · 合計{gasto}。平均は{esp}回の約束でした。",
            "share": "ガチャの現実：1回{p}%・{preco}。100回で当たる確率{c100}%。期待値{espcusto}、中央値{medcusto}。100回で{vazio100}%が空振り。あなたの数字で計算：",
            "orc_tent": "{n}回分",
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
h1 .cor{color:#a1127d}
.sub{font-size:14.5px;color:#5d5468;margin-top:10px;max-width:56ch;line-height:1.6}
.capa{width:100%;border-radius:18px;border:2px solid #16121a;margin-top:18px;display:block}
h2{font-size:12px;font-weight:800;letter-spacing:.18em;color:#8d8296;margin:30px 0 12px}
.nota{font-size:12.5px;color:#8d8296;margin-top:8px;line-height:1.55}
.presets{display:flex;gap:8px;flex-wrap:wrap}
.btn{border:2px solid #16121a;background:#fff;border-radius:22px;padding:10px 16px;font:inherit;font-size:13.5px;font-weight:800;cursor:pointer;min-height:44px;transition:transform .12s ease,background .15s ease,color .15s ease}
.btn:active{transform:scale(.96)}
.btn.preto{background:#16121a;color:#fff}
.btn.rosa{background:#a1127d;border-color:#a1127d;color:#fff}
.btn.ativo{background:#a1127d;border-color:#a1127d;color:#fff}
.campos{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px}
.campo{background:#fff;border:1.5px solid #e4dcea;border-radius:16px;padding:12px 14px}
.campo label{display:block;font-size:12px;font-weight:800;color:#5d5468;line-height:1.45;min-height:2.6em}
.campo .linha{display:flex;align-items:center;gap:6px;margin-top:6px}
.campo input,.campo select{width:100%;font:inherit;font-size:20px;font-weight:900;border:0;border-bottom:2px solid #e4dcea;background:transparent;padding:4px 0;color:#16121a;font-variant-numeric:tabular-nums}
.campo input:focus,.campo select:focus{outline:none;border-bottom-color:#a1127d}
.campo .un{font-size:14px;font-weight:800;color:#8d8296}
.chips{display:flex;gap:6px;margin-top:10px;flex-wrap:wrap}
.chip{border:1.5px solid #d8cde2;background:#fff;border-radius:999px;padding:6px 12px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;min-height:36px}
.chip:active{transform:scale(.95)}
.veredito{background:#16121a;color:#fff;border-radius:20px;padding:22px;margin-top:14px}
.veredito .grande{font-size:clamp(44px,11vw,76px);font-weight:900;letter-spacing:-.03em;line-height:1;color:#ff5fc8;font-variant-numeric:tabular-nums}
.veredito .rot{font-size:12px;font-weight:800;letter-spacing:.16em;color:#cbbfd6;margin-bottom:8px}
.veredito p{font-size:15.5px;line-height:1.65;margin-top:12px;max-width:58ch}
.grade{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}
.stat{background:#fff;border:1.5px solid #e4dcea;border-radius:16px;padding:14px}
.stat .v{font-size:27px;font-weight:900;letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.stat .v.rosa{color:#a1127d}
.stat .r{font-size:12.5px;font-weight:700;color:#5d5468;margin-top:4px;line-height:1.45}
.stat .s{font-size:12px;color:#8d8296;margin-top:2px}
.barra{height:8px;background:#efe8f3;border-radius:99px;margin-top:10px;overflow:hidden}
.barra i{display:block;height:100%;background:#a1127d;border-radius:99px;transition:width .35s ease}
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
.historico i.veio{background:#a1127d;box-shadow:0 0 0 3px rgba(161,18,125,.25)}
.metodo{background:#fff;border:1.5px solid #e4dcea;border-radius:16px;padding:18px;font-size:14px;line-height:1.7;color:#3d3549}
.metodo p+p{margin-top:10px}
.metodo .falacia{font-weight:800;color:#a1127d}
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
}
function gravarUrl(){
  var q = new URLSearchParams();
  q.set("p", cfg.p); q.set("preco", cfg.preco); q.set("moeda", cfg.moeda);
  if (cfg.pity) q.set("pity", cfg.pity);
  if (cfg.soft) { q.set("soft", cfg.soft); q.set("softinc", cfg.softinc); }
  if (cfg.orc) q.set("orc", cfg.orc);
  history.replaceState(null, "", location.pathname + "?" + q.toString());
  try { localStorage.setItem("againdex-gacha", q.toString()); } catch(e){}
}
var ultimo = {};
function calcular(){
  lerCampos(); gravarUrl();
  var esp = esperado(cfg), med = quantil(0.5, cfg), p90 = quantil(0.9, cfg);
  var c10 = chance(10, cfg), c50 = chance(50, cfg), c100 = chance(100, cfg);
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
  var pares = [["c10", c10, 10], ["c50", c50, 50], ["c100", c100, 100]];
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
    '<polyline points="' + pts.join(" ") + '" fill="none" stroke="#a1127d" stroke-width="3.5" stroke-linejoin="round"/>' +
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
    var r = simularUm(100), d = document.createElement("div");
    d.className = "ponto " + (r === 0 ? "vazio" : r <= 10 ? "g10" : r <= 50 ? "g50" : "g100");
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
  capsula.textContent = veio ? "🌟" : "🫧";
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
  x.fillStyle = "#ff5fc8"; x.font = "900 92px sans-serif"; x.textAlign = "center";
  x.fillText("GACHA, NO ILLUSION", 540, 170);
  x.font = "900 300px sans-serif";
  x.fillText(fmtPct(ultimo.c100) + "%", 540, 560);
  x.fillStyle = "#ffffff"; x.font = "700 44px sans-serif";
  var linhas = [troca(T.em_n, { n: 100 }),
    T.esperado + ": " + fmtDin(ultimo.esp * cfg.preco),
    T.mediano + ": " + fmtDin(ultimo.med * cfg.preco),
    "AGAINDEX"];
  linhas.forEach(function(l, i){ x.fillText(l, 540, 700 + i * 110); });
  var a = document.createElement("a");
  a.download = "gacha-no-illusion.png"; a.href = c.toDataURL("image/png"); a.click();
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
  $("historico").innerHTML = ""; $("capsula").textContent = "🎰";
  $("giroMsg").textContent = ""; $("giroResumo").textContent = "";
}
function iniciar(){
  var q = new URLSearchParams(location.search);
  if (!q.has("p")){
    try { q = new URLSearchParams(localStorage.getItem("againdex-gacha") || ""); } catch(e){}
  }
  if (q.has("p")) $("inP").value = q.get("p");
  if (q.has("preco")) $("inPreco").value = q.get("preco");
  if (q.has("moeda")) $("inMoeda").value = q.get("moeda");
  if (q.has("pity")) $("inPity").value = q.get("pity");
  if (q.has("soft")) $("inSoft").value = q.get("soft");
  if (q.has("softinc")) $("inSoftInc").value = q.get("softinc");
  if (q.has("orc")) $("inOrc").value = q.get("orc");
  ["inP","inPreco","inMoeda","inPity","inSoft","inSoftInc","inOrc"].forEach(function(id){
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
    "pt": {"raiz": "../../", "casa": "../../casa/", "capa": "../capas/gacha-no-illusion.webp",
           "empresa": "../../empresa/", "dir": "../../diretorio/",
           "lang": [("./", "PT", True), ("../en/gacha/", "EN", False),
                    ("../ja/gacha/", "日本語", False)]},
    "en": {"raiz": "../../../", "casa": "../", "capa": "../../capas/gacha-no-illusion.webp",
           "empresa": "../../../empresa/", "dir": "../../../diretorio/en/",
           "lang": [("../../gacha/", "PT", False), ("./", "EN", True),
                    ("../../ja/gacha/", "日本語", False)]},
    "ja": {"raiz": "../../../", "casa": "../", "capa": "../../capas/gacha-no-illusion.webp",
           "empresa": "../../../empresa/ja/", "dir": "../../../diretorio/ja/",
           "lang": [("../../gacha/", "PT", False), ("../../en/gacha/", "EN", False),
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
    ("preset1", {"p": 1, "preco": 300}),
    ("preset2", {"p": 0.6, "preco": 300, "pity": 90, "soft": 74, "softinc": 6}),
    ("preset3", {"p": 3, "preco": 500}),
    ("preset4", {"p": 8.33, "preco": 400}),
    ("preset5", {"p": 0.1, "preco": 300}),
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
<img class="capa" src="%%capa%%" alt="GACHA, NO ILLUSION" width="900" height="450">
</header>

<h2>%%presets_titulo%%</h2>
<div class="presets">%%PRESETS%%</div>
<p class="nota">%%presets_nota%%</p>

<h2>%%campos_titulo%%</h2>
<div class="campos">
<div class="campo"><label for="inP">%%rot_p%%</label>
<div class="linha"><input id="inP" type="number" inputmode="decimal" min="0" max="100" step="any" value="1"><span class="un">%</span></div>
<div class="chips"><button class="chip" type="button" data-chip="0.1">0,1%</button><button class="chip" type="button" data-chip="0.5">0,5%</button><button class="chip" type="button" data-chip="1">1%</button><button class="chip" type="button" data-chip="3">3%</button><button class="chip" type="button" data-chip="10">10%</button></div></div>
<div class="campo"><label for="inPreco">%%rot_preco%%</label>
<div class="linha"><input id="inPreco" type="number" inputmode="decimal" min="0" step="any" value="300"></div>
<div class="linha"><select id="inMoeda" aria-label="%%rot_moeda%%"><option value="¥">¥</option><option value="$">$</option><option value="€">€</option><option value="R$">R$</option></select></div></div>
<div class="campo"><label for="inPity">%%rot_pity%%</label>
<div class="linha"><input id="inPity" type="number" inputmode="numeric" min="0" step="1" placeholder="%%pity_off%%"></div></div>
<div class="campo"><label for="inSoft">%%rot_soft%%</label>
<div class="linha"><input id="inSoft" type="number" inputmode="numeric" min="0" step="1" placeholder="—"></div>
<label for="inSoftInc" style="min-height:0;margin-top:8px">%%rot_softinc%%</label>
<div class="linha"><input id="inSoftInc" type="number" inputmode="decimal" min="0" step="any" placeholder="0"><span class="un">%</span></div></div>
<div class="campo"><label for="inOrc">%%rot_orc%%</label>
<div class="linha"><input id="inOrc" type="number" inputmode="decimal" min="0" step="any" placeholder="—"></div></div>
</div>

<h2>%%veredito_titulo%%</h2>
<div class="veredito" aria-live="polite">
<div class="rot">%%em100%%</div>
<div class="grande" id="grande">—</div>
<p id="vereditoTxt"></p>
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
        print("gacha diverge:", ", ".join(diverge))
        sys.exit(1)
    print("gacha em dia" if check else f"gacha gerado: {len(diverge)} arquivo(s)")


if __name__ == "__main__":
    main()
