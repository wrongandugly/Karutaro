#!/usr/bin/env python3
"""Suíte WeatherFit PT/EN/JP: vigia, chuva com hora, sensação, umidade,
lugar visível, abas sair/bicicleta/cachorro/pesca/correr/secar roupa
com veredito+dica+números; sem banho, dormir, trânsito nem custo.
Data no topo: dia da semana, data e hora da leitura (14/12).
Próximos 5 dias: máxima, mínima, chuva com hora do pico e
veredito curto por dia (14/12).
Dica útil viva (15/12): sai o talismã; embaixo das abas de escolha
entra a dica da aba aberta lida do tempo na hora, com hora e dado
que a geraram — talismã/sorte/ficção não voltam.
Dias clicáveis + veredito hora em hora (15/12): hoje/amanhã/depois
trocam a página inteira; veredito do topo resume as viradas por
hora e cada hora carrega veredito curto — genérico do dia não volta.
Faixa atravessa a meia-noite (15/12): hoje mostra as próximas 12
horas entrando na madrugada — cortar às 23h não volta.
Céu em todas as abas (15/12): veredito por hora combina sensação
e céu (gelado e ensolarado), chuva manda sem enfeite; cada aba lê
o céu e secar roupa lê sol, umidade, vento e hora de recolher.
Neve de verdade (20/12): weather_code WMO de neve e snowfall
lidos — ícone, veredito da hora, dica de cada aba, tile/chip;
neve disfarçada de chuva não volta.
Segunda fonte + divergência (20/12): modelo ECMWF via Open-Meteo
lido ao lado; discordância neve/chuva nomeia as duas fontes;
fronteira precipitação até 2°C avisa pode virar neve sem
inventar. Ícone de neve é floco grande sozinho, sem nuvem —
não confunde com nublado."""
import os, subprocess, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
falhas = []
def confere(cond, msg):
    print(("ok  " if cond else "FALHA"), msg)
    if not cond: falhas.append(msg)
r = subprocess.run([sys.executable, os.path.join(RAIZ, "casa/weatherfit_linguas.py"), "--check"],
                   capture_output=True, text=True)
confere(r.returncode == 0, "vigia: PT/EN/JP em dia com o gerador")
def ler(p): return open(os.path.join(RAIZ, p), encoding="utf-8").read()
paginas = {"pt": ler("casa/weatherfit.html"), "en": ler("casa/en/weatherfit.html"),
           "ja": ler("casa/ja/weatherfit.html")}
