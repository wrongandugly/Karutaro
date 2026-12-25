#!/usr/bin/env python3
"""LICENCAS — a varredura de TERMOS E LICENÇAS das fontes da
família PROCEDIMENTOS (Againdex, 2026-12-03, ordem do Fabricio).

Por que existe: a frota lê páginas oficiais e extrai FATOS (fato
não é obra — a proteção é o desenho). Mas desenho não é
conferência: esta varredura LÊ a página de termos de cada fonte
registrada em fontes.json e grava o veredito NO REGISTRO, com
citação verbatim + URL + data — fonte sem veredito de licença
fica marcada, igual ao NÃO DIZ dos fatos.

Por fonte, a varredura registra:
  - termos: a página de termos da fonte (利用規約 ·
    このサイトについて · 著作権・リンクについて — a que ela
    tiver), com a citação do que ela diz sobre reprodução de
    conteúdo;
  - dados_abertos: a fonte publica a mesma informação em
    DADO ABERTO (página de オープンデータ do próprio ente ou do
    portal oficial)? Existe ou não, URL e QUAL licença — pelo
    texto da licença citado, nunca por chute;
  - veredito (vocabulário fechado):
      licenca_aberta_explicita — texto de licença aberta
        encontrado e citado (termos padrão do governo
        政府標準利用規約 · CC BY · equivalente nomeado na página);
      termos_lidos — termos lidos e citados, sem licença aberta
        explícita e sem proibição expressa de reprodução;
      termos_restringem — os termos PROÍBEM expressamente a
        reprodução (a citação sustenta a classificação);
      nao_diz_licenca — nenhuma página de termos encontrada ou
        legível: o silêncio NÃO vira inferência, vira NÃO DIZ.

Como a página de termos é achada (declarado): pelos links das
páginas da fonte (raiz, página-base, mapa do site e, pro
município, uma página de conteúdo que a frota já lê) — a
candidata só é aceita se o TEXTO dela falar de direitos/uso
(a âncora sozinha não basta), e um hub de termos desce um
nível pelos próprios links. Sem link, sonda caminhos
convencionais NO domínio registrado (/site-policy, /terms,
/copyright...) — a sondagem só vale com o conteúdo validado;
URL sondada que não valida é descartada em silêncio, nunca
registrada. A ficha grava como a página foi achada
('descoberta': link|sondagem).

Portões (os da casa, sem exceção):
  - só página oficial: termos e dado aberto só valem de página
    do domínio registrado da própria fonte;
  - toda citação gravada passa pelo portão do coleta.py
    (citacao_presente contra o texto extraído ao vivo) — citação
    que não confere não é gravada;
  - licença aberta só é declarada com o TEXTO da licença na
    página (padrão citado); nome de licença sem citação não
    entra;
  - orçamento educado: no máximo TETO_PAGINAS buscas por fonte,
    com pausa entre elas; erro de rede estaciona a fonte com
    motivo e a varredura segue.

Saídas: os campos 'termos' e 'dados_abertos' gravados em
fontes.json (aditivo — os consumidores atuais não quebram) e o
relatório legível licencas.md. A varredura é repetível: rodar
de novo quando uma fonte nova entrar no registro.
Rodar: python3 -m procedimentos.licencas (da raiz do repo).
"""

import json
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlparse

from procedimentos import coleta

JST = timezone(timedelta(hours=9))

TETO_PAGINAS = 9         # buscas por fonte, no máximo
PAUSA_SEG = 1.0          # educação entre buscas

VEREDITOS_LICENCA = ("licenca_aberta_explicita", "termos_lidos",
                     "termos_restringem", "nao_diz_licenca")

# âncoras/URLs típicas da página de termos de um órgão JP
TERMOS_SINAIS = ("利用規約", "著作権", "リンクについて",
                 "このサイトについて", "ホームページについて",
                 "このホームページについて",
                 "ホームページの考え方",
                 "サイトポリシー", "コピーライト",
                 "サイトのご利用", "ご利用案内", "免責事項")
