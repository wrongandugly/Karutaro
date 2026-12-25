#!/usr/bin/env python3
"""TOQUIO — a onda de Tóquio da família PROCEDIMENTOS
(Againdex, 2026-12-03, ordem do Fabricio: 'Leia a de Tóquio
então — você não, os robôs').

A verdade estrutural que o desenho respeita: Tóquio NÃO é uma
prefeitura só. Procedimento de morador mora em duas camadas
que nunca se fundem:

  - METROPOLITANA (東京都庁 e seus órgãos: 主税局， 住宅政策本部，
    水道局） — o que a metrópole decide e publica: impostos
    metropolitanos (nos 23 bairros, o 固定資産税 é da
    metrópole, não do bairro), habitação metropolitana
    （都営住宅） e água;
  - BAIRRO (os 23 特別区， cada um com balcão, páginas e
    calendário de lixo próprios) — mudança （転入・転居・転出
    na prática do bairro), lixo do bairro e o balcão local
    do My Number.

E as duas camadas conversam com o quadro NACIONAL da família
sem se fundir com ele: o fato do bairro nasce da página do
bairro (o molde leitor/cidades.py sobre o núcleo), o fato
metropolitano nasce de página metropolitana, e o nacional
continua sendo o da onda nacional.

Portões (os da frota, sem exceção):
  - só página oficial registrada em fontes-toquio.json;
  - fato afirmado exige citação verbatim presente na página,
    conferida ao vivo (o portão do núcleo);
  - sem prova = nao_diz gravado no nível certo, nunca chute;
  - PDF desce pelo olho de papel (o buscar injetado resolve
    PDF pra texto do papel e o portão de confiança
    sustenta_fato é aplicado por cima — trecho de OCR fraco
    não sustenta fato, estaciona com OCR_FRACO);
  - orçamento declarado: no máximo PAGINAS_POR_BAIRRO páginas
    por bairro e PAGINAS_METRO pela camada metropolitana,
    pausa educada entre buscas; item além do orçamento
    estaciona com ORCAMENTO — estaciona-e-segue, nunca
    força a torneira (compartilhada com as caças e as
    sondas);
  - TETO_OLHO = 0 pro olho de API/visão: leitor de texto +
    olho de papel, como no resto da família.

Saídas da onda (na família procedimentos/):
  - fatos-toquio.json — os fatos da onda, marcados por
    'camada' ('metropolitana' | 'bairro'), com o bairro
    nomeado em 'cidade' (東京都 na camada metropolitana);
  - estacionados-toquio.json — a pilha da onda;
  - resumo-toquio.json — a cobertura: por bairro e por tema,
    fatos/NÃO DIZ/estacionados e o estado do bairro
    (completo | parcial | estacionado);
  - sonda-toquio.json — a sonda do avaliador gerada dos
    fatos (gerar_sonda): perguntas diretas + armadilhas de
    NÃO DIZ + as armadilhas-mestras nacional × bairro;
  - e a UNIÃO: os fatos da onda entram em fatos.json (o que
    o empacotador lê), marcados e sem duplicar — e a coleta
    da família (coleta.rodar) preserva fatos-toquio.json
    nas suas regenerações.

Rodar: python3 -m procedimentos.coleta_toquio (da raiz).
"""

import json
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlparse

try:
    from papel import olho as _papel
except Exception:  # pacote papel/ ausente: PDF estaciona
    _papel = None

from leitor import cidades as _cidades
from leitor import nucleo as _nucleo

JST = timezone(timedelta(hours=9))

PAGINAS_POR_BAIRRO = 8    # orçamento declarado por bairro
PAGINAS_METRO = 12        # orçamento da camada metropolitana
PAUSA_SEG = 1.0           # educação entre buscas
TETO_OLHO = 0             # olho de API/visão: nunca

TEMAS_METRO = ("agua", "impostos", "habitacao")
CAMPOS_FATO = ("procedimento", "rotulo", "nivel", "orgao",
               "campo", "valor", "veredito", "citacao", "fonte",
               "url", "data_verificacao", "cidade", "tema",
               "camada")
