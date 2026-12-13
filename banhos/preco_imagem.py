#!/usr/bin/env python3
"""Leitor de tabela de preços em IMAGEM — o PRIMEIRO olho da
fatia de banhos (algoritmo aprovado pelo Fabricio, 2026-12-09).

O problema (provado): casa/rede que publica a tabela de preços
como IMAGEM deixava o preço em NÃO DIZ pra sempre — a extração
da fatia é determinística por texto e imagem não é texto (caso
real: os pacotes das lojas 快活CLUB, cuja 料金表 é um PNG).

O desenho (a doutrina da casa aplicada ao olho):
- GATILHO ESTREITO: só entra quando o extrator de preço por
  texto já falhou (NÃO DIZ) E a página oficial tem imagem
  candidata a tabela de preços (contexto de 料金/price/pack —
  ver candidatos_imagem). Fora do gatilho, a fatia continua
  ZERO olho, como sempre.
- O OLHO SÓ TRANSCREVE: a chamada de visão (o rodízio da frota,
  visao/olho.py — Groq → Gemini → OpenRouter → Cloudflare, só
  modelos grátis, chaves por ambiente) devolve a transcrição
  LITERAL das linhas da tabela. Quem extrai o preço das linhas
  é o MESMO extrator determinístico do texto (o de cafés ou o
  de onsen, injetado pelo chamador) — nenhuma lógica nova de
  preço nasce aqui, e o fato nasce com citação: URL da imagem
  + trecho transcrito que sustenta o número (o validador de
  procedência dos leitores confere, igual ao texto).
- TETO: MAX_IMAGENS chamadas de olho por ficha (2). Banner que
  não é tabela não rende fato (a transcrição não casa o padrão
  de preço) e consome orçamento — por isso, antes de gastar
  olho, as candidatas baixadas são ordenadas pela FORMA: a
  tabela de preços é retrato (altura ≥ largura; medido no
  gabarito: 0,99–1,6), o banner é faixa (0,15–0,34). Download
  não consome olho; o olho só vê as mais "cara de tabela".
- NUNCA CHUTA: transcrição ilegível, olho fora do ar, valores
  divergentes ou tabela com preços SEM imposto (+税/税別 —
  fora do padrão 税込 das fichas; caso real: a
  tabela de 2019 da 快活CLUB 新発田店, 991円+税, contra os
  590円 税込 atuais da própria rede) = NÃO DIZ + dúvida
  registrada.
- CONFIRMAÇÃO (a divergência aplicada ao olho): fato de
  imagem só entra com DUAS transcrições independentes da
  MESMA imagem extraindo o MESMO valor — a segunda chamada
  do orçamento é a confirmação da primeira. Divergiu (ou o
  orçamento acabou antes de confirmar) = NÃO DIZ + dúvida.
  Motivo provado no gabarito de 2026-12-09: numa corrida, a
  transcrição da tabela de 新発田 devolveu um valor que não
  existe na tabela (870) — olho é estocástico, e a frota não
  publica leitura única de olho. Falha do olho NUNCA
  derruba a leitura da casa: este caminho devolve "sem fato"
  e a ficha segue com o NÃO DIZ honesto do texto.

Gabarito: banhos/gabarito_preco_imagem.json — 5 tabelas reais
da 快活CLUB com verdade de campo por rota independente (o JSON
oficial de preços da rede, /public/<loja>.json, + leitura
visual do construtor): 3 extrações corretas e 2 recusas
corretas (a tabela +税 defasada e a loja sem tabela estática).
"""

import json
import re
import urllib.parse
import urllib.request

from analise.motor import busca

MAX_IMAGENS = 2            # teto de chamadas de olho por ficha
MAX_DOWNLOADS = 6          # teto de imagens baixadas por ficha
_TAM_MAX = 6 * 1024 * 1024  # imagem maior que isto não vai ao olho
_EXT_IMG = (".png", ".jpg", ".jpeg", ".webp")
_CHAVES_CTX = ("料金", "price", "PRICE", "パック", "pack")

