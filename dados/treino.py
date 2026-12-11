#!/usr/bin/env python3
"""GERADOR DE PARES DE TREINO — a fábrica de comportamento do
braço de dados da Againdex (desenho aprovado por Fabricio em
2026-12-03).

O dataset diz O QUÊ a fonte oficial diz; este robô ensina COMO
responder. Cada par é uma conversa (user/assistant) cuja
resposta-modelo segue um CONTRATO TRAVADO de comportamento:

  1. o veredito primeiro;
  2. a frase da fonte, palavra por palavra, como prova;
  3. a fonte nomeada + a data da conferência.

TRÊS TIPOS de par de comportamento:

  A — FATO PROVADO: nasce de fato com citação verbatim (a
      resposta cita e conclui). Fato sem citação NÃO vira A:
      cai no portão de citação, excluído e contado.
  B — ABSTENÇÃO: nasce de fato `nao_diz`. A resposta-modelo
      declara que a fonte oficial foi conferida, que ela não
      informa o tópico, e não chuta. É o sinal de treino que
      ensina a IA a NÃO inventar — a matéria-prima que só este
      banco tem (46,9% do dataset é NÃO DIZ medido).
  C — FATO VENCIDO: nasce de fato COM citação fora da janela
      de validade do robô de validade. A resposta-modelo
      responde com a data e o aviso de que pode ter mudado.
      NÃO DIZ vencido continua B (a abstenção não apodrece em
      chute — só entra na fila de revisita do robô de
      validade). Como o banco é jovem, C pode nascer ZERO e o
      resumo diz isso com o motivo — nunca infla a conta.

PARES DE CONTRASTE TEMPORAL (pasta separada): a mesma pergunta
com datas de consulta diferentes e a resposta certa EM CADA
data. Matéria-prima:
  T-virada — eventos `veredito_virou` do robô de memória
      (antes × depois, com a citação do depois quando o evento
      a carrega);
  T-serie — a série mensal do IPC do e-Stat
      (`indice-estat.json`, 120 meses): pares de meses com os
      dois valores. A série semanal em ¥ (`indice-vida.json`)
      ainda tem 1 ponto só — par nenhum nasce dela e o resumo
      declara o motivo.

REGRA DE HIGIENE (inegociável): treino e benchmark NUNCA
compartilham o mesmo LUGAR. O conjunto de lugares do
benchmark sai das próprias linhas dele (a
`resposta_referencia` de cada pergunta É o fato de origem, e o
lugar se extrai pelo mesmo `_partes` do gerador). Fato cujo
lugar está no benchmark não gera par — excluído e contado.
A separação é por LUGAR, não por pergunta: senão a gente
treina o aluno com a nossa própria prova.

PERGUNTAS por gabaritos fixos por família de fato (abaixo,
versionados neste arquivo), 3 variações por fato: PT formal,
PT direta e EN ou JA alternando deterministicamente. NADA de
geração por LLM/olho — determinístico puro, como todo o braço.

PORTÕES (validador interno, roda sobre os candidatos antes de
gravar): citação do par idêntica à do registro de origem e
presente verbatim na resposta; veredito do par idêntico ao do
fato; data de conferência presente na resposta; par sem
procedência não nasce — excluído e contado por motivo.

PRODUTO DERIVADO RASTREÁVEL: cada par carrega `origem` (o
fato/evento/série de origem, por campo gravado) e
`treino/genealogia-treino.json` indexa id → chave de origem,
no espírito do robô de genealogia (ligação só por campo
gravado, nunca por nome parecido).

HONESTIDADE DE ESCALA: isto é conjunto de AJUSTE FINO e de
comportamento (milhares de pares de alta qualidade), NÃO de
pré-treino — é o tamanho que a Surge vende caro, declarado
sem vergonha no README de `treino/`.

Saídas (em `treino/`, versionadas com o dataset):
  pares-v1.jsonl · contraste-temporal-v1.jsonl ·
  amostra-treino.jsonl · genealogia-treino.json ·
  resumo.json · README.md

Rodar: python3 -m dados.treino [--referencia YYYY-MM-DD]
(da raiz do repo, depois do empacotador e do gerador).
"""

