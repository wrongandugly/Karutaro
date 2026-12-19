#!/usr/bin/env python3
"""WeatherFit PT/EN/JP nativo — mesma fonte, mesmo dado, moldura própria.

Opção C (13/12/2026) + abas refeitas (palavra do Fabricio, 13/12):
saem banho, dormir, trânsito e custo; entram bicicleta e umidade.
Abas: sair, bicicleta, cachorro, pesca, correr, secar roupa — cada
uma com veredito, dica do dia e os números que sustentam.
Data no topo (palavra do Fabricio, 14/12): dia da semana, data e
hora da leitura na cara, nas três línguas nativas.
Próximos 5 dias (palavra do Fabricio, 14/12): máxima, mínima,
chuva com a hora do pico e veredito curto por dia, pra se
programar pra amanhã — mesma fonte, regra declarada.
Dica útil viva (palavra do Fabricio, 15/12): sai o talismã; logo
embaixo das abas de escolha entra a dica da aba aberta, lida do
tempo na hora (sensação, chuva com hora, vento, umidade) por regra
de limiar, com a hora e o dado que a geraram — muda quando o tempo
muda, nunca a mesma frase o dia inteiro. Sequência: números, abas,
dica, detalhe.
Dias clicáveis + veredito hora em hora (palavra do Fabricio,
15/12): tocar hoje/amanhã/depois troca a página inteira pra
aquele dia (veredito, números, horas, abas e dica lendo a
previsão do dia, referência declarada); o veredito do topo deixa
de ser genérico do dia e vira resumo das viradas hora em hora
(agora gelado, 13:00 ameno, 16:00 chuva), e cada hora da faixa
carrega seu veredito curto por regra de limiar.
Faixa atravessa a meia-noite (palavra do Fabricio, 15/12): hoje
mostra as próximas 12 horas a partir da hora atual, entrando na
madrugada do dia seguinte — não corta às 23h. Dia futuro escolhido
continua mostrando as 24 horas dele.
Cara de app de tempo profissional (palavra do Fabricio, 16/12,
liberdade criativa): modelado nos apps existentes — hero com
temperatura grande e condição, faixa de horas com ícone do céu,
dias clicáveis, grade de detalhes (sensação, umidade, vento, UV,
pressão, nuvens, chuva em mm, sol) e abas de atividade embaixo;
frase começa com maiúscula, escrita de produto, não de rascunho.
Céu em todas as abas (palavra do Fabricio, 15/12): veredito por
hora combina sensação e céu (gelado e ensolarado, frio e nublado;
chuva manda, sem enfeite) lendo nuvens/dia da previsão hora a
hora; cada aba lê o céu do seu jeito e secar roupa lê horas de
sol, umidade, vento e hora de recolher.
Neve de verdade (palavra do Fabricio, 20/12): weather_code WMO
71/73/75/77/85/86 e snowfall hourly/daily lidos — ícone, veredito
da hora, dica de cada aba e tile/chip de neve quando nevar; neve
não se disfarça mais de chuva.
Segunda fonte + divergência (20/12): modelo ECMWF via Open-Meteo
(models=ecmwf_ifs025) lido ao lado da fonte principal; quando as
duas discordam neve/chuva nas próximas 12h, a sala nomeia as duas.
Regra de fronteira: precipitação com temperatura até 2°C ganha
aviso de chuva gelada que pode virar neve, sem inventar neve.
Ícone de neve é floco grande sozinho, sem nuvem, pra não
confundir com nublado.
Uso: python3 casa/weatherfit_linguas.py [--check]
--check falha se as páginas geradas divergem do gerador (vigia de
versão velha; nunca traduz sozinho — quem revisa é gente).
"""
import hashlib, json, os, sys
from string import Template
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import seo as _seo
import pwa_salas  # versão do ícone mora lá (VERSAO_ICONE)

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)  # raiz do repo (este arquivo mora em casa/)
SAIDAS = {"pt": "casa/weatherfit.html", "en": "casa/en/weatherfit.html",
          "ja": "casa/ja/weatherfit.html"}
ESTADO = os.path.join(AQUI, "weatherfit-linguas-estado.json")

CSS = """
  * { margin:0; padding:0; box-sizing:border-box; }
  body { font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Hiragino Sans","Noto Sans JP",sans-serif; background:linear-gradient(180deg,#e8f2f8 0,#f4f4f2 340px); color:#111; -webkit-font-smoothing:antialiased; }
  .wrap { max-width:560px; margin:0 auto; padding:0 14px 44px; }
  header { padding:30px 2px 4px; }
  .brand { font-size:11px; font-weight:700; letter-spacing:.22em; color:#8a8a84; }
  h1 { font-size:34px; font-weight:900; letter-spacing:-.03em; line-height:1.05; margin-top:6px; }
  .sub { font-size:14px; color:#5c5c58; margin-top:4px; line-height:1.5; max-width:68ch; }
  .data-hoje { font-size:16px; font-weight:900; margin-top:14px; letter-spacing:-.01em; }
  .lugar { display:flex; flex-wrap:wrap; align-items:center; gap:8px; margin:16px 0 0; }
  .lugar .onde { font-size:15px; font-weight:800; }
  .lugar button, .busca button { border:1px solid #d9d9d3; background:#fff; border-radius:999px; padding:8px 14px; font-size:13px; font-weight:700; cursor:pointer; min-height:40px; }
  .lugar button:hover, .busca button:hover { border-color:#111; }
  .busca { display:none; margin-top:10px; background:#fff; border:1px solid #e2e2dc; border-radius:16px; padding:14px; }
  .busca.aberta { display:block; }
  .busca .linha-busca { display:flex; gap:8px; flex-wrap:wrap; }
  .busca input { flex:1 1 180px; min-height:44px; border:1px solid #d9d9d3; border-radius:12px; padding:0 12px; font-size:15px; }
  .busca .resultados { display:flex; flex-direction:column; gap:6px; margin-top:10px; }
  .busca .resultados button { text-align:left; border-radius:12px; }
  .busca .nota { font-size:12.5px; color:#6a6a66; margin-top:8px; line-height:1.5; }
  .veredito { background:linear-gradient(155deg,#0d3a52 0%,#1d6f8e 58%,#2f93b8 100%); color:#fff; border-radius:26px; padding:26px 24px 22px; margin:18px 0 8px; box-shadow:0 18px 40px rgba(13,58,82,.28); }
  .hero-top { display:flex; align-items:flex-end; gap:18px; margin-top:10px; }
  .hero-temp { font-size:76px; font-weight:200; line-height:.95; letter-spacing:-.04em; }
  .hero-cond { padding-bottom:8px; min-width:0; }
  .hero-cond .cond { font-size:19px; font-weight:800; line-height:1.25; }
  .hero-cond .hl { font-size:14px; color:#cfe8f4; margin-top:3px; font-weight:600; }
  .hero-chips { display:flex; flex-wrap:wrap; gap:7px; margin-top:16px; }
  .chip { background:rgba(255,255,255,.16); border:1px solid rgba(255,255,255,.22); border-radius:999px; padding:6px 12px; font-size:12.5px; font-weight:700; color:#fff; }
  .secao { font-size:13px; font-weight:900; letter-spacing:.14em; color:#41657a; margin:22px 2px 0; }
  .veredito .rot { font-size:11px; font-weight:800; letter-spacing:2px; color:#ffd34d; }
  .veredito .grande { font-size:21px; font-weight:800; line-height:1.35; margin-top:16px; letter-spacing:-.01em; }
  .veredito .linha { font-size:13.5px; color:#d7ecf6; margin-top:8px; line-height:1.55; }
  .selo { display:inline-block; font-size:10px; font-weight:800; letter-spacing:1px; padding:2px 8px; border-radius:20px; vertical-align:2px; margin-left:7px; }
  .selo.real { background:#1d7a3a; color:#fff; }
  .selo.naodiz { background:#fff; color:#111; border:1.5px solid #111; }
  .horas { display:flex; gap:8px; overflow-x:auto; padding:14px 2px 6px; scrollbar-width:none; }
  .horas::-webkit-scrollbar { display:none; }
  .hora { flex:0 0 auto; width:72px; background:#fff; border:1px solid #e2e2dc; border-radius:16px; padding:11px 6px; text-align:center; box-shadow:0 1px 2px rgba(17,17,17,.04); }
  .hora.agora { background:#0d3a52; border-color:#0d3a52; color:#fff; }
  .hora.agora .h, .hora.agora .s { color:#bcd9e8; }
  .hora .ic { font-size:21px; line-height:1.25; }
  .hora .h { font-size:12px; font-weight:800; color:#6a6a66; }
  .hora .t { font-size:17px; font-weight:900; margin-top:2px; }
  .hora .s { font-size:11px; color:#6a6a66; }
  .hora .c { font-size:12px; font-weight:800; color:#2f6fd0; margin-top:4px; }
  .hora.molhada { border-color:#2f6fd0; background:#eef4fd; }
  .hora .hv { font-size:11.5px; font-weight:800; margin-top:4px; line-height:1.3; }
  .prox .toque { font-size:12.5px; color:#6a6a66; margin-left:8px; }
  .prox { margin:16px 0 2px; }
  .prox .prox-titulo { font-size:13px; font-weight:900; letter-spacing:.14em; color:#2f6fd0; }
  .dias { display:flex; gap:8px; overflow-x:auto; padding:10px 2px 6px; scrollbar-width:none; }
  .dias::-webkit-scrollbar { display:none; }
  .dia { flex:1 0 104px; background:#fff; border:1px solid #e2e2dc; border-radius:16px; padding:13px 10px; text-align:center; font:inherit; cursor:pointer; min-height:44px; box-shadow:0 1px 2px rgba(17,17,17,.04); }
  .dia .ic { font-size:22px; line-height:1.3; }
  .dia .barra { height:5px; border-radius:99px; background:linear-gradient(90deg,#2f6fd0,#ffd34d,#e05a2b); margin:9px 4px 2px; }
  .dia:hover { border-color:#111; }
  .dia.on { background:#0d3a52; color:#fff; border-color:#0d3a52; }
  .dia.on .dow, .dia.on .ddata, .dia.on .dtemp .dmin { color:#b9b9b4; }
  .dia.on .dver { color:#fff; }
  .dia .dow { font-size:12px; font-weight:800; color:#6a6a66; text-transform:capitalize; }
  .dia .ddata { font-size:11px; color:#8a8a84; margin-top:1px; }
  .dia .dtemp { font-size:19px; font-weight:900; margin-top:6px; }
  .dia .dtemp .dmin { color:#6a6a66; font-size:15px; }
  .dia .dchuva { font-size:12px; font-weight:800; color:#2f6fd0; margin-top:5px; line-height:1.4; }
  .dia .dver { font-size:12.5px; font-weight:700; color:#111; margin-top:6px; line-height:1.4; }
  .dia.molhado { border-color:#2f6fd0; background:#eef4fd; }
  .abas { display:flex; gap:8px; flex-wrap:wrap; margin:18px 0 14px; }
  .aba { border:1px solid #d9d9d3; background:#fff; border-radius:999px; padding:9px 15px; font-size:13.5px; font-weight:700; cursor:pointer; min-height:44px; }
  .aba:hover { border-color:#111; }
  .aba.on { background:#0d3a52; color:#fff; border-color:#0d3a52; }
  .grade { display:grid; grid-template-columns:1fr; gap:14px; }
  .cartao { background:#fff; border:1px solid #e2e2dc; border-radius:18px; padding:19px 20px; box-shadow:0 1px 2px rgba(17,17,17,.04); }
  .cartao .nome { font-size:13px; font-weight:900; letter-spacing:.14em; }
  .cartao .linha { font-size:14px; color:#4a4a46; line-height:1.55; margin-top:8px; }
  .cartao .dica { font-size:15.5px; font-weight:700; color:#111; line-height:1.5; margin-top:9px; }
  .cartao.tempo .nome { color:#2f6fd0; } .cartao.ceu .nome { color:#5b4bc4; }
  .cartao.cal .nome { color:#d03a2f; } .cartao.temp .nome { color:#c2437e; }
  .cartao.bolso .nome { color:#97760f; } .cartao.rua .nome { color:#2e8b57; }
  .dica-viva { background:linear-gradient(180deg,#ffffff,#f2f8fc); border:1px solid #cfe0f5; border-left:6px solid #1d6f8e; border-radius:20px; padding:20px; margin:0 0 14px; box-shadow:0 6px 18px rgba(13,58,82,.08); }
  .dica-viva .nome { font-size:13px; font-weight:900; letter-spacing:.14em; color:#2f6fd0; }
  .dica-viva .dica-texto { font-size:17px; font-weight:700; color:#111; line-height:1.5; margin-top:9px; }
  .dica-viva .dica-base { font-size:12.5px; color:#6a6a66; line-height:1.55; margin-top:8px; }
  .detalhes { display:grid; grid-template-columns:1fr 1fr; gap:12px; margin-top:12px; }
  .tile { background:#fff; border:1px solid #e2e2dc; border-radius:18px; padding:16px; box-shadow:0 1px 2px rgba(17,17,17,.04); min-height:104px; }
  .tile .rot2 { font-size:11px; font-weight:900; letter-spacing:.13em; color:#7a8a94; }
  .tile .valor { font-size:27px; font-weight:800; letter-spacing:-.02em; margin-top:5px; }
  .tile .nota2 { font-size:12.5px; color:#6a6a66; line-height:1.5; margin-top:4px; }
  @media (min-width:900px) { .detalhes { grid-template-columns:repeat(4,1fr); } .hero-temp { font-size:96px; } }
  footer { margin-top:26px; font-size:12.5px; color:#8a8a84; line-height:1.6; text-align:center; }
  footer a { color:#111; font-weight:700; }
  a:focus-visible, button:focus-visible, input:focus-visible { outline:2px solid #111; outline-offset:3px; }
  @media (min-width:900px) {
    .wrap { max-width:1080px; padding:0 28px 56px; }
    h1 { font-size:46px; }
    .grade { grid-template-columns:1fr 1fr; gap:18px; }
    .veredito { padding:32px; } .veredito .grande { font-size:34px; }
  }
  @media (prefers-reduced-motion:reduce) { *,*::before,*::after { transition-duration:.01ms !important; animation-duration:.01ms !important; } html { scroll-behavior:auto; } }
  .agxnav{position:sticky;top:0;z-index:50;display:flex;flex-wrap:wrap;align-items:center;gap:4px 12px;padding:10px 0 8px;background:#fbfbfa;border-bottom:1px solid rgba(17,17,17,.1)}
  .agxnav .agxlogo{display:inline-flex;align-items:center;min-height:44px;font-weight:800;letter-spacing:.14em;font-size:14.5px;color:#111;text-decoration:none;white-space:nowrap}
  .agxnav .agxlogo::after{content:".";color:#bb141d}
  .agxnav .agxlang{display:inline-flex;gap:2px;background:rgba(17,17,17,.06);border-radius:14px;padding:3px;margin-left:auto}
  .agxnav .agxlang a{display:inline-flex;align-items:center;justify-content:center;min-width:46px;min-height:44px;padding:0 11px;font-size:12.5px;font-weight:600;color:#5c5c60;text-decoration:none;border-radius:11px}
  .agxnav .agxlang a[aria-current="true"]{background:#111;color:#fff}
  .agxnav .agxlinks{display:flex;gap:6px;flex:1 1 100%;order:3;overflow-x:auto;scrollbar-width:none;padding:4px 0 2px}
  .agxnav .agxlinks::-webkit-scrollbar{display:none}
  .agxnav .agxlinks a{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:0 14px;border-radius:14px;background:rgba(17,17,17,.05);color:#111;font-size:13.5px;font-weight:600;text-decoration:none;white-space:nowrap}
  .agxnav .agxlinks a.agxemp{background:transparent;color:#5c5c60;box-shadow:inset 0 0 0 1px rgba(17,17,17,.18)}
  .agxfoot{margin-top:26px;padding-top:14px;border-top:1px solid #dededa;font-size:12.5px;line-height:2;text-align:center}
  .agxfoot a{color:#6a6a66;font-weight:600;text-decoration:none;margin:0 7px;white-space:nowrap}
"""

