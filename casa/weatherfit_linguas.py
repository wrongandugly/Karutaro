#!/usr/bin/env python3
"""WeatherFit PT/EN/JP nativo — mesma fonte, mesmo dado, moldura própria.

Opção C (13/12/2026, palavra do Fabricio): chuva com hora, sensação
térmica visível e decidindo, localização visível com troca manual,
aba cachorro e aba pesca de rio/lago (sem maré, sem índice de peixe).
Uso: python3 casa/weatherfit_linguas.py [--check]
--check falha se as páginas geradas divergem do gerador (vigia de
versão velha; nunca traduz sozinho — quem revisa é gente).
"""
import hashlib, json, os, sys
from string import Template

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)  # raiz do repo (este arquivo mora em casa/)
SAIDAS = {"pt": "casa/weatherfit.html", "en": "casa/en/weatherfit.html",
          "ja": "casa/ja/weatherfit.html"}
ESTADO = os.path.join(AQUI, "weatherfit-linguas-estado.json")

CSS = """
  * { margin:0; padding:0; box-sizing:border-box; }
  body { font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Hiragino Sans","Noto Sans JP",sans-serif; background:#f4f4f2; color:#111; -webkit-font-smoothing:antialiased; }
  .wrap { max-width:560px; margin:0 auto; padding:0 14px 44px; }
  header { padding:30px 2px 4px; }
  .brand { font-size:11px; font-weight:700; letter-spacing:.22em; color:#8a8a84; }
  h1 { font-size:34px; font-weight:900; letter-spacing:-.03em; line-height:1.05; margin-top:6px; }
  .sub { font-size:14px; color:#5c5c58; margin-top:4px; line-height:1.5; max-width:68ch; }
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
  .veredito { background:#111; color:#fff; border-radius:20px; padding:24px 22px; margin:18px 0 8px; box-shadow:0 12px 32px rgba(0,0,0,.14); }
  .veredito .rot { font-size:11px; font-weight:800; letter-spacing:2px; color:#ffd34d; }
  .veredito .grande { font-size:26px; font-weight:900; line-height:1.25; margin-top:6px; letter-spacing:-.02em; }
  .veredito .linha { font-size:13.5px; color:#b9b9b4; margin-top:8px; line-height:1.55; }
  .selo { display:inline-block; font-size:10px; font-weight:800; letter-spacing:1px; padding:2px 8px; border-radius:20px; vertical-align:2px; margin-left:7px; }
  .selo.real { background:#1d7a3a; color:#fff; }
  .selo.ficcao { background:#eee; color:#666; border:1.5px dashed #999; }
  .selo.naodiz { background:#fff; color:#111; border:1.5px solid #111; }
  .horas { display:flex; gap:8px; overflow-x:auto; padding:14px 2px 6px; scrollbar-width:none; }
  .horas::-webkit-scrollbar { display:none; }
  .hora { flex:0 0 auto; width:64px; background:#fff; border:1px solid #e2e2dc; border-radius:14px; padding:10px 6px; text-align:center; }
  .hora .h { font-size:12px; font-weight:800; color:#6a6a66; }
  .hora .t { font-size:17px; font-weight:900; margin-top:2px; }
  .hora .s { font-size:11px; color:#6a6a66; }
  .hora .c { font-size:12px; font-weight:800; color:#2f6fd0; margin-top:4px; }
  .hora.molhada { border-color:#2f6fd0; background:#eef4fd; }
  .abas { display:flex; gap:8px; flex-wrap:wrap; margin:18px 0 14px; }
  .aba { border:1px solid #d9d9d3; background:#fff; border-radius:999px; padding:9px 15px; font-size:13.5px; font-weight:700; cursor:pointer; min-height:44px; }
  .aba:hover { border-color:#111; }
  .aba.on { background:#111; color:#fff; }
  .grade { display:grid; grid-template-columns:1fr; gap:14px; }
  .cartao { background:#fff; border:1px solid #e2e2dc; border-radius:18px; padding:19px 20px; box-shadow:0 1px 2px rgba(17,17,17,.04); }
  .cartao .nome { font-size:13px; font-weight:900; letter-spacing:.14em; }
  .cartao .linha { font-size:14px; color:#4a4a46; line-height:1.55; margin-top:8px; }
  .cartao.tempo .nome { color:#2f6fd0; } .cartao.ceu .nome { color:#5b4bc4; }
  .cartao.cal .nome { color:#d03a2f; } .cartao.temp .nome { color:#c2437e; }
  .cartao.bolso .nome { color:#97760f; } .cartao.rua .nome { color:#2e8b57; }
  .ficcao-box { margin-top:16px; border:1px dashed #c6c6be; border-radius:18px; padding:19px 20px; background:#fff; }
  footer { margin-top:26px; font-size:12.5px; color:#8a8a84; line-height:1.6; text-align:center; }
  footer a { color:#111; font-weight:700; }
  a:focus-visible, button:focus-visible, input:focus-visible { outline:2px solid #111; outline-offset:3px; }
  @media (min-width:900px) {
    .wrap { max-width:1080px; padding:0 28px 56px; }
    h1 { font-size:46px; }
    .grade { grid-template-columns:1fr 1fr 1fr; gap:18px; }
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
 "desc":"O bom-dia da casa: tempo com hora, sensação térmica, cachorro, pesca e o resto do dia — o real com selo, a ficção rotulada.",
 "prefixo":"../","casa":"../casa/","salas":"../casa/#salas",
 "nav":[("../casa/","Casa"),("../casa/#salas","Salas"),("../diretorio/michi-no-eki.html","Estações"),("../diretorio/banhos.html","Banhos"),("../jvgt/placar.html","Placar")],
 "emp":("../empresa/","Empresas ↗"),"navlabel":"Navegação Againdex",
 "langlinks":[("weatherfit.html","PT","pt",True),("en/weatherfit.html","EN","en",False),("ja/weatherfit.html","日本語","ja",False)],
 "foot":[("../casa/","Casa"),("../casa/#salas","Salas"),("../diretorio/michi-no-eki.html","Estações"),("../diretorio/banhos.html","Banhos"),("../jvgt/placar.html","Placar"),("../dados/amostra-50.jsonl","Amostra grátis"),("../empresa/","Para empresas"),("../empresa/terms.html","Termos"),("../empresa/privacy.html","Privacidade"),("../empresa/legal.html","Legal")],
 "brand":"AGAINDEX · TODO DIA","sub":"O veredito de hoje em um minuto — chuva com hora, sensação térmica na cara e, embaixo, as abas pra decidir o dia. O real leva selo; a ficção, rótulo.",
 "trocar":"trocar","buscar_ph":"Cidade, ex.: Nagano","buscar":"Buscar","minha_pos":"📍 usar minha posição","padrao":"Gyoda, Saitama (padrão da casa)",
 "busca_nota":"O lugar escolhido fica guardado só neste aparelho. Sem escolha e sem permissão, a sala mostra Gyoda, Saitama — dito na cara, nunca escondido.",
 "rot":"VEREDITO DE HOJE","real":"REAL","naodiz":"NÃO DIZ","ficcao":"FICÇÃO ROTULADA",
 "lendo":"Lendo o céu…","buscando":"Buscando a previsão (Open-Meteo). Se não responder, a casa diz NÃO DIZ — não inventa.",
 "cartoes":[("tempo","TEMPO"),("ceu","CÉU"),("cal","CALENDÁRIO"),("temp","TEMPORADA"),("bolso","BOLSO"),("rua","RUA")],
 "bolso":'A cesta da semana mora no <a href="../cesta/">QUANTO TÁ?</a> — aqui a casa não repete número sem a data do lado. O valor de revenda do seu usado é outra sala: <a href="vale-laudo2.html">QUANTO VALE O SEU USADO?</a>',
 "rua":"Trânsito e rua ao vivo ainda não têm fonte ligada nesta sala. Quando tiver, entra com selo e hora.",
 "sorte":"SORTE DO DIA","voltar":'<a href="index.html">← voltar pra casa</a> · AGAINDEX',
 "fonte_rodape":"Tempo e céu: Open-Meteo, buscados no seu aparelho. A página busca de novo a cada 15 minutos e ao voltar pra aba.",
},
"en": {
 "lang":"en","geo":"en","titulo":"WeatherFit — today's verdict · AGAINDEX",
 "desc":"The house's good morning: rain with an hour on it, feels-like up front, dog, fishing and the rest of the day — real data sealed, fiction labeled.",
 "prefixo":"../../","casa":"./","salas":"./#salas",
 "nav":[("./","House"),("./#salas","Rooms"),("../../diretorio/en/michi-no-eki.html","Stations"),("../../diretorio/en/banhos.html","Baths"),("placar/","Scoreboard")],
 "emp":("../../empresa/","For business →"),"navlabel":"Againdex navigation",
 "langlinks":[("../weatherfit.html","PT","pt",False),("weatherfit.html","EN","en",True),("../ja/weatherfit.html","日本語","ja",False)],
 "foot":[("./","House"),("./#salas","Rooms"),("../../diretorio/en/michi-no-eki.html","Stations"),("../../diretorio/en/banhos.html","Baths"),("placar/","Scoreboard"),("../../dados/amostra-50.jsonl","Free sample"),("../../empresa/","For business"),("../../empresa/terms.html","Terms"),("../../empresa/privacy.html","Privacy"),("../../empresa/legal.html","Legal"),("weekly-lists/","Lists"),("karutaro/","Karutaro")],
 "brand":"AGAINDEX · EVERY DAY","sub":"Today's verdict in one minute — rain with the hour it arrives, feels-like up front, and below, the tabs for deciding the day. Real data gets a seal; fiction gets a label.",
 "trocar":"change","buscar_ph":"City, e.g. Nagano","buscar":"Search","minha_pos":"📍 use my location","padrao":"Gyoda, Saitama (house default)",
 "busca_nota":"Your chosen place stays on this device only. With no choice and no permission, the room shows Gyoda, Saitama — said out loud, never hidden.",
 "rot":"TODAY'S VERDICT","real":"REAL","naodiz":"NOT STATED","ficcao":"LABELED FICTION",
 "lendo":"Reading the sky…","buscando":"Fetching the forecast (Open-Meteo). If it doesn't answer, the house says NOT STATED — it doesn't invent.",
 "cartoes":[("tempo","WEATHER"),("ceu","SKY"),("cal","CALENDAR"),("temp","SEASON"),("bolso","POCKET"),("rua","STREET")],
 "bolso":'The weekly basket lives in <a href="../../cesta/en/">HOW MUCH IS IT?</a> — this room doesn\'t repeat a number without its date beside it.',
 "rua":"Live traffic has no source wired into this room yet. When it does, it enters with a seal and a timestamp.",
 "sorte":"LUCK OF THE DAY","voltar":'<a href="./">← back to the house</a> · AGAINDEX',
 "fonte_rodape":"Weather and sky: Open-Meteo, fetched on your device. The page refetches every 15 minutes and when you return to the tab.",
},
"ja": {
 "lang":"ja","geo":"ja","titulo":"WeatherFit — 今日の判定 · AGAINDEX",
 "desc":"家の「おはよう」：何時に雨か、体感温度、犬の散歩、釣り、そして今日の残り。実データには印、フィクションにはラベル。",
 "prefixo":"../../","casa":"./","salas":"./#salas",
 "nav":[("./","ホーム"),("./#salas","部屋"),("../../diretorio/ja/michi-no-eki.html","道の駅"),("../../diretorio/ja/banhos.html","お風呂"),("placar/","スコア")],
 "emp":("../../empresa/ja/","企業向け →"),"navlabel":"Againdexナビゲーション",
 "langlinks":[("../weatherfit.html","PT","pt",False),("../en/weatherfit.html","EN","en",False),("weatherfit.html","日本語","ja",True)],
 "foot":[("./","ホーム"),("./#salas","部屋"),("../../diretorio/ja/michi-no-eki.html","道の駅"),("../../diretorio/ja/banhos.html","お風呂"),("placar/","スコア"),("../../dados/amostra-50.jsonl","無料サンプル"),("../../empresa/ja/","企業向け"),("../../empresa/terms.html","規約"),("../../empresa/privacy.html","プライバシー"),("../../empresa/legal.html","法的表示"),("weekly-lists/","リスト"),("karutaro/","カルタロ")],
 "brand":"AGAINDEX · 毎日","sub":"今日の判定を1分で。雨は何時からか、体感温度は正面に。下には、今日を決めるためのタブ。実データには印、フィクションにはラベル。",
 "trocar":"変更","buscar_ph":"市区町村、例：長野","buscar":"検索","minha_pos":"📍 現在地を使う","padrao":"行田・埼玉（家の初期値）",
 "busca_nota":"選んだ場所はこの端末だけに保存されます。選択も許可もなければ、行田・埼玉を表示します。隠さず、正面に書きます。",
 "rot":"今日の判定","real":"実データ","naodiz":"記載なし","ficcao":"ラベル付きフィクション",
 "lendo":"空を読んでいます…","buscando":"予報を取得しています（Open-Meteo）。応答がなければ「記載なし」と言います。作り話はしません。",
 "cartoes":[("tempo","天気"),("ceu","空"),("cal","カレンダー"),("temp","季節"),("bolso","財布"),("rua","街")],
 "bolso":'今週の買い物かごは <a href="../../cesta/ja/">いくら？</a> にあります。この部屋では、日付のない数字を繰り返しません。',
 "rua":"交通のライブ情報は、まだこの部屋につながっていません。つながったら、印と時刻付きで入ります。",
 "sorte":"今日の運","voltar":'<a href="./">← 家に戻る</a> · AGAINDEX',
 "fonte_rodape":"天気と空：Open-Meteo、この端末で取得。15分ごとと、タブに戻ったときに取り直します。",
},
}

# Textos do JavaScript por língua (mesmas regras, escrita nativa).
JS = {
"pt": {
 "dias":["domingo","segunda","terça","quarta","quinta","sexta","sábado"],
 "meses":["janeiro","fevereiro","março","abril","maio","junho","julho","agosto","setembro","outubro","novembro","dezembro"],
 "cal":'Hoje é {dia}, {d} de {mes} de {ano}','feriado':' — feriado no Japão ({nome}).','comum':'. Dia comum no calendário japonês.',
 "temporadas":["inverno fundo: onsen e neve mandam no fim de semana","fim do inverno: ameixa florescendo, frio cedendo","começo da primavera: sakura no radar","sakura e começo do ano fiscal","verde novo, Golden Week no começo do mês","tsuyu: guarda-chuva vira equipamento","verão: calor e umidade no talo","verão no auge: festival e kakigori","fim do verão: tufões no radar","outono: koyo descendo do norte","koyo e frio chegando","inverno chegando: iluminação e onsen"],
 "temp":'{mes} no Japão — {t}.',
 "cores":["azul","vermelho","verde","amarelo","roxo","rosa","branco","preto"],
 "itens":["uma moeda no bolso","o guarda-chuva pequeno","um lenço","a garrafa cheia","um caderno","fones de ouvido","uma bala"],
 "sorte":'Talismã de hoje: cor {cor} e {item}. É jogo, não dado — a regra é a data virando número, publicada aqui mesmo.',
 "abas":{"sair":"🚶 Sair","correr":"🏃 Correr","roupa":"👕 Lavar roupa","dirigir":"🚗 Dirigir","banho":"♨️ Banho","dormir":"🌙 Dormir","cachorro":"🐕 Cachorro","pesca":"🎣 Pesca"},
 "sem_prev":'Sem previsão lida ainda — a casa não chuta veredito.',
 "regra_casa":' Regra da casa sobre a previsão de hoje.',
 "falhou_g":'Hoje a casa diz: NÃO DIZ.','falhou_l':'A previsão não respondeu. Sem fonte, sem veredito — tente de novo daqui a pouco.',
 "falhou_t":'NÃO DIZ — fonte do tempo fora do ar agora.','falhou_c':'NÃO DIZ — sem leitura do céu agora.',
 "agora":'agora','sensacao':'sensação','max':'máxima','min':'mínima','vento_ate':'vento até',
 "chuva_agora":'chuva agora ou já já',"seco_ate":'seco até {h}',"chuva_depois":'chuva sobe pra {p}% às {h}',
 "sem_chuva":'sem chuva prevista nas próximas 12 horas',"janela_seca":'janela seca: {a}–{b}',
 "leitura":'Leitura das {h} ({idade}). Fonte: Open-Meteo.',"ha_min":'há {n} min',"agora_mesmo":'agora mesmo',
 "v_chuva":'Chuva a caminho. Guarda-chuva na mão.',"v_seco_chuva":'Seco por enquanto — chuva só mais tarde.',
 "v_calor":'Hoje esquenta. Água e sombra.',"v_frio":'Hoje gela. Casaco de verdade.',"v_bom":'Hoje o dia está a seu favor.',
 "ceu":'Sol nasce às {nasce} e se põe às {poe} (hora local).',
 "sua_pos":'Sua posição',"buscando_lugar":'buscando…',"sem_resultado":'Nenhum lugar encontrado com esse nome.',
 "sair_chuva":'Leva guarda-chuva',"sair_seco":'Sai sem guarda-chuva',
 "correr_cedo":'Corre cedo ou à noite',"correr_ok":'Dá pra correr',
 "roupa_dentro":'Seca dentro de casa',"roupa_fora":'Estende fora',
 "dirigir_vento":'Vento forte na estrada',"dirigir_ok":'Estrada tranquila pelo tempo',
 "banho_onsen":'Dia de onsen',"banho_normal":'Banho normal resolve',
 "dormir_pesado":'Cobertor pesado',"dormir_ameno":'Noite amena',
 "dog_titulo":'Passeio com o cachorro',"dog_melhor":'melhor janela seca: {a}–{b}',"dog_sem_janela":'sem janela seca clara nas próximas horas',
 "dog_asfalto":'Asfalto em sol direto: faixa estimada de {a}–{b}°C (regra declarada: ar {t}°C medido em estudos de rua vira ~{c}°C no asfalto sem vento; sombra é bem menos). Conferência no local: mão no chão por 7 segundos — não aguentou, não pisa.',
 "dog_frio":'Frio de verdade na sensação: passeio mais curto e pata seca na volta.',"dog_molhado":'Chão molhado no caminho: seca as patas na volta.',
 "dog_ok":'Condição boa pra passeio: sensação {s}°C, vento {v} km/h.',
 "pesca_titulo":'Pesca de rio e lago',"pesca_pressao":'pressão {p} hPa, {tend} nas próximas 3 horas',
 "pressao_sobe":'subindo',"pressao_cai":'caindo',"pressao_estavel":'estável',
 "pesca_horas":'próximas horas (vento/rajada · chuva)',"pesca_nota":'A aba julga condição, não promete peixe. Sem índice inventado.',
 "detalhe_sair_chuva":'Chance de chuva de {p}% às {h}.',"detalhe_sair_seco":'Seco até {h}; depois a chance sobe pra {p}%.',"detalhe_sair_sem":'Sem chuva prevista nas próximas 12 horas.',
 "detalhe_correr":'Sensação máxima de {s}°C (termômetro {t}°C), vento até {v} km/h.',
 "detalhe_roupa":'Chuva {txt}, vento até {v} km/h.',"detalhe_dirigir":'Vento até {v} km/h, rajadas de {r} km/h. Trânsito: NÃO DIZ nesta sala.',
 "detalhe_banho":'Sensação mínima de {s}°C.',"detalhe_dormir":'Sensação mínima de {s}°C esta noite (termômetro {t}°C).',
},
"en": {
 "dias":["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"],
 "meses":["January","February","March","April","May","June","July","August","September","October","November","December"],
 "cal":'Today is {dia}, {mes} {d}, {ano}','feriado':' — a holiday in Japan ({nome}).','comum':'. An ordinary day on the Japanese calendar.',
 "temporadas":["deep winter: onsen and snow rule the weekend","late winter: plum blossom, cold easing","early spring: sakura on the radar","sakura and the new fiscal year","fresh green, Golden Week at the month's start","tsuyu: the umbrella becomes equipment","summer: heat and humidity at full blast","high summer: festivals and kakigori","late summer: typhoons on the radar","autumn: koyo coming down from the north","koyo and cold arriving","winter arriving: illuminations and onsen"],
 "temp":'{mes} in Japan — {t}.',
 "cores":["blue","red","green","yellow","purple","pink","white","black"],
 "itens":["a coin in your pocket","the small umbrella","a handkerchief","a full bottle","a notebook","earphones","a candy"],
 "sorte":'Today\'s talisman: the color {cor} and {item}. It\'s a game, not data — the rule is the date turned into a number, published right here.',
 "abas":{"sair":"🚶 Go out","correr":"🏃 Run","roupa":"👕 Laundry","dirigir":"🚗 Drive","banho":"♨️ Bath","dormir":"🌙 Sleep","cachorro":"🐕 Dog","pesca":"🎣 Fishing"},
 "sem_prev":'No forecast read yet — the house doesn\'t guess a verdict.',
 "regra_casa":' House rule over today\'s forecast.',
 "falhou_g":'Today the house says: NOT STATED.','falhou_l':'The forecast didn\'t answer. No source, no verdict — try again in a bit.',
 "falhou_t":'NOT STATED — weather source is down right now.','falhou_c':'NOT STATED — no sky reading right now.',
 "agora":'now','sensacao':'feels like','max':'high','min':'low','vento_ate':'wind up to',
 "chuva_agora":'rain now or very soon',"seco_ate":'dry until {h}',"chuva_depois":'rain rises to {p}% at {h}',
 "sem_chuva":'no rain forecast in the next 12 hours',"janela_seca":'dry window: {a}–{b}',
 "leitura":'Reading from {h} ({idade}). Source: Open-Meteo.',"ha_min":'{n} min ago',"agora_mesmo":'just now',
 "v_chuva":'Rain on the way. Umbrella in hand.',"v_seco_chuva":'Dry for now — rain only later.',
 "v_calor":'Hot today. Water and shade.',"v_frio":'Freezing today. A real coat.',"v_bom":'Today is on your side.',
 "ceu":'Sunrise {nasce}, sunset {poe} (local time).',
 "sua_pos":'Your location',"buscando_lugar":'searching…',"sem_resultado":'No place found with that name.',
 "sair_chuva":'Take an umbrella',"sair_seco":'Go without an umbrella',
 "correr_cedo":'Run early or at night',"correr_ok":'Good to run',
 "roupa_dentro":'Dry indoors',"roupa_fora":'Hang it outside',
 "dirigir_vento":'Strong wind on the road',"dirigir_ok":'Calm road, weather-wise',
 "banho_onsen":'Onsen day',"banho_normal":'A normal bath does it',
 "dormir_pesado":'Heavy blanket',"dormir_ameno":'Mild night',
 "dog_titulo":'Walking the dog',"dog_melhor":'best dry window: {a}–{b}',"dog_sem_janela":'no clear dry window in the next hours',
 "dog_asfalto":'Asphalt in direct sun: estimated range {a}–{b}°C (declared rule: air at {t}°C measured in street studies becomes ~{c}°C on asphalt with no wind; shade is far less). Check on the spot: hand on the ground for 7 seconds — can\'t hold it, paws don\'t go.',
 "dog_frio":'Properly cold by feels-like: shorter walk, dry paws when back.',"dog_molhado":'Wet ground on the way: dry the paws when back.',
 "dog_ok":'Good walking weather: feels like {s}°C, wind {v} km/h.',
 "pesca_titulo":'River and lake fishing',"pesca_pressao":'pressure {p} hPa, {tend} over the next 3 hours',
 "pressao_sobe":'rising',"pressao_cai":'falling',"pressao_estavel":'steady',
 "pesca_horas":'next hours (wind/gust · rain)',"pesca_nota":'This tab judges conditions, it doesn\'t promise fish. No invented index.',
 "detalhe_sair_chuva":'Rain chance {p}% at {h}.',"detalhe_sair_seco":'Dry until {h}; then the chance rises to {p}%.',"detalhe_sair_sem":'No rain forecast in the next 12 hours.',
 "detalhe_correr":'Feels-like high of {s}°C (thermometer {t}°C), wind up to {v} km/h.',
 "detalhe_roupa":'Rain {txt}, wind up to {v} km/h.',"detalhe_dirigir":'Wind up to {v} km/h, gusts {r} km/h. Traffic: NOT STATED in this room.',
 "detalhe_banho":'Feels-like low of {s}°C.',"detalhe_dormir":'Feels-like low of {s}°C tonight (thermometer {t}°C).',
},
"ja": {
 "dias":["日曜日","月曜日","火曜日","水曜日","木曜日","金曜日","土曜日"],
 "meses":["1月","2月","3月","4月","5月","6月","7月","8月","9月","10月","11月","12月"],
 "cal":'今日は{ano}年{mes}{d}日、{dia}','feriado':' — 日本の祝日（{nome}）。','comum':'。日本の暦では普通の日です。',
 "temporadas":["冬本番：週末は温泉と雪が主役","冬の終わり：梅が咲き、寒さが緩む","春の始まり：桜が視野に","桜と新年度","新緑、月初めはゴールデンウィーク","梅雨：傘が装備になる","夏：暑さと湿気が全開","夏本番：祭りとかき氷","夏の終わり：台風が視野に","秋：紅葉が北から降りてくる","紅葉と寒さの到来","冬の到来：イルミネーションと温泉"],
 "temp":'日本の{mes} — {t}。',
 "cores":["青","赤","緑","黄","紫","ピンク","白","黒"],
 "itens":["ポケットのコイン","小さい傘","ハンカチ","満タンのボトル","ノート","イヤホン","飴"],
 "sorte":'今日のお守り：色は{cor}、持ち物は{item}。データではなく遊びです。ルールは日付を数字に変えるだけ、ここに公開しています。',
 "abas":{"sair":"🚶 外出","correr":"🏃 ランニング","roupa":"👕 洗濯","dirigir":"🚗 運転","banho":"♨️ お風呂","dormir":"🌙 睡眠","cachorro":"🐕 犬","pesca":"🎣 釣り"},
 "sem_prev":'まだ予報を読んでいません。この家は判定を当てずっぽうで出しません。',
 "regra_casa":' 今日の予報に対する家のルールです。',
 "falhou_g":'今日、この家は「記載なし」と言います。','falhou_l':'予報が応答しませんでした。出典がなければ判定もありません。少し待って再試行してください。',
 "falhou_t":'記載なし — 天気の出典がいま止まっています。','falhou_c':'記載なし — いま空の読み取りがありません。',
 "agora":'いま','sensacao':'体感','max':'最高','min':'最低','vento_ate':'風は最大',
 "chuva_agora":'雨はいま、またはすぐ',"seco_ate":'{h}まで乾いています',"chuva_depois":'雨は{h}に{p}%まで上がります',
 "sem_chuva":'今後12時間、雨の予報なし',"janela_seca":'乾いた時間帯：{a}–{b}',
 "leitura":'{h}の読み取り（{idade}）。出典：Open-Meteo。',"ha_min":'{n}分前',"agora_mesmo":'たったいま',
 "v_chuva":'雨が近づいています。傘を手に。',"v_seco_chuva":'いまは乾いています。雨は後から。',
 "v_calor":'今日は暑くなります。水と日陰を。',"v_frio":'今日は凍えます。本物のコートを。',"v_bom":'今日は味方です。',
 "ceu":'日の出 {nasce}、日の入り {poe}（現地時刻）。',
 "sua_pos":'現在地',"buscando_lugar":'検索中…',"sem_resultado":'その名前の場所が見つかりませんでした。',
 "sair_chuva":'傘を持って',"sair_seco":'傘なしで大丈夫',
 "correr_cedo":'早朝か夜に走って',"correr_ok":'走れます',
 "roupa_dentro":'室内干しで',"roupa_fora":'外に干して',
 "dirigir_vento":'道路は強風',"dirigir_ok":'天気的には穏やかな道路',
 "banho_onsen":'温泉の日',"banho_normal":'普通のお風呂で十分',
 "dormir_pesado":'厚い毛布を',"dormir_ameno":'穏やかな夜',
 "dog_titulo":'犬の散歩',"dog_melhor":'一番いい乾いた時間帯：{a}–{b}',"dog_sem_janela":'今後数時間、はっきりした乾いた時間帯なし',
 "dog_asfalto":'直射日光のアスファルト：推定{a}–{b}°C（宣言したルール：気温{t}°Cは、風のないアスファルトで約{c}°Cになるという街路の測定。日陰ははるかに低い）。現地で確認：地面に手を7秒。耐えられなければ、肉球もだめ。',
 "dog_frio":'体感は本物の寒さ：散歩は短めに、帰ったら足を乾かして。',"dog_molhado":'道は濡れています：帰ったら足を乾かして。',
 "dog_ok":'散歩にいい条件：体感{s}°C、風{v} km/h。',
 "pesca_titulo":'川と湖の釣り',"pesca_pressao":'気圧{p} hPa、今後3時間で{tend}',
 "pressao_sobe":'上昇',"pressao_cai":'下降',"pressao_estavel":'安定',
 "pesca_horas":'今後数時間（風/突風 · 雨）',"pesca_nota":'このタブは条件を判定します。魚は約束しません。作った指数もありません。',
 "detalhe_sair_chuva":'{h}の雨の確率は{p}%。',"detalhe_sair_seco":'{h}まで乾いています。その後、確率は{p}%まで上がります。',"detalhe_sair_sem":'今後12時間、雨の予報なし。',
 "detalhe_correr":'体感の最高{s}°C（気温{t}°C）、風は最大{v} km/h。',
 "detalhe_roupa":'雨は{txt}、風は最大{v} km/h。',"detalhe_dirigir":'風は最大{v} km/h、突風{r} km/h。交通：この部屋では記載なし。',
 "detalhe_banho":'体感の最低{s}°C。',"detalhe_dormir":'今夜の体感の最低{s}°C（気温{t}°C）。',
},
}

PAGINA = Template("""<!DOCTYPE html>
<html lang="$lang">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="agx-build" content="2026-12-13-weatherfit-c">
<link rel="manifest" href="${prefixo}manifest.webmanifest"><meta name="theme-color" content="#fbfbfa"><link rel="apple-touch-icon" href="${prefixo}icons/apple-touch-icon.png"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="AGAINDEX"><script>if('serviceWorker' in navigator)navigator.serviceWorker.register('${prefixo}sw.js').catch(function(){});</script>
<title>$titulo</title>
<meta name="description" content="$desc">
<style>$css</style>
</head>
<body>
<div style="max-width:1120px;margin:0 auto;padding:0 14px"><nav class="agxnav" aria-label="$navlabel"><a class="agxlogo" href="$casa">AGAINDEX</a><span class="agxlinks">$navlinks</span><span class="agxlang">$langlinks</span></nav></div>
<div class="wrap">
  <header>
    <div class="brand">$brand</div>
    <h1>WeatherFit</h1>
    <div class="sub">$sub</div>
    <div class="lugar"><span class="onde" id="onde">📍 $padrao</span><button type="button" id="btn-trocar">$trocar</button></div>
    <div class="busca" id="busca">
      <div class="linha-busca"><input id="busca-input" type="search" placeholder="$buscar_ph" aria-label="$buscar_ph"><button type="button" id="btn-buscar">$buscar</button><button type="button" id="btn-posicao">$minha_pos</button></div>
      <div class="resultados" id="busca-resultados"></div>
      <div class="nota">$busca_nota</div>
    </div>
  </header>
  <section class="veredito" aria-live="polite">
    <div class="rot">$rot <span class="selo real">$real</span></div>
    <div class="grande" id="v-grande">$lendo</div>
    <div class="linha" id="v-linha">$buscando</div>
    <div class="linha" id="v-chuva"></div>
    <div class="linha" id="v-idade"></div>
  </section>
  <div class="horas" id="horas" aria-label="hora a hora"></div>
  <nav class="abas" id="abas" aria-label="atividades"></nav>
  <div class="cartao" id="atividade" style="margin-bottom:16px"></div>
  <div class="grade">$cartoes</div>
  <div class="ficcao-box">
    <span class="nome" style="font-weight:900;letter-spacing:.14em;font-size:13px">$sorte</span><span class="selo ficcao">$ficcao</span>
    <div class="linha" id="c-sorte" style="font-size:13.5px;color:#444;line-height:1.55;margin-top:5px"></div>
  </div>
  <footer>$fonte_rodape<br>$voltar</footer>