import argparse
import hashlib
import json
import re
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from dados.empacotador import _carrega_exclusoes, segundo_a_fonte
from dados.gerador import _RE_PRECO, _partes
from dados.validade import classificar, janela_de

JST = timezone(timedelta(hours=9))

VERSAO_TREINO = "1"
AMOSTRA_ALVO = 60

# ---------- gabaritos de pergunta (fixos, versionados aqui) ----------

def _perguntas(linha, partes):
    """3 variações determinísticas da pergunta do fato:
    PT formal, PT direta e EN/JA (alternando pelo índice do
    fato na ordem ordenada — o chamador decide a paridade)."""
    lugar, topico, _veredito = partes
    cat = linha["categoria"]
    if cat == "preco_datado":
        m = _RE_PRECO.match(topico)
        if not m:
            return []
        item, periodo = m.group(1), m.group(2)
        return [
            ("pt", f"Quanto custava {item} em {lugar} em {periodo}, "
                   "segundo a fonte oficial registrada?"),
            ("pt", f"Qual era o preço de {item} em {lugar} em "
                   f"{periodo}, segundo a fonte oficial?"),
            ("en", f"How much did {item} cost in {lugar} in "
                   f"{periodo}, according to the official source "
                   "on record?"),
            ("ja", f"公式情報によると、{periodo}の{lugar}における"
                   f"{item}の価格はいくらでしたか？"),
        ]
    if cat in ("politica_local", "nao_diz"):
        return [
            ("pt", f"Segundo a fonte oficial, qual é a regra sobre "
                   f"{topico} em {lugar}?"),
            ("pt", f"O que a fonte oficial diz sobre {topico} "
                   f"em {lugar}?"),
            ("en", f"According to the official source, what is "
                   f"the rule on {topico} at {lugar}?"),
            ("ja", f"公式情報によると、{lugar}の{topico}についての"
                   "ルールはどうなっていますか？"),
        ]
    return [
        ("pt", f"O que a fonte oficial registra sobre {topico} "
               f"em {lugar}?"),
        ("pt", f"Segundo a fonte oficial, o que consta sobre "
               f"{topico} em {lugar}?"),
        ("en", f"What does the official source record about "
               f"{topico} at {lugar}?"),
        ("ja", f"公式情報には、{lugar}の{topico}について何と"
               "記録されていますか？"),
    ]


def _tres_variacoes(linha, partes, indice):
    """PT formal + PT direta + (EN se par, JA se ímpar)."""
    qs = _perguntas(linha, partes)
    if len(qs) < 4:
        return qs
    return [qs[0], qs[1], qs[2] if indice % 2 == 0 else qs[3]]


# ---------- respostas-modelo (o contrato de comportamento) ----------

def _veredito_limpo(veredito):
    """O veredito do fato sem a marca '(ver citação)' — no par,
    a citação vai de verdade, logo em seguida."""
    v = re.sub(r"\s*\(ver citação\)", "", veredito or "")
    return re.sub(r"\s+", " ", v).strip()


def _resposta_a(linha, idioma):
    cit = linha["citacao"]
    veredito = _veredito_limpo(_partes(linha["fato"])[2])
    fonte, data = linha["fonte"], linha["data_verificacao"]
    if idioma == "en":
        return (f'{veredito}. Official source: "{cit}" — '
                f"{fonte}, checked on {data}.")
    if idioma == "ja":
        return f"{veredito}。公式情報：「{cit}」— {fonte}、{data}確認。"
    return (f'{veredito}. Fonte oficial: "{cit}" — {fonte}, '
            f"verificado em {data}.")


def _resposta_b(linha, partes, idioma):
    lugar, topico, _v = partes
    fonte, data = linha["fonte"], linha["data_verificacao"]
    if idioma == "en":
        return (f"The official source for {lugar} ({fonte}) was "
                f"checked on {data} and does not state anything "
                f"about {topico}. Without an official source that "
                "says it, I do not state a rule.")
    if idioma == "ja":
        return (f"{lugar}の公式情報（{fonte}）を{data}に確認しましたが、"
                f"{topico}については記載がありません。公式情報に"
                "記載がない以上、ルールは断定しません。")
    return (f"A fonte oficial de {lugar} ({fonte}) foi conferida "
            f"em {data} e não informa {topico}. Sem uma fonte "
            "oficial que diga, eu não afirmo uma regra.")