# Molduras nativas. Mesmo dado; a escrita é de cada língua.
L = {
"pt": {
 "lang":"pt-BR","geo":"pt","titulo":"WeatherFit — o veredito de hoje · AGAINDEX",
 "desc":"O bom-dia da casa: tempo com hora, sensação térmica, cachorro, pesca e o resto do dia — dica útil lida do tempo na hora, com selo e fonte.",
 "prefixo":"../","casa":"../casa/","salas":"../casa/#salas",
 "nav":[("../casa/","Casa"),("../casa/#salas","Salas"),("../diretorio/michi-no-eki.html","Estações"),("../diretorio/banhos.html","Banhos"),("../jvgt/placar.html","Placar")],
 "emp":("../empresa/","Empresas ↗"),"navlabel":"Navegação Againdex",
 "langlinks":[("weatherfit.html","PT","pt",True),("en/weatherfit.html","EN","en",False),("ja/weatherfit.html","日本語","ja",False)],
 "foot":[("../casa/","Casa"),("../casa/#salas","Salas"),("../diretorio/michi-no-eki.html","Estações"),("../diretorio/banhos.html","Banhos"),("../jvgt/placar.html","Placar"),("../dados/amostra-50.jsonl","Amostra grátis"),("../empresa/","Para empresas"),("../empresa/terms.html","Termos"),("../empresa/privacy.html","Privacidade"),("../empresa/legal.html","Legal")],
 "brand":"AGAINDEX · TODO DIA","sub":"O tempo de hoje, com hora e veredito: sensação térmica na frente, chuva com a hora em que chega e uma dica útil para sair, pedalar, passear com o cachorro, pescar, correr e secar roupa. Dado real leva selo; sem dado, a casa diz NÃO DIZ.",
 "trocar":"Trocar","buscar_ph":"Cidade, ex.: Nagano","buscar":"Buscar","minha_pos":"📍 usar minha posição","padrao":"Gyoda, Saitama (padrão da casa)",
 "busca_nota":"O lugar escolhido fica guardado só neste aparelho. Sem escolha e sem permissão, a sala mostra Gyoda, Saitama — dito na cara, nunca escondido.",
 "prox5":"HOJE E PRÓXIMOS 5 DIAS","toque_dia":"Toque num dia para ver a página dele","rot":"VEREDITO DE HOJE","real":"REAL","naodiz":"NÃO DIZ",
 "lendo":"Lendo o céu…","buscando":"Buscando a previsão (Open-Meteo). Se não responder, a casa diz NÃO DIZ — não inventa.",
 "cartoes":[("tempo","TEMPO"),("ceu","CÉU"),("cal","CALENDÁRIO"),("temp","TEMPORADA")],
 "dica":"DICA DE AGORA","detalhes":"DETALHES","horas_label":"Hora a hora","abas_label":"Atividades","voltar":'<a href="index.html">← voltar pra casa</a> · AGAINDEX',
 "fonte_rodape":"Tempo e céu: Open-Meteo e modelo ECMWF via Open-Meteo, buscados no seu aparelho. A página busca de novo a cada 15 minutos e ao voltar pra aba.",
},
"en": {
 "lang":"en","geo":"en","titulo":"WeatherFit — today's verdict · AGAINDEX",
 "desc":"The house's good morning: rain with an hour on it, feels-like up front, dog, fishing and the rest of the day — a useful tip read from the weather right now, sealed and sourced.",
 "prefixo":"../../","casa":"./","salas":"./#salas",
 "nav":[("./","House"),("./#salas","Rooms"),("../../diretorio/en/michi-no-eki.html","Stations"),("../../diretorio/en/banhos.html","Baths"),("placar/","Scoreboard")],
 "emp":("../../empresa/","For business →"),"navlabel":"Againdex navigation",
 "langlinks":[("../weatherfit.html","PT","pt",False),("weatherfit.html","EN","en",True),("../ja/weatherfit.html","日本語","ja",False)],
 "foot":[("./","House"),("./#salas","Rooms"),("../../diretorio/en/michi-no-eki.html","Stations"),("../../diretorio/en/banhos.html","Baths"),("placar/","Scoreboard"),("../../dados/amostra-50.jsonl","Free sample"),("../../empresa/","For business"),("../../empresa/terms.html","Terms"),("../../empresa/privacy.html","Privacy"),("../../empresa/legal.html","Legal"),("weekly-lists/","Lists"),("karutaro/","Karutaro")],
 "brand":"AGAINDEX · EVERY DAY","sub":"Today's weather, with the hour and a verdict: feels-like up front, rain with the hour it arrives, and a useful tip for going out, cycling, walking the dog, fishing, running and drying laundry. Real data gets a seal; no data, the house says NOT STATED.",
 "trocar":"Change","buscar_ph":"City, e.g. Nagano","buscar":"Search","minha_pos":"📍 use my location","padrao":"Gyoda, Saitama (house default)",
 "busca_nota":"Your chosen place stays on this device only. With no choice and no permission, the room shows Gyoda, Saitama — said out loud, never hidden.",
 "prox5":"TODAY AND NEXT 5 DAYS","toque_dia":"Tap a day to see its page","rot":"TODAY'S VERDICT","real":"REAL","naodiz":"NOT STATED",
 "lendo":"Reading the sky…","buscando":"Fetching the forecast (Open-Meteo). If it doesn't answer, the house says NOT STATED — it doesn't invent.",
 "cartoes":[("tempo","WEATHER"),("ceu","SKY"),("cal","CALENDAR"),("temp","SEASON")],
 "dica":"TIP FOR RIGHT NOW","detalhes":"DETAILS","horas_label":"Hour by hour","abas_label":"Activities","voltar":'<a href="./">← back to the house</a> · AGAINDEX',
 "fonte_rodape":"Weather and sky: Open-Meteo and the ECMWF model via Open-Meteo, fetched on your device. The page refetches every 15 minutes and when you return to the tab.",
},
"ja": {
 "lang":"ja","geo":"ja","titulo":"WeatherFit — 今日の判定 · AGAINDEX",
 "desc":"家の「おはよう」：何時に雨か、体感温度、犬の散歩、釣り、そして今日の残り。いまの天気から読んだ役立つヒントに、印と出典付き。",
 "prefixo":"../../","casa":"./","salas":"./#salas",
 "nav":[("./","ホーム"),("./#salas","部屋"),("../../diretorio/ja/michi-no-eki.html","道の駅"),("../../diretorio/ja/banhos.html","お風呂"),("placar/","スコア")],
 "emp":("../../empresa/ja/","企業向け →"),"navlabel":"Againdexナビゲーション",
 "langlinks":[("../weatherfit.html","PT","pt",False),("../en/weatherfit.html","EN","en",False),("weatherfit.html","日本語","ja",True)],
 "foot":[("./","ホーム"),("./#salas","部屋"),("../../diretorio/ja/michi-no-eki.html","道の駅"),("../../diretorio/ja/banhos.html","お風呂"),("placar/","スコア"),("../../dados/amostra-50.jsonl","無料サンプル"),("../../empresa/ja/","企業向け"),("../../empresa/terms.html","規約"),("../../empresa/privacy.html","プライバシー"),("../../empresa/legal.html","法的表示"),("weekly-lists/","リスト"),("karutaro/","カルタロ")],
 "brand":"AGAINDEX · 毎日","sub":"今日の判定を1分で。雨は何時からか、体感温度、予定を立てるための今日と今後5日間（タップ可）は正面に。下には、いまの天気から読んだ役立つヒント付きタブ：外出、自転車、犬、釣り、ランニング、洗濯物を干す。実データには印、データがなければ「記載なし」。",
 "trocar":"変更","buscar_ph":"市区町村、例：長野","buscar":"検索","minha_pos":"📍 現在地を使う","padrao":"行田・埼玉（家の初期値）",
 "busca_nota":"選んだ場所はこの端末だけに保存されます。選択も許可もなければ、行田・埼玉を表示します。隠さず、正面に書きます。",
 "prox5":"今日と今後5日間","toque_dia":"日をタップするとその日のページに","rot":"今日の判定","real":"実データ","naodiz":"記載なし",
 "lendo":"空を読んでいます…","buscando":"予報を取得しています（Open-Meteo）。応答がなければ「記載なし」と言います。作り話はしません。",
 "cartoes":[("tempo","天気"),("ceu","空"),("cal","カレンダー"),("temp","季節")],
 "dica":"今のヒント","detalhes":"詳細","horas_label":"時間ごと","abas_label":"活動","voltar":'<a href="./">← 家に戻る</a> · AGAINDEX',
 "fonte_rodape":"天気と空：Open-Meteoと、Open-Meteo経由のECMWFモデル。この端末で取得。15分ごとと、タブに戻ったときに取り直します。",
},
}