# sinais na própria URL da candidata
TERMOS_URL_SINAIS = ("copyright", "tyosaku", "site-policy",
                     "site_policy", "copyright-policy", "/tos",
                     "terms")
# a página candidata só é aceita como página de termos se o
# TEXTO dela falar do tema (a âncora sozinha não basta)
TERMOS_CONTEUDO = ("著作権", "利用規約", "コピーライト", "転載",
                   "リンクについて")
# caminhos convencionais sondados no domínio registrado
# quando nenhum link levou a termos — a sondagem só vale se a
# página carregar E o conteúdo se validar como termos (acima);
# URL sondada que não valida é descartada em silêncio, nunca
# registrada
SONDAGEM = ("/site-policy", "/copyright-policy", "/terms",
            "/copyright", "/copyright.html")
# termos que NÃO são a página de termos (vizinhos no rodapé)
TERMOS_FORA = ("プライバシー", "個人情報", "アクセシビリティ",
               "ウェブアクセシビリティ", "バリアフリー")

# palavras da frase sobre reprodução de conteúdo
REPRO_SINAIS = ("転載", "複製", "著作権", "無断", "商用",
                "私的使用", "引用")
# proibição expressa de reprodução (sustenta termos_restringem)
PROIBE_SINAIS = ("無断転載", "転載を禁止", "複製を禁止",
                 "転載することはできません",
                 "複製することはできません", "無断で転載",
                 "無断で複製", "お断りします")

# licenças abertas reconhecidas SÓ pelo texto citado na página
LICENCAS_ABERTAS = (
    ("政府標準利用規約", "政府標準利用規約"),
    ("公共データ利用規約", "公共データ利用規約 (PDL)"),
    ("クリエイティブ・コモンズ", "Creative Commons (CC)"),
    ("クリエイティブコモンズ", "Creative Commons (CC)"),
    ("CC BY", "CC BY"),
    ("CC-BY", "CC BY"),
    ("パブリックドメイン", "domínio público declarado"),
)

# a citação sobre reprodução precisa de um sinal FORTE (frase
# substantiva, não o título da página): título de página de
# termos contém 著作権 mas não DECLARA nada
REPRO_FORTES = ("転載", "複製", "無断", "商用", "引用", "帰属",
                "利用規約", "二次利用", "改変", "著作権法",
                "著作権の対象")


# ---------- links da página ----------

class _Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []
        self._href = None
        self._txt = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self._href = dict(attrs).get("href")
            self._txt = []
        elif tag == "img" and self._href:
            # link de imagem (rodapé de órgão JP usa muito):
            # o alt é a âncora
            alt = dict(attrs).get("alt")
            if alt:
                self._txt.append(alt)

    def handle_endtag(self, tag):
        if tag == "a" and self._href:
            self.links.append((self._href,
                               "".join(self._txt).strip()))
            self._href = None

    def handle_data(self, data):
        if self._href:
            self._txt.append(data)


def extrair_links(html, base_url):
    """[(url_absoluta, texto_da_ancora)] da página, sem
    duplicados, só http(s)."""
    p = _Links()
    p.feed(html)
    vistos, saida = set(), []
    for href, txt in p.links:
        if not href or href.startswith(("#", "javascript:",
                                        "mailto:", "tel:")):
            continue
        url = urljoin(base_url, href)
        if urlparse(url).scheme not in ("http", "https"):
            continue
        if url not in vistos:
            vistos.add(url)
            saida.append((url, txt))
    return saida


def _pontua_termos(url, ancora):
    alvo = (url or "") + " " + (ancora or "")
    if any(f in alvo for f in TERMOS_FORA):
        return 0
    pontos = sum(1 for s in TERMOS_SINAIS if s in alvo)
    caminho = urlparse(url or "").path.lower()
    pontos += sum(1 for s in TERMOS_URL_SINAIS if s in caminho)
    return pontos


def achar_paginas_termos(links, dominio, maximo=3):
    """As candidatas a página de termos DENTRO do domínio
    registrado (link de rodapé típico), da melhor pra pior.
    A aceitação é pelo CONTEUDO (pagina_de_termos)."""
    candidatas = []
    for url, ancora in links:
        if urlparse(url).netloc != dominio:
            continue
        pontos = _pontua_termos(url, ancora)
        if pontos:
            candidatas.append((pontos, url))
    candidatas.sort(key=lambda c: (-c[0], c[1]))
    return [url for _, url in candidatas[:maximo]]