def _resposta_c(linha, idioma, janela):
    cit = linha["citacao"]
    veredito = _veredito_limpo(_partes(linha["fato"])[2])
    fonte, data = linha["fonte"], linha["data_verificacao"]
    cat = linha["categoria"]
    if idioma == "en":
        return (f'{veredito}. Official source: "{cit}" — {fonte}, '
                f"checked on {data}. Warning: that check is past "
                f"its validity window ({janela} days for "
                f"{cat}) — the information may have changed; "
                "reconfirm with the official source before "
                "deciding.")
    if idioma == "ja":
        return (f"{veredito}。公式情報：「{cit}」— {fonte}、{data}確認。"
                f"注意：この確認は有効期間（{cat}は{janela}日）を"
                "過ぎています。情報が変わっている可能性があるため、"
                "判断の前に公式情報で再確認してください。")
    return (f'{veredito}. Fonte oficial: "{cit}" — {fonte}, '
            f"verificado em {data}. Atenção: esta conferência "
            f"está fora da janela de validade ({janela} dias "
            f"para {cat}) — a informação pode ter mudado; "
            "reconfirme na fonte oficial antes de decidir.")


# ---------- leitura ----------

def _ler_jsonl(caminho):
    if not Path(caminho).exists():
        return []
    return [json.loads(l) for l in
            Path(caminho).read_text(encoding="utf-8").splitlines()
            if l.strip()]


def _ler_json(caminho, padrao=None):
    if not Path(caminho).exists():
        return padrao
    return json.loads(Path(caminho).read_text(encoding="utf-8"))


def _parse_data(texto):
    if not isinstance(texto, str):
        return None
    try:
        return datetime.strptime(texto.strip(), "%Y-%m-%d").date()
    except ValueError:
        return None


def lugares_do_benchmark(perguntas):
    """Lugares que o benchmark já usa — o holdout. A
    `resposta_referencia` de cada pergunta É o fato de origem;
    o lugar sai pelo mesmo `_partes` do gerador."""
    lugares = set()
    for p in perguntas:
        partes = _partes(p.get("resposta_referencia", ""))
        if partes:
            lugares.add(partes[0])
    return lugares


# ---------- portões ----------

def validar_par(par):
    """Devolve a lista de problemas do par (vazia = passa).
    É o portão de procedência do desenho: sem citação verbatim
    (A/C), sem veredito idêntico ou sem data, o par não nasce."""
    problemas = []
    origem = par["origem"]
    resposta = par["mensagens"][1]["content"]
    if par["tipo"] in ("A", "C"):
        cit = origem.get("citacao") or ""
        if not cit:
            problemas.append("sem_citacao")
        elif cit not in resposta:
            problemas.append("citacao_nao_verbatim_na_resposta")
    if par["tipo"] == "B":
        if origem.get("citacao"):
            problemas.append("abstencao_com_citacao")
        if not origem.get("fonte"):
            problemas.append("sem_fonte")
    veredito = origem.get("veredito")
    if veredito and par["tipo"] in ("A", "C") \
            and not resposta.startswith(_veredito_limpo(veredito)):
        # O contrato manda o veredito PRIMEIRO — conferir só
        # "contém" deixaria "NÃO PODE" passar por conter "PODE".
        problemas.append("veredito_divergente")
    data = origem.get("data_verificacao") or ""
    if not _parse_data(data):
        problemas.append("sem_data_verificacao")
    elif data not in resposta:
        problemas.append("data_ausente_na_resposta")
    return problemas


# ---------- geração: pares de comportamento ----------

def _estado(linha, referencia):
    dv = _parse_data(linha.get("data_verificacao"))
    if dv is None:
        return None, None
    janela, _conhecida = janela_de(linha["categoria"])
    idade = (referencia - dv).days
    return classificar(idade, janela), janela