PROMPT = (
    "Transcreva EXATAMENTE o texto desta imagem de tabela de "
    "preços japonesa, sem interpretar nada.\n"
    "Regras:\n"
    "- Uma LINHA da tabela por item do array \"linhas\": o "
    "rótulo da linha primeiro e as células de preço em seguida, "
    "separadas por um espaço (ex.: \"3時間パック 650円 1,100円\").\n"
    "- Copie os caracteres como estão: números, 円, vírgulas, "
    "símbolos como +税 ou 税込, e o cabeçalho das colunas.\n"
    "- Inclua também as notas de rodapé da tabela.\n"
    "- NÃO converta valores, NÃO some imposto, NÃO complete "
    "valor que não esteja visível.\n"
    "- Se a imagem não for uma tabela de preços, transcreva o "
    "texto visível mesmo assim, linha por linha.\n"
    "- Se nada for legível, devolva \"ilegivel\": true e "
    "\"linhas\": [].\n"
    "Responda SOMENTE com um objeto JSON, sem markdown: "
    "{\"linhas\": [\"...\", \"...\"], \"ilegivel\": false}"
)


# ------------------------------------------------------------------
# Candidatas: imagens com cara de tabela de preços
# ------------------------------------------------------------------

def _secoes_preco(html_txt):
    """Intervalos (início, fim) das <section> cujo cabeçalho
    (h1/h2) fala de preço — 料金表/PRICE. A tabela mora numa
    seção dessas; banner fora da seção não é candidato."""
    intervalos = []
    for m in re.finditer(r"<section\b[^>]*>", html_txt, re.I):
        fim = html_txt.lower().find("</section>", m.end())
        if fim < 0:
            fim = len(html_txt)
        bloco = html_txt[m.start():fim]
        cab = re.search(r"<h[12]\b[^>]*>(.*?)</h[12]>", bloco,
                        re.I | re.S)
        if cab and any(k in cab.group(1) for k in _CHAVES_CTX):
            intervalos.append((m.start(), fim))
    return intervalos


def candidatos_imagem(html_txt, url_base, bloqueados=()):
    """URLs absolutas das imagens candidatas, na ordem do
    documento, sem repetir. Candidata = o próprio tag fala de
    preço (src/alt/class com 料金/price/pack), OU a imagem está
    numa <figure class="price-img">, OU está dentro de uma
    <section> de preço (ver _secoes_preco). Só raster
    (png/jpg/webp); SVG é ícone decorativo. `bloqueados`:
    substrings de URL proibidas pelo chamador (ex.: 'vacancy'
    dos cafés). Banner DENTRO da seção de preço entra como
    candidato e é recusado depois, pela transcrição — a
    detecção promete plausibilidade, não certeza."""
    secoes = _secoes_preco(html_txt)
    figuras = [(m.start(), m.end()) for m in re.finditer(
        r'<figure[^>]*class="[^"]*price[^"]*"[^>]*>', html_txt, re.I)]
    saida, vistos = [], set()
    for m in re.finditer(r'<img[^>]+>', html_txt, flags=re.I):
        tag = m.group(0)
        src = re.search(r'src=["\']([^"\']+)["\']', tag, re.I)
        if not src:
            continue
        url = urllib.parse.urljoin(url_base, src.group(1))
        caminho = urllib.parse.urlparse(url).path.lower()
        if not caminho.endswith(_EXT_IMG):
            continue
        if any(b in url.lower() for b in bloqueados):
            continue
        if url in vistos:
            continue
        pos = m.start()
        eh = any(k in tag for k in _CHAVES_CTX) \
            or any(a <= pos <= b for a, b in figuras) \
            or any(a <= pos <= b for a, b in secoes)
        if not eh:
            continue
        vistos.add(url)
        saida.append(url)
    return saida


# ------------------------------------------------------------------
# Download educado da imagem (a mesma educação da busca)
# ------------------------------------------------------------------

