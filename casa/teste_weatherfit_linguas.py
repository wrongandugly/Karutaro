#!/usr/bin/env python3
"""Suíte WeatherFit PT/EN/JP: vigia, chuva com hora, sensação, umidade,
lugar visível, abas sair/bicicleta/cachorro/pesca/correr/secar roupa
com veredito+dica+números; sem banho, dormir, trânsito nem custo.
Data no topo: dia da semana, data e hora da leitura (14/12).
Próximos 5 dias: máxima, mínima, chuva com hora do pico e
veredito curto por dia (14/12).
Sorte do dia por aba: talismã da atividade, semente data+aba,
FICÇÃO ROTULADA separada do veredito."""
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
 "pt": ["sensação", "umidade", "Bicicleta", "Cuidado: está ventando", "Cachorro", "Pesca de rio e lago", "Secar roupa", "Gyoda, Saitama (padrão da casa)", "janela seca", "FICÇÃO ROTULADA", "Talismã {aba} de hoje", "data mais a aba", "um sino que canta", "a isca da sorte", "um prendedor extra", "segunda-feira", "PRÓXIMOS 5 DIAS", "amanhã", "Guarda-chuva na mão.", "Leitura de {dia}, {d} de {mes} de {ano}, às {h}"],
 "en": ["feels like", "humidity", "Bike", "Careful: it's windy", "Dog", "River and lake fishing", "Drying laundry", "Gyoda, Saitama (house default)", "dry window", "LABELED FICTION", "talisman {aba}", "date plus the tab", "a bell that sings", "the lucky lure", "an extra clothespin", "NEXT 5 DAYS", "tomorrow", "Umbrella in hand.", "Reading from {dia}, {mes} {d}, {ano}, at {h}"],
 "ja": ["体感", "湿度", "自転車", "注意：風が強い", "犬", "川と湖の釣り", "洗濯物を干す", "行田・埼玉（家の初期値）", "乾いた時間帯", "ラベル付きフィクション", "日付にタブを足して", "よく鳴るベル", "幸運のルアー", "予備の洗濯ばさみ", "{ano}年{mes}{d}日（{dia}）{h}の読み取り", "今後5日間", "明日", "傘を手に。"],
}
for lang, html in paginas.items():
    for m in marcadores[lang]:
        confere(m in html, f"weatherfit/{lang} marcador {m!r}")
    confere("apparent_temperature" in html, f"weatherfit/{lang} pede sensação à fonte")
    confere("relative_humidity_2m" in html, f"weatherfit/{lang} pede umidade à fonte")
    confere('ORDEM = ["sair","bike","cachorro","pesca","correr","roupa"]' in html,
            f"weatherfit/{lang} ordem das abas")
    confere('class="dica"' in html, f"weatherfit/{lang} dica do dia na aba")
    confere("precipitation_probability" in html and "hourly=" in html,
            f"weatherfit/{lang} dado hora a hora")
    confere("precipitation_probability_max" not in html,
            f"weatherfit/{lang} sem chance máxima do dia disfarçada")
    confere("visibilitychange" in html and "15 * 60 * 1000" in html,
            f"weatherfit/{lang} atualiza ao voltar e a cada 15 min")
    confere("geocoding-api.open-meteo.com" in html, f"weatherfit/{lang} busca manual de lugar")
    confere("agx-build" in html and "2026-12-14-weatherfit-5dias" in html,
            f"weatherfit/{lang} carimbo")
    confere('id="data-hoje"' in html and "data_topo" in html and "dias_longos" in html,
            f"weatherfit/{lang} data no topo")
    confere("forecast_days=6" in html and "proximosDias" in html and 'id="dias"' in html,
            f"weatherfit/{lang} próximos 5 dias da mesma fonte")
    confere("itens_aba" in html and "mostraSorte" in html and "semente + ORDEM.indexOf(id)" in html,
            f"weatherfit/{lang} sorte por aba, semente data+aba")
    confere('"itens":' not in html, f"weatherfit/{lang} sem lista genérica de sorte")
    for aba in ["sair", "bike", "cachorro", "pesca", "correr", "roupa"]:
        confere(f'"{aba}": [' in html, f"weatherfit/{lang} talismãs da aba {aba}")
    for proibido in ["maré", "tide", "潮汐", "índice de peixe", "fish index", "♨️", "🚗", "BOLSO", "POCKET", "STREET", "財布", "dormir_pesado", "dirigir_vento"]:
        confere(proibido not in html.lower(), f"weatherfit/{lang} sem {proibido!r}")
print("FALHAS:", falhas if falhas else "nenhuma")
sys.exit(1 if falhas else 0)
