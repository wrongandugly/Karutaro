#!/usr/bin/env python3
"""Vigia do placar público: página viva, não retrato velho.

Falha se PT/EN/JP divergirem das fontes agregadas (JVGT mais
recente não queimado, documentos/placar.json e última corrida de
texto), se a leva queimada voltar como prova atual, se ausência
virar zero ou se a parcial de texto perder data/denominador/Wilson.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import placar_pagina as pagina

falhas = []


def confere(cond, msg):
    print(("ok  " if cond else "FALHA"), msg)
    if not cond:
        falhas.append(msg)


esperado = pagina.gerar()
paginas = {lang: caminho.read_text(encoding="utf-8")
           for lang, caminho in pagina.PAGINAS.items()}
for lang, html_atual in paginas.items():
    confere(html_atual == esperado[lang],
            f"placar/{lang} em dia com as fontes")
    confere(pagina.INICIO in html_atual and pagina.FIM in html_atual,
            f"placar/{lang} bloco dinâmico marcado")
    confere("Nenhuma nota de modelo" not in html_atual
            and "No model score published yet" not in html_atual
            and "モデルの点数はまだ公開されていません" not in html_atual,
            f"placar/{lang} sem nota velha de texto")
    confere("None%" not in html_atual,
            f"placar/{lang} ausência nunca vira None%")

jvgt = pagina.carrega_jvgt()
documentos = pagina.carrega_documentos()
texto_data, texto_linhas = pagina.carrega_texto()
for lang, html_atual in paginas.items():
    confere(str(jvgt["_fotos"]) in html_atual
            and str(jvgt["_perguntas"]) in html_atual
            and str(jvgt["_armadilhas"]) in html_atual,
            f"placar/{lang} contagens JVGT atuais")
    confere(pagina._data(documentos["meta"]["data"], lang) in html_atual,
            f"placar/{lang} data de documentos atual")
    confere(pagina._data(texto_data, lang) in html_atual,
            f"placar/{lang} data da parcial de texto")
    for celulas in texto_linhas:
        respondidas = pagina._respondidas_texto(celulas[3])
        confere(celulas[1] in html_atual
                and f"{respondidas}/300" in html_atual,
                f"placar/{lang} parcial {celulas[1]} com denominador")
    confere("Wilson" in html_atual,
            f"placar/{lang} faixa de Wilson declarada")

# Ausência total no JVGT aparece como —, nunca como 0 invenções.
for modelo, condicoes in jvgt["resumo"].items():
    for condicao, dados in condicoes.items():
        if dados.get("ausencia") and not dados.get(
                "respondiveis_respondidas"):
            for lang, html_atual in paginas.items():
                linha = re.search(
                    re.escape(modelo) + r".*?</tr>", html_atual, re.S)
                confere(bool(linha) and "—" in linha.group(0),
                        f"placar/{lang} ausência de {modelo} sem zero")

print("FALHAS:", falhas if falhas else "nenhuma")
sys.exit(1 if falhas else 0)