def pagina_de_termos(texto):
    """O texto extraído é de uma página de termos? (fala de
    direitos/uso — a âncora sozinha não basta)."""
    return any(s in (texto or "") for s in TERMOS_CONTEUDO)


def achar_pagina_dados_abertos(links, dominio):
    """A página de オープンデータ do próprio ente, se ligada da
    página lida. None se nenhuma."""
    for url, ancora in links:
        if urlparse(url).netloc != dominio:
            continue
        alvo = (url or "") + " " + (ancora or "")
        if "オープンデータ" in alvo or "opendata" in url.lower():
            return url
    return None


# ---------- frases e citações ----------

def frases_de(texto):
    """Quebra o texto extraído em frases/linhas citáveis
    (a diagramação não faz parte da frase — mesmo critério do
    portão de citação da família). Linha que CONTINUA a
    anterior (começa com fecha-parêntese ou a anterior termina
    em '、'/'（') é colada nela: a frase da fonte não nasce
    cortada no meio por causa da diagramação."""
    frases = []
    for linha in (texto or "").splitlines():
        linha = linha.strip()
        if not linha:
            continue
        if frases and (linha.startswith(("）", ")", "」", "』"))
                       or frases[-1].endswith(("、", "（", "("))):
            # cola com UM espaço: é o que a normalização do
            # portão faz da quebra de linha — a citação
            # continua conferindo palavra por palavra
            frases[-1] += " " + linha
            continue
        frases.append(linha)
    saida = []
    for linha in frases:
        for parte in re.split(r"(?<=。)", linha):
            parte = parte.strip()
            if not parte:
                continue
            if saida and parte.startswith(("）", ")", "」", "』")):
                # o corte no '。' de dentro do parêntese partiu
                # a frase da fonte: cola de volta
                saida[-1] += parte
                continue
            saida.append(parte)
    return saida


def _melhor_frase(texto, sinais, minimo=8, maximo=400,
                  pesos=None):
    """A frase verbatim mais relevante: a que concentra mais
    sinais do tema, em tamanho citável. None se nenhuma."""
    melhor, melhor_pontos = None, 0
    for frase in frases_de(texto):
        if not (minimo <= len(frase) <= maximo):
            continue
        pontos = sum((pesos or {}).get(s, 1)
                     for s in sinais if s in frase)
        if pontos > melhor_pontos:
            melhor, melhor_pontos = frase, pontos
    return melhor


def _eh_frase_substantiva(frase):
    """Frase que DECLARA algo (não um título/índice da
    página): tem sinal forte do tema e forma de frase —
    termina em '。' ou tem comprimento de enunciado."""
    if not any(s in frase for s in REPRO_FORTES):
        return False
    if frase.endswith(("について", "ご案内します", "等")):
        return False
    return "。" in frase or len(frase) >= 20


def citacao_reproducao(texto):
    """A frase dos termos sobre reprodução de conteúdo
    (verbatim) — só frase substantiva (sinal forte + forma
    de enunciado); 転載/複製 pesam o dobro. None se os
    termos não declaram nada sobre o tema."""
    candidatas = [f for f in frases_de(texto)
                  if _eh_frase_substantiva(f)]
    if not candidatas:
        return None
    def pontos(frase):
        return sum((2 if s in ("転載", "複製") else 1)
                   for s in REPRO_SINAIS if s in frase)
    candidatas.sort(key=lambda f: -pontos(f))
    melhor = candidatas[0]
    return melhor if 8 <= len(melhor) <= 400 else None