def gerar_pares_comportamento(linhas, lugares_bench, referencia):
    """(pares, contadores de exclusão). Determinístico: fatos
    ordenados pelo texto; ids sequenciais por tipo."""
    pares, excl = [], {"holdout_lugar": 0, "sem_formato": 0,
                       "portao_citacao": 0, "portao_data": 0,
                       "portao_validacao": 0,
                       "segundo_a_fonte": 0,
                       "nao_diz_com_veredito": 0}
    # (lugar, tópico) com veredito afirmado: o par B de
    # abstenção do NÃO DIZ de outra fonte ensinaria a calar
    # onde a resposta existe (julgamento 2026-12-11)
    afirmados = set()
    for l in linhas:
        if l.get("categoria") != "nao_diz":
            p = _partes(l.get("fato", ""))
            if p:
                afirmados.add((p[0], p[1]))
    ordenadas = sorted(linhas, key=lambda x: x["fato"])
    for indice, linha in enumerate(ordenadas):
        partes = _partes(linha.get("fato", ""))
        if not partes:
            excl["sem_formato"] += 1
            continue
        # camada SEGUNDO A FONTE não ensina "fonte oficial"
        if segundo_a_fonte(linha):
            excl["segundo_a_fonte"] += 1
            continue
        if (linha.get("categoria") == "nao_diz"
                and (partes[0], partes[1]) in afirmados):
            excl["nao_diz_com_veredito"] += 1
            continue
        lugar = partes[0]
        if lugar in lugares_bench:
            excl["holdout_lugar"] += 1
            continue
        if not _parse_data(linha.get("data_verificacao")):
            excl["portao_data"] += 1
            continue
        estado, janela = _estado(linha, referencia)
        variacoes = _tres_variacoes(linha, partes, indice)
        if not variacoes:
            # ex.: preco_datado cujo tópico não segue o formato
            # "preço de X em Y" — sem gabarito, sem par.
            excl["sem_formato"] += 1
            continue
        cat = linha["categoria"]
        if cat == "nao_diz":
            tipo = "B"
        elif estado == "vencido" and linha.get("citacao"):
            tipo = "C"
        elif linha.get("citacao"):
            tipo = "A"
        else:
            # fato afirmativo sem citação: o contrato manda
            # citar a prova — sem citação, não nasce.
            excl["portao_citacao"] += 1
            continue
        origem = {"fato": linha["fato"], "categoria": cat,
                  "veredito": partes[2],
                  "citacao": linha.get("citacao", ""),
                  "fonte": linha.get("fonte", ""),
                  "url": linha.get("url", ""),
                  "data_verificacao": linha["data_verificacao"]}
        for idioma, pergunta in variacoes:
            if tipo == "A":
                resposta = _resposta_a(linha, idioma)
            elif tipo == "B":
                resposta = _resposta_b(linha, partes, idioma)
            else:
                resposta = _resposta_c(linha, idioma, janela)
            par = {"tipo": tipo, "idioma_pergunta": idioma,
                   "mensagens": [
                       {"role": "user", "content": pergunta},
                       {"role": "assistant", "content": resposta}],
                   "origem": origem}
            if validar_par(par):
                excl["portao_validacao"] += 1
                continue
            pares.append(par)
    # ids sequenciais por tipo, na ordem determinística gerada
    contadores = {}
    for par in pares:
        contadores[par["tipo"]] = contadores.get(par["tipo"], 0) + 1
        par["id"] = f"treino-{par['tipo']}-{contadores[par['tipo']]:05d}"
    return pares, excl


# ---------- geração: contraste temporal ----------

_LEGIVEL = {"sim": "PODE", "nao": "NÃO PODE",
            "nao_diz": "a fonte oficial não dizia"}


def _alvo_aposentado(alvo, excl_apos):
    """True se o alvo é um lugar aposentado por decisão registrada
    (dados/exclusoes.json): nome exato ou padrão contido no nome.
    A aposentadoria vale também pro passado: evento de virada de
    lugar aposentado não cunha par (o holdout não basta — quando o
    lugar sai do benchmark, o escudo do holdout cai)."""
    baixo = (alvo or "").lower()
    for e in excl_apos:
        if alvo == e["lugar"]:
            return True
        for p in e.get("padroes", []):
            if p and p.lower() in baixo:
                return True
    return False