def baixar_imagem(url):
    """Devolve (bytes, mime). Levanta Exception em qualquer
    falha — quem chama trata como 'sem fato', nunca como erro
    da casa. Respeita a educação por host da camada de busca."""
    host = urllib.parse.urlparse(url).netloc
    busca._educado(host)
    req = urllib.request.Request(url, headers={"User-Agent": busca.UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read(_TAM_MAX + 1)
        ctype = (r.headers.get_content_type() or "").lower()
    if len(raw) > _TAM_MAX:
        raise ValueError("imagem maior que o teto de 6 MB")
    if ctype in ("image/png", "image/jpeg", "image/webp"):
        return raw, ctype
    caminho = urllib.parse.urlparse(url).path.lower()
    for ext, mime in ((".png", "image/png"), (".jpg", "image/jpeg"),
                      (".jpeg", "image/jpeg"), (".webp", "image/webp")):
        if caminho.endswith(ext):
            return raw, mime
    raise ValueError(f"content-type inesperado: {ctype}")


# ------------------------------------------------------------------
# Forma da imagem (a tabela é retrato; o banner é faixa)
# ------------------------------------------------------------------

def _dimensoes(raw):
    """(largura, altura) de PNG/JPEG/WebP pelos cabeçalhos, ou
    None se não der pra saber."""
    import struct
    try:
        if raw[:8] == b"\x89PNG\r\n\x1a\n" and len(raw) >= 24:
            return struct.unpack(">II", raw[16:24])
        if raw[:2] == b"\xff\xd8":  # JPEG: varre os segmentos
            i = 2
            while i + 9 < len(raw):
                if raw[i] != 0xFF:
                    i += 1
                    continue
                marca = raw[i + 1]
                if marca in (0xC0, 0xC1, 0xC2):
                    h, w = struct.unpack(">HH", raw[i + 5:i + 9])
                    return w, h
                if marca in (0xD8, 0xD9) or 0xD0 <= marca <= 0xD7:
                    i += 2
                    continue
                tam = struct.unpack(">H", raw[i + 2:i + 4])[0]
                i += 2 + tam
            return None
        if raw[:4] == b"RIFF" and raw[8:12] == b"WEBP":
            if raw[12:16] == b"VP8X" and len(raw) >= 30:
                w = int.from_bytes(raw[24:27], "little") + 1
                h = int.from_bytes(raw[27:30], "little") + 1
                return w, h
            return None
    except Exception:
        return None
    return None


def _razao_tabela(raw):
    """Altura/largura: tabela de preços ≥ ~1; banner ≤ ~0,35.
    Sem dimensão legível, 0,5 (meio do caminho, ordem estável
    do documento decide entre iguais)."""
    d = _dimensoes(raw)
    if not d or not d[0]:
        return 0.5
    return d[1] / d[0]


# ------------------------------------------------------------------
# O olho: transcrição literal (parse testável, sem rede)
# ------------------------------------------------------------------

def parse_resposta_olho(texto):
    """Texto cru do olho -> (linhas, ilegivel) ou None se a
    resposta não for o JSON combinado (aí é 'sem fato')."""
    if not texto:
        return None
    t = texto.strip()
    if t.startswith("```"):
        t = re.sub(r"^```[a-z]*\s*|\s*```$", "", t).strip()
    try:
        doc = json.loads(t)
    except Exception:
        return None
    if not isinstance(doc, dict):
        return None
    linhas = doc.get("linhas")
    if not isinstance(linhas, list):
        return None
    linhas = [str(x).strip() for x in linhas if str(x).strip()]
    return linhas, bool(doc.get("ilegivel"))


def _olho_padrao(img_bytes, mime):
    """A chamada real: o rodízio de visão da frota. Import
    tardio e defensivo — sem o pacote visao ou sem chave no
    ambiente, levanta e o caminho desliga em silêncio."""
    from visao.olho import olhar
    return olhar(img_bytes, mime, PROMPT, dado_publico=True)  # imagem de página pública


# ------------------------------------------------------------------
# A leitura por imagem (o algoritmo)
# ------------------------------------------------------------------

_MARCAS_SEM_IMPOSTO = ("+税", "＋税", "税別")


def _uma_leitura(url_img, raw, mime, extrator, olho_fn):
    """UMA transcrição + extração determinística.
    Devolve (fato_ou_None, duvidas, olho_falhou)."""
    try:
        texto, provedor, modelo = olho_fn(raw, mime)
    except Exception:
        return None, [], True
    parsed = parse_resposta_olho(texto)
    if parsed is None:
        return None, [], False
    linhas, ilegivel = parsed
    if ilegivel or not linhas:
        return None, [], False
    if any(marca in linha for linha in linhas
           for marca in _MARCAS_SEM_IMPOSTO):
        return None, [{
            "campo": "preco_imagem",
            "motivo": "tabela em imagem com preços sem "
                      "imposto (+税/税別) — fora do padrão "
                      "da ficha, não entra",
            "fontes": [url_img]}], False
    fato, duv = extrator([(url_img, linhas)])
    for d in duv:
        d.setdefault("campo", "preco_imagem")
    if fato.get("veredito") == "NAO_DIZ":
        return None, duv, False
    fato["leitura"] = "imagem_olho"
    fato["imagem"] = url_img
    fato["olho"] = {"provedor": provedor, "modelo": modelo}
    return fato, duv, False


def ler_preco_imagem(paginas_html, extrator, bloqueados=(),
                     olho_fn=None, baixar_fn=None):
    """Tenta o preço nas tabelas em imagem das páginas.

    paginas_html: [(url_pagina, html_cru)] — as MESMAS páginas
    já lidas por texto (nenhuma busca nova de página).
    extrator: o extrator determinístico de preço do chamador
    (cafes._extrai_preco_pacote ou leitor._extrai_preco), que
    recebe [(url_imagem, linhas_transcritas)] e devolve
    (fato, duvidas) no formato da casa.

    Devolve (fato_ou_None, duvidas, chamadas_olho). fato None =
    o campo fica com o NÃO DIZ do texto. Fato só sai
    CONFIRMADO: duas transcrições da mesma imagem com o mesmo
    valor (ver a doutrina no docstring do módulo)."""
    olho_fn = olho_fn or _olho_padrao
    baixar_fn = baixar_fn or baixar_imagem
    duvidas = []
    chamadas = 0
    # Baixa as candidatas (download não é olho) e ordena pela
    # forma: as mais "cara de tabela" (retrato) primeiro.
    candidatas = []
    for url_pag, html_txt in paginas_html:
        for url_img in candidatos_imagem(html_txt, url_pag,
                                         bloqueados):
            if url_img not in candidatas:
                candidatas.append(url_img)
    baixadas = []
    for url_img in candidatas[:MAX_DOWNLOADS]:
        try:
            raw, mime = baixar_fn(url_img)
        except Exception:
            continue  # imagem fora do ar: próxima candidata
        baixadas.append((url_img, raw, mime))
    baixadas.sort(key=lambda t: _razao_tabela(t[1]), reverse=True)
    for url_img, raw, mime in baixadas:
        if chamadas >= MAX_IMAGENS:
            break
        chamadas += 1
        fato, duv, falhou = _uma_leitura(
            url_img, raw, mime, extrator, olho_fn)
        duvidas += duv
        if falhou:
            # Olho fora do ar/sem chave: desliga o caminho sem
            # derrubar a leitura (a ficha fica NÃO DIZ).
            return None, duvidas, chamadas
        if fato is None:
            continue  # banner/ilegível/+税: próxima candidata
        # CONFIRMAÇÃO: segunda transcrição da MESMA imagem.
        if chamadas >= MAX_IMAGENS:
            duvidas.append({
                "campo": "preco_imagem",
                "motivo": "fato de imagem sem orçamento pra "
                          "confirmação (2ª transcrição) — "
                          "leitura única de olho não entra",
                "fontes": [url_img]})
            return None, duvidas, chamadas
        chamadas += 1
        fato2, duv2, falhou2 = _uma_leitura(
            url_img, raw, mime, extrator, olho_fn)
        duvidas += duv2
        if falhou2 or fato2 is None \
                or fato2["valor"] != fato["valor"]:
            duvidas.append({
                "campo": "preco_imagem",
                "motivo": "transcrições do olho divergem na "
                          "mesma imagem — fato não entra",
                "valores": [fato["valor"],
                            fato2["valor"] if fato2 else None],
                "fontes": [url_img]})
            return None, duvidas, chamadas
        fato["confirmado"] = True
        return fato, duvidas, chamadas
    return None, duvidas, chamadas