marcadores = {
 "pt": ["sensação", "umidade", "Bicicleta", "Cuidado: está ventando", "Cachorro", "Pesca de rio e lago", "Secar roupa", "Gyoda, Saitama (padrão da casa)", "janela seca", "DICA DE AGORA", "Vai de blusa e casaco fechado, heim", "Lido às {h}", "muda quando o tempo muda", "Esfria depois: sensação cai pra {s}°C às {h}", "Escurece às {h}.", "segunda-feira", "HOJE E PRÓXIMOS 5 DIAS", "Toque num dia para ver a página dele", "amanhã", "VEREDITO DE {dia}", "DICA DESSE DIA", "gelado", "ameno", "ensolarado", "sol entre nuvens", "nublado", "céu limpo", "Gelado, mas ensolarado", "Sol bom em {n} das próximas horas", "céu: {ceu}", "talvez chuva", "Guarda-chuva na mão.", "neve forte", "Vai nevar: casaco, gorro e luva", "Neve: hoje não vai de bike", "NEVE · 12 H", "Fontes discordam", "pode virar neve", "Leitura de {dia}, {d} de {mes} de {ano}, às {h}"],
 "en": ["feels like", "humidity", "Bike", "Careful: it's windy", "Dog", "River and lake fishing", "Drying laundry", "Gyoda, Saitama (house default)", "dry window", "TIP FOR RIGHT NOW", "Read at {h}", "it changes when the weather changes", "It cools down later: feels-like drops to {s}°C at {h}", "Dark at {h}.", "TODAY AND NEXT 5 DAYS", "Tap a day to see its page", "tomorrow", "VERDICT FOR {dia}", "TIP FOR THAT DAY", "freezing", "mild", "sunny", "sun between clouds", "cloudy", "clear sky", "Freezing but sunny", "Good sun in {n} of the next hours", "sky: {ceu}", "maybe rain", "Umbrella in hand.", "heavy snow", "Snow coming: coat, hat and gloves", "Snow: skip the bike today", "SNOW · 12 H", "Sources disagree", "may turn to snow", "Reading from {dia}, {mes} {d}, {ano}, at {h}"],
 "ja": ["体感", "湿度", "自転車", "注意：風が強い", "犬", "川と湖の釣り", "洗濯物を干す", "行田・埼玉（家の初期値）", "乾いた時間帯", "今のヒント", "天気が変われば変わります", "あとで冷えます。{h}には体感{s}°Cまで下がります", "{h}に暗くなります。", "{ano}年{mes}{d}日（{dia}）{h}の読み取り", "今日と今後5日間", "日をタップするとその日のページに", "明日", "{dia}の判定", "その日のヒント", "凍える", "穏やか", "晴れ", "晴れ時々曇り", "曇り", "快晴", "凍えるけど晴れ", "今後{n}時間はいい日差し", "空：{ceu}", "雨かも", "傘を手に。", "大雪", "雪が降ります：コート、帽子、手袋を", "雪：今日は自転車をやめて", "雪・12時間", "情報源が割れています", "雪に変わるかも"],
}
for lang, html in paginas.items():
    for m in marcadores[lang]:
        confere(m in html, f"weatherfit/{lang} marcador {m!r}")
    confere("apparent_temperature" in html, f"weatherfit/{lang} pede sensação à fonte")
    confere("relative_humidity_2m" in html, f"weatherfit/{lang} pede umidade à fonte")
    confere('ORDEM = ["sair","bike","cachorro","pesca","correr","roupa"]' in html,
            f"weatherfit/{lang} ordem das abas")
    confere('class="dica-texto"' in html and 'id="dica-viva"' in html,
            f"weatherfit/{lang} dica viva embaixo das abas")
    confere(html.index('id="abas"') < html.index('id="dica-viva"') < html.index('id="atividade"'),
            f"weatherfit/{lang} sequência números, abas, dica, detalhe")
    confere("clausulaViva" in html and "dica_base" in html and "mostraDica" in html,
            f"weatherfit/{lang} dica nasce da hora com base declarada")
    confere("precipitation_probability" in html and "hourly=" in html,
            f"weatherfit/{lang} dado hora a hora")
    confere("precipitation_probability_max" not in html,
            f"weatherfit/{lang} sem chance máxima do dia disfarçada")
    confere("visibilitychange" in html and "15 * 60 * 1000" in html,
            f"weatherfit/{lang} atualiza ao voltar e a cada 15 min")
    confere("geocoding-api.open-meteo.com" in html, f"weatherfit/{lang} busca manual de lugar")
    confere("agx-build" in html and "2026-12-20-weatherfit-fonte2" in html,
            f"weatherfit/{lang} carimbo")
    confere("geral.slice(refGeral, refGeral + 12)" in html
            and "atravessando a meia-noite" in html,
            f"weatherfit/{lang} faixa de hoje atravessa a meia-noite, sem cortar às 23h")
    confere('id="data-hoje"' in html and "data_topo" in html and "dias_longos" in html,
            f"weatherfit/{lang} data no topo")
    confere("forecast_days=6" in html and "listaDias" in html and 'id="dias"' in html,
            f"weatherfit/{lang} hoje e próximos 5 dias da mesma fonte")
    confere("diaSel" in html and "renderiza" in html and 'b.className = "dia"' in html
            and "aria-pressed" in html,
            f"weatherfit/{lang} dias clicáveis trocam a página")
    confere("ceuHora" in html and "cloud_cover" in html and "is_day" in html
            and "solHoras" in html and "ceu_sair_sol_frio" in html
            and "ceu_bike_sol" in html and "ceu_dog_nublado" in html
            and "ceu_pesca_nublado" in html and "ceu_correr_sol" in html
            and "roupa_sol_horas" in html and "roupa_vento" in html,
            f"weatherfit/{lang} céu no veredito e em todas as abas, roupa lê sol/umidade/vento")
    confere("uv_index" in html and 'id="detalhes"' in html and 'id="v-temp"' in html
            and "iconeCeu" in html and "function cap(" in html,
            f"weatherfit/{lang} cara de app: hero, grade de detalhes com UV, ícone do céu, maiúscula")
    confere("CODIGOS_NEVE = [71, 73, 75, 77, 85, 86]" in html
            and "ehNeve" in html and "snowfall" in html and "snowfall_sum" in html
            and "hv_neve" in html and "tile_neve" in html and "neve_pico" in html
            and "sair_dica_neve" in html and "bike_dica_neve" in html
            and "dog_neve" in html and "pesca_dica_neve" in html
            and "correr_dica_neve" in html and "roupa_dica_neve" in html
            and "🌨️" in html,
            f"weatherfit/{lang} neve de verdade: código WMO, snowfall, ícone, abas, tile")
    confere("models=ecmwf_ifs025" in html and "avisoFonte2" in html
            and "fonte2_diverge_neve" in html and "fonte2_diverge_chuva" in html
            and "fonte2_fronteira" in html and 'id="v-fonte2"' in html
            and "tFria <= 2" in html,
            f"weatherfit/{lang} segunda fonte ECMWF, divergência nomeada, fronteira sem inventar")
    confere('if (ehNeve(codigo, neveCm)) return "❄️";' in html
            and "🌨️" not in html.split("function iconeCeu")[1].split("}")[0],
            f"weatherfit/{lang} ícone neve floco grande sozinho, sem nuvem")
    confere("vereditoHora" in html and "resumoHoras" in html and 'class="hv"' in html,
            f"weatherfit/{lang} veredito hora em hora, não genérico do dia")
    confere("dica_base_dia" in html and "cal_dia" in html and "rot_dia" in html,
            f"weatherfit/{lang} dia futuro declarado na dica, calendário e rótulo")
    for fora in ["talismã", "talisman", "お守り", "itens_aba", "mostraSorte",
                 "ficção rotulada", "labeled fiction", "ラベル付きフィクション",
                 "sorte do dia", "luck of the day", "今日の運"]:
        confere(fora not in html.lower(), f"weatherfit/{lang} sem {fora!r} (talismã saiu 15/12)")
    for proibido in ["maré", "tide", "潮汐", "índice de peixe", "fish index", "♨️", "🚗", "BOLSO", "POCKET", "STREET", "財布", "dormir_pesado", "dirigir_vento"]:
        confere(proibido not in html.lower(), f"weatherfit/{lang} sem {proibido!r}")
print("FALHAS:", falhas if falhas else "nenhuma")
sys.exit(1 if falhas else 0)