# Textos do JavaScript por língua (mesmas regras, escrita nativa).
JS = {
"pt": {
 "dias":["domingo","segunda","terça","quarta","quinta","sexta","sábado"],
 "dias_longos":["domingo","segunda-feira","terça-feira","quarta-feira","quinta-feira","sexta-feira","sábado"],
 "data_topo":'{dia}, {d} de {mes} de {ano}', 
 "meses":["janeiro","fevereiro","março","abril","maio","junho","julho","agosto","setembro","outubro","novembro","dezembro"],
 "cal":'Hoje é {dia}, {d} de {mes} de {ano}','feriado':' — feriado no Japão ({nome}).','comum':'. Dia comum no calendário japonês.',
 "temporadas":["inverno fundo: onsen e neve mandam no fim de semana","fim do inverno: ameixa florescendo, frio cedendo","começo da primavera: sakura no radar","sakura e começo do ano fiscal","verde novo, Golden Week no começo do mês","tsuyu: guarda-chuva vira equipamento","verão: calor e umidade no talo","verão no auge: festival e kakigori","fim do verão: tufões no radar","outono: koyo descendo do norte","koyo e frio chegando","inverno chegando: iluminação e onsen"],
 "temp":'{mes} no Japão — {t}.',
 "abas":{"sair":"🚶 Sair","bike":"🚲 Bicicleta","cachorro":"🐕 Cachorro","pesca":"🎣 Pesca","correr":"🏃 Correr","roupa":"👕 Secar roupa"},
 "dica_titulo":"DICA DE AGORA",
 "dica_sem":'Sem previsão lida ainda — sem dado, sem dica. A casa não chuta.',
 "dica_base":'Lido às {h} · sensação {s}°C · umidade {u}% · vento {v} km/h · chuva {p}% na próxima hora · céu: {ceu}. Regra da casa sobre a previsão — muda quando o tempo muda.',
 "dica_esfria":'Esfria depois: sensação cai pra {s}°C às {h} — leva uma camada extra.',
 "dica_esquenta":'Esquenta depois: sensação sobe pra {s}°C às {h} — casaco que dá pra tirar.',
 "dica_rajada_hora":'Rajadas até {r} km/h às {h}.',
 "dica_escurece":'Escurece às {h}.',
 "dica_sol_ate":'Sol até às {h}.',
 "dica_umidade_media":'Umidade média de {um}% nas próximas 6 horas.', 
 "sem_prev":'Sem previsão lida ainda — a casa não chuta veredito.',
 "regra_casa":' Regra da casa sobre a previsão de hoje.',
 "falhou_g":'Hoje a casa diz: NÃO DIZ.','falhou_l':'A previsão não respondeu. Sem fonte, sem veredito — tente de novo daqui a pouco.',
 "falhou_t":'NÃO DIZ — fonte do tempo fora do ar agora.','falhou_c':'NÃO DIZ — sem leitura do céu agora.',
 "agora":'agora','sensacao':'sensação','max':'máxima','min':'mínima','vento_ate':'vento até',
 "chuva_agora":'chuva agora ou já já',"seco_ate":'seco até {h}',"chuva_depois":'chuva sobe pra {p}% às {h}',
 "sem_chuva":'sem chuva prevista nas próximas 12 horas',"janela_seca":'janela seca: {a}–{b}',
 "leitura":'Leitura de {dia}, {d} de {mes} de {ano}, às {h} ({idade}). Fonte: Open-Meteo.',"ha_min":'há {n} min',"agora_mesmo":'agora mesmo',
 "v_chuva":'Chuva a caminho. Guarda-chuva na mão.',"v_seco_chuva":'Seco por enquanto — chuva só mais tarde.',
 "v_calor":'Hoje esquenta. Água e sombra.',"v_frio":'Hoje gela. Casaco de verdade.',"v_bom":'Hoje o dia está a seu favor.',
 "ceu":'Sol nasce às {nasce} e se põe às {poe} (hora local).',
 "sua_pos":'Sua posição',"buscando_lugar":'buscando…',"sem_resultado":'Nenhum lugar encontrado com esse nome.',
 "umidade":'umidade',
 "v_abafado":'Hoje abafa. Calor com umidade — água e sombra.',
 "sair_chuva":'Leva guarda-chuva',"sair_neve":'Vai nevar: casaco, gorro e luva',"sair_dica_neve":'Neve no caminho: bota com sola que agarra, passo curto e luva — chão branco escorrega onde parece firme.',"dica_neve":'Neve prevista: {cm} cm nas próximas 12 horas, começando às {h}.',"detalhe_neve_agora":'Neve agora ou já já: {cm} cm previstos nas próximas 12 horas.',"detalhe_neve_depois":'Neve a partir das {h}: {cm} cm previstos nas próximas 12 horas.',"neve_pico":'❄️ {cm} cm de neve', 
 "sair_seco":'Sai sem guarda-chuva',
 "sair_dica_frio":'Casaco de verdade e gorro: a sensação manda, não o termômetro.',
 "sair_dica_casaco":'Vai de blusa e casaco fechado, heim — manga curta vai arrepender.',
 "sair_dica_manga":'Vai de manga longa ou casaco leve, heim — na sombra esfria.',
 "sair_dica_leve":'Roupa leve, sem casaco.',
 "sair_dica_calor":'Roupa leve, água na garrafa e sombra no caminho.',
 "sair_dica_abafado":'Umidade alta: o suor não seca. Roupa que respira e água.',
 "bike_forte":'Hoje não vai de bike',
 "bike_cuidado":'Cuidado: está ventando',
 "bike_vento":'Vento chato, mas vai',
 "bike_ok":'Bike tranquila',
 "bike_chuva":'Vai molhar no caminho',"bike_neve":'Neve: hoje não vai de bike',"bike_dica_neve":'Neve no asfalto derruba bike: pneu fino não agarra em neve nem gelo escondido embaixo. Hoje é a pé ou transporte.', 
 "bike_dica_rajada":'Rajada empurra de lado: segura o guidão com as duas mãos, principalmente em ponte e esquina aberta.',
 "bike_dica_chuva":'Seco até {h}; depois a chuva sobe. Volta antes ou leva capa.',
 "bike_dica_frio":'Pedalando, o vento no rosto derruba a sensação uns 3–5° (estimativa declarada): luva e casaco que corta vento.',
 "bike_dica_ok":'Vento fraco e sem chuva no caminho: dia de pedalar sem pressa.',
 "detalhe_bike":'Vento agora {v} km/h, rajadas até {r} km/h. {chuva} Sensação {s}°C, umidade {u}%.',
 "dog_titulo":'Passeio com o cachorro',
 "dog_melhor":'Melhor janela seca: {a}–{b}.',
 "dog_sem_janela":'Sem janela seca clara nas próximas horas.',
 "dog_asfalto":'Asfalto em sol direto: faixa estimada de {a}–{b}°C (regra declarada: ar {t}°C medido em estudos de rua vira ~{c}°C no asfalto sem vento; sombra é bem menos). Conferência no local: mão no chão por 7 segundos — não aguentou, não pisa.',
 "dog_frio":'Frio de verdade na sensação: passeio mais curto e pata seca na volta.',
 "dog_molhado":'Chão molhado no caminho: seca as patas na volta.',"dog_neve":'Neve no passeio: mais curto, pata seca e sem neve grudada entre os dedos na volta.', 
 "dog_ok":'Sensação {s}°C, vento {v} km/h, umidade {u}%.',
 "pesca_titulo":'Pesca de rio e lago',
 "pesca_boa":'Condição boa pra pescar',
 "pesca_vento":'Vento atrapalha a linha',
 "pesca_chuva":'Chuva no caminho da pesca',"pesca_neve":'Neve no caminho da pesca',"pesca_dica_neve":'Neve caindo: margem escorrega e a mão gela no molinete — luva seca de reserva e passo curto na beira.', 
 "pesca_dica_cai":'Pressão caindo costuma mexer com o peixe antes da frente chegar — condição, não promessa.',
 "pesca_dica_sobe":'Pressão subindo: céu limpando; peixe costuma ficar manhoso logo depois da frente.',
 "pesca_dica_estavel":'Pressão estável: condição previsível; escolhe a janela sem chuva.',
 "pesca_pressao":'Pressão {p} hPa, {tend} nas próximas 3 horas',
 "pressao_sobe":'subindo',
 "pressao_cai":'caindo',
 "pressao_estavel":'estável',
 "pesca_horas":'Próximas horas (vento/rajada · chuva)',
 "pesca_nota":'A aba julga condição, não promete peixe. Sem índice inventado.',
 "correr_cedo":'Corre cedo ou à noite',
 "correr_ok":'Dá pra correr',
 "correr_frio":'Corre agasalhado',
 "correr_chuva":'Corre entre as chuvas',"correr_neve":'Neve: corre devagar ou adia',"correr_dica_neve":'Neve no chão: passada curta, ritmo leve e nada de curva fechada — gelo escondido derruba sem avisar.', 
 "correr_dica_manga":'Sensação baixa: manga longa e luva leve; esquenta depois do primeiro quilômetro.',
 "correr_dica_agua":'Calor na sensação: água antes e depois, ritmo mais leve.',
 "correr_dica_janela":'Melhor janela seca: {a}–{b}.',
 "roupa_dentro":'Seca dentro de casa',
 "roupa_fora":'Estende fora',
 "roupa_devagar":'Fora seca devagar',
 "roupa_dica_recolher":'Estende agora e recolhe antes das {h}, quando a chuva sobe.',
 "roupa_dica_umidade":'Umidade alta o dia todo: fora, a roupa não seca — dentro, com ventilador ou ar.',
 "roupa_dica_virar":'Vento ajuda: vira a peça grossa no meio do dia pra secar por igual.',"roupa_dica_neve":'Neve prevista: varal fora não rende — seca dentro de casa, com ventilador ou ar.', 
 "detalhe_sair_chuva":'Chance de chuva de {p}% às {h}.',
 "detalhe_sair_seco":'Seco até {h}; depois a chance sobe pra {p}%.',
 "detalhe_sair_sem":'Sem chuva prevista nas próximas 12 horas.',
 "detalhe_sair":'{chuva} Sensação {s}°C, umidade {u}%.',
 "detalhe_correr":'Sensação máxima de {s}°C (termômetro {t}°C), vento até {v} km/h, umidade {u}%.',
 "detalhe_roupa":'Umidade agora {u}%, média de {um}% nas próximas 6 horas. {txt} Vento até {v} km/h. Sol bom em {n} das próximas horas.',
 "amanha":'amanhã',"hoje":'hoje',"chuva_pico":'💧 até {p}% às {h}',"chuva_baixa":'💧 até {p}%',
 "rot_dia":'VEREDITO DE {dia}',"dica_titulo_dia":"DICA DESSE DIA",
 "cal_dia":'Nesse dia é {dia}, {d} de {mes} de {ano}',
 "dica_base_dia":'Previsão pra {dia} ({data}), referência {h} · sensação {s}°C · umidade {u}% · vento {v} km/h · chuva {p}% na hora seguinte · céu: {ceu}. Regra da casa sobre a previsão daquele dia.',
 "hv_chuva":'chuva',"hv_talvez":'talvez chuva',"hv_neve":'neve',"hv_neve_forte":'neve forte', "hv_vento":'ventania',"hv_gelado":'gelado',
 "hv_frio":'frio',"hv_fresco":'fresco',"hv_ameno":'ameno',"hv_quente":'quente',
 "hv_calor":'calor',"hv_abafado":'abafado',
 "hv_sol":'ensolarado',"hv_sol_nuvens":'sol entre nuvens',"hv_nublado":'nublado',"hv_limpo":'céu limpo',"hv_e":' e ',
 "ceu_sair_sol_frio":'Gelado, mas ensolarado: no sol alivia, na sombra o casaco manda.',
 "ceu_sair_nublado":'Céu nublado: sem sol pra esquentar, veste pela sensação.',
 "ceu_bike_sol":'Sol aberto: óculos ajudam contra o brilho no caminho.',
 "ceu_bike_nublado":'Céu nublado: luz fraca, luz da bike acesa ajuda a ser visto.',
 "ceu_dog_sol_frio":'Gelado e ensolarado: passeio bom no sol, sombra continua fria.',
 "ceu_dog_nublado":'Nublado: asfalto esquenta bem menos, pata agradece.',
 "ceu_pesca_nublado":'Céu nublado: luz difusa, condição clássica de beira de rio.',
 "ceu_pesca_limpo":'Céu limpo: sol direto na água, procura sombra na margem.',
 "ceu_correr_sol":'Sol aberto: sombra no trajeto e água, mesmo se a sensação estiver boa.',
 "ceu_correr_nublado":'Nublado: sem sol batendo, corrida rende melhor.',
 "roupa_sol_horas":'Sol bom em {n} das próximas horas: varal rende.',
 "roupa_sem_sol":'Sem sol bom nas próximas horas: seca pelo vento e pela umidade, devagar.',
 "roupa_vento":'Vento até {v} km/h ajuda a tirar a umidade da peça.',
 "d_chuva":'Guarda-chuva na mão.',"d_neve":'Vai nevar: casaco e bota.', "d_talvez":'Talvez chova: leva o pequeno.',
 "d_calor":'Esquenta: água e sombra.',"d_frio":'Gela: casaco de verdade.',
 "d_vento":'Ventando: segura o chapéu.',"d_bom":'Dia a seu favor.',
 "tile_sensacao":"SENSAÇÃO","tile_umidade":"UMIDADE","tile_vento":"VENTO","tile_uv":"ÍNDICE UV","tile_pressao":"PRESSÃO","tile_nuvens":"NUVENS","tile_chuva":"CHUVA · 12 H","tile_sol":"SOL","tile_neve":"NEVE · 12 H","neve_nota":"Neve prevista nas próximas 12 horas.",
 "fonte2_diverge_neve":"⚠️ Fontes discordam: Open-Meteo diz chuva, modelo ECMWF diz neve a partir das {h} ({cm} cm em 12 h). Prepare-se pra neve sem descartar chuva.",
 "fonte2_diverge_chuva":"⚠️ Fontes discordam: Open-Meteo diz neve, modelo ECMWF diz só chuva nas próximas 12 h. Neve é possível, não certa.",
 "fonte2_fronteira":"🌨️ Chuva gelada, pode virar neve: precipitação com {t}°C a partir das {h} nas duas fontes (Open-Meteo e modelo ECMWF). Nenhuma afirma neve — dia de fronteira.",
 "uv_baixo":"Baixo. Sem pressa com protetor.","uv_moderado":"Moderado. Protetor se for ficar no sol.","uv_alto":"Alto. Protetor, chapéu e sombra.","uv_muito":"Muito alto. Evite o sol do meio-dia.",
 "vento_nota":"Rajadas até {r} km/h.","pressao_nota":"{tend} nas próximas 3 horas.","nuvens_nota":"Céu: {ceu}.","chuva_nota":"Volume previsto nas próximas 12 horas.","sol_nota":"Nasce às {nasce} · põe-se às {poe}.","umidade_nota":"Média de {um}% nas próximas 6 horas.","sensacao_nota":"Termômetro em {t}°C.",
 "prox_falhou":'NÃO DIZ — sem previsão dos próximos dias agora.',
},
"en": {
 "dias":["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"],
 "dias_longos":["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"],
 "data_topo":'{dia}, {mes} {d}, {ano}', 
 "meses":["January","February","March","April","May","June","July","August","September","October","November","December"],
 "cal":'Today is {dia}, {mes} {d}, {ano}','feriado':' — a holiday in Japan ({nome}).','comum':'. An ordinary day on the Japanese calendar.',
 "temporadas":["deep winter: onsen and snow rule the weekend","late winter: plum blossom, cold easing","early spring: sakura on the radar","sakura and the new fiscal year","fresh green, Golden Week at the month's start","tsuyu: the umbrella becomes equipment","summer: heat and humidity at full blast","high summer: festivals and kakigori","late summer: typhoons on the radar","autumn: koyo coming down from the north","koyo and cold arriving","winter arriving: illuminations and onsen"],
 "temp":'{mes} in Japan — {t}.',
 "abas":{"sair":"🚶 Go out","bike":"🚲 Bike","cachorro":"🐕 Dog","pesca":"🎣 Fishing","correr":"🏃 Run","roupa":"👕 Drying laundry"},
 "dica_titulo":"TIP FOR RIGHT NOW",
 "dica_sem":'No forecast read yet — no data, no tip. The house doesn\'t guess.',
 "dica_base":'Read at {h} · feels like {s}°C · humidity {u}% · wind {v} km/h · rain {p}% in the next hour · sky: {ceu}. House rule over the forecast — it changes when the weather changes.',
 "dica_esfria":'It cools down later: feels-like drops to {s}°C at {h} — take an extra layer.',
 "dica_esquenta":'It warms up later: feels-like rises to {s}°C at {h} — a coat you can take off.',
 "dica_rajada_hora":'Gusts up to {r} km/h at {h}.',
 "dica_escurece":'Dark at {h}.',
 "dica_sol_ate":'Sun until {h}.',
 "dica_umidade_media":'Average humidity {um}% over the next 6 hours.', 
 "sem_prev":'No forecast read yet — the house doesn\'t guess a verdict.',
 "regra_casa":' House rule over today\'s forecast.',
 "falhou_g":'Today the house says: NOT STATED.','falhou_l':'The forecast didn\'t answer. No source, no verdict — try again in a bit.',
 "falhou_t":'NOT STATED — weather source is down right now.','falhou_c':'NOT STATED — no sky reading right now.',
 "agora":'now','sensacao':'feels like','max':'high','min':'low','vento_ate':'wind up to',
 "chuva_agora":'rain now or very soon',"seco_ate":'dry until {h}',"chuva_depois":'rain rises to {p}% at {h}',
 "sem_chuva":'no rain forecast in the next 12 hours',"janela_seca":'dry window: {a}–{b}',
 "leitura":'Reading from {dia}, {mes} {d}, {ano}, at {h} ({idade}). Source: Open-Meteo.',"ha_min":'{n} min ago',"agora_mesmo":'just now',
 "v_chuva":'Rain on the way. Umbrella in hand.',"v_seco_chuva":'Dry for now — rain only later.',
 "v_calor":'Hot today. Water and shade.',"v_frio":'Freezing today. A real coat.',"v_bom":'Today is on your side.',
 "ceu":'Sunrise {nasce}, sunset {poe} (local time).',
 "sua_pos":'Your location',"buscando_lugar":'searching…',"sem_resultado":'No place found with that name.',
 "umidade":'humidity',
 "v_abafado":'Muggy today. Heat plus humidity — water and shade.',
 "sair_chuva":'Take an umbrella',"sair_neve":'Snow coming: coat, hat and gloves',"sair_dica_neve":'Snow on the way: boots with grip, short steps and gloves — white ground slips where it looks solid.',"dica_neve":'Snow forecast: {cm} cm over the next 12 hours, starting at {h}.',"detalhe_neve_agora":'Snow now or very soon: {cm} cm forecast over the next 12 hours.',"detalhe_neve_depois":'Snow from {h}: {cm} cm forecast over the next 12 hours.',"neve_pico":'❄️ {cm} cm of snow', 
 "sair_seco":'Go without an umbrella',
 "sair_dica_frio":'A real coat and a hat: feels-like is in charge, not the thermometer.',
 "sair_dica_casaco":'A closed coat does it; short sleeves will regret it.',
 "sair_dica_manga":'Long sleeves or a light jacket — shade gets chilly.',
 "sair_dica_leve":'Light clothes, no coat.',
 "sair_dica_calor":'Light clothes, water in the bottle, shade on the way.',
 "sair_dica_abafado":"High humidity: sweat doesn't dry. Breathable clothes and water.",
 "bike_forte":'Skip the bike today',
 "bike_cuidado":"Careful: it's windy",
 "bike_vento":'Annoying wind, but doable',
 "bike_ok":'Easy ride',
 "bike_chuva":"You'll get wet on the way","bike_neve":'Snow: skip the bike today',"bike_dica_neve":"Snow on asphalt drops bikes: thin tyres grip neither snow nor the ice hidden under it. Walk or take transit today.", 
 "bike_dica_rajada":'Gusts push you sideways: both hands on the bars, especially on bridges and open corners.',
 "bike_dica_chuva":'Dry until {h}; rain rises after that. Head back before, or take a rain layer.',
 "bike_dica_frio":'Riding, wind on your face drops feels-like by about 3–5° (declared estimate): gloves and a windproof layer.',
 "bike_dica_ok":'Light wind and no rain on the way: an easy day to ride.',
 "detalhe_bike":'Wind now {v} km/h, gusts up to {r} km/h. {chuva} Feels like {s}°C, humidity {u}%.',
 "dog_titulo":'Walking the dog',
 "dog_melhor":'Best dry window: {a}–{b}.',
 "dog_sem_janela":'No clear dry window in the next hours.',
 "dog_asfalto":"Asphalt in direct sun: estimated range {a}–{b}°C (declared rule: air at {t}°C measured in street studies becomes ~{c}°C on asphalt with no wind; shade is far less). Check on the spot: hand on the ground for 7 seconds — can't hold it, paws don't go.",
 "dog_frio":'Properly cold by feels-like: shorter walk, dry paws when back.',
 "dog_molhado":'Wet ground on the way: dry the paws when back.',"dog_neve":'Snow on the walk: keep it shorter, dry paws and clear snow from between the toes when back.', 
 "dog_ok":'Feels like {s}°C, wind {v} km/h, humidity {u}%.',
 "pesca_titulo":'River and lake fishing',
 "pesca_boa":'Good conditions to fish',
 "pesca_vento":'Wind fights the line',
 "pesca_chuva":'Rain on the way to fishing',"pesca_neve":'Snow on the way to fishing',"pesca_dica_neve":'Falling snow: the bank slips and hands freeze on the reel — spare dry gloves and short steps at the edge.', 
 "pesca_dica_cai":'Falling pressure often stirs fish before the front arrives — a condition, not a promise.',
 "pesca_dica_sobe":'Rising pressure: sky clearing; fish often turn picky right after a front.',
 "pesca_dica_estavel":'Steady pressure: predictable conditions; pick the dry window.',
 "pesca_pressao":'Pressure {p} hPa, {tend} over the next 3 hours',
 "pressao_sobe":'rising',
 "pressao_cai":'falling',
 "pressao_estavel":'steady',
 "pesca_horas":'Next hours (wind/gust · rain)',
 "pesca_nota":"This tab judges conditions, it doesn't promise fish. No invented index.",
 "correr_cedo":'Run early or at night',
 "correr_ok":'Good to run',
 "correr_frio":'Run layered up',
 "correr_chuva":'Run between showers',"correr_neve":'Snow: run easy or skip it',"correr_dica_neve":'Snow on the ground: short strides, easy pace, no tight corners — hidden ice drops you without warning.', 
 "correr_dica_manga":'Low feels-like: long sleeves and light gloves; you warm up after the first kilometre.',
 "correr_dica_agua":'Hot by feels-like: water before and after, easier pace.',
 "correr_dica_janela":'Best dry window: {a}–{b}.',
 "roupa_dentro":'Dry indoors',
 "roupa_fora":'Hang it outside',
 "roupa_devagar":'Outside dries slowly',
 "roupa_dica_recolher":'Hang it now and bring it in before {h}, when the rain rises.',
 "roupa_dica_umidade":"High humidity all day: outside, laundry won't dry — indoors, with a fan or AC.",
 "roupa_dica_virar":'Wind helps: turn thick pieces midday so they dry evenly.',"roupa_dica_neve":'Snow forecast: the outside line will not pay off — dry indoors, with a fan or AC.', 
 "detalhe_sair_chuva":'Rain chance {p}% at {h}.',
 "detalhe_sair_seco":'Dry until {h}; then the chance rises to {p}%.',
 "detalhe_sair_sem":'No rain forecast in the next 12 hours.',
 "detalhe_sair":'{chuva} Feels like {s}°C, humidity {u}%.',
 "detalhe_correr":'Feels-like high of {s}°C (thermometer {t}°C), wind up to {v} km/h, humidity {u}%.',
 "detalhe_roupa":'Humidity now {u}%, averaging {um}% over the next 6 hours. {txt} Wind up to {v} km/h. Good sun in {n} of the next hours.',
 "amanha":'tomorrow',"hoje":'today',"chuva_pico":'💧 up to {p}% at {h}',"chuva_baixa":'💧 up to {p}%',
 "rot_dia":'VERDICT FOR {dia}',"dica_titulo_dia":"TIP FOR THAT DAY",
 "cal_dia":'That day is {dia}, {mes} {d}, {ano}',
 "dica_base_dia":'Forecast for {dia} ({data}), reference {h} · feels like {s}°C · humidity {u}% · wind {v} km/h · rain {p}% in the next hour · sky: {ceu}. House rule over that day\'s forecast.',
 "hv_chuva":'rain',"hv_talvez":'maybe rain',"hv_neve":'snow',"hv_neve_forte":'heavy snow', "hv_vento":'howling wind',"hv_gelado":'freezing',
 "hv_frio":'cold',"hv_fresco":'cool',"hv_ameno":'mild',"hv_quente":'warm',
 "hv_calor":'hot',"hv_abafado":'muggy',
 "hv_sol":'sunny',"hv_sol_nuvens":'sun between clouds',"hv_nublado":'cloudy',"hv_limpo":'clear sky',"hv_e":' and ',
 "ceu_sair_sol_frio":'Freezing but sunny: sun helps, shade still wants the coat.',
 "ceu_sair_nublado":'Cloudy sky: no sun to warm you, dress by feels-like.',
 "ceu_bike_sol":'Open sun: sunglasses help against glare on the way.',
 "ceu_bike_nublado":'Cloudy sky: weak light, a bike light helps you be seen.',
 "ceu_dog_sol_frio":'Freezing and sunny: a good walk in the sun, shade stays cold.',
 "ceu_dog_nublado":'Cloudy: asphalt heats far less, paws are grateful.',
 "ceu_pesca_nublado":'Cloudy sky: diffuse light, classic riverbank conditions.',
 "ceu_pesca_limpo":'Clear sky: direct sun on the water, look for shade on the bank.',
 "ceu_correr_sol":'Open sun: shade on the route and water, even if feels-like is fine.',
 "ceu_correr_nublado":'Cloudy: no sun beating down, the run goes better.',
 "roupa_sol_horas":'Good sun in {n} of the next hours: the line pays off.',
 "roupa_sem_sol":'No good sun in the next hours: it dries by wind and humidity, slowly.',
 "roupa_vento":'Wind up to {v} km/h helps pull moisture out of the fabric.',
 "d_chuva":'Umbrella in hand.',"d_neve":'Snow coming: coat and boots.', "d_talvez":'Might rain: take the small one.',
 "d_calor":'Hot: water and shade.',"d_frio":'Freezing: a real coat.',
 "d_vento":'Windy: hold your hat.',"d_bom":'Day on your side.',
 "tile_sensacao":"FEELS LIKE","tile_umidade":"HUMIDITY","tile_vento":"WIND","tile_uv":"UV INDEX","tile_pressao":"PRESSURE","tile_nuvens":"CLOUD COVER","tile_chuva":"RAIN · 12 H","tile_sol":"SUN","tile_neve":"SNOW · 12 H","neve_nota":"Snow forecast over the next 12 hours.",
 "fonte2_diverge_neve":"⚠️ Sources disagree: Open-Meteo says rain, the ECMWF model says snow from {h} ({cm} cm in 12 h). Be ready for snow without ruling out rain.",
 "fonte2_diverge_chuva":"⚠️ Sources disagree: Open-Meteo says snow, the ECMWF model says rain only over the next 12 h. Snow is possible, not certain.",
 "fonte2_fronteira":"🌨️ Icy rain that may turn to snow: precipitation at {t}°C from {h} in both sources (Open-Meteo and the ECMWF model). Neither states snow — a borderline day.",
 "uv_baixo":"Low. No rush for sunscreen.","uv_moderado":"Moderate. Sunscreen if you stay in the sun.","uv_alto":"High. Sunscreen, hat and shade.","uv_muito":"Very high. Avoid the midday sun.",
 "vento_nota":"Gusts up to {r} km/h.","pressao_nota":"{tend} over the next 3 hours.","nuvens_nota":"Sky: {ceu}.","chuva_nota":"Expected volume over the next 12 hours.","sol_nota":"Sunrise {nasce} · sunset {poe}.","umidade_nota":"Averaging {um}% over the next 6 hours.","sensacao_nota":"Thermometer at {t}°C.",
 "prox_falhou":'NOT STATED — no forecast for the coming days right now.',
},
"ja": {
 "dias":["日曜日","月曜日","火曜日","水曜日","木曜日","金曜日","土曜日"],
 "dias_longos":["日","月","火","水","木","金","土"],
 "data_topo":'{ano}年{mes}{d}日（{dia}）', 
 "meses":["1月","2月","3月","4月","5月","6月","7月","8月","9月","10月","11月","12月"],
 "cal":'今日は{ano}年{mes}{d}日、{dia}','feriado':' — 日本の祝日（{nome}）。','comum':'。日本の暦では普通の日です。',
 "temporadas":["冬本番：週末は温泉と雪が主役","冬の終わり：梅が咲き、寒さが緩む","春の始まり：桜が視野に","桜と新年度","新緑、月初めはゴールデンウィーク","梅雨：傘が装備になる","夏：暑さと湿気が全開","夏本番：祭りとかき氷","夏の終わり：台風が視野に","秋：紅葉が北から降りてくる","紅葉と寒さの到来","冬の到来：イルミネーションと温泉"],
 "temp":'日本の{mes} — {t}。',
 "abas":{"sair":"🚶 外出","bike":"🚲 自転車","cachorro":"🐕 犬","pesca":"🎣 釣り","correr":"🏃 ランニング","roupa":"👕 洗濯物を干す"},
 "dica_titulo":"今のヒント",
 "dica_sem":'予報をまだ読んでいません。データがなければヒントもありません。当てずっぽうは言いません。',
 "dica_base":'{h}の読み取り・体感{s}°C・湿度{u}%・風{v}km/h・次の1時間の雨{p}%・空：{ceu}。予報に対する家のルールで、天気が変われば変わります。',
 "dica_esfria":'あとで冷えます。{h}には体感{s}°Cまで下がります。一枚余分に持って。',
 "dica_esquenta":'あとで暖かくなります。{h}には体感{s}°Cまで上がります。脱げる上着を。',
 "dica_rajada_hora":'{h}に突風{r}km/hまで。',
 "dica_escurece":'{h}に暗くなります。',
 "dica_sol_ate":'日差しは{h}まで。',
 "dica_umidade_media":'今後6時間の平均湿度は{um}%です。', 
 "sem_prev":'まだ予報を読んでいません。この家は判定を当てずっぽうで出しません。',
 "regra_casa":' 今日の予報に対する家のルールです。',
 "falhou_g":'今日、この家は「記載なし」と言います。','falhou_l':'予報が応答しませんでした。出典がなければ判定もありません。少し待って再試行してください。',
 "falhou_t":'記載なし — 天気の出典がいま止まっています。','falhou_c':'記載なし — いま空の読み取りがありません。',
 "agora":'いま','sensacao':'体感','max':'最高','min':'最低','vento_ate':'風は最大',
 "chuva_agora":'雨はいま、またはすぐ',"seco_ate":'{h}まで乾いています',"chuva_depois":'雨は{h}に{p}%まで上がります',
 "sem_chuva":'今後12時間、雨の予報なし',"janela_seca":'乾いた時間帯：{a}–{b}',
 "leitura":'{ano}年{mes}{d}日（{dia}）{h}の読み取り（{idade}）。出典：Open-Meteo。',"ha_min":'{n}分前',"agora_mesmo":'たったいま',
 "v_chuva":'雨が近づいています。傘を手に。',"v_seco_chuva":'いまは乾いています。雨は後から。',
 "v_calor":'今日は暑くなります。水と日陰を。',"v_frio":'今日は凍えます。本物のコートを。',"v_bom":'今日は味方です。',
 "ceu":'日の出 {nasce}、日の入り {poe}（現地時刻）。',
 "sua_pos":'現在地',"buscando_lugar":'検索中…',"sem_resultado":'その名前の場所が見つかりませんでした。',
 "umidade":'湿度',
 "v_abafado":'今日は蒸し暑い。暑さと湿気。水と日陰を。',
 "sair_chuva":'傘を持って',"sair_neve":'雪が降ります：コート、帽子、手袋を',"sair_dica_neve":'道に雪：滑りにくい靴底のブーツ、小さな歩幅、手袋を。白い地面は、しっかり見えるところで滑ります。',"dica_neve":'雪の予報：今後12時間で{cm}cm、{h}から降り始めます。',"detalhe_neve_agora":'雪はいま、またはすぐ：今後12時間で{cm}cmの予報です。',"detalhe_neve_depois":'雪は{h}から：今後12時間で{cm}cmの予報です。',"neve_pico":'❄️ 雪{cm}cm', 
 "sair_seco":'傘なしで大丈夫',
 "sair_dica_frio":'本物のコートと帽子を。決めるのは気温ではなく体感です。',
 "sair_dica_casaco":'コートを閉めれば十分。半袖は後悔します。',
 "sair_dica_manga":'長袖か薄い上着を。日陰は冷えます。',
 "sair_dica_leve":'軽い服装で、コートなし。',
 "sair_dica_calor":'軽い服装、水筒の水、途中の日陰を。',
 "sair_dica_abafado":'湿度が高い：汗が乾きません。通気のいい服と水を。',
 "bike_forte":'今日は自転車をやめて',
 "bike_cuidado":'注意：風が強い',
 "bike_vento":'風はうるさいが、行けます',
 "bike_ok":'自転車日和',
 "bike_chuva":'途中で濡れます',"bike_neve":'雪：今日は自転車をやめて',"bike_dica_neve":'アスファルトの雪は自転車を倒します。細いタイヤは雪にも、その下に隠れた氷にも効きません。今日は徒歩か公共交通で。', 
 "bike_dica_rajada":'突風は横から押します。両手でハンドルを、特に橋と開けた角で。',
 "bike_dica_chuva":'{h}まで乾いています。その後雨が上がります。それ前に戻るか、雨具を。',
 "bike_dica_frio":'走ると、顔の風で体感は3–5°ほど下がります（宣言した推定）。手袋と防風の上着を。',
 "bike_dica_ok":'風は弱く、途中に雨なし。のんびり走れる日です。',
 "detalhe_bike":'いまの風{v} km/h、突風は最大{r} km/h。{chuva} 体感{s}°C、湿度{u}%。',
 "dog_titulo":'犬の散歩',
 "dog_melhor":'一番いい乾いた時間帯：{a}–{b}。',
 "dog_sem_janela":'今後数時間、はっきりした乾いた時間帯なし。',
 "dog_asfalto":'直射日光のアスファルト：推定{a}–{b}°C（宣言したルール：気温{t}°Cは、風のないアスファルトで約{c}°Cになるという街路の測定。日陰ははるかに低い）。現地で確認：地面に手を7秒。耐えられなければ、肉球もだめ。',
 "dog_frio":'体感は本物の寒さ：散歩は短めに、帰ったら足を乾かして。',
 "dog_molhado":'道は濡れています：帰ったら足を乾かして。',"dog_neve":'雪の散歩：短めに、帰ったら足を乾かし、指の間の雪も取って。', 
 "dog_ok":'体感{s}°C、風{v} km/h、湿度{u}%。',
 "pesca_titulo":'川と湖の釣り',
 "pesca_boa":'釣りにいい条件',
 "pesca_vento":'風が糸を邪魔します',
 "pesca_chuva":'釣りの途中に雨',"pesca_neve":'釣りの途中に雪',"pesca_dica_neve":'雪が降っています：岸は滑り、リールで手が凍えます。予備の乾いた手袋と、岸辺では小さな歩幅を。', 
 "pesca_dica_cai":'気圧が下がると、前線の前に魚が動くことがあります。条件であって、約束ではありません。',
 "pesca_dica_sobe":'気圧上昇：空は晴れてきます。前線の直後は魚が渋くなることが多い。',
 "pesca_dica_estavel":'気圧は安定：読みやすい条件。乾いた時間帯を選んで。',
 "pesca_pressao":'気圧{p} hPa、今後3時間で{tend}',
 "pressao_sobe":'上昇',
 "pressao_cai":'下降',
 "pressao_estavel":'安定',
 "pesca_horas":'今後数時間（風/突風 · 雨）',
 "pesca_nota":'このタブは条件を判定します。魚は約束しません。作った指数もありません。',
 "correr_cedo":'早朝か夜に走って',
 "correr_ok":'走れます',
 "correr_frio":'着込んで走って',
 "correr_chuva":'雨の合間に走って',"correr_neve":'雪：ゆっくり走るか、見送って',"correr_dica_neve":'地面に雪：歩幅は短く、ペースは軽く、きついカーブはなし。隠れた氷は予告なく倒します。', 
 "correr_dica_manga":'体感が低い：長袖と薄い手袋を。最初の1キロで温まります。',
 "correr_dica_agua":'体感は暑い：前後に水を、ペースは軽めに。',
 "correr_dica_janela":'一番いい乾いた時間帯：{a}–{b}。',
 "roupa_dentro":'室内干しで',
 "roupa_fora":'外に干して',
 "roupa_devagar":'外ではゆっくり乾きます',
 "roupa_dica_recolher":'いま干して、雨が上がる{h}前に取り込んで。',
 "roupa_dica_umidade":'一日中湿度が高い：外では乾きません。室内で、扇風機かエアコンを。',
 "roupa_dica_virar":'風が味方：厚いものは昼に裏返して、均一に乾かして。',"roupa_dica_neve":'雪の予報：外の物干しは働きません。室内で、扇風機かエアコンを。', 
 "detalhe_sair_chuva":'{h}の雨の確率は{p}%。',
 "detalhe_sair_seco":'{h}まで乾いています。その後、確率は{p}%まで上がります。',
 "detalhe_sair_sem":'今後12時間、雨の予報なし。',
 "detalhe_sair":'{chuva} 体感{s}°C、湿度{u}%。',
 "detalhe_correr":'体感の最高{s}°C（気温{t}°C）、風は最大{v} km/h、湿度{u}%。',
 "detalhe_roupa":'いまの湿度{u}%、今後6時間の平均{um}%。{txt} 風は最大{v} km/h。今後{n}時間はいい日差し。',
 "amanha":'明日',"hoje":'今日',"chuva_pico":'💧 {h}に最大{p}%',"chuva_baixa":'💧 最大{p}%',
 "rot_dia":'{dia}の判定',"dica_titulo_dia":"その日のヒント",
 "cal_dia":'その日は{ano}年{mes}{d}日、{dia}',
 "dica_base_dia":'{dia}（{data}）の予報、基準{h}・体感{s}°C・湿度{u}%・風{v}km/h・次の1時間の雨{p}%・空：{ceu}。その日の予報に対する家のルールです。',
 "hv_chuva":'雨',"hv_talvez":'雨かも',"hv_neve":'雪',"hv_neve_forte":'大雪', "hv_vento":'強風',"hv_gelado":'凍える',
 "hv_frio":'寒い',"hv_fresco":'涼しい',"hv_ameno":'穏やか',"hv_quente":'暖かい',
 "hv_calor":'暑い',"hv_abafado":'蒸し暑い',
 "hv_sol":'晴れ',"hv_sol_nuvens":'晴れ時々曇り',"hv_nublado":'曇り',"hv_limpo":'快晴',"hv_e":'・',
 "ceu_sair_sol_frio":'凍えるけど晴れ：日なたは楽、日陰はコートが主役。',
 "ceu_sair_nublado":'曇り空：温める日差しなし、体感で着て。',
 "ceu_bike_sol":'晴天：まぶしさにはサングラスが役立ちます。',
 "ceu_bike_nublado":'曇り空：光が弱い、自転車のライトで見てもらって。',
 "ceu_dog_sol_frio":'凍える晴れ：日なたの散歩は快適、日陰は寒いまま。',
 "ceu_dog_nublado":'曇り：アスファルトはあまり熱くならず、肉球に優しい。',
 "ceu_pesca_nublado":'曇り空：拡散した光、川辺の定番の条件。',
 "ceu_pesca_limpo":'快晴：水面に直射日光、岸の日陰を探して。',
 "ceu_correr_sol":'晴天：コースの日陰と水を。体感が良くても。',
 "ceu_correr_nublado":'曇り：日差しが当たらず、走りが楽になります。',
 "roupa_sol_horas":'今後{n}時間はいい日差し：物干しが働きます。',
 "roupa_sem_sol":'今後いい日差しなし：風と湿度で、ゆっくり乾きます。',
 "roupa_vento":'最大{v} km/hの風が、生地の湿気を抜くのを助けます。',
 "d_chuva":'傘を手に。',"d_neve":'雪が降ります：コートとブーツを。', "d_talvez":'降るかも：小さい傘を。',
 "d_calor":'暑い：水と日陰を。',"d_frio":'凍える：本物のコートを。',
 "d_vento":'風が強い：帽子を押さえて。',"d_bom":'味方の日です。',
 "tile_sensacao":"体感温度","tile_umidade":"湿度","tile_vento":"風","tile_uv":"UV指数","tile_pressao":"気圧","tile_nuvens":"雲量","tile_chuva":"雨・12時間","tile_sol":"日差し","tile_neve":"雪・12時間","neve_nota":"今後12時間の降雪予報。",
 "fonte2_diverge_neve":"⚠️ 情報源が割れています：Open-Meteoは雨、ECMWFモデルは{h}から雪（12時間で{cm}cm）。雨の可能性も残して、雪の準備を。",
 "fonte2_diverge_chuva":"⚠️ 情報源が割れています：Open-Meteoは雪、ECMWFモデルは今後12時間は雨だけ。雪は可能性で、確実ではありません。",
 "fonte2_fronteira":"🌨️ 冷たい雨、雪に変わるかも：{h}から{t}°Cで降水、両方の情報源（Open-MeteoとECMWFモデル）とも。どちらも雪とは言っていません。境目の日です。",
 "uv_baixo":"弱い。日焼け止めは急がなくて大丈夫。","uv_moderado":"中程度。日なたにいるなら日焼け止めを。","uv_alto":"強い。日焼け止め、帽子、日陰を。","uv_muito":"非常に強い。真昼の日差しを避けて。",
 "vento_nota":"突風は最大{r} km/h。","pressao_nota":"今後3時間で{tend}。","nuvens_nota":"空：{ceu}。","chuva_nota":"今後12時間の予想雨量。","sol_nota":"日の出{nasce}・日の入り{poe}。","umidade_nota":"今後6時間の平均{um}%。","sensacao_nota":"気温は{t}°C。",
 "prox_falhou":'記載なし — 今後数日の予報がいまありません。',
},
}