</div>
<script>
var T = $js_textos;
var GEO_LANG = "$geo";
(function () {
  function fmt(s, o){ return s.replace(/\\{(\\w+)\\}/g, function(_, k){ return o[k]; }); }
  function el(id){ return document.getElementById(id); }
  var hoje = new Date();
  var FERIADOS = {"2026-01-01":"元日","2026-01-12":"成人の日","2026-02-11":"建国記念の日","2026-02-23":"天皇誕生日","2026-03-20":"春分の日","2026-04-29":"昭和の日","2026-05-03":"憲法記念日","2026-05-04":"みどりの日","2026-05-05":"こどもの日","2026-05-06":"振替休日","2026-07-20":"海の日","2026-08-11":"山の日","2026-09-21":"敬老の日","2026-09-22":"国民の休日","2026-09-23":"秋分の日","2026-10-12":"スポーツの日","2026-11-03":"文化の日","2026-11-23":"勤労感謝の日","2026-12-31":"大晦日","2027-01-01":"元日"};
  var chave = hoje.getFullYear() + "-" + String(hoje.getMonth()+1).padStart(2,"0") + "-" + String(hoje.getDate()).padStart(2,"0");
  el("c-cal").textContent = fmt(T.cal, {dia:T.dias[hoje.getDay()], d:hoje.getDate(), mes:T.meses[hoje.getMonth()], ano:hoje.getFullYear()}) +
    (FERIADOS[chave] ? fmt(T.feriado, {nome:FERIADOS[chave]}) : T.comum);
  el("c-temp").textContent = fmt(T.temp, {mes:T.meses[hoje.getMonth()], t:T.temporadas[hoje.getMonth()]});
  var semente = hoje.getFullYear()*372 + (hoje.getMonth()+1)*31 + hoje.getDate();
  el("c-sorte").textContent = fmt(T.sorte, {cor:T.cores[semente % T.cores.length], item:T.itens[semente % T.itens.length]});

  var PADRAO = { lat:36.139, lon:139.455, nome:"$padrao" };
  var lugar = PADRAO, tempo = null, abaAtual = "sair", lidoEm = null;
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

  var ORDEM = ["sair","correr","roupa","dirigir","banho","dormir","cachorro","pesca"];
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
      var seca = i < horas.length && horas[i].chuva < 30;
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
  function regra(id, w){
    var js = janelaSeca(w.horas);
    if (id === "sair") {
      if (w.chuvaLogo) return [T.sair_chuva, fmt(T.detalhe_sair_chuva, {p:w.chuvaLogo.p, h:hh(w.chuvaLogo.hora)})];
      if (w.chuvaDepois) return [T.sair_seco, fmt(T.detalhe_sair_seco, {h:hh(w.chuvaDepois.hora), p:w.chuvaDepois.p})];
      return [T.sair_seco, T.detalhe_sair_sem];
    }
    if (id === "correr") return [w.smax >= 30 ? T.correr_cedo : T.correr_ok,
      fmt(T.detalhe_correr, {s:w.smax, t:w.tmax, v:w.vento})];
    if (id === "roupa") {
      var txt = w.chuvaDepois ? fmt(T.chuva_depois, {p:w.chuvaDepois.p, h:hh(w.chuvaDepois.hora)}) :
                w.chuvaLogo ? T.chuva_agora : T.sem_chuva;
      return [(w.chuvaLogo || (w.chuvaDepois && w.chuvaDepois.p >= 60)) ? T.roupa_dentro : T.roupa_fora,
        fmt(T.detalhe_roupa, {txt:txt, v:w.vento})];
    }
    if (id === "dirigir") return [w.rajada >= 40 ? T.dirigir_vento : T.dirigir_ok,
      fmt(T.detalhe_dirigir, {v:w.vento, r:w.rajada})];
    if (id === "banho") return [w.smin <= 5 ? T.banho_onsen : T.banho_normal,
      fmt(T.detalhe_banho, {s:w.smin})];
    if (id === "dormir") return [w.smin <= 3 ? T.dormir_pesado : T.dormir_ameno,
      fmt(T.detalhe_dormir, {s:w.smin, t:w.tmin})];
    if (id === "cachorro") {
      var partes = [fmt(T.dog_ok, {s:w.sensacao, v:w.ventoNow})];
      partes.push(js ? fmt(T.dog_melhor, {a:js[0], b:js[1]}) : T.dog_sem_janela);
      if (w.agora >= 25 && w.solAcima) {
        partes.push(fmt(T.dog_asfalto, {a:w.agora+24, b:w.agora+31, t:w.agora, c:w.agora+27}));
      } else if (w.sensacao <= 5) partes.push(T.dog_frio);
      else if (w.chuvaLogo) partes.push(T.dog_molhado);
      return [T.dog_titulo, partes.join(" ")];
    }
    if (id === "pesca") {
      var tend = w.pressaoTend > 1 ? T.pressao_sobe : w.pressaoTend < -1 ? T.pressao_cai : T.pressao_estavel;
      var linhas = w.horas.slice(0, 6).map(function(h){
        return hh(h.hora) + " " + h.vento + "/" + h.rajada + " km/h · " + h.chuva + "%";
      }).join(" · ");
      return [T.pesca_titulo,
        fmt(T.pesca_pressao, {p:w.pressao, tend:tend}) + " · " + T.sensacao + " " + w.sensacao + "°C · " +
        fmt(T.ceu, {nasce:w.nasce, poe:w.poe}) + " " + T.pesca_horas + ": " + linhas + ". " + T.pesca_nota];
    }
    return ["", ""];
  }
  function mostraAtividade(){
    var caixa = el("atividade");
    if (!tempo) {
      caixa.innerHTML = '<span class="nome">' + T.abas[abaAtual] + '</span><span class="selo naodiz">$naodiz</span>' +
        '<div class="linha">' + T.sem_prev + '</div>';
      return;
    }
    var r = regra(abaAtual, tempo);
    caixa.innerHTML = '<span class="nome">' + T.abas[abaAtual] + ": " + r[0] + '</span><span class="selo real">$real</span>' +
      '<div class="linha">' + r[1] + T.regra_casa + '</div>';
  }
  mostraAtividade();
  function idade(){
    if (!lidoEm) return;
    var min = Math.floor((Date.now() - lidoEm) / 60000);
    var h = new Date(lidoEm);
    var hhmm = String(h.getHours()).padStart(2,"0") + ":" + String(h.getMinutes()).padStart(2,"0");
    el("v-idade").textContent = fmt(T.leitura, {h:hhmm, idade: min < 1 ? T.agora_mesmo : fmt(T.ha_min, {n:min})});
  }
  function falhou(){
    if (tempo) return;  // leitura velha declarada vale mais que apagar
    el("v-grande").textContent = T.falhou_g;
    el("v-linha").textContent = T.falhou_l;
    el("c-tempo").textContent = T.falhou_t;
    el("c-ceu").textContent = T.falhou_c;
  }
  function busca(){
    var url = "https://api.open-meteo.com/v1/forecast?latitude=" + lugar.lat + "&longitude=" + lugar.lon +
      "&current=temperature_2m,apparent_temperature,weather_code,wind_speed_10m,wind_gusts_10m,surface_pressure" +
      "&hourly=temperature_2m,apparent_temperature,precipitation_probability,wind_speed_10m,wind_gusts_10m,surface_pressure" +
      "&daily=temperature_2m_max,temperature_2m_min,apparent_temperature_max,apparent_temperature_min,wind_speed_10m_max,wind_gusts_10m_max,sunrise,sunset" +
      "&timezone=auto&forecast_days=2";
    fetch(url).then(function(r){ if (!r.ok) throw 0; return r.json(); }).then(function(d){
      lidoEm = Date.now();
      var dia = d.daily, cur = d.current;
      var agoraIso = cur.time;
      var horas = [];
      for (var i = 0; i < d.hourly.time.length && horas.length < 12; i++) {
        if (d.hourly.time[i] < agoraIso.slice(0,13)) continue;
        horas.push({ hora:d.hourly.time[i], t:Math.round(d.hourly.temperature_2m[i]),
          s:Math.round(d.hourly.apparent_temperature[i]),
          chuva:d.hourly.precipitation_probability[i] || 0,
          vento:Math.round(d.hourly.wind_speed_10m[i]), rajada:Math.round(d.hourly.wind_gusts_10m[i]),
          pressao:d.hourly.surface_pressure[i] });
      }
      var chuvaLogo = null, chuvaDepois = null;
      horas.forEach(function(h, idx){
        if (h.chuva >= 50) {
          if (idx <= 2 && !chuvaLogo) chuvaLogo = { p:h.chuva, hora:h.hora };
          else if (!chuvaDepois && !chuvaLogo) chuvaDepois = { p:h.chuva, hora:h.hora };
        }
      });
      var pressaoTend = horas.length > 3 ? Math.round((horas[3].pressao - cur.surface_pressure) * 10) / 10 : 0;
      tempo = { agora:Math.round(cur.temperature_2m), sensacao:Math.round(cur.apparent_temperature),
        tmax:Math.round(dia.temperature_2m_max[0]), tmin:Math.round(dia.temperature_2m_min[0]),
        smax:Math.round(dia.apparent_temperature_max[0]), smin:Math.round(dia.apparent_temperature_min[0]),
        vento:Math.round(dia.wind_speed_10m_max[0]), rajada:Math.round(dia.wind_gusts_10m_max[0]),
        ventoNow:Math.round(cur.wind_speed_10m), pressao:Math.round(cur.surface_pressure),
        pressaoTend:pressaoTend, horas:horas, chuvaLogo:chuvaLogo, chuvaDepois:chuvaDepois,
        nasce:hh(dia.sunrise[0]), poe:hh(dia.sunset[0]),
        solAcima: agoraIso > dia.sunrise[0] && agoraIso < dia.sunset[0] };
      var w = tempo;
      el("v-grande").textContent =
        w.chuvaLogo ? T.v_chuva : w.chuvaDepois ? T.v_seco_chuva :
        w.smax >= 30 ? T.v_calor : w.smin <= 3 ? T.v_frio : T.v_bom;
      var difere = Math.abs(w.agora - w.sensacao) >= 2;
      el("v-linha").textContent = lugar.nome + ": " + T.agora + " " + w.agora + "°C" +
        (difere ? " (" + T.sensacao + " " + w.sensacao + "°C)" : "") +
        ", " + T.max + " " + w.tmax + "°C, " + T.min + " " + w.tmin + "°C, " +
        T.vento_ate + " " + w.vento + " km/h.";
      el("v-chuva").textContent =
        w.chuvaLogo ? fmt(T.detalhe_sair_chuva, {p:w.chuvaLogo.p, h:hh(w.chuvaLogo.hora)}) :
        w.chuvaDepois ? fmt(T.detalhe_sair_seco, {h:hh(w.chuvaDepois.hora), p:w.chuvaDepois.p}) :
        T.sem_chuva + ".";
      el("c-tempo").textContent = T.agora + " " + w.agora + "°C · " + T.sensacao + " " + w.sensacao + "°C · " +
        T.max + " " + w.tmax + "°C (" + T.sensacao + " " + w.smax + "°C) · " + T.min + " " + w.tmin +
        "°C (" + T.sensacao + " " + w.smin + "°C) · " + T.vento_ate + " " + w.vento + " km/h.";
      el("c-ceu").textContent = fmt(T.ceu, {nasce:w.nasce, poe:w.poe});
      el("horas").innerHTML = horas.map(function(h){
        return '<div class="hora' + (h.chuva >= 50 ? " molhada" : "") + '"><div class="h">' + hh(h.hora) +
          '</div><div class="t">' + h.t + '°</div><div class="s">' + T.sensacao + " " + h.s + '°</div>' +
          '<div class="c">💧 ' + h.chuva + '%</div></div>';
      }).join("");
      idade(); mostraAtividade();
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
        if cid == "bolso":
            corpo, selo = c["bolso"], f'<span class="selo naodiz">{c["naodiz"]}</span>'
        elif cid == "rua":
            corpo, selo = c["rua"], f'<span class="selo naodiz">{c["naodiz"]}</span>'
        else:
            corpo, selo = "—", f'<span class="selo real">{c["real"]}</span>'
        cartoes += (f'<div class="cartao {cid}"><span class="nome">{nome}</span>{selo}'
                    f'<div class="linha" id="c-{cid}">{corpo}</div></div>')
    return PAGINA.substitute(
        css=CSS, navlinks=navlinks, langlinks=langlinks, footlinks=footlinks,
        cartoes=cartoes, js_textos=json.dumps(JS[lang], ensure_ascii=False),
        **{k: v for k, v in c.items() if isinstance(v, str)})

def gerar():
    return {lang: pagina(lang) for lang in SAIDAS}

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
