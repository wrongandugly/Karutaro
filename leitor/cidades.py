#!/usr/bin/env python3
"""CIDADES — o MOLDE do leitor de cidades (Frente 2 da expansão
de leitores, 2026-12-03).

O que é: a generalização do leitor de procedimentos pra
qualquer município. Onde procedimentos/coleta.py nasceu com o
registro de fontes de um piloto (órgãos nacionais + a cidade
do teste), este molde recebe o registro POR CIDADE:

    {
      "cidade": "Exemplópolis",
      "dominio": "www.city.exemplo.lg.jp",
      "temas": ["mudanca", "lixo", "my_number"]
    }

e um PLANO no mesmo formato do piloto (itens com a citação
esperada, o nível 'local' e o tema), executado sobre o NÚCLEO
compartilhado (leitor/nucleo.py): só página oficial do domínio
registrado, citação verbatim conferida ao vivo, NÃO DIZ sem
prova, estaciona-e-segue. O esquema do fato é o MESMO da
família procedimentos (o empacotador já o conhece) acrescido
do campo 'cidade' e do 'tema'.

Os temas do piloto (os que o desenho aprovou):
  - mudanca    — 転入・転居・転出 no balcão da cidade (prazos,
                 documentos, onde);
  - lixo       — a separação e os dias da coleta da cidade;
  - my_number  — o balcão local do My Number (o que faz lá,
                 horário, agendamento).

ESTADO DESTE ARQUIVO: molde + testes, SEM onda. Nenhuma
cidade está registrada em produção e nenhuma corrida real
roda daqui — a onda de Gyoda completa segue travada e as
demais cidades ainda não foram ordenadas. Quando uma cidade
for ordenada, ela ganha: registro próprio, plano próprio
(montado com as citações das páginas dela) e a corrida por
este executar_plano — sem código novo.
"""

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import nucleo

JST = timezone(timedelta(hours=9))

TEMAS_DO_PILOTO = ("mudanca", "lixo", "my_number")

CAMPOS_FATO = ("procedimento", "rotulo", "nivel", "orgao",
               "campo", "valor", "veredito", "citacao", "fonte",
               "url", "data_verificacao", "cidade", "tema")


def registro_de(registro_cidade):
    """Monta o RegistroFontes do núcleo a partir do registro
    de UMA cidade: um nível só ('local'), o domínio dela."""
    return nucleo.RegistroFontes([{
        "nivel": "local",
        "dominios": {registro_cidade["dominio"]},
        "nome": registro_cidade.get("cidade", ""),
    }])


def validar_registro(registro_cidade):
    """O registro de cidade válido: nome, domínio e temas
    dentro do vocabulário do piloto."""
    erros = []
    if not str(registro_cidade.get("cidade") or "").strip():
        erros.append("registro sem 'cidade'")
    if not str(registro_cidade.get("dominio") or "").strip():
        erros.append("registro sem 'dominio'")
    for tema in registro_cidade.get("temas") or []:
        if tema not in TEMAS_DO_PILOTO:
            erros.append(f"tema fora do piloto: {tema!r}")
    return erros


def validar_fato_cidade(rec):
    """O esquema do fato de cidade: o da família procedimentos
    + cidade + tema do piloto."""
    erros = []
    for campo in CAMPOS_FATO:
        if campo not in rec:
            erros.append(f"falta o campo '{campo}'")
    if erros:
        return erros
    if rec["veredito"] not in ("registrado", "nao_diz"):
        erros.append(f"veredito fora do vocabulário: "
                     f"{rec['veredito']!r}")
    if rec["nivel"] != "local":
        erros.append("fato de cidade é sempre nível 'local' "
                     "(o quadro nacional é da família "
                     "procedimentos — nunca fundir)")
    if rec["tema"] not in TEMAS_DO_PILOTO:
        erros.append(f"tema fora do piloto: {rec['tema']!r}")
    if rec["veredito"] == "registrado":
        if not str(rec["valor"]).strip():
            erros.append("fato registrado sem valor")
        if not str(rec["citacao"]).strip():
            erros.append("fato registrado sem citação verbatim "
                         "(portão de citação)")
    return erros


def executar_plano(registro_cidade, plano, buscar_fn=nucleo.buscar,
                   hoje=None):
    """Executa o plano de uma cidade sobre o núcleo. Devolve
    (fatos, estacionados, stats) — a mesma forma da família
    procedimentos. buscar_fn é injetável (o teste usa fixture,
    sem rede)."""
    erros_reg = validar_registro(registro_cidade)
    if erros_reg:
        raise ValueError("registro de cidade inválido: "
                         + "; ".join(erros_reg))
    hoje = hoje or datetime.now(JST).strftime("%Y-%m-%d")
    registro = registro_de(registro_cidade)
    fatos, estacionados = [], []
    stats = {"paginas": 0, "fatos": 0, "nao_diz": 0,
             "estacionados": 0}
    paginas = {}
    for item in plano.get("itens") or []:
        url = item.get("url") or ""
        if item.get("motivo_estacionado"):
            estacionados.append(nucleo.registro_estacionado(
                item, url, item["motivo_estacionado"],
                item.get("detalhe_estacionado", "")))
            continue
        if not registro.url_oficial(url):
            estacionados.append(nucleo.registro_estacionado(
                item, url, "FONTE_NAO_OFICIAL",
                "domínio fora do registro da cidade"))
            continue
        if not registro.nivel_confere("local", url):
            estacionados.append(nucleo.registro_estacionado(
                item, url, "NIVEL_FONTE_DIVERGE",
                "veredito em camadas: fato de cidade só nasce "
                "de página da própria cidade"))
            continue
        if url not in paginas:
            try:
                paginas[url] = nucleo.texto_de(buscar_fn(url))
                stats["paginas"] += 1
            except Exception as e:
                paginas[url] = None
                estacionados.append(nucleo.registro_estacionado(
                    {"campo": "(página inteira)",
                     "procedimento": item.get("procedimento")},
                    url, "ERRO_DE_REDE",
                    f"{type(e).__name__}: {e}"))
        texto = paginas.get(url)
        if texto is None:
            continue
        rec = dict(item)
        rec["data_verificacao"] = hoje
        rec["cidade"] = registro_cidade["cidade"]
        if rec.get("veredito") == "registrado" and \
                not nucleo.citacao_presente(
                    rec.get("citacao", ""), texto):
            estacionados.append(nucleo.registro_estacionado(
                item, url, "CITACAO_NAO_CONFERE",
                "a citação do plano não foi encontrada no texto "
                "da página oficial — o fato NÃO entra"))
            continue
        erros = validar_fato_cidade(rec)
        if erros:
            estacionados.append(nucleo.registro_estacionado(
                item, url, "ESQUEMA", "; ".join(erros)))
            continue
        fatos.append(rec)
    stats["fatos"] = len(fatos)
    stats["nao_diz"] = sum(1 for f in fatos
                           if f["veredito"] == "nao_diz")
    stats["estacionados"] = len(estacionados)
    return fatos, estacionados, stats