PAGINA = Template(r"""<!DOCTYPE html>
<html lang="$lang">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="agx-build" content="2026-12-20-weatherfit-fonte2">
<link rel="manifest" href="${prefixo}pwa/weatherfit-${geo}.webmanifest?v=$versao_icone"><meta name="theme-color" content="#1d6f8e"><link rel="apple-touch-icon" href="${prefixo}icons/salas/weatherfit-apple-$versao_icone.png"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="WeatherFit"><script>if('serviceWorker' in navigator)navigator.serviceWorker.register('${prefixo}sw.js').catch(function(){});</script>
<title>$titulo</title>
$seo
<style>$css</style>
</head>
<body>
<div style="max-width:1120px;margin:0 auto;padding:0 14px"><nav class="agxnav" aria-label="$navlabel"><a class="agxlogo" href="$casa">AGAINDEX</a><span class="agxlinks">$navlinks</span><span class="agxlang">$langlinks</span></nav></div>
<div class="wrap">
  <header>
    <div class="brand">$brand</div>
    <h1>WeatherFit</h1>
    <div class="sub">$sub</div>
    <div class="data-hoje" id="data-hoje"></div>
    <div class="lugar"><span class="onde" id="onde">📍 $padrao</span><button type="button" id="btn-trocar">$trocar</button></div>
    <div class="busca" id="busca">
      <div class="linha-busca"><input id="busca-input" type="search" placeholder="$buscar_ph" aria-label="$buscar_ph"><button type="button" id="btn-buscar">$buscar</button><button type="button" id="btn-posicao">$minha_pos</button></div>
      <div class="resultados" id="busca-resultados"></div>
      <div class="nota">$busca_nota</div>
    </div>
  </header>
  <section class="veredito" aria-live="polite">
    <div class="rot"><span id="v-rot">$rot</span> <span class="selo real">$real</span></div>
    <div class="hero-top"><div class="hero-temp" id="v-temp">—°</div><div class="hero-cond"><div class="cond" id="v-cond">$lendo</div><div class="hl" id="v-hl"></div></div></div>
    <div class="hero-chips" id="v-chips"></div>
    <div class="grande" id="v-grande">$lendo</div>
    <div class="linha" id="v-linha">$buscando</div>
    <div class="linha" id="v-chuva"></div>
    <div class="linha" id="v-fonte2" aria-live="polite"></div>
    <div class="linha" id="v-idade"></div>
  </section>
  <div class="secao">$horas_label</div><div class="horas" id="horas" aria-label="$horas_label"></div>
  <section class="prox" aria-label="$prox5"><span class="prox-titulo">$prox5</span><span class="selo real">$real</span><span class="toque">$toque_dia</span><div class="dias" id="dias"></div></section>
  <div class="secao">$abas_label</div><nav class="abas" id="abas" aria-label="$abas_label"></nav>
  <div class="dica-viva" id="dica-viva" aria-live="polite"></div>
  <div class="cartao" id="atividade" style="margin-bottom:16px"></div>
  <div class="secao">$detalhes <span class="selo real">$real</span></div>
  <div class="detalhes" id="detalhes"></div>
  <div class="grade" style="margin-top:14px">$cartoes</div>
  <footer>$fonte_rodape<br>$voltar</footer>
</div>
<script>
var T = $js_textos;
var GEO_LANG = "$geo";
(function () {
  function fmt(s, o){ return s.replace(/\{(\w+)\}/g, function(_, k){ return o[k]; }); }
  function cap(s){ s = String(s || ""); return s ? s.charAt(0).toUpperCase() + s.slice(1) : s; }
  var CODIGOS_NEVE = [71, 73, 75, 77, 85, 86];  // WMO: neve, grãos de neve, pancadas de neve
  function ehNeve(codigo, neveCm){ return CODIGOS_NEVE.indexOf(codigo) >= 0 || (neveCm || 0) > 0; }
  function neveForte(codigo, neveCm){ return codigo === 75 || codigo === 86 || (neveCm || 0) >= 1; }
  function iconeCeu(chuva, nuvem, diaSol, codigo, neveCm){
    if (ehNeve(codigo, neveCm)) return "❄️";  // floco grande sozinho, sem nuvem: não confunde com nublado/chuva
    if (chuva >= 50) return "🌧️";
    if (chuva >= 30) return "🌦️";
    if (!diaSol) return (nuvem != null && nuvem <= 25) ? "🌙" : "☁️";
    if (nuvem == null) return "🌤️";
    return nuvem <= 25 ? "☀️" : nuvem <= 65 ? "🌤️" : "☁️";
  }
  function el(id){ return document.getElementById(id); }
  var hoje = new Date();
  var FERIADOS = {"2026-01-01":"元日","2026-01-12":"成人の日","2026-02-11":"建国記念の日","2026-02-23":"天皇誕生日","2026-03-20":"春分の日","2026-04-29":"昭和の日","2026-05-03":"憲法記念日","2026-05-04":"みどりの日","2026-05-05":"こどもの日","2026-05-06":"振替休日","2026-07-20":"海の日","2026-08-11":"山の日","2026-09-21":"敬老の日","2026-09-22":"国民の休日","2026-09-23":"秋分の日","2026-10-12":"スポーツの日","2026-11-03":"文化の日","2026-11-23":"勤労感謝の日","2026-12-31":"大晦日","2027-01-01":"元日"};
  function mostraData(dt, ehHoje){
    var chave = dt.getFullYear() + "-" + String(dt.getMonth()+1).padStart(2,"0") + "-" + String(dt.getDate()).padStart(2,"0");
    el("data-hoje").textContent = fmt(T.data_topo, {dia:T.dias_longos[dt.getDay()], d:dt.getDate(), mes:T.meses[dt.getMonth()], ano:dt.getFullYear()});
    el("c-cal").textContent = fmt(ehHoje ? T.cal : T.cal_dia, {dia:T.dias[dt.getDay()], d:dt.getDate(), mes:T.meses[dt.getMonth()], ano:dt.getFullYear()}) +
      (FERIADOS[chave] ? fmt(T.feriado, {nome:FERIADOS[chave]}) : T.comum);
    el("c-temp").textContent = fmt(T.temp, {mes:T.meses[dt.getMonth()], t:T.temporadas[dt.getMonth()]});
  }
  mostraData(hoje, true);

  var PADRAO = { lat:36.139, lon:139.455, nome:"$padrao" };
  var lugar = PADRAO, tempo = null, abaAtual = "sair", lidoEm = null, dadosBrutos = null, dadosFonte2 = null, diaSel = 0;
  try {
    var salvo = JSON.parse(localStorage.getItem("agx-wf-lugar") || "null");
    if (salvo && salvo.lat && salvo.nome) lugar = salvo;
  } catch (e) {}
  function mostraLugar(){ el("onde").textContent = "📍 " + lugar.nome; }
  mostraLugar();
  el("btn-trocar").onclick = function(){ el("busca").classList.toggle("aberta"); el("busca-input").focus(); };
  function escolhe(lat, lon, nome, guardar){
    lugar = { lat:lat, lon:lon, nome:nome };
    if (guardar) { try { localStorage.setItem("agx-wf-lugar", JSON.stringify(lugar)); } catch (e) {} }
    mostraLugar(); el("busca").classList.remove("aberta"); busca();
  }
  el("btn-posicao").onclick = function(){ pedePosicao(true); };
  function pedePosicao(manual){
    if (!navigator.geolocation) { if (!manual) busca(); return; }
    navigator.geolocation.getCurrentPosition(function(p){
      var lat = +p.coords.latitude.toFixed(3), lon = +p.coords.longitude.toFixed(3);
      fetch("https://api.bigdatacloud.net/data/reverse-geocode-client?latitude=" + lat + "&longitude=" + lon + "&localityLanguage=" + GEO_LANG)
        .then(function(r){ return r.json(); })
        .then(function(d){
          var nome = [d.city || d.locality, d.principalSubdivision].filter(Boolean).join(", ") || T.sua_pos;
          escolhe(lat, lon, nome, manual);
        })
        .catch(function(){ escolhe(lat, lon, T.sua_pos, manual); });
    }, function(){ if (manual) { lugar = PADRAO; mostraLugar(); } busca(); }, { timeout:5000 });
  }
  el("btn-buscar").onclick = function(){
    var q = el("busca-input").value.trim(); if (!q) return;
    var caixa = el("busca-resultados"); caixa.textContent = T.buscando_lugar;
    fetch("https://geocoding-api.open-meteo.com/v1/search?name=" + encodeURIComponent(q) + "&count=5&language=" + GEO_LANG + "&format=json")
      .then(function(r){ return r.json(); })
      .then(function(d){
        caixa.innerHTML = "";
        var res = (d && d.results) || [];
        if (!res.length) { caixa.textContent = T.sem_resultado; return; }
        res.forEach(function(r){
          var b = document.createElement("button"); b.type = "button";
          b.textContent = "📍 " + [r.name, r.admin1, r.country].filter(Boolean).join(", ");
          b.onclick = function(){ escolhe(r.latitude, r.longitude, [r.name, r.admin1].filter(Boolean).join(", "), true); };
          caixa.appendChild(b);
        });
      })
      .catch(function(){ caixa.textContent = T.sem_resultado; });
  };
  el("busca-input").addEventListener("keydown", function(e){ if (e.key === "Enter") el("btn-buscar").click(); });

  var ORDEM = ["sair","bike","cachorro","pesca","correr","roupa"];
  var nav = el("abas");
  ORDEM.forEach(function(id){
    var b = document.createElement("button");
    b.className = "aba" + (id === abaAtual ? " on" : "");
    b.textContent = T.abas[id]; b.dataset.aba = id;
    b.onclick = function(){ abaAtual = id;
      nav.querySelectorAll(".aba").forEach(function(x){ x.classList.remove("on"); });
      b.classList.add("on"); mostraAtividade(); };
    nav.appendChild(b);
  });
  function hh(iso){ return iso.slice(11,16); }
  function janelaSeca(horas){
    var melhor = null, ini = null;
    for (var i = 0; i <= horas.length; i++) {
      var seca = i < horas.length && horas[i].chuva < 30 && !horas[i].neve;
      if (seca && ini === null) ini = i;
      if (!seca && ini !== null) {
        if (!melhor || (i - ini) > (melhor[1] - melhor[0])) melhor = [ini, i];
        ini = null;
      }
    }
    if (!melhor) return null;
    var fim = melhor[1] < horas.length ? hh(horas[melhor[1]].hora) : hh(horas[horas.length-1].hora);
    return [hh(horas[melhor[0]].hora), fim];
  }
  function textoChuva(w){
    if (w.neveLogo) return fmt(T.detalhe_neve_agora, {cm:w.neveCm});
    if (w.neveDepois) return fmt(T.detalhe_neve_depois, {h:hh(w.neveDepois.hora), cm:w.neveCm});
    if (w.chuvaLogo) return fmt(T.detalhe_sair_chuva, {p:w.chuvaLogo.p, h:hh(w.chuvaLogo.hora)});
    if (w.chuvaDepois) return fmt(T.detalhe_sair_seco, {h:hh(w.chuvaDepois.hora), p:w.chuvaDepois.p});
    return T.detalhe_sair_sem;
  }
  function clausulaViva(id, w){
    // a parte da dica que nasce da hora: muda quando o tempo muda
    var partes = [];
    if (w.neveLogo || w.neveDepois)
      partes.push(fmt(T.dica_neve, {cm:w.neveCm, h:hh((w.neveLogo || w.neveDepois).hora)}));
    var daqui3 = w.horas.length > 3 ? w.horas[3] : null;
    if ((id === "sair" || id === "correr") && daqui3) {
      if (daqui3.s <= w.sensacao - 3) partes.push(fmt(T.dica_esfria, {s:daqui3.s, h:hh(daqui3.hora)}));
      else if (daqui3.s >= w.sensacao + 3) partes.push(fmt(T.dica_esquenta, {s:daqui3.s, h:hh(daqui3.hora)}));
    }
    if (id === "bike" || id === "pesca") {
      var pior = null;
      w.horas.slice(0, 6).forEach(function(h){ if (!pior || h.rajada > pior.rajada) pior = h; });
      if (pior && pior.rajada >= 25) partes.push(fmt(T.dica_rajada_hora, {r:pior.rajada, h:hh(pior.hora)}));
    }
    if (id === "cachorro" && w.solAcima) partes.push(fmt(T.dica_escurece, {h:w.poe}));
    if (id === "sair" && w.ensolarado && w.sensacao <= 12) partes.push(T.ceu_sair_sol_frio);
    else if (id === "sair" && w.nublado && w.solAcima) partes.push(T.ceu_sair_nublado);
    if (id === "bike" && w.ensolarado) partes.push(T.ceu_bike_sol);
    else if (id === "bike" && w.nublado && w.solAcima) partes.push(T.ceu_bike_nublado);
    if (id === "cachorro" && w.ensolarado && w.sensacao <= 12) partes.push(T.ceu_dog_sol_frio);
    else if (id === "cachorro" && w.nublado && w.solAcima && w.agora >= 20) partes.push(T.ceu_dog_nublado);
    if (id === "pesca" && w.nublado && w.solAcima) partes.push(T.ceu_pesca_nublado);
    else if (id === "pesca" && w.ensolarado) partes.push(T.ceu_pesca_limpo);
    if (id === "correr" && w.ensolarado && w.sensacao >= 18) partes.push(T.ceu_correr_sol);
    else if (id === "correr" && w.nublado && w.solAcima) partes.push(T.ceu_correr_nublado);
    if (id === "roupa") {
      partes.push(w.solHoras > 0 ? fmt(T.roupa_sol_horas, {n:w.solHoras}) : T.roupa_sem_sol);
      partes.push(fmt(T.dica_umidade_media, {um:w.umidadeMedia}));
      if (w.vento >= 10) partes.push(fmt(T.roupa_vento, {v:w.vento}));
      if (w.solAcima && !w.chuvaLogo) partes.push(fmt(T.dica_sol_ate, {h:w.poe}));
    }
    if (!partes.length) partes.push(textoChuva(w));
    return partes.join(" ");
  }
  function mostraDica(texto, base, selo){
    el("dica-viva").innerHTML = '<span class="nome">' + (diaSel > 0 ? T.dica_titulo_dia : T.dica_titulo) + " · " + T.abas[abaAtual] +
      '</span><span class="selo ' + (selo ? "real" : "naodiz") + '">' + (selo ? "$real" : "$naodiz") + '</span>' +
      '<div class="dica-texto">' + texto + '</div>' +
      (base ? '<div class="dica-base">' + base + '</div>' : "");
  }
  function regra(id, w){
    var js = janelaSeca(w.horas);
    if (id === "sair") {
      var dica = (w.umidade >= 80 && w.agora >= 25) ? T.sair_dica_abafado :
        w.sensacao <= 5 ? T.sair_dica_frio : w.sensacao <= 12 ? T.sair_dica_casaco :
        w.sensacao <= 20 ? T.sair_dica_manga : w.sensacao <= 27 ? T.sair_dica_leve : T.sair_dica_calor;
      return [w.neveLogo || w.neveDepois ? T.sair_neve : w.chuvaLogo ? T.sair_chuva : T.sair_seco,
        w.neveLogo || w.neveDepois ? T.sair_dica_neve : dica,
        fmt(T.detalhe_sair, {chuva:textoChuva(w), s:w.sensacao, u:w.umidade})];
    }
    if (id === "bike") {
      var veredito = w.neveLogo || w.neveDepois ? T.bike_neve : w.rajada >= 50 ? T.bike_forte : w.chuvaLogo ? T.bike_chuva :
        w.rajada >= 35 ? T.bike_cuidado : w.rajada >= 25 ? T.bike_vento : T.bike_ok;
      var dicaBike = w.neveLogo || w.neveDepois ? T.bike_dica_neve : w.rajada >= 35 ? T.bike_dica_rajada :
        w.chuvaDepois ? fmt(T.bike_dica_chuva, {h:hh(w.chuvaDepois.hora)}) :
        w.sensacao <= 12 ? T.bike_dica_frio : T.bike_dica_ok;
      return [veredito, dicaBike,
        fmt(T.detalhe_bike, {v:w.ventoNow, r:w.rajada, chuva:textoChuva(w), s:w.sensacao, u:w.umidade})];
    }
    if (id === "cachorro") {
      var dicaDog = js ? fmt(T.dog_melhor, {a:js[0], b:js[1]}) : T.dog_sem_janela;
      if (w.agora >= 25 && w.solAcima)
        dicaDog += " " + fmt(T.dog_asfalto, {a:w.agora+24, b:w.agora+31, t:w.agora, c:w.agora+27});
      else if (w.sensacao <= 5) dicaDog += " " + T.dog_frio;
      else if (w.neveLogo || w.neveDepois) dicaDog += " " + T.dog_neve;
      else if (w.chuvaLogo) dicaDog += " " + T.dog_molhado;
      return [T.dog_titulo, dicaDog,
        fmt(T.dog_ok, {s:w.sensacao, v:w.ventoNow, u:w.umidade})];
    }
    if (id === "pesca") {
      var tend = w.pressaoTend > 1 ? T.pressao_sobe : w.pressaoTend < -1 ? T.pressao_cai : T.pressao_estavel;
      var dicaPesca = w.neveLogo || w.neveDepois ? T.pesca_dica_neve : w.pressaoTend < -1 ? T.pesca_dica_cai :
        w.pressaoTend > 1 ? T.pesca_dica_sobe : T.pesca_dica_estavel;
      var linhas = w.horas.slice(0, 6).map(function(h){
        return hh(h.hora) + " " + h.vento + "/" + h.rajada + " km/h · " + (h.neve ? "❄️" + h.neveCm + "cm" : h.chuva + "%");
      }).join(" · ");
      return [w.neveLogo || w.neveDepois ? T.pesca_neve : w.chuvaLogo ? T.pesca_chuva : w.rajada >= 35 ? T.pesca_vento : T.pesca_boa,
        dicaPesca,
        fmt(T.pesca_pressao, {p:w.pressao, tend:tend}) + " · " + T.sensacao + " " + w.sensacao + "°C · " +
        T.umidade + " " + w.umidade + "% · " + fmt(T.ceu, {nasce:w.nasce, poe:w.poe}) + " " +
        T.pesca_horas + ": " + linhas + ". " + T.pesca_nota];
    }
    if (id === "correr") {
      var vereditoCorrer = w.neveLogo || w.neveDepois ? T.correr_neve : w.smax >= 30 ? T.correr_cedo : w.chuvaLogo ? T.correr_chuva :
        w.sensacao <= 5 ? T.correr_frio : T.correr_ok;
      var dicaCorrer = w.neveLogo || w.neveDepois ? T.correr_dica_neve : w.sensacao <= 10 ? T.correr_dica_manga :
        w.sensacao >= 25 ? T.correr_dica_agua :
        js ? fmt(T.correr_dica_janela, {a:js[0], b:js[1]}) : T.correr_dica_agua;
      return [vereditoCorrer, dicaCorrer,
        fmt(T.detalhe_correr, {s:w.smax, t:w.tmax, v:w.vento, u:w.umidade})];
    }
    if (id === "roupa") {
      var naoSeca = w.neveLogo || w.neveDepois || w.chuvaLogo || w.umidadeMedia >= 85 || (w.solHoras === 0 && w.umidadeMedia >= 75 && w.vento < 10);
      var devagar = !naoSeca && (w.umidadeMedia >= 70 || w.solHoras === 0 || (w.chuvaDepois && w.chuvaDepois.p >= 60));
      var dicaRoupa = w.neveLogo || w.neveDepois ? T.roupa_dica_neve : w.umidadeMedia >= 85 ? T.roupa_dica_umidade :
        w.chuvaDepois ? fmt(T.roupa_dica_recolher, {h:hh(w.chuvaDepois.hora)}) : T.roupa_dica_virar;
      var txt = w.neveLogo || w.neveDepois ? textoChuva(w) : w.chuvaDepois ? fmt(T.chuva_depois, {p:w.chuvaDepois.p, h:hh(w.chuvaDepois.hora)}) :
                w.chuvaLogo ? T.chuva_agora : T.sem_chuva;
      return [naoSeca ? T.roupa_dentro : devagar ? T.roupa_devagar : T.roupa_fora, dicaRoupa,
        fmt(T.detalhe_roupa, {u:w.umidade, um:w.umidadeMedia, txt:txt, v:w.vento, n:w.solHoras})];
    }
    return ["", "", ""];
  }
  function mostraAtividade(){
    var caixa = el("atividade");
    if (!tempo) {
      mostraDica(T.dica_sem, "", false);
      caixa.innerHTML = '<span class="nome">' + T.abas[abaAtual] + '</span><span class="selo naodiz">$naodiz</span>' +
        '<div class="linha">' + T.sem_prev + '</div>';
      return;
    }
    var r = regra(abaAtual, tempo);
    var lido = lidoEm ? new Date(lidoEm) : null;
    var horaLeitura = lido ? String(lido.getHours()).padStart(2,"0") + ":" + String(lido.getMinutes()).padStart(2,"0") : hh(tempo.horas[0].hora);
    var proxHora = tempo.horas.length > 1 ? tempo.horas[1] : tempo.horas[0];
    mostraDica(r[1] + " " + clausulaViva(abaAtual, tempo),
      diaSel > 0 ? fmt(T.dica_base_dia, {dia:tempo.nomeDia, data:tempo.dataCurta, h:tempo.refHora, s:tempo.sensacao, u:tempo.umidade, v:tempo.ventoNow, p:proxHora.chuva, ceu:tempo.ceu})
                 : fmt(T.dica_base, {h:horaLeitura, s:tempo.sensacao, u:tempo.umidade, v:tempo.ventoNow, p:proxHora.chuva, ceu:tempo.ceu}), true);
    caixa.innerHTML = '<span class="nome">' + T.abas[abaAtual] + ": " + r[0] + '</span><span class="selo real">$real</span>' +
      '<div class="linha">' + r[2] + T.regra_casa + '</div>';
  }
  mostraAtividade();
  function idade(){
    if (!lidoEm) return;
    var min = Math.floor((Date.now() - lidoEm) / 60000);
    var h = new Date(lidoEm);
    var hhmm = String(h.getHours()).padStart(2,"0") + ":" + String(h.getMinutes()).padStart(2,"0");
    el("v-idade").textContent = fmt(T.leitura, {dia:T.dias_longos[h.getDay()], d:h.getDate(), mes:T.meses[h.getMonth()], ano:h.getFullYear(), h:hhmm, idade: min < 1 ? T.agora_mesmo : fmt(T.ha_min, {n:min})});
  }
  function falhou(){
    if (tempo) return;  // leitura velha declarada vale mais que apagar
    el("v-grande").textContent = T.falhou_g;
    el("v-linha").textContent = T.falhou_l;
    el("v-fonte2").textContent = avisoFonte2(horas);
    el("c-tempo").textContent = T.falhou_t;
    el("c-ceu").textContent = T.falhou_c;
    el("dias").innerHTML = '<div class="dia"><div class="dver">' + T.prox_falhou + '</div></div>';
  }
  function ceuHora(h){
    // céu daquela hora pelas nuvens da previsão; chuva manda, sem enfeite
    if (h.neve || h.chuva >= 30 || h.nuvem == null) return null;
    if (!h.diaSol) return h.nuvem <= 25 ? T.hv_limpo : T.hv_nublado;
    return h.nuvem <= 25 ? T.hv_sol : h.nuvem <= 65 ? T.hv_sol_nuvens : T.hv_nublado;
  }
  function vereditoHora(h){
    if (h.neve) return neveForte(h.codigo, h.neveCm) ? T.hv_neve_forte : T.hv_neve;
    if (h.chuva >= 50) return T.hv_chuva;
    if (h.chuva >= 30) return T.hv_talvez;
    var base = h.rajada >= 45 ? T.hv_vento :
      (h.umidade >= 80 && h.s >= 25) ? T.hv_abafado :
      h.s <= 3 ? T.hv_gelado : h.s <= 8 ? T.hv_frio :
      h.s <= 14 ? T.hv_fresco : h.s <= 22 ? T.hv_ameno :
      h.s <= 27 ? T.hv_quente : T.hv_calor;
    var ceu = ceuHora(h);
    return ceu ? base + T.hv_e + ceu : base;
  }
  function resumoHoras(lista, comAgora){
    var partes = [], atual = null;
    lista.forEach(function(h, i){
      var v = vereditoHora(h);
      if (v !== atual) {
        atual = v;
        partes.push((i === 0 && comAgora ? T.agora : hh(h.hora)) + " " + v);
      }
    });
    return cap(partes.slice(0, 6).join(" · ") + ".");
  }
  function listaDias(d){
    var dia = d.daily, out = [];
    for (var k = 0; k < dia.time.length && out.length < 6; k++) {
      var dataIso = dia.time[k], pico = 0, horaPico = "", neveDiaCm = 0, codigoDia = null;
      for (var i = 0; i < d.hourly.time.length; i++) {
        if (d.hourly.time[i].slice(0,10) !== dataIso) continue;
        var p = d.hourly.precipitation_probability[i] || 0;
        if (p > pico) { pico = p; horaPico = hh(d.hourly.time[i]); }
        var cmH = d.hourly.snowfall ? (d.hourly.snowfall[i] || 0) : 0;
        neveDiaCm += cmH;
        if (ehNeve(d.hourly.weather_code ? d.hourly.weather_code[i] : null, cmH)) codigoDia = d.hourly.weather_code[i];
      }
      if (dia.snowfall_sum && dia.snowfall_sum[k] != null) neveDiaCm = dia.snowfall_sum[k];
      neveDiaCm = Math.round(neveDiaCm * 10) / 10;
      var diaNeve = ehNeve(codigoDia, neveDiaCm) || ehNeve(dia.weather_code ? dia.weather_code[k] : null, 0);
      var dt = new Date(dataIso + "T12:00:00");
      var smax = Math.round(dia.apparent_temperature_max[k]);
      var rajada = Math.round(dia.wind_gusts_10m_max[k]);
      out.push({ idx: k, nome: k === 0 ? T.hoje : k === 1 ? T.amanha : T.dias[dt.getDay()],
        data: dt.getDate() + "/" + (dt.getMonth() + 1),
        tmax: Math.round(dia.temperature_2m_max[k]),
        tmin: Math.round(dia.temperature_2m_min[k]),
        pico: pico, hora: horaPico, neveCm: neveDiaCm, neve: diaNeve,
        icone: iconeCeu(pico, null, true, codigoDia, neveDiaCm),
        veredito: diaNeve ? T.d_neve : pico >= 60 ? T.d_chuva : pico >= 30 ? T.d_talvez :
          smax >= 30 ? T.d_calor : smax <= 8 ? T.d_frio :
          rajada >= 50 ? T.d_vento : T.d_bom });
    }
    return out;
  }
  function avisoFonte2(horas){
    // segunda fonte: modelo ECMWF via Open-Meteo; divergência nomeada,
    // fronteira sem inventar neve. Sem segunda leitura, silêncio.
    if (!dadosFonte2 || !dadosFonte2.hourly) return "";
    var j = {}, neveJma = 0, primeiraNeveJma = null;
    for (var i = 0; i < dadosFonte2.hourly.time.length; i++)
      j[dadosFonte2.hourly.time[i]] = { codigo:dadosFonte2.hourly.weather_code ? dadosFonte2.hourly.weather_code[i] : null,
        cm:dadosFonte2.hourly.snowfall ? (dadosFonte2.hourly.snowfall[i] || 0) : 0,
        t:dadosFonte2.hourly.temperature_2m ? dadosFonte2.hourly.temperature_2m[i] : null,
        mm:dadosFonte2.hourly.precipitation ? (dadosFonte2.hourly.precipitation[i] || 0) : 0 };
    var nevePrincipal = horas.some(function(h){ return h.neve; });
    horas.forEach(function(h){
      var e = j[h.hora]; if (!e) return;
      if (ehNeve(e.codigo, e.cm)) { neveJma += e.cm; if (!primeiraNeveJma) primeiraNeveJma = h.hora; }
    });
    if (!nevePrincipal && primeiraNeveJma)
      return fmt(T.fonte2_diverge_neve, {h:hh(primeiraNeveJma), cm:Math.round(neveJma * 10) / 10});
    if (nevePrincipal && !primeiraNeveJma) return T.fonte2_diverge_chuva;
    if (!nevePrincipal && !primeiraNeveJma) {
      for (var k2 = 0; k2 < horas.length; k2++) {
        var h2 = horas[k2], e2 = j[h2.hora];
        var precipita = h2.mm > 0 || h2.chuva >= 50 || (e2 && e2.mm > 0);
        var tFria = Math.min(h2.t, e2 && e2.t != null ? e2.t : h2.t);
        if (precipita && tFria <= 2)
          return fmt(T.fonte2_fronteira, {t:Math.round(tFria * 10) / 10, h:hh(h2.hora)});
      }
    }
    return "";
  }
  function renderiza(){
    var d = dadosBrutos; if (!d) return;
    var dia = d.daily, cur = d.current, k = Math.min(diaSel, dia.time.length - 1);
    var dataIso = dia.time[k], dtDia = new Date(dataIso + "T12:00:00");
    var todas = [], geral = [];
    for (var i = 0; i < d.hourly.time.length; i++) {
      var entrada = { hora:d.hourly.time[i], t:Math.round(d.hourly.temperature_2m[i]),
        s:Math.round(d.hourly.apparent_temperature[i]),
        chuva:d.hourly.precipitation_probability[i] || 0,
        vento:Math.round(d.hourly.wind_speed_10m[i]), rajada:Math.round(d.hourly.wind_gusts_10m[i]),
        umidade:d.hourly.relative_humidity_2m[i], pressao:d.hourly.surface_pressure[i],
        nuvem:d.hourly.cloud_cover ? d.hourly.cloud_cover[i] : null,
        uv:d.hourly.uv_index ? d.hourly.uv_index[i] : null,
        mm:d.hourly.precipitation ? d.hourly.precipitation[i] : 0,
        codigo:d.hourly.weather_code ? d.hourly.weather_code[i] : null,
        neveCm:d.hourly.snowfall ? Math.round((d.hourly.snowfall[i] || 0) * 10) / 10 : 0,
        diaSol:d.hourly.is_day ? !!d.hourly.is_day[i] : null };
      entrada.neve = ehNeve(entrada.codigo, entrada.neveCm);
      geral.push(entrada);
      if (d.hourly.time[i].slice(0,10) === dataIso) todas.push(entrada);
    }
    var refIdx = 0;
    if (k === 0) {
      while (refIdx < todas.length - 1 && todas[refIdx].hora < cur.time.slice(0,13)) refIdx++;
    } else {
      refIdx = Math.min(12, todas.length - 1);  // dia futuro: referência meio-dia, declarada na dica
    }
    var ref = todas[refIdx];
    // hoje: próximas 12 horas atravessando a meia-noite (madrugada do
    // dia seguinte entra); dia futuro: 12 horas a partir do meio-dia dele
    var refGeral = geral.indexOf(ref);
    var horas = k === 0 ? geral.slice(refGeral, refGeral + 12)
                        : todas.slice(refIdx, refIdx + 12);
    var chuvaLogo = null, chuvaDepois = null, neveLogo = null, neveDepois = null;
    horas.forEach(function(h, idx){
      if (h.neve) {
        if (idx <= 2 && !neveLogo) neveLogo = { hora:h.hora };
        else if (!neveDepois && !neveLogo) neveDepois = { hora:h.hora };
      }
      if (h.chuva >= 50 && !h.neve) {
        if (idx <= 2 && !chuvaLogo) chuvaLogo = { p:h.chuva, hora:h.hora };
        else if (!chuvaDepois && !chuvaLogo) chuvaDepois = { p:h.chuva, hora:h.hora };
      }
    });
    var pressaoRef = k === 0 ? cur.surface_pressure : ref.pressao;
    var pressaoTend = horas.length > 3 ? Math.round((horas[3].pressao - pressaoRef) * 10) / 10 : 0;
    var um6 = horas.slice(0, 6).filter(function(h){ return h.umidade != null; });
    var umidadeMedia = um6.length ? Math.round(um6.reduce(function(a, h){ return a + h.umidade; }, 0) / um6.length) : Math.round(ref.umidade);
    var nomeDia = k === 0 ? T.hoje : k === 1 ? T.amanha : T.dias[dtDia.getDay()];
    tempo = { agora: k === 0 ? Math.round(cur.temperature_2m) : ref.t,
      sensacao: k === 0 ? Math.round(cur.apparent_temperature) : ref.s,
      umidade: k === 0 ? Math.round(cur.relative_humidity_2m) : Math.round(ref.umidade),
      umidadeMedia:umidadeMedia,
      tmax:Math.round(dia.temperature_2m_max[k]), tmin:Math.round(dia.temperature_2m_min[k]),
      smax:Math.round(dia.apparent_temperature_max[k]), smin:Math.round(dia.apparent_temperature_min[k]),
      vento:Math.round(dia.wind_speed_10m_max[k]), rajada:Math.round(dia.wind_gusts_10m_max[k]),
      ventoNow: k === 0 ? Math.round(cur.wind_speed_10m) : ref.vento,
      pressao:Math.round(pressaoRef), pressaoTend:pressaoTend, horas:horas,
      chuvaLogo:chuvaLogo, chuvaDepois:chuvaDepois,
      neveLogo:neveLogo, neveDepois:neveDepois,
      neveCm: Math.round(horas.reduce(function(a, h){ return a + (h.neveCm || 0); }, 0) * 10) / 10,
      nasce:hh(dia.sunrise[k]), poe:hh(dia.sunset[k]),
      solAcima: ref.hora > dia.sunrise[k] && ref.hora < dia.sunset[k],
      ceu: ref.neve ? (neveForte(ref.codigo, ref.neveCm) ? T.hv_neve_forte : T.hv_neve)
           : ceuHora(ref) || (ref.chuva >= 30 ? T.hv_chuva : T.hv_nublado),
      ensolarado: !!(ref.diaSol && ref.nuvem != null && ref.nuvem <= 25 && ref.chuva < 30 && !ref.neve),
      nublado: !!(ref.nuvem != null && ref.nuvem > 65),
      solHoras: horas.filter(function(h){ return h.diaSol && h.nuvem != null && h.nuvem <= 40 && h.chuva < 30 && !h.neve; }).length,
      uv: ref.uv, nuvem: ref.nuvem,
      chuvaMm: Math.round(horas.reduce(function(a, h){ return a + (h.mm || 0); }, 0) * 10) / 10,
      nomeDia:nomeDia, dataCurta: dtDia.getDate() + "/" + (dtDia.getMonth() + 1),
      refHora: hh(ref.hora) };
    var w = tempo;
    mostraData(dtDia, k === 0);
    el("v-rot").textContent = k === 0 ? "$rot" : fmt(T.rot_dia, {dia:nomeDia + " " + w.dataCurta});
    var faixa = k === 0 ? horas : todas.filter(function(h){ var hh24 = +h.hora.slice(11,13); return hh24 >= 6 && hh24 <= 23; });
    el("v-grande").textContent = resumoHoras(faixa, k === 0);
    el("v-temp").textContent = w.agora + "°";
    el("v-cond").textContent = cap(w.ceu) + " " + iconeCeu(ref.chuva, ref.nuvem, ref.diaSol, ref.codigo, ref.neveCm);
    el("v-hl").textContent = cap(T.max) + " " + w.tmax + "° · " + cap(T.min) + " " + w.tmin + "°";
    el("v-chips").innerHTML = [
      cap(T.sensacao) + " " + w.sensacao + "°C",
      cap(T.umidade) + " " + w.umidade + "%",
      T.tile_vento.charAt(0) + T.tile_vento.slice(1).toLowerCase() + " " + w.ventoNow + " km/h",
      w.uv != null ? "UV " + Math.round(w.uv) : null,
      w.neveCm > 0 ? "❄️ " + w.neveCm + " cm" : w.chuvaMm > 0 ? "💧 " + w.chuvaMm + " mm" : null
    ].filter(Boolean).map(function(c){ return '<span class="chip">' + c + '</span>'; }).join("");
    var tendTxt = w.pressaoTend > 1 ? T.pressao_sobe : w.pressaoTend < -1 ? T.pressao_cai : T.pressao_estavel;
    var uvNota = w.uv == null ? "" : w.uv < 3 ? T.uv_baixo : w.uv < 6 ? T.uv_moderado : w.uv < 8 ? T.uv_alto : T.uv_muito;
    el("detalhes").innerHTML = [
      [T.tile_sensacao, w.sensacao + "°C", fmt(T.sensacao_nota, {t:w.agora})],
      [T.tile_umidade, w.umidade + "%", fmt(T.umidade_nota, {um:w.umidadeMedia})],
      [T.tile_vento, w.ventoNow + " km/h", fmt(T.vento_nota, {r:w.rajada})],
      [T.tile_uv, w.uv == null ? "—" : String(Math.round(w.uv)), uvNota],
      [T.tile_pressao, w.pressao + " hPa", fmt(T.pressao_nota, {tend:tendTxt})],
      [T.tile_nuvens, w.nuvem == null ? "—" : Math.round(w.nuvem) + "%", fmt(T.nuvens_nota, {ceu:w.ceu})],
      w.neveCm > 0 ? [T.tile_neve, w.neveCm + " cm", T.neve_nota]
                   : [T.tile_chuva, w.chuvaMm + " mm", T.chuva_nota],
      [T.tile_sol, w.nasce + "–" + w.poe, fmt(T.sol_nota, {nasce:w.nasce, poe:w.poe})]
    ].map(function(t){ return '<div class="tile"><div class="rot2">' + t[0] + '</div><div class="valor">' + t[1] + '</div><div class="nota2">' + t[2] + '</div></div>'; }).join("");
    var difere = Math.abs(w.agora - w.sensacao) >= 2;
    el("v-linha").textContent = lugar.nome + ": " +
      (k === 0 ? T.agora : nomeDia + " " + w.dataCurta + " " + w.refHora) + " " + w.agora + "°C" +
      (difere ? " (" + T.sensacao + " " + w.sensacao + "°C)" : "") +
      ", " + T.max + " " + w.tmax + "°C, " + T.min + " " + w.tmin + "°C, " +
      T.umidade + " " + w.umidade + "%, " + T.vento_ate + " " + w.vento + " km/h.";
    el("v-chuva").textContent = cap(
      w.neveLogo || w.neveDepois ? textoChuva(w) :
      w.chuvaLogo ? fmt(T.detalhe_sair_chuva, {p:w.chuvaLogo.p, h:hh(w.chuvaLogo.hora)}) :
      w.chuvaDepois ? fmt(T.detalhe_sair_seco, {h:hh(w.chuvaDepois.hora), p:w.chuvaDepois.p}) :
      T.sem_chuva + ".");
    el("c-tempo").textContent = (k === 0 ? T.agora : nomeDia + " " + w.dataCurta + " " + w.refHora) +
      " " + w.agora + "°C · " + T.sensacao + " " + w.sensacao + "°C · " +
      T.max + " " + w.tmax + "°C (" + T.sensacao + " " + w.smax + "°C) · " + T.min + " " + w.tmin +
      "°C (" + T.sensacao + " " + w.smin + "°C) · " + T.umidade + " " + w.umidade + "% · " +
      T.vento_ate + " " + w.vento + " km/h.";
    el("c-ceu").textContent = fmt(T.ceu, {nasce:w.nasce, poe:w.poe});
    el("horas").innerHTML = (k === 0 ? horas : todas).map(function(h, idx){
      return '<div class="hora' + (h.neve || h.chuva >= 50 ? " molhada" : "") + (k === 0 && idx === 0 ? " agora" : "") + '"><div class="h">' +
        (k === 0 && idx === 0 ? cap(T.agora) : hh(h.hora)) +
        '</div><div class="ic">' + iconeCeu(h.chuva, h.nuvem, h.diaSol, h.codigo, h.neveCm) + '</div><div class="t">' + h.t + '°</div><div class="s">' + cap(T.sensacao) + " " + h.s + '°</div>' +
        '<div class="hv">' + cap(vereditoHora(h)) + '</div>' +
        '<div class="c">' + (h.neve ? "❄️ " + h.neveCm + " cm" : "💧 " + h.chuva + "%") + '</div></div>';
    }).join("");
    var caixaDias = el("dias"); caixaDias.innerHTML = "";
    listaDias(d).forEach(function(x){
      var b = document.createElement("button"); b.type = "button";
      b.className = "dia" + (x.neve || x.pico >= 50 ? " molhado" : "") + (x.idx === k ? " on" : "");
      b.setAttribute("aria-pressed", x.idx === k ? "true" : "false");
      b.innerHTML = '<div class="dow">' + cap(x.nome) + '</div><div class="ddata">' + x.data +
        '</div><div class="ic">' + x.icone + '</div><div class="dtemp">' + x.tmax + '° <span class="dmin">/ ' + x.tmin + '°</span></div><div class="barra"></div>' +
        '<div class="dchuva">' + (x.neve ? fmt(T.neve_pico, {cm:x.neveCm}) : x.pico >= 30 ? fmt(T.chuva_pico, {p:x.pico, h:x.hora}) : fmt(T.chuva_baixa, {p:x.pico})) +
        '</div><div class="dver">' + x.veredito + '</div>';
      b.onclick = function(){ diaSel = x.idx; renderiza(); };
      caixaDias.appendChild(b);
    });
    idade(); mostraAtividade();
  }
  function busca(){
    var url = "https://api.open-meteo.com/v1/forecast?latitude=" + lugar.lat + "&longitude=" + lugar.lon +
      "&current=temperature_2m,apparent_temperature,relative_humidity_2m,weather_code,snowfall,wind_speed_10m,wind_gusts_10m,surface_pressure" +
      "&hourly=temperature_2m,apparent_temperature,relative_humidity_2m,precipitation_probability,precipitation,snowfall,uv_index,wind_speed_10m,wind_gusts_10m,surface_pressure,cloud_cover,is_day,weather_code" +
      "&daily=temperature_2m_max,temperature_2m_min,apparent_temperature_max,apparent_temperature_min,wind_speed_10m_max,wind_gusts_10m_max,sunrise,sunset,snowfall_sum,weather_code" +
      "&timezone=auto&forecast_days=6";
    var url2 = "https://api.open-meteo.com/v1/forecast?latitude=" + lugar.lat + "&longitude=" + lugar.lon +
      "&hourly=temperature_2m,precipitation,snowfall,weather_code&models=ecmwf_ifs025&timezone=auto&forecast_days=6";
    fetch(url2).then(function(r){ if (!r.ok) throw 0; return r.json(); })
      .then(function(d2){ dadosFonte2 = d2; if (dadosBrutos) renderiza(); })
      .catch(function(){ dadosFonte2 = null; });
    fetch(url).then(function(r){ if (!r.ok) throw 0; return r.json(); }).then(function(d){
      lidoEm = Date.now(); dadosBrutos = d; renderiza();
    }).catch(falhou);
  }
  // arranque: lugar guardado manda; senão tenta posição; sem permissão, Gyoda declarado
  if (lugar !== PADRAO) busca(); else pedePosicao(false);
  setInterval(function(){ if (!document.hidden) busca(); }, 15 * 60 * 1000);
  setInterval(idade, 60 * 1000);
  document.addEventListener("visibilitychange", function(){
    if (!document.hidden && (!lidoEm || Date.now() - lidoEm > 5 * 60 * 1000)) busca();
    idade();
  });
})();
</script>
<div style="max-width:1120px;margin:0 auto;padding:0 14px 30px"><div class="agxfoot">$footlinks</div></div>
</body>
</html>
""")