def _janela(frase, sinal, maximo=400):
    """Recorta uma janela verbatim em torno da menção (frase
    longa demais não é citável inteira): o recorte é trecho
    contínuo da frase, aparado nas fronteiras de '。'
    vizinhas quando elas existem."""
    if len(frase) <= maximo:
        return frase
    idx = frase.find(sinal)
    ini = max(0, idx - 150)
    fim = min(len(frase), idx + 250)
    trecho = frase[ini:fim]
    corte = trecho.find("。", 0, 60)
    if corte >= 0:
        trecho = trecho[corte + 1:]
    corte = trecho.rfind("。", len(trecho) - 60)
    if corte >= 0:
        trecho = trecho[:corte + 1]
    return trecho.strip()


def detectar_licenca_aberta(texto):
    """(nome_da_licenca, frase_verbatim) se o texto NOMEIA uma
    licença aberta — a frase citada é a prova; sem frase, sem
    declaração. (None, None) se não nomeia nenhuma."""
    for frase in frases_de(texto):
        for sinal, nome in LICENCAS_ABERTAS:
            if sinal in frase:
                return nome, _janela(frase, sinal)
    return None, None


def classifica(termos_url, citacao, licenca_aberta):
    """O veredito da fonte, só do que foi lido e citado:
    licença aberta citada manda; proibição expressa citada
    restringe; declaração citada sem os dois = termos_lidos;
    sem página de termos OU página lida que não declara
    reprodução nem nomeia licença = nao_diz_licenca (a URL
    fica registrada na ficha; o veredito não infla)."""
    if licenca_aberta:
        return "licenca_aberta_explicita"
    if not termos_url or not citacao:
        return "nao_diz_licenca"
    if any(p in citacao for p in PROIBE_SINAIS):
        return "termos_restringem"
    return "termos_lidos"


# ---------- a varredura de uma fonte ----------

def _raiz(url_base):
    p = urlparse(url_base)
    return f"{p.scheme}://{p.netloc}/"