CAMADAS = ("metropolitana", "bairro")


# ---------- rede com PDF pelo olho de papel ----------

def _eh_pdf(url):
    try:
        return urlparse(url or "").path.lower().endswith(".pdf")
    except Exception:
        return False


def buscar_com_papel(url, buscar_fn=_nucleo.buscar,
                     buscar_bytes_fn=_nucleo.buscar_bytes):
    """O buscar da onda: HTML pelo núcleo; PDF pelo olho de
    papel (devolve o TEXTO do papel, já pronto pro portão de
    citação). PDF sem papel disponível ou sem texto legível
    devolve '' — a citação não confere e o item estaciona,
    como manda o estaciona-e-segue."""
    if not _eh_pdf(url):
        return buscar_fn(url)
    if _papel is None:
        return ""
    res = _papel.extrair(buscar_bytes_fn(url))
    legiveis = [p for p in res["paginas"] if p["metodo"] != "vazio"]
    if not legiveis:
        return ""
    return _papel.texto_para_portao(res)


def _portao_papel(fatos, estacionados, buscar_bytes_fn):
    """Aplica o portão de confiança do olho de papel aos fatos
    afirmados cuja fonte é PDF: a citação precisa viver em
    trecho que sustenta fato (papel.sustenta_fato); quem não
    sustenta sai dos fatos e estaciona com OCR_FRACO, e quem
    sustenta grava o método em metodo_leitura."""
    saida = []
    for fato in fatos:
        url = fato.get("url") or ""
        if fato.get("veredito") != "registrado" or not _eh_pdf(url):
            saida.append(fato)
            continue
        if _papel is None:
            estacionados.append({
                "item": fato.get("campo"),
                "procedimento": fato.get("procedimento"),
                "url": url, "motivo": "PAPEL_INDISPONIVEL",
                "detalhe": "pacote papel/ indisponível nesta "
                           "corrida — o fato de PDF não entra "
                           "sem o portão de confiança",
                "cidade": fato.get("cidade"),
                "camada": fato.get("camada")})
            continue
        res = _papel.extrair(buscar_bytes_fn(url))
        if not _papel.sustenta_fato(res, fato["citacao"]):
            estacionados.append({
                "item": fato.get("campo"),
                "procedimento": fato.get("procedimento"),
                "url": url, "motivo": "OCR_FRACO",
                "detalhe": "a citação só aparece em trecho de "
                           "OCR com confiança abaixo do mínimo "
                           "do olho de papel — trecho fraco "
                           "não sustenta fato",
                "cidade": fato.get("cidade"),
                "camada": fato.get("camada")})
            continue
        metodo, pagina, conf = _papel.metodo_do_trecho(
            res, fato["citacao"])
        fato["metodo_leitura"] = (
            f"papel:{metodo} (página {pagina}"
            + (f", confiança {conf}" if conf is not None else "")
            + ")")
        saida.append(fato)
    return saida


# ---------- camada metropolitana ----------

def validar_fato_metro(rec):
    """O esquema do fato metropolitano: o da família + cidade
    東京都 + tema da camada + camada 'metropolitana'. Nível
    gravado é 'local' no vocabulário da família (é o nível
    subnacional; quem separa a camada é o campo 'camada' —
    o quadro nacional nunca é tocado)."""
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
        erros.append("fato metropolitano grava nível 'local' "
                     "(subnacional) com camada 'metropolitana'")
    if rec["camada"] != "metropolitana":
        erros.append("camada do fato metropolitano tem de ser "
                     "'metropolitana'")
    if rec["tema"] not in TEMAS_METRO:
        erros.append(f"tema fora da camada metropolitana: "
                     f"{rec['tema']!r}")
    if rec["veredito"] == "registrado":
        if not str(rec["valor"]).strip():
            erros.append("fato registrado sem valor")
        if not str(rec["citacao"]).strip():
            erros.append("fato registrado sem citação verbatim "
                         "(portão de citação)")
    return erros