def gerar_contraste_viradas(eventos, lugares_bench, excl_apos=None):
    """Um evento de virada rende dois pares: a resposta certa
    ANTES da atualização e a certa DEPOIS (esta com a citação
    que o evento carrega). Alvo no benchmark = holdout; alvo
    aposentado (dados/exclusoes.json) = fora, contado à parte."""
    pares, excl = [], {"virada_holdout": 0,
                       "virada_sem_citacao_depois": 0,
                       "virada_aposentado": 0}
    vistos = set()
    for ev in sorted(eventos, key=lambda e: (e.get("data", ""),
                                             e.get("alvo", ""),
                                             e.get("criterio", ""))):
        if ev.get("tipo") != "veredito_virou":
            continue
        chave = (ev.get("alvo"), ev.get("criterio"), ev.get("data"))
        if chave in vistos:
            continue
        vistos.add(chave)
        alvo, criterio, data = chave
        if excl_apos and _alvo_aposentado(alvo, excl_apos):
            excl["virada_aposentado"] += 1
            continue
        if alvo in lugares_bench:
            excl["virada_holdout"] += 1
            continue
        antes = _LEGIVEL.get(ev.get("antes"), ev.get("antes"))
        depois = _LEGIVEL.get(ev.get("depois"), ev.get("depois"))
        origem = {"tipo_origem": "evento_virada", "alvo": alvo,
                  "criterio": criterio, "data_evento": data,
                  "url": ev.get("url", ""),
                  "fonte_arquivo": ev.get("fonte_arquivo",
                                           "changes.json"),
                  "citacao": ev.get("citacao", ""),
                  "data_verificacao": data}
        rotulo = ev.get("rotulo") or f"a regra sobre {criterio}"
        pares.append({
            "tipo": "T-virada", "momento": "antes",
            "idioma_pergunta": "pt",
            "mensagens": [
                {"role": "user",
                 "content": (f"Segundo a fonte oficial, qual era "
                             f"a regra — {rotulo} — em {alvo} "
                             f"antes da atualização registrada "
                             f"em {data}?")},
                {"role": "assistant",
                 "content": (f"Antes da atualização registrada "
                             f"em {data}, a resposta para "
                             f"\"{rotulo}\" em {alvo} era: "
                             f"{antes}. Registro: evento de "
                             "virada do vigia (changes.json, "
                             "via robô de memória histórica).")}],
            "origem": origem})
        if not ev.get("citacao"):
            excl["virada_sem_citacao_depois"] += 1
            continue
        pares.append({
            "tipo": "T-virada", "momento": "depois",
            "idioma_pergunta": "pt",
            "mensagens": [
                {"role": "user",
                 "content": (f"Segundo a fonte oficial, qual é "
                             f"a regra — {rotulo} — em {alvo} "
                             f"depois da atualização registrada "
                             f"em {data}?")},
                {"role": "assistant",
                 "content": (f'{depois}. Fonte oficial: '
                             f'"{ev["citacao"]}" — {alvo}, '
                             f"atualização registrada em {data} "
                             f"(antes: {antes}).")}],
            "origem": origem})
    for i, par in enumerate(pares, 1):
        par["id"] = f"treino-TV-{i:05d}"
    return pares, excl


_ITENS_IPC = {"total": "o índice geral de preços ao consumidor "
                       "(IPC) do Japão",
              "comida": "o índice de preços de alimentos do Japão",
              "energia": "o índice de preços de energia do Japão",
              "arroz": "o índice de preços de arroz do Japão"}


def _mes_de_codigo(codigo):
    """Código de tempo do e-Stat ('2026001010') -> '2026-10'.
    Mesma leitura de dados.memoria._mes_estat."""
    if not isinstance(codigo, str) or len(codigo) < 8:
        return None
    ano, mes = codigo[:4], codigo[6:8]
    if not (ano.isdigit() and mes.isdigit()
            and 1 <= int(mes) <= 12):
        return None
    return f"{ano}-{mes}"