def pagina(lang):
    c = L[lang]
    navlinks = "".join(f'<a href="{h}">{t}</a>' for h, t in c["nav"]) + \
        f'<a class="agxemp" href="{c["emp"][0]}">{c["emp"][1]}</a>'
    langlinks = "".join(
        f'<a href="{h}"{" aria-current=\"true\"" if cur else ""} lang="{lg}">{t}</a>'
        for h, t, lg, cur in c["langlinks"])
    footlinks = " ".join(f'<a href="{h}">{t}</a>' for h, t in c["foot"])
    cartoes = ""
    for cid, nome in c["cartoes"]:
        corpo, selo = "—", f'<span class="selo real">{c["real"]}</span>'
        cartoes += (f'<div class="cartao {cid}"><span class="nome">{nome}</span>{selo}'
                    f'<div class="linha" id="c-{cid}">{corpo}</div></div>')
    return PAGINA.substitute(
        versao_icone=pwa_salas.VERSAO_ICONE,
        seo=_seo.bloco(SAIDAS[lang], c["titulo"], c["desc"]),
        css=CSS, navlinks=navlinks, langlinks=langlinks, footlinks=footlinks,
        cartoes=cartoes, js_textos=json.dumps(JS[lang], ensure_ascii=False),
        **{k: v for k, v in c.items() if isinstance(v, str)})