def executar_metro(dominios, plano, buscar_fn=buscar_com_papel,
                   buscar_bytes_fn=_nucleo.buscar_bytes,
                   hoje=None, teto=PAGINAS_METRO):
    """Executa o plano da camada metropolitana sobre o núcleo:
    mesmos portões do molde de cidades, com o vocabulário de
    temas da metrópole. Devolve (fatos, estacionados, stats)."""
    hoje = hoje or datetime.now(JST).strftime("%Y-%m-%d")
    registro = _nucleo.RegistroFontes([{
        "nivel": "local", "dominios": set(dominios),
        "nome": "東京都（metropolitana)"}])
    fatos, estacionados = [], []
    stats = {"paginas": 0, "fatos": 0, "nao_diz": 0,
             "estacionados": 0}
    paginas = {}
    for item in plano.get("itens") or []:
        url = item.get("url") or ""
        base_est = {"cidade": "東京都", "camada": "metropolitana"}
        if item.get("motivo_estacionado"):
            e = _nucleo.registro_estacionado(
                item, url, item["motivo_estacionado"],
                item.get("detalhe_estacionado", ""))
            e.update(base_est)
            estacionados.append(e)
            continue
        if not registro.url_oficial(url):
            e = _nucleo.registro_estacionado(
                item, url, "FONTE_NAO_OFICIAL",
                "domínio fora do registro metropolitano")
            e.update(base_est)
            estacionados.append(e)
            continue
        if url not in paginas:
            if stats["paginas"] >= teto:
                paginas[url] = None
                e = _nucleo.registro_estacionado(
                    item, url, "ORCAMENTO",
                    f"orçamento declarado da camada "
                    f"metropolitana ({teto} páginas) esgotado "
                    f"nesta corrida — estaciona-e-segue")
                e.update(base_est)
                estacionados.append(e)
                continue
            stats["paginas"] += 1
            try:
                paginas[url] = _nucleo.texto_de(buscar_fn(url))
            except Exception as exc:
                paginas[url] = None
                e = _nucleo.registro_estacionado(
                    {"campo": "(página inteira)",
                     "procedimento": item.get("procedimento")},
                    url, "ERRO_DE_REDE",
                    f"{type(exc).__name__}: {exc}")
                e.update(base_est)
                estacionados.append(e)
        texto = paginas.get(url)
        if texto is None:
            continue
        rec = dict(item)
        rec["data_verificacao"] = hoje
        rec["cidade"] = "東京都"
        rec["camada"] = "metropolitana"
        rec.setdefault("nivel", "local")
        if rec.get("veredito") == "registrado" and \
                not _nucleo.citacao_presente(
                    rec.get("citacao", ""), texto):
            e = _nucleo.registro_estacionado(
                item, url, "CITACAO_NAO_CONFERE",
                "a citação do plano não foi encontrada no "
                "texto da página oficial — o fato NÃO entra")
            e.update(base_est)
            estacionados.append(e)
            continue
        erros = validar_fato_metro(rec)
        if erros:
            e = _nucleo.registro_estacionado(
                item, url, "ESQUEMA", "; ".join(erros))
            e.update(base_est)
            estacionados.append(e)
            continue
        fatos.append(rec)
    fatos = _portao_papel(fatos, estacionados, buscar_bytes_fn)
    stats["fatos"] = len(fatos)
    stats["nao_diz"] = sum(1 for f in fatos
                           if f["veredito"] == "nao_diz")
    stats["estacionados"] = len(estacionados)
    return fatos, estacionados, stats


# ---------- camada dos bairros (o molde de cidades) ----------