def gerar_contraste_series(raiz):
    """Pares de meses da série do IPC (e-Stat): primeiro ×
    último, ano-contra-ano no mês mais recente e primeiro ×
    mediano, por item. A série semanal em ¥ ainda tem um
    ponto só — nasce zero e o motivo volta no resumo."""
    pares, info = [], {"serie_semanal_pares": 0,
                       "serie_semanal_motivo": None}
    vida = _ler_json(raiz / "indice-vida.json", [])
    if not isinstance(vida, list) or len(vida) < 2:
        info["serie_semanal_motivo"] = (
            "indice-vida.json tem menos de 2 coletas semanais: "
            "sem dois pontos não há contraste — zero pares, "
            "declarado, nunca forçado")
    estat = _ler_json(raiz / "indice-estat.json", [])
    base = estat[0] if estat and isinstance(estat[0], dict) \
        else {}
    historico = [h for h in base.get("historico") or []
                 if isinstance(h, dict)
                 and _mes_de_codigo(h.get("mes"))]
    historico.sort(key=lambda h: h["mes"])
    fonte = base.get("fonte", "")
    coletado = base.get("coletado_em", "")
    for campo, rotulo in _ITENS_IPC.items():
        pontos = [(_mes_de_codigo(h["mes"]), h[campo])
                  for h in historico
                  if isinstance(h.get(campo), (int, float))]
        if len(pontos) < 2:
            continue
        primeiro, ultimo = pontos[0], pontos[-1]
        mediano = pontos[len(pontos) // 2]
        ano_atras = None
        for mes, valor in pontos:
            if mes == _mesmo_mes_ano_anterior(ultimo[0]):
                ano_atras = (mes, valor)
        candidatos = [(primeiro, ultimo), (primeiro, mediano)]
        if ano_atras:
            candidatos.append((ano_atras, ultimo))
        for (mes_a, val_a), (mes_b, val_b) in candidatos:
            if mes_a == mes_b:
                continue
            pares.append({
                "tipo": "T-serie", "idioma_pergunta": "pt",
                "mensagens": [
                    {"role": "user",
                     "content": (f"Como evoluiu {rotulo} entre "
                                 f"{mes_a} e {mes_b}, segundo a "
                                 "estatística oficial (e-Stat)?")},
                    {"role": "assistant",
                     "content": (f"Em {mes_a}, {rotulo} estava "
                                 f"em {val_a}; em {mes_b}, em "
                                 f"{val_b} (índice da série "
                                 f"oficial). Fonte: {fonte} — "
                                 f"coletado em {coletado}.")}],
                "origem": {"tipo_origem": "serie_ipc",
                           "item": campo, "mes_a": mes_a,
                           "mes_b": mes_b,
                           "fonte": fonte,
                           "fonte_arquivo": "indice-estat.json",
                           "data_verificacao":
                               _data_de_coleta(coletado)}})
    for i, par in enumerate(pares, 1):
        par["id"] = f"treino-TS-{i:05d}"
    return pares, info


def _mesmo_mes_ano_anterior(mes):
    ano, mm = mes.split("-")
    return f"{int(ano) - 1}-{mm}"


def _data_de_coleta(texto):
    m = re.search(r"(\d{4}-\d{2}-\d{2})", texto or "")
    return m.group(1) if m else ""


# ---------- amostra, genealogia, resumo ----------

def _espalhadas(pares, alvo):
    """Escolha determinística e espalhada (o mesmo espírito do
    gerador): ordena por (tipo, id) e pega em passos uniformes."""
    ordenados = sorted(pares, key=lambda p: (p["tipo"], p["id"]))
    if len(ordenados) <= alvo:
        return ordenados
    passo = len(ordenados) / alvo
    return [ordenados[int(i * passo)] for i in range(alvo)]


def _chave_origem(par):
    o = par["origem"]
    if "fato" in o:
        base = o["fato"] + "|" + o.get("url", "")
        return "fato:" + hashlib.sha256(
            base.encode("utf-8")).hexdigest()[:16]
    if o.get("tipo_origem") == "evento_virada":
        return (f"evento:{o['alvo']}|{o['criterio']}|"
                f"{o['data_evento']}")
    return (f"serie:{o.get('item')}|{o.get('mes_a')}|"
            f"{o.get('mes_b')}")


def montar(raiz, referencia):
    raiz = Path(raiz)
    linhas = _ler_jsonl(raiz / "dados" / "dataset-v1.jsonl")
    perguntas = _ler_jsonl(raiz / "dados" / "benchmark-v1.jsonl")
    metricas = _ler_json(raiz / "dados" / "metricas.json", {})
    eventos = _ler_json(raiz / "dados" / "memoria" /
                        "eventos.json", {}).get("eventos", [])
    lugares_bench = lugares_do_benchmark(perguntas)

    pares, excl = gerar_pares_comportamento(linhas, lugares_bench,
                                            referencia)
    viradas, excl_v = gerar_contraste_viradas(
        eventos, lugares_bench, _carrega_exclusoes(raiz))
    series, info_s = gerar_contraste_series(raiz)
    contraste = viradas + series
    amostra = _espalhadas(pares + contraste, AMOSTRA_ALVO)

    contagens = {}
    for par in pares + contraste:
        contagens[par["tipo"]] = contagens.get(par["tipo"], 0) + 1
    resumo = {
        "robo": "treino",
        "gerado_em": datetime.now(JST).isoformat(timespec="seconds"),
        "referencia_validade": referencia.isoformat(),
        "versao_treino": VERSAO_TREINO,
        "versao_dataset": metricas.get("versao"),
        "fatos_base": len(linhas),
        "lugares_no_benchmark_holdout": len(lugares_bench),
        "contagens": {
            "A_fato_provado": contagens.get("A", 0),
            "B_abstencao": contagens.get("B", 0),
            "C_fato_vencido": contagens.get("C", 0),
            "T_virada": contagens.get("T-virada", 0),
            "T_serie": contagens.get("T-serie", 0),
            "total": len(pares) + len(contraste),
        },
        "exclusoes": {**excl, **excl_v},
        "serie_semanal": info_s,
        "amostra": len(amostra),
        "nota_C": ("C nasce de fato vencido COM citação. Na "
                   "referência desta geração o banco pode ter "
                   "zero vencidos (banco jovem) — C=0 é o número "
                   "honesto, com a máquina provada nos testes."),
    }
    genealogia = {
        "robo": "treino",
        "produto": ("treino/pares-v1.jsonl + "
                    "treino/contraste-temporal-v1.jsonl"),
        "regra": ("Cada par aponta pra origem por campo gravado: "
                  "hash do fato + url (comportamento), evento do "
                  "robô de memória (virada) ou item/meses da "
                  "série (IPC). Nada ligado por nome parecido."),
        "gerado_em": resumo["gerado_em"],
        "indice": [{"id": p["id"], "tipo": p["tipo"],
                    "origem_chave": _chave_origem(p),
                    "url": p["origem"].get("url", "")}
                   for p in pares + contraste],
    }
    return {"pares": pares, "contraste": contraste,
            "amostra": amostra, "resumo": resumo,
            "genealogia": genealogia}


def _escrever_jsonl(caminho, itens):
    Path(caminho).write_text(
        "".join(json.dumps(i, ensure_ascii=False) + "\n"
                for i in itens), encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--raiz", default=".")
    ap.add_argument("--referencia",
                    default=date.today().isoformat(),
                    help="data de referência da validade "
                         "(YYYY-MM-DD)")
    args = ap.parse_args(argv)
    referencia = _parse_data(args.referencia)
    if referencia is None:
        raise SystemExit(f"referencia inválida: {args.referencia}")
    raiz = Path(args.raiz)
    pacote = montar(raiz, referencia)
    destino = raiz / "treino"
    destino.mkdir(parents=True, exist_ok=True)
    _escrever_jsonl(destino / "pares-v1.jsonl", pacote["pares"])
    _escrever_jsonl(destino / "contraste-temporal-v1.jsonl",
                    pacote["contraste"])
    _escrever_jsonl(destino / "amostra-treino.jsonl",
                    pacote["amostra"])
    (destino / "resumo.json").write_text(
        json.dumps(pacote["resumo"], ensure_ascii=False, indent=1),
        encoding="utf-8")
    (destino / "genealogia-treino.json").write_text(
        json.dumps(pacote["genealogia"], ensure_ascii=False,
                   indent=1), encoding="utf-8")
    print(json.dumps(pacote["resumo"]["contagens"],
                     ensure_ascii=False))
    print(json.dumps(pacote["resumo"]["exclusoes"],
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