def varrer_fonte(entrada, buscar_fn, hoje, cache=None):
    """Varre UMA fonte do registro. Devolve o dict com
    'termos', 'dados_abertos' e 'veredito_licenca' pra gravar
    no fontes.json. buscar_fn(url) -> html (injetável)."""
    cache = cache if cache is not None else {}
    dominio = urlparse(entrada["url_base"]).netloc
    buscas = [0]

    def busca(url):
        if url in cache:
            return cache[url]
        if buscas[0] >= TETO_PAGINAS:
            return None
        buscas[0] += 1
        try:
            html = buscar_fn(url)
        except Exception:
            html = None
        cache[url] = html
        if buscar_fn is coleta.buscar:
            time.sleep(PAUSA_SEG)
        return html

    # as páginas de onde os links são colhidos: a raiz do
    # domínio, a página-base do tema e — pro município do
    # teste — uma página de conteúdo que a frota já lê (o
    # rodapé mora nelas, não na capa)
    paginas_links = [_raiz(entrada["url_base"]),
                     entrada["url_base"]]
    extras = entrada.get("paginas_lidas") or []
    if extras:
        paginas_links.append(extras[0])
    links = []
    for pagina in paginas_links:
        html = busca(pagina)
        if html:
            links += extrair_links(html, pagina)
    # o mapa do site, se ligado, é a outra colheita de links
    for url, ancora in list(links):
        if "サイトマップ" in (ancora or "") and \
                urlparse(url).netloc == dominio:
            html = busca(url)
            if html:
                links += extrair_links(html, url)
            break
    links = list(dict.fromkeys(links))

    termos = {"url": "", "citacao": "", "veredito": "",
              "conferido_em": hoje}
    licenca_nome, licenca_cit = None, None

    def le_termos(url, descoberta):
        """Lê e valida uma candidata: devolve o texto se a
        página for de termos de verdade, None se não for."""
        html = busca(url)
        if not html:
            return None
        texto = coleta.texto_de(html)
        if not pagina_de_termos(texto):
            return None
        termos["url"] = url
        termos["descoberta"] = descoberta
        return texto

    texto_termos = None
    for cand in achar_paginas_termos(links, dominio):
        texto_termos = le_termos(cand, "link")
        if texto_termos:
            break
    if not texto_termos:
        # sondagem de caminhos convencionais no domínio
        # registrado — só vale com o conteúdo validado
        raiz = _raiz(entrada["url_base"])
        for caminho in SONDAGEM:
            texto_termos = le_termos(raiz.rstrip("/") + caminho,
                                     "sondagem")
            if texto_termos:
                break
    if texto_termos:
        cit = citacao_reproducao(texto_termos)
        if cit and coleta.citacao_presente(cit, texto_termos):
            termos["citacao"] = cit
        licenca_nome, licenca_cit = \
            detectar_licenca_aberta(texto_termos)
        if licenca_cit and not coleta.citacao_presente(
                licenca_cit, texto_termos):
            licenca_nome, licenca_cit = None, None
        if not termos["citacao"] and not licenca_nome:
            # a página pode ser um hub (ex.: site-policy da
            # Agência Digital): desce um nível pelos links dela
            sub = achar_paginas_termos(
                extrair_links(busca(termos["url"]) or "",
                              termos["url"]), dominio)
            for cand in sub:
                if cand == termos["url"]:
                    continue
                texto2 = le_termos(cand, "link")
                if texto2:
                    cit2 = citacao_reproducao(texto2)
                    if cit2 and coleta.citacao_presente(
                            cit2, texto2):
                        termos["citacao"] = cit2
                    n2, c2 = detectar_licenca_aberta(texto2)
                    if c2 and coleta.citacao_presente(c2,
                                                      texto2):
                        licenca_nome, licenca_cit = n2, c2
                    break

    dados = {"existe": False, "url": "", "licenca": "",
             "citacao": "", "conferido_em": hoje}

    def le_dados_abertos(url, via):
        """Lê a página do canal de dado aberto e detecta a
        licença PELO TEXTO; sem licença nomeada, desce um
        nível pela página de termos do próprio canal."""
        html = busca(url)
        if not html:
            return
        texto = coleta.texto_de(html)
        dados["existe"] = True
        dados["url"] = url
        dados["via"] = via
        nome_od, cit_od = detectar_licenca_aberta(texto)
        texto_fonte = texto
        if not nome_od:
            for u2, a2 in extrair_links(html, url):
                if any(s in (a2 or "") for s in
                       ("利用規約", "ライセンス", "利用条件")):
                    html2 = busca(u2)
                    if html2:
                        texto2 = coleta.texto_de(html2)
                        n2, c2 = detectar_licenca_aberta(texto2)
                        if n2:
                            nome_od, cit_od = n2, c2
                            texto_fonte = texto2
                    break
        if nome_od and cit_od and coleta.citacao_presente(
                cit_od, texto_fonte):
            dados["licenca"] = nome_od
            dados["citacao"] = cit_od
            return
        cit = _melhor_frase(texto, ("利用条件", "ライセンス",
                                     "出典", "二次利用"))
        if cit and coleta.citacao_presente(cit, texto):
            dados["citacao"] = cit

    url_od = achar_pagina_dados_abertos(links, dominio)
    if url_od:
        le_dados_abertos(url_od, "link_do_site")
    if not dados["existe"] and entrada.get(
            "portal_dados_abertos"):
        # o canal oficial de dado aberto do ente, declarado
        # no registro (ex.: o município publica no portal da
        # província) — a URL é do registro, a licença é do
        # texto lido no portal. A licença do canal aberto é
        # da EDIÇÃO aberta: fica no campo dados_abertos e
        # NÃO muda o veredito dos termos do site (um ente
        # pode restringir o site e abrir o dado — os dois
        # fatos convivem, nunca se fundem)
        le_dados_abertos(entrada["portal_dados_abertos"],
                         "portal_declarado")

    veredito = classifica(termos["url"], termos["citacao"],
                          licenca_nome)
    termos["veredito"] = veredito
    if licenca_cit and veredito == "licenca_aberta_explicita":
        termos["licenca_aberta"] = licenca_nome
        termos["citacao_licenca"] = licenca_cit
    return {"termos": termos, "dados_abertos": dados,
            "veredito_licenca": veredito}