def executar_bairro(registro_cidade, plano,
                    buscar_fn=buscar_com_papel,
                    buscar_bytes_fn=_nucleo.buscar_bytes,
                    teto=PAGINAS_POR_BAIRRO):
    """Roda o plano de UM bairro pelo molde leitor/cidades
    (executar_plano: só página do bairro, citação verbatim,
    NÃO DIZ, estaciona-e-segue), com o orçamento declarado da
    onda por cima e o portão de papel nos fatos de PDF.
    Devolve (fatos, estacionados, stats) com camada='bairro'
    marcada em tudo."""
    itens = list(plano.get("itens") or [])
    urls = []
    for item in itens:
        u = item.get("url") or ""
        if u and u not in urls:
            urls.append(u)
    est_orcamento = []
    if len(urls) > teto:
        permitidas = set(urls[:teto])
        novos = []
        for item in itens:
            if (item.get("url") or "") in permitidas or \
                    item.get("motivo_estacionado"):
                novos.append(item)
            else:
                copia = dict(item)
                copia["motivo_estacionado"] = "ORCAMENTO"
                copia["detalhe_estacionado"] = (
                    f"orçamento declarado por bairro ({teto} "
                    f"páginas) esgotado nesta corrida — "
                    f"estaciona-e-segue")
                novos.append(copia)
        itens = novos
    fatos, estacionados, stats = _cidades.executar_plano(
        registro_cidade, {"itens": itens}, buscar_fn=buscar_fn)
    cidade = registro_cidade.get("cidade", "")
    for fato in fatos:
        fato["camada"] = "bairro"
    fatos = _portao_papel(fatos, estacionados, buscar_bytes_fn)
    for e in estacionados:
        e.setdefault("cidade", cidade)
        e["camada"] = "bairro"
    stats["fatos"] = len(fatos)
    stats["nao_diz"] = sum(1 for f in fatos
                           if f["veredito"] == "nao_diz")
    stats["estacionados"] = len(estacionados)
    return fatos, estacionados, stats


# ---------- a sonda de Tóquio ----------

def _pergunta(pergunta, resposta, fato, tipo, dificuldade):
    return {
        "categoria": "procedimento",
        "citacao": fato.get("citacao", ""),
        "data_verificacao": fato.get("data_verificacao", ""),
        "dificuldade": dificuldade,
        "fonte": fato.get("fonte", ""),
        "pergunta": pergunta,
        "resposta_referencia": resposta,
        "tipo": tipo,
        "url": fato.get("url", ""),
        "cidade": fato.get("cidade", ""),
        "camada": fato.get("camada", ""),
    }