def gerar():
    # a página publicada é gerador + camada SEO/menu (seo.aplicar_html);
    # o vigia compara contra isso, senão nasce vermelho sem defeito real
    return {lang: _seo.aplicar_html(pagina(lang), SAIDAS[lang]) for lang in SAIDAS}

def main():
    paginas = gerar()
    resumo = hashlib.sha256(
        json.dumps({"L": L, "JS": JS}, ensure_ascii=False, sort_keys=True).encode()
    ).hexdigest()
    if "--check" in sys.argv:
        estado = json.load(open(ESTADO, encoding="utf-8")) if os.path.exists(ESTADO) else {}
        if estado.get("weatherfit") != resumo:
            print("FALHA vigia: moldura mudou sem regenerar"); sys.exit(1)
        for lang, rel in SAIDAS.items():
            caminho = os.path.join(RAIZ, rel)
            atual = open(caminho, encoding="utf-8").read() if os.path.exists(caminho) else ""
            if atual != paginas[lang]:
                print(f"FALHA vigia: {rel} diverge do gerador"); sys.exit(1)
        print("ok vigia WeatherFit PT/EN/JP em dia"); return
    for lang, rel in SAIDAS.items():
        caminho = os.path.join(RAIZ, rel)
        os.makedirs(os.path.dirname(caminho), exist_ok=True)
        open(caminho, "w", encoding="utf-8").write(paginas[lang])
        print("gerado", rel, len(paginas[lang]))
    json.dump({"weatherfit": resumo}, open(ESTADO, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("estado", resumo[:12])

if __name__ == "__main__":
    main()