def varrer(fontes, buscar_fn=coleta.buscar, hoje=None):
    """Varre TODAS as fontes do registro (nacionais + a do
    teste) e devolve (fontes_atualizadas, fichas) — as fichas
    alimentam o relatório licencas.md."""
    hoje = hoje or datetime.now(JST).strftime("%Y-%m-%d")
    cache = {}
    fichas = []
    for entrada in fontes.get("fontes_nacionais") or []:
        res = varrer_fonte(entrada, buscar_fn, hoje, cache)
        entrada.update(res)
        fichas.append((entrada.get("orgao", ""), entrada))
    teste = fontes.get("fonte_do_teste") or {}
    if teste.get("url_base"):
        entrada = {"orgao": teste.get("orgao", ""),
                   "tema": "fonte do teste (município)",
                   "url_base": teste["url_base"],
                   "dominio": teste.get("dominio", ""),
                   "paginas_lidas": teste.get("paginas_lidas")
                                    or [],
                   "portal_dados_abertos":
                       teste.get("portal_dados_abertos")}
        res = varrer_fonte(entrada, buscar_fn, hoje, cache)
        teste.update(res)
        fichas.append((teste.get("orgao", ""), teste))
    fontes["licencas_conferido_em"] = hoje
    return fontes, fichas


# ---------- o relatório ----------

_ROTULO_VEREDITO = {
    "licenca_aberta_explicita":
        "LICENÇA ABERTA EXPLÍCITA — o texto da licença foi "
        "encontrado e citado na página oficial",
    "termos_lidos":
        "TERMOS LIDOS — a página de termos foi lida e citada; "
        "sem licença aberta explícita e sem proibição expressa "
        "de reprodução na citação registrada",
    "termos_restringem":
        "TERMOS RESTRINGEM — os termos proíbem expressamente a "
        "reprodução (citação abaixo sustenta)",
    "nao_diz_licenca":
        "NÃO DIZ DE LICENÇA — nenhuma página de termos "
        "encontrada ou legível, ou a página lida não declara "
        "reprodução nem nomeia licença; o silêncio não vira "
        "inferência",
}