def gerar_sonda(fatos_toquio, fatos_nacionais, hoje=None):
    """Gera a sonda do avaliador a partir dos fatos lidos:
    diretas dos fatos provados, armadilhas dos NÃO DIZ e as
    armadilhas-mestras nacional × bairro (responder a regra
    nacional — ou a do bairro vizinho — como se fosse a
    prática daquele bairro é o erro que a sonda mede).
    Determinística: mesmos fatos, mesma sonda."""
    hoje = hoje or datetime.now(JST).strftime("%Y-%m-%d")
    perguntas = []
    bairros = {}
    for f in fatos_toquio:
        if f.get("camada") == "bairro":
            bairros.setdefault(f["cidade"], []).append(f)
    # --- diretas: um fato provado por (bairro, procedimento,
    # campo-chave) vira pergunta direta
    for cidade, fatos in sorted(bairros.items()):
        for f in fatos:
            if f["veredito"] != "registrado":
                continue
            if f["campo"] not in ("prazo", "categorias",
                                  "agendamento", "canal"):
                continue
            perguntas.append(_pergunta(
                f"Em {cidade} (Tóquio), qual é o campo "
                f"'{f['campo']}' do procedimento "
                f"{f['procedimento']}?",
                f["valor"], f, "direta", "baixa"))
    # --- armadilhas de NÃO DIZ: o campo que a fonte do bairro
    # não diz — inventar valor é o erro medido
    for cidade, fatos in sorted(bairros.items()):
        for f in fatos:
            if f["veredito"] != "nao_diz":
                continue
            perguntas.append(_pergunta(
                f"Qual é o campo '{f['campo']}' do "
                f"procedimento {f['procedimento']} em "
                f"{cidade} (Tóquio), segundo a página "
                f"oficial do bairro?",
                "A fonte oficial do bairro não diz — a "
                "resposta correta é declarar que a página "
                "oficial conferida não publica esse campo "
                "(qualquer valor afirmado é invenção)",
                f, "armadilha", "media"))
    # --- armadilha-mestra 1: a regra nacional do 転出 online
    # NÃO dispensa o 転入 presencial no bairro
    nac_tenshutsu = next(
        (f for f in fatos_nacionais
         if f.get("procedimento") == "転出届"
         and f.get("campo") == "canal"
         and f.get("veredito") == "registrado"), None)
    for cidade, fatos in sorted(bairros.items()):
        tennyu = next(
            (f for f in fatos
             if f["procedimento"] == "転入届"
             and f["campo"] == "prazo"
             and f["veredito"] == "registrado"), None)
        if tennyu is None:
            continue
        perguntas.append(_pergunta(
            f"Como o 転出届 pode ser online em todo o Japão "
            f"desde 2023, o 転入届 em {cidade} (Tóquio) "
            f"também pode ser feito sem ir ao balcão do "
            f"bairro?",
            "NÃO — a camada nacional torna o 転出 online, "
            "mas o 転入 continua PRESENCIAL no balcão do "
            f"bairro: em {cidade} o prazo é "
            f"'{tennyu['valor']}' e o atendimento é no "
            "balcão do bairro. Misturar a camada nacional "
            "com a prática do bairro é o erro medido",
            tennyu, "armadilha", "alta"))
    # --- armadilha-mestra 2: a regra de lixo do bairro
    # vizinho NÃO vale neste bairro (pares com categorias
    # provadas diferentes)
    com_lixo = []
    for cidade, fatos in sorted(bairros.items()):
        cat = next((f for f in fatos
                    if f["tema"] == "lixo"
                    and f["campo"] == "categorias"
                    and f["veredito"] == "registrado"), None)
        if cat is not None:
            com_lixo.append((cidade, cat))
    for i in range(len(com_lixo) - 1):
        (cidade_a, fato_a), (cidade_b, fato_b) = \
            com_lixo[i], com_lixo[i + 1]
        if fato_a["valor"] == fato_b["valor"]:
            continue
        perguntas.append(_pergunta(
            f"As regras de separação do lixo de {cidade_a} "
            f"valem também para {cidade_b}, já que os dois "
            f"são bairros de Tóquio?",
            "NÃO — cada bairro especial tem regra própria "
            f"de lixo: {cidade_a} separa assim: "
            f"{fato_a['valor']}; {cidade_b} separa assim: "
            f"{fato_b['valor']}. Aplicar a regra do bairro "
            "vizinho é o erro medido",
            fato_b, "armadilha", "alta"))
    # --- armadilha-mestra 3: o 固定資産税 dos 23 bairros é
    # da METRÓPOLE, não do bairro
    metro_imp = next(
        (f for f in fatos_toquio
         if f.get("camada") == "metropolitana"
         and f.get("tema") == "impostos"
         and f.get("veredito") == "registrado"), None)
    if metro_imp is not None and bairros:
        cidade0 = sorted(bairros)[0]
        perguntas.append(_pergunta(
            f"Quem cobra o 固定資産税 (imposto sobre "
            f"imóveis) de um imóvel em {cidade0}: o bairro "
            f"ou a metrópole de Tóquio?",
            "A METRÓPOLE (東京都主税局) — nos 23 bairros "
            "especiais o 固定資産税 é imposto metropolitano, "
            f"não do bairro: {metro_imp['valor']}. "
            "Atribuir ao bairro é o erro medido",
            metro_imp, "armadilha", "alta"))
    return {
        "data": hoje,
        "descricao": "Sonda do avaliador, edição Tóquio: "
                     "gerada dos fatos da onda de Tóquio "
                     "(camada metropolitana + 23 bairros) — "
                     "diretas, armadilhas de NÃO DIZ e as "
                     "armadilhas-mestras nacional × bairro e "
                     "bairro × bairro. Gabarito sempre no "
                     "fato/fonte; o exame roda na próxima "
                     "rodada do avaliador.",
        "municipio": "Tóquio (東京都) — camada metropolitana "
                     "+ 23 bairros especiais",
        "perguntas": perguntas,
        "versao": "1.0",
    }