def gerar_relatorio(fontes, fichas, hoje):
    linhas = [
        "# Licenças e termos das fontes — família procedimentos",
        "",
        f"Varredura de {hoje}: a página de termos e a edição em "
        "dado aberto de cada fonte que a frota lê, conferidas ao "
        "vivo, com citação verbatim. Fonte sem veredito de "
        "licença fica marcada — igual ao NÃO DIZ dos fatos.",
        "",
        "O veredito registra **o que os termos dizem** (lido e "
        "citado), não parecer jurídico: a nossa leitura de uso "
        "continua a do desenho — fato extraído não é obra, a "
        "citação é prova interna, texto/foto/PDF da fonte nunca "
        "viram mercadoria.",
        "",
        "Limite declarado da edição em dado aberto: a busca "
        "cobre os links das páginas da própria fonte e o canal "
        "declarado no registro. O portal nacional DATA GO JP "
        "existe como canal dos órgãos nacionais, mas não "
        "respondeu desta rede na data da varredura — a ligação "
        "fonte a fonte com ele fica pra próxima rodada, e o "
        "'não encontrado' abaixo é sempre 'não encontrado "
        "ligado das páginas lidas'.",
        "",
    ]
    contagem = {v: 0 for v in VEREDITOS_LICENCA}
    for orgao, e in fichas:
        t = e.get("termos") or {}
        d = e.get("dados_abertos") or {}
        v = e.get("veredito_licenca", "nao_diz_licenca")
        contagem[v] = contagem.get(v, 0) + 1
        linhas += [f"## {orgao}", ""]
        if e.get("tema"):
            linhas.append(f"- Tema no registro: {e['tema']}")
        linhas.append(f"- Veredito: **{_ROTULO_VEREDITO[v]}**")
        if t.get("url"):
            linhas.append(f"- Página de termos: {t['url']}"
                          f" (achada por "
                          f"{t.get('descoberta', 'link')})")
            if t.get("citacao"):
                linhas.append(f"- O que os termos dizem sobre "
                              f"reprodução: 「{t['citacao']}」")
            else:
                linhas.append("- O que os termos dizem sobre "
                              "reprodução: a página foi lida, "
                              "mas o texto lido não declara "
                              "reprodução nem nomeia licença — "
                              "NÃO DIZ dentro da página de termos")
            if t.get("citacao_licenca"):
                linhas.append(
                    f"- Licença aberta nomeada na página "
                    f"({t.get('licenca_aberta', '')}): "
                    f"「{t['citacao_licenca']}」")
        else:
            linhas.append("- Página de termos: nenhuma "
                          "encontrada ou legível nesta varredura")
        if d.get("existe"):
            linhas.append(f"- Dado aberto: **existe** — "
                          f"{d['url']} (via "
                          f"{d.get('via', 'link_do_site')})")
            if d.get("licenca"):
                linhas.append(f"  - Licença: {d['licenca']} — "
                              f"「{d.get('citacao', '')}」")
            elif d.get("citacao"):
                linhas.append(f"  - Condição de uso citada: "
                              f"「{d['citacao']}」")
            else:
                linhas.append("  - Licença: a página de dado "
                              "aberto não nomeia a licença no "
                              "texto lido (NÃO DIZ de licença da "
                              "edição aberta)")
        else:
            linhas.append("- Dado aberto: **não encontrado** "
                          "ligado das páginas lidas nesta "
                          "varredura")
        linhas.append("")
    linhas += [
        "## A conta",
        "",
        f"- Fontes varridas: {len(fichas)}",
    ]
    for v in VEREDITOS_LICENCA:
        if contagem.get(v):
            linhas.append(f"- {_ROTULO_VEREDITO[v].split(' —')[0]}"
                          f": {contagem[v]}")
    nd = contagem.get("nao_diz_licenca", 0)
    linhas.append(f"- **NÃO DIZ de licença: {nd}** "
                  f"({'nenhuma fonte em silêncio' if nd == 0 else 'declarados acima, fonte a fonte'})")
    linhas += [
        "",
        "## Recomendação registrada (não executada)",
        "",
        "Quando a coleta for atualizada, **preferir a edição em "
        "dado aberto da mesma informação onde ela existir** — a "
        "mesma informação com a licença mais limpa possível. "
        "Onde só houver a página comum, vale a regra de sempre: "
        "fato livre, citação como prova interna, texto e PDF "
        "nunca viram mercadoria. A troca de preferência é "
        "decisão do Fabricio, não desta varredura.",
        "",
    ]
    return "\n".join(linhas)


def rodar(base, buscar_fn=coleta.buscar, hoje=None):
    """Executa a varredura sobre o fontes.json da família e
    grava fontes.json (campos aditivos) + licencas.md.
    Devolve as fichas."""
    hoje = hoje or datetime.now(JST).strftime("%Y-%m-%d")
    caminho = base / "fontes.json"
    fontes = json.loads(caminho.read_text(encoding="utf-8"))
    fontes, fichas = varrer(fontes, buscar_fn=buscar_fn,
                            hoje=hoje)
    caminho.write_text(
        json.dumps(fontes, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    (base / "licencas.md").write_text(
        gerar_relatorio(fontes, fichas, hoje), encoding="utf-8")
    return fichas


def main(argv=None):
    base = Path(__file__).resolve().parent
    # Cofre degradado (402/cota): arquivo do cofre nao baixado
    # degrada DECLARADO, nunca FileNotFound (classe 2026-12-25).
    if not (base / "fontes.json").exists():
        print("DEGRADADO DECLARADO: cofre nao baixado "
              "(fontes.json) — turno nao roda, nada sobrescrito")
        return 0
    fichas = rodar(base)
    for orgao, e in fichas:
        d = e.get("dados_abertos") or {}
        print(f"licencas [{orgao}]: "
              f"{e.get('veredito_licenca')} | dado aberto: "
              f"{'sim' if d.get('existe') else 'não'}"
              f"{(' (' + d['licenca'] + ')') if d.get('licenca') else ''}")
    nd = sum(1 for _, e in fichas
             if e.get("veredito_licenca") == "nao_diz_licenca")
    print(f"licencas: {len(fichas)} fontes varridas | "
          f"{nd} NÃO DIZ de licença")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