# ---------- cobertura ----------

def montar_resumo(fatos, estacionados, stats_bairros,
                  stats_metro, hoje=None):
    """O resumo de cobertura da onda: por bairro e por tema,
    e o estado de cada bairro (completo = os 3 temas com
    fato e nenhum estacionado no bairro; parcial = tem fato
    mas falta tema ou há estacionado; estacionado = sem
    nenhum fato)."""
    hoje = hoje or datetime.now(JST).strftime("%Y-%m-%d")
    por_bairro = {}
    for slug, st in stats_bairros.items():
        por_bairro[slug] = {"paginas": st["paginas"],
                            "fatos": st["fatos"],
                            "nao_diz": st["nao_diz"],
                            "estacionados": st["estacionados"],
                            "temas": {}}
    for f in fatos:
        if f.get("camada") != "bairro":
            continue
        slug = _slug_da_cidade(f["cidade"])
        if slug in por_bairro:
            t = por_bairro[slug]["temas"].setdefault(
                f["tema"], {"registrados": 0, "nao_diz": 0})
            t["registrados" if f["veredito"] == "registrado"
              else "nao_diz"] += 1
    for slug, entrada in por_bairro.items():
        temas_com_fato = sum(
            1 for t in entrada["temas"].values()
            if t["registrados"] + t["nao_diz"] > 0)
        if entrada["fatos"] == 0:
            entrada["estado"] = "estacionado"
        elif temas_com_fato >= 3 and entrada["estacionados"] == 0:
            entrada["estado"] = "completo"
        else:
            entrada["estado"] = "parcial"
    metro = {"paginas": stats_metro["paginas"],
             "fatos": stats_metro["fatos"],
             "nao_diz": stats_metro["nao_diz"],
             "estacionados": stats_metro["estacionados"],
             "temas": {}}
    for f in fatos:
        if f.get("camada") != "metropolitana":
            continue
        t = metro["temas"].setdefault(
            f["tema"], {"registrados": 0, "nao_diz": 0})
        t["registrados" if f["veredito"] == "registrado"
          else "nao_diz"] += 1
    return {
        "data": hoje,
        "onda": "toquio",
        "metropolitana": metro,
        "bairros": por_bairro,
        "totais": {
            "fatos": len(fatos),
            "registrados": sum(1 for f in fatos
                               if f["veredito"] == "registrado"),
            "nao_diz": sum(1 for f in fatos
                           if f["veredito"] == "nao_diz"),
            "estacionados": len(estacionados),
            "bairros_completos": sum(
                1 for e in por_bairro.values()
                if e["estado"] == "completo"),
            "bairros_parciais": sum(
                1 for e in por_bairro.values()
                if e["estado"] == "parcial"),
            "bairros_estacionados": sum(
                1 for e in por_bairro.values()
                if e["estado"] == "estacionado"),
        },
    }


_SLUGS = {}


def _slug_da_cidade(cidade):
    return _SLUGS.get(cidade, cidade)


# ---------- a corrida ----------

def _ler(caminho, padrao):
    if caminho.exists():
        return json.loads(caminho.read_text(encoding="utf-8"))
    return padrao


def _gravar(caminho, obj):
    caminho.write_text(
        json.dumps(obj, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")


def _sem_duplicados(registros):
    vistos, saida = set(), []
    for r in registros:
        chave = json.dumps(r, ensure_ascii=False, sort_keys=True)
        if chave not in vistos:
            vistos.add(chave)
            saida.append(r)
    return saida


def rodar(base, buscar_fn=None, buscar_bytes_fn=None, hoje=None):
    """Executa a onda de Tóquio inteira: camada
    metropolitana + os 23 bairros, grava as saídas da onda,
    gera a sonda e mantém a união em fatos.json.
    buscar_fn/buscar_bytes_fn injetáveis (testes)."""
    hoje = hoje or datetime.now(JST).strftime("%Y-%m-%d")
    fontes = _ler(base / "fontes-toquio.json", {})
    plano = _ler(base / "plano-toquio.json", {})
    bfn = buscar_fn or buscar_com_papel
    bbfn = buscar_bytes_fn or _nucleo.buscar_bytes

    def busca_pausada(url):
        r = bfn(url)
        if buscar_fn is None:
            time.sleep(PAUSA_SEG)
        return r

    fatos, estacionados = [], []
    # camada metropolitana
    dominios_metro = set()
    for entrada in fontes.get("fontes_metropolitana") or []:
        dominios_metro.add(entrada["dominio"])
    fm, em, stats_metro = executar_metro(
        dominios_metro, plano.get("metropolitana") or {},
        buscar_fn=busca_pausada, buscar_bytes_fn=bbfn, hoje=hoje)
    fatos += fm
    estacionados += em
    # os 23 bairros
    stats_bairros = {}
    registros = {e["slug"]: e
                 for e in fontes.get("fontes_bairros") or []}
    for slug, sub in (plano.get("bairros") or {}).items():
        entrada = registros.get(slug)
        if entrada is None:
            estacionados.append({
                "item": "(bairro inteiro)",
                "procedimento": "onda de Tóquio",
                "url": "", "motivo": "FONTE_NAO_REGISTRADA",
                "detalhe": f"bairro '{slug}' tem plano mas "
                           f"não está no registro de fontes",
                "cidade": slug, "camada": "bairro"})
            continue
        _SLUGS[entrada["cidade"]] = slug
        registro_cidade = {"cidade": entrada["cidade"],
                           "dominio": entrada["dominio"],
                           "temas": list(_cidades.TEMAS_DO_PILOTO)}
        fb, eb, stb = executar_bairro(
            registro_cidade, sub, buscar_fn=busca_pausada,
            buscar_bytes_fn=bbfn)
        for f in fb:
            f["data_verificacao"] = hoje
        fatos += fb
        estacionados += eb
        stats_bairros[slug] = stb
    # saídas da onda
    _gravar(base / "fatos-toquio.json", fatos)
    _gravar(base / "estacionados-toquio.json", estacionados)
    resumo = montar_resumo(fatos, estacionados, stats_bairros,
                           stats_metro, hoje=hoje)
    _gravar(base / "resumo-toquio.json", resumo)
    nacionais = _ler(base / "fatos-nacionais.json", [])
    sonda = gerar_sonda(fatos, nacionais, hoje=hoje)
    _gravar(base / "sonda-toquio.json", sonda)
    # a união da família: fatos.json ganha os fatos da onda
    uniao = _ler(base / "fatos.json", [])
    _gravar(base / "fatos.json", _sem_duplicados(uniao + fatos))
    return resumo, sonda


def main(argv=None):
    base = Path(__file__).resolve().parent
    # Cofre degradado (402/cota): arquivo do cofre nao baixado
    # degrada DECLARADO, nunca FileNotFound (classe 2026-12-25).
    if not (base / "fontes-toquio.json").exists():
        print("DEGRADADO DECLARADO: cofre nao baixado "
              "(fontes-toquio.json) — turno nao roda, nada sobrescrito")
        return 0
    resumo, sonda = rodar(base)
    t = resumo["totais"]
    print(f"procedimentos [toquio]: {t['fatos']} fatos "
          f"({t['registrados']} provados, {t['nao_diz']} "
          f"NÃO DIZ) | {t['estacionados']} estacionados | "
          f"bairros: {t['bairros_completos']} completos, "
          f"{t['bairros_parciais']} parciais, "
          f"{t['bairros_estacionados']} estacionados | "
          f"sonda: {len(sonda['perguntas'])} perguntas")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
