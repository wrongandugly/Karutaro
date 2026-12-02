#!/usr/bin/env python3
"""Colhedor multi-fonte — o escritor de transporte pesquisa
SOZINHO, sem olho (LLM) e sem curadoria manual.

Ordem de serviço: a fila analise/filas/transporte-colheita.json
recebe só os DOIS NOMES (título da Wikipedia de cada veículo) e
a classe comparada. Este robô faz o resto:

1. FONTES (escada determinística):
   a. Wikipedia JP pela API de wikitext — infobox ({{Infobox}}
      ou {{鉄道車両}}) + corpo segmentado por seção/frase;
   b. páginas ligadas do artigo (refs/links externos) pontuadas
      por regra — página oficial da operadora/fabricante e
      imprensa especializada; PDF entra no registro como
      "não lido" (sem parser na stdlib), nunca é chutado;
   c. as bases especializadas entram pela mesma escada quando
      citadas no artigo (tetsudo.com, jrrollingstock...).

2. ESCOPO POR FRASE: cada afirmação (claim) nasce com o escopo
   da frase que a contém — a classe comparada (alvo), outra
   classe (outra), a série inteira (serie) ou frase de
   comparação (misto). Uma frase que nomeia uma classe manda
   nela; as seguintes herdam dentro do mesmo parágrafo. A
   seleção por fonte prefere alvo > serie > misto; só 'outra'
   não serve pra classe comparada.

3. REGRA DOS DOIS ACORDOS: especificação de manchete (pitch,
   layout, tomada, largura) só é PRIMÁRIA com 2+ fontes
   independentes concordando depois da normalização (mm
   inteiros; tomada num enum fechado; suspensão em ranks).
   Uma fonte só = SECUNDÁRIA (aparece na tabela com a fonte
   nomeada, nunca decide veredito — fica fora da comparacao).
   Empate no topo (inclusive 1×1) = CONFLITO -> NÃO DIZ e o
   caso vai pra analise/duvidas-transporte.json. Minoria
   dissidente sob maioria = primário mantido + dissenso
   registrado (nunca escolha silenciosa). Mecanismo é
   multi-valor: cada item precisa dos seus 2 acordos.

4. PROCEDÊNCIA ATÉ A PÁGINA: cada número carrega {fonte, url,
   trecho}; o JSON da colheita (analise/dados/colheita-<slug>.
   json) guarda tudo; o validador pré-publicação ABORTA o
   pedido se algum número da página não tiver procedência ou
   se um secundário vazar pra comparacao.

Educação: a camada de busca do motor (≥4s/host, cache por
corrida) + UA honesto na API da Wikimedia. Zero olho.
"""

import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent  # analise/
sys.path.insert(0, str(BASE.parent))

from analise.motor import busca  # noqa: E402
from analise.motor.processa import HOJE  # noqa: E402
from analise.escritores.escritor import _gravar_json, _ler_json  # noqa: E402

UA_WIKI = "AgaindexAnaliseBot/1.0 (analise robot; repo wrongandugly/karutaro)"
FILA = BASE / "filas" / "transporte-colheita.json"
DUVIDAS = BASE / "duvidas-transporte.json"

MANCHETE = ("pitch_mm", "layout", "tomada", "largura_mm")
ROTULO_SPEC = {
    "pitch_mm": "シートピッチ", "layout": "座席配置",
    "tomada": "コンセント", "largura_mm": "座席幅",
    "susp": "サスペンション", "mesa": "テーブル",
    "bagagem": "荷物置場", "mecanismo": "座席の機構",
    "velocidade_kmh": "最高速度", "inicio": "営業運転開始",
    "reclinio": "リクライニング角度", "panorama": "展望席",
}
SUSP_ROTULO = {2: "フルアクティブサスペンション",
               1: "セミアクティブサスペンション",
               0: "アクティブサスペンションなし"}
TOMADA_ROTULO = {"todas": "全席", "janela": "窓側のみ",
                 "por-composição": "編成による", "nenhuma": "なし"}
MESA_ROTULO = {"grande": "大型テーブル", "costas": "背面テーブル",
               "comum": "収納式テーブル"}
BAGAGEM_ROTULO = {2: "大型荷物置場あり", 1: "荷物置場あり"}

# ------------------------------------------------------------------
# Escopo: qual classe uma frase/seção descreve
# ------------------------------------------------------------------

_ALVO = ("レギュラー", "普通車", "スタンダード")
_OUTRA = ("デラックス", "プレミアム", "グリーン", "ファースト",
          "スイート", "ロイヤル", "グランクラス", "特別車")


_FW = {0xFF01 + i: 0x21 + i for i in range(0x5E)}


def _meia_largura(texto):
    """Full-width ASCII (１１６ｃｍ, ２＋２) -> half-width."""
    return texto.translate(_FW)


def _escopo_de(texto):
    """alvo | outra | misto | None (não nomeia classe).
    Parênteses são contraste, não assunto: fora deles é que se
    decide de quem a frase fala."""
    texto = re.sub(r"（[^）]*）|\([^)]*\)", "", texto)
    alvo = any(t in texto for t in _ALVO)
    outra = any(t in texto for t in _OUTRA)
    if alvo and outra:
        return "misto"
    if alvo:
        return "alvo"
    if outra:
        return "outra"
    return None


def _frases_de(texto, escopo_base):
    """Frases com escopo: a frase que nomeia uma classe manda
    nela; as sem nome herdam a corrente do parágrafo; o parágrafo
    começa no escopo base (da seção/bloco)."""
    saida = []
    for parag in re.split(r"\n\s*\n", texto):
        parag = parag.strip()
        if not parag:
            continue
        corrente = escopo_base
        for frase in re.split(r"(?<=。)\s*", parag):
            frase = frase.strip()
            if not frase:
                continue
            proprio = _escopo_de(frase)
            if proprio:
                corrente = proprio
            saida.append((corrente, frase))
    return saida


def _paragrafos_de(texto, escopo_base):
    return [(escopo_base, p.strip()) for p in re.split(r"\n\s*\n", texto)
            if p.strip()]


# ------------------------------------------------------------------
# Wikipedia: limpeza, seções, infobox
# ------------------------------------------------------------------

def _limpa_wiki(texto):
    texto = re.sub(r"<ref[^>]*/>", "", texto)
    texto = re.sub(r"<ref[^>]*>.*?</ref>", "", texto, flags=re.S)
    texto = re.sub(r"<!--.*?-->", "", texto, flags=re.S)
    texto = re.sub(r"\[\[(?:ファイル|File|画像)[^\]]*\]\]", "", texto)
    texto = re.sub(r"\[\[[^\]|]+\|([^\]]+)\]\]", r"\1", texto)
    texto = re.sub(r"\[\[([^\]]+)\]\]", r"\1", texto)
    texto = re.sub(r"'''?", "", texto)
    texto = re.sub(r"<[^>]+>", "", texto)
    return _meia_largura(texto)


def _segmentos_wiki(wikitext):
    """(frases, paragrafos) do corpo do artigo, por seção."""
    limpo = _limpa_wiki(wikitext)
    partes = re.split(r"(?m)^(={2,6})\s*(.+?)\s*\1\s*$", limpo)
    secoes = [("serie", partes[0])]
    i = 1
    while i < len(partes):
        titulo = partes[i + 1] if i + 1 < len(partes) else ""
        corpo = partes[i + 2] if i + 2 < len(partes) else ""
        secoes.append((_escopo_de(titulo) or "serie", corpo))
        i += 3
    frases, paragrafos = [], []
    for base, corpo in secoes:
        frases += _frases_de(corpo, base)
        paragrafos += _paragrafos_de(corpo, base)
    return frases, paragrafos


def _bloco_template(wikitext, nomes):
    """Extrai o texto do primeiro template cujo nome casa."""
    for m in re.finditer(r"\{\{\s*([^\s\{|]+)", wikitext):
        if any(m.group(1).startswith(n) for n in nomes):
            prof, i = 0, m.start()
            while i < len(wikitext):
                if wikitext[i:i + 2] == "{{":
                    prof += 1
                    i += 2
                    continue
                if wikitext[i:i + 2] == "}}":
                    prof -= 1
                    i += 2
                    if prof == 0:
                        return wikitext[m.start():i]
                    continue
                i += 1
    return ""


def _infobox(wikitext):
    bruto = _bloco_template(wikitext, ("Infobox", "鉄道車両"))
    campos = {}
    if not bruto:
        return campos
    partes = re.split(r"\n\s*\|", bruto)
    for parte in partes[1:]:
        if "=" not in parte:
            continue
        chave, valor = parte.split("=", 1)
        valor = re.sub(r"\}\}\s*$", "", valor.strip())
        valor = valor.replace("&nbsp;", " ").replace("<br>", " ")
        valor = _limpa_wiki(valor)
        for _ in range(3):  # restos de templates {{R|...}}
            valor = re.sub(r"\{\{[^{}]*\}\}", "", valor)
        campos[chave.strip()] = re.sub(r"\s+", " ", valor).strip()
    return campos


def _claims_infobox(box):
    claims = []
    for chave in ("営業最高速度", "最高速度", "最高運転速度"):
        if chave in box:
            # o campo pode listar "登場時 120 km/h / 現行 130 km/h":
            # vale o ÚLTIMO valor em km/h (o vigente)
            nums = re.findall(r"([\d]+)\s*km/h", box[chave])
            if nums:
                claims.append({"spec": "velocidade_kmh",
                               "valor": int(nums[-1]),
                               "trecho": f"Infobox: {chave} = {box[chave]}",
                               "escopo": "serie"})
            break
    for chave in ("運用開始", "営業運転開始", "登場"):
        if chave in box:
            m = re.search(r"(\d{4})年\s*(?:(\d{1,2})月)?", box[chave])
            if m:
                valor = (f"{m.group(1)}年{int(m.group(2))}月"
                         if m.group(2) else f"{m.group(1)}年")
                claims.append({"spec": "inicio", "valor": valor,
                               "trecho": f"Infobox: {chave} = {box[chave]}",
                               "escopo": "serie"})
            break
    return claims


# ------------------------------------------------------------------
# HTML genérico (operadora / imprensa): texto e blocos por classe
# ------------------------------------------------------------------

def _texto_html(html):
    html = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", "", html)
    html = re.sub(r"(?i)<(br|/p|/div|/li|/tr|/h[1-6]|/section|/article)[^>]*>",
                  "\n", html)
    texto = re.sub(r"<[^>]+>", "", html)
    texto = (texto.replace("&nbsp;", " ").replace("&amp;", "&")
             .replace("&lt;", "<").replace("&gt;", ">"))
    texto = _meia_largura(texto)
    linhas = [re.sub(r"\s+", " ", l).strip() for l in texto.splitlines()]
    return "\n".join(l for l in linhas if l)


def _segmentos_html(texto):
    """Blocos delimitados por menções de classe (títulos de
    bloco das páginas de veículo): cada bloco herda o escopo do
    marcador que o abre; o texto antes do 1º marcador é 'serie'.
    Devolve (frases, paragrafos-bloco)."""
    marcas = []
    for token in _ALVO + _OUTRA:
        for m in re.finditer(re.escape(token), texto):
            marcas.append((m.start(), _escopo_de(token)))
    marcas.sort()
    blocos = []
    if not marcas or marcas[0][0] > 0:
        fim = marcas[0][0] if marcas else len(texto)
        blocos.append(("serie", texto[:fim]))
    for j, (pos, esc) in enumerate(marcas):
        fim = marcas[j + 1][0] if j + 1 < len(marcas) else len(texto)
        trecho = texto[pos:fim]
        # um bloco só interessa se tem conteúdo além do marcador
        if len(trecho) > 12:
            blocos.append((esc, trecho))
    frases, paragrafos = [], []
    for base, bloco in blocos:
        frases += _frases_de(bloco, base)
        paragrafos.append((base, bloco))
    return frases, paragrafos


# ------------------------------------------------------------------
# Extratores por rótulo (determinísticos, com sanidade)
# ------------------------------------------------------------------

_CON = r"[はがをの：:に]*"


def _claim(spec, valor, trecho, escopo):
    return {"spec": spec, "valor": valor,
            "trecho": trecho[:180], "escopo": escopo}


def _extrai_pitch(frases):
    out = []
    for esc, f in frases:
        if "先頭車" in f:
            continue  # a先頭車 tem pitch próprio: exceção, não é a regra
        for padrao in (r"シートピッチ" + _CON + r"\s*([\d,]+)\s*(mm|cm)",
                       r"前後間隔" + _CON + r"\s*([\d,]+)\s*(mm|cm)"):
            for m in re.finditer(padrao, f):
                v = int(m.group(1).replace(",", ""))
                if m.group(2) == "cm":
                    v *= 10
                if 700 <= v <= 1400:
                    out.append(_claim("pitch_mm", v, f, esc))
    return out


def _extrai_largura(frases):
    out = []
    for esc, f in frases:
        for m in re.finditer(
                r"(?:座席幅|シート幅|横幅)[^。]{0,14}?([\d]{3})\s*mm", f):
            v = int(m.group(1))
            if 380 <= v <= 620:
                out.append(_claim("largura_mm", v, f, esc))
        for m in re.finditer(
                r"([\d]{3})\s*mm[^。]{0,10}(?:の座席幅|のシート幅)", f):
            v = int(m.group(1))
            if 380 <= v <= 620:
                out.append(_claim("largura_mm", v, f, esc))
    return out


def _extrai_layout(frases):
    out = []
    for esc, f in frases:
        if "座席" not in f and "シート" not in f and "列" not in f:
            continue
        for m in re.finditer(r"([123])\s*列?\s*\+\s*([123])\s*列", f):
            out.append(_claim("layout", f"{m.group(1)}+{m.group(2)}",
                              f, esc))
    return out


def _tomada_valor(trecho):
    if re.search(r"編成(により|で異|ごと)", trecho):
        return "por-composição"
    if "全席" in trecho or "全座席" in trecho:
        return "todas"
    if "窓側" in trecho:
        return "janela"
    if re.search(r"コンセント(は|も)?(ない|なし|未設置)", trecho):
        return "nenhuma"
    return None


def _extrai_tomada(segmentos, regra_bloco):
    """Oficial/imprensa (regra_bloco): um veredito por bloco —
    a lista de equipamentos do bloco é a cobertura da classe.
    Wikipedia: frase a frase (um parágrafo mistura classes).
    Menção nua de コンセント (sem 全席/窓側) não decide nada."""
    frases, paragrafos = segmentos
    out = []
    if regra_bloco:
        for esc, p in paragrafos:
            if "コンセント" not in p:
                continue
            valor = _tomada_valor(p)
            if valor:
                out.append(_claim("tomada", valor, p, esc))
    else:
        for esc, f in frases:
            if "コンセント" not in f:
                continue
            valor = _tomada_valor(f)
            if valor:
                out.append(_claim("tomada", valor, f, esc))
    return out


def _extrai_susp(frases):
    out = []
    for esc, f in frases:
        if "フルアクティブ" in f:
            out.append(_claim("susp", 2, f, esc))
        elif "セミアクティブ" in f:
            out.append(_claim("susp", 1, f, esc))
    return out


def _extrai_reclinio(frases):
    out = []
    for esc, f in frases:
        for m in re.finditer(r"リクライニング[^。]{0,14}?(\d{2})\s*(?:度|°)",
                             f):
            v = int(m.group(1))
            if 10 <= v <= 80:
                out.append(_claim("reclinio", v, f, esc))
    return out


_FEATURES = ("バックシェル", "電動リクライニング",
             "可動式枕", "座面スライド")


def _extrai_mecanismo(frases):
    out = []
    for esc, f in frases:
        for feat in _FEATURES:
            if feat in f:
                out.append(_claim("mecanismo", feat, f, esc))
    return out


def _extrai_bagagem(frases):
    out = []
    for esc, f in frases:
        if "荷物" not in f:
            continue
        if re.search(r"大型|大きな|特大", f) \
                and re.search(r"置き?場|スペース|ロッカー|収容", f):
            out.append(_claim("bagagem", 2, f, esc))
        elif re.search(r"荷物置き?場|荷物スペース|荷物置きスペース", f):
            out.append(_claim("bagagem", 1, f, esc))
    return out


def _extrai_mesa(frases):
    out = []
    for esc, f in frases:
        if re.search(r"大型(の)?テーブル", f):
            out.append(_claim("mesa", "grande", f, esc))
        elif "背面テーブル" in f:
            out.append(_claim("mesa", "costas", f, esc))
        elif "収納式テーブル" in f:
            out.append(_claim("mesa", "comum", f, esc))
    return out


def _extrai_panorama(frases):
    out = []
    for esc, f in frases:
        if re.search(r"展望席|パノラマシート|展望車両", f):
            out.append(_claim("panorama", True, f, esc))
    return out


def _extrai_velocidade_html(frases):
    out = []
    for esc, f in frases:
        for m in re.finditer(r"最高速度" + _CON + r"\s*([\d]+)\s*km/h", f):
            out.append(_claim("velocidade_kmh", int(m.group(1)), f, esc))
    return out


def _extrai_tudo(segmentos, regra_bloco):
    frases, paragrafos = segmentos
    claims = []
    claims += _extrai_pitch(frases)
    claims += _extrai_largura(frases)
    claims += _extrai_layout(frases)
    claims += _extrai_tomada(segmentos, regra_bloco)
    claims += _extrai_susp(frases)
    claims += _extrai_reclinio(frases)
    claims += _extrai_mecanismo(frases)
    claims += _extrai_bagagem(frases)
    claims += _extrai_mesa(frases)
    claims += _extrai_panorama(frases)
    if regra_bloco:
        claims += _extrai_velocidade_html(frases)
    return claims


# ------------------------------------------------------------------
# Seleção por fonte (escopo) + resolvedor (dois acordos)
# ------------------------------------------------------------------

def _seleciona_da_fonte(claims):
    """Por fonte e spec: o pool do melhor escopo presente
    (alvo > serie > misto; 'outra' nunca serve). Pool com 2+
    valores distintos = a fonte se abstém (conflito interno).
    Mecanismo é multi-valor: passa inteiro."""
    selecionados, conflitos = [], []
    specs = {}
    for c in claims:
        specs.setdefault(c["spec"], []).append(c)
    for spec, cs in specs.items():
        if spec == "mecanismo":
            selecionados += [c for c in cs if c["escopo"] != "outra"]
            continue
        alvo = [c for c in cs if c["escopo"] == "alvo"]
        serie = [c for c in cs if c["escopo"] == "serie"]
        misto = [c for c in cs if c["escopo"] == "misto"]
        # prioridade de escopo: a frase da classe comparada manda;
        # depois a afirmação de série (seção neutra); depois a
        # frase mista (comparação). Só 'outra' = nada pro alvo.
        if alvo:
            pool = alvo
        elif serie:
            pool = serie
        elif misto:
            pool = misto
        else:
            pool = []
        valores = {c["valor"] for c in pool}
        if len(valores) == 1:
            selecionados += pool
        elif len(valores) > 1:
            conflitos.append({"spec": spec,
                              "valores": sorted(map(str, valores))})
    return selecionados, conflitos


def _fonte_de(claim, fonte):
    return {"nome": fonte["nome"], "nome_curto": fonte["nome_curto"],
            "url": fonte["url"], "trecho": claim["trecho"]}


def resolver(fontes):
    """fontes: [{nome, nome_curto, url, selecionados}].
    Devolve {spec: resolucao} + lista de dúvidas."""
    specs = {}
    for idx, fonte in enumerate(fontes):
        for c in fonte["selecionados"]:
            specs.setdefault(c["spec"], []).append((idx, c))
    resolucoes, duvidas = {}, []
    for spec, pares in specs.items():
        if spec == "mecanismo":
            por_item = {}
            for idx, c in pares:
                por_item.setdefault(c["valor"], {}) \
                    .setdefault(idx, []).append(c)
            primario, secundario = [], []
            fontes_prim = []
            for item in _FEATURES:
                if item not in por_item:
                    continue
                if len(por_item[item]) >= 2:
                    primario.append(item)
                    for idx, cs in por_item[item].items():
                        fontes_prim += [_fonte_de(cs[0], fontes[idx])]
                else:
                    secundario.append(item)
            if primario:
                resolucoes[spec] = {
                    "nivel": "primario", "valor": primario,
                    "fontes": fontes_prim,
                    "secundarios": secundario}
            elif secundario:
                resolucoes[spec] = {
                    "nivel": "secundario", "valor": secundario,
                    "fontes": [_fonte_de(cs[0], fontes[idx])
                               for item in secundario
                               for idx, cs in por_item[item].items()]}
            continue
        por_valor = {}
        for idx, c in pares:
            por_valor.setdefault(c["valor"], {}) \
                .setdefault(idx, []).append(c)
        ranking = sorted(por_valor.items(),
                         key=lambda kv: -len(kv[1]))
        topo_valor, topo_fontes = ranking[0]
        n_topo = len(topo_fontes)
        fontes_topo = [_fonte_de(cs[0], fontes[idx])
                       for idx, cs in topo_fontes.items()]
        rivais = {v: sorted(fontes[i]["nome_curto"] for i in fs)
                  for v, fs in ranking[1:]}
        if n_topo >= 2 and (len(ranking) == 1
                            or len(ranking[1][1]) < n_topo):
            resolucoes[spec] = {"nivel": "primario", "valor": topo_valor,
                                "fontes": fontes_topo}
            if rivais:
                duvidas.append({"spec": spec, "tipo": "dissenso",
                                "detalhe": {
                                    "mantido": str(topo_valor),
                                    "dissenso": {str(v): f
                                                 for v, f in rivais.items()}}})
        elif len(ranking) == 1 and n_topo == 1:
            resolucoes[spec] = {"nivel": "secundario",
                                "valor": topo_valor, "fontes": fontes_topo}
        else:
            resolucoes[spec] = {"nivel": "conflito", "valor": None,
                                "fontes": fontes_topo}
            duvidas.append({"spec": spec, "tipo": "conflito",
                            "detalhe": {
                                str(v): sorted(fontes[i]["nome_curto"]
                                               for i in fs)
                                for v, fs in por_valor.items()}})
    return resolucoes, duvidas


# ------------------------------------------------------------------
# Coleta: Wikipedia + candidatos ligados do artigo
# ------------------------------------------------------------------

def _busca_wiki(titulo):
    url = ("https://ja.wikipedia.org/w/api.php?action=query&format=json"
           "&prop=revisions&rvprop=content&rvslots=main&titles="
           + urllib.parse.quote(titulo))
    busca._educado("ja.wikipedia.org")
    req = urllib.request.Request(url, headers={"User-Agent": UA_WIKI})
    with urllib.request.urlopen(req, timeout=60) as r:
        dados = json.loads(r.read().decode("utf-8"))
    paginas = dados["query"]["pages"]
    pagina = next(iter(paginas.values()))
    rev = pagina["revisions"][0]
    return rev["slots"]["main"]["*"]


def _candidatos(wikitext, veiculo):
    """URLs citadas nas REFERÊNCIAS do artigo (<ref>), pontuadas
    por regra. Devolve (para_buscar, registros_pdf).
    Oficial = contexto com 公式 ou caminho de imprensa/veículos
    da operadora (/kouhou/, /Train/)."""
    achados = {}
    for m in re.finditer(r"https?://[^\s\]\)\|\"'<>]+", wikitext):
        url = m.group(0).rstrip(".,;")
        ini = max(0, m.start() - 60)
        achados.setdefault(url, wikitext[ini:m.start()])
    digitos = re.findall(r"\d{3,}", veiculo.get("wiki", ""))
    bons, pdfs = [], []
    for url, contexto in achados.items():
        host = urllib.parse.urlparse(url).netloc
        if any(h in host for h in ("wikipedia.org", "wikimedia.org",
                                   "archive.org", "google.", "twitter.com",
                                   "x.com", "facebook.com", "instagram.com",
                                   "youtube.com")):
            continue
        if url.lower().split("?")[0].endswith(".pdf"):
            pdfs.append(url)
            continue
        pontos = 0
        if any(d in url for d in digitos):
            pontos += 3
        if re.search(r"train|kouhou|tetsudo|vehicle|car", url, re.I):
            pontos += 2
        if "公式" in contexto or "車両" in contexto:
            pontos += 2
        if veiculo.get("curto", "") in contexto:
            pontos += 1
        oficial = ("公式" in contexto or "/kouhou/" in url
                   or "/Train/" in url)
        if pontos >= 2:
            bons.append((pontos, url, oficial))
    bons.sort(key=lambda t: -t[0])
    return bons[:3], pdfs[:6]


def _colhe_veiculo(veiculo):
    """Colhe um veículo em todas as fontes. Devolve
    (fontes_para_o_resolvedor, tentadas, resolucoes, duvidas)."""
    tentadas = []
    fontes = []
    titulo = veiculo["wiki"]
    wiki_url = "https://ja.wikipedia.org/wiki/" + urllib.parse.quote(titulo)
    try:
        wt = _busca_wiki(titulo)
    except Exception as e:
        tentadas.append({"url": wiki_url, "resultado": f"falhou: {e}"})
        return fontes, tentadas, {}, []
    claims = _claims_infobox(_infobox(wt))
    claims += _extrai_tudo(_segmentos_wiki(wt), regra_bloco=False)
    sel, conf = _seleciona_da_fonte(claims)
    fontes.append({"nome": "Wikipedia 日本語版", "nome_curto": "Wikipedia",
                   "url": wiki_url, "selecionados": sel,
                   "conflitos_internos": conf})
    tentadas.append({"url": wiki_url, "resultado": f"{len(claims)} claims"})
    candidatos, pdfs = _candidatos(wt, veiculo)
    for url in pdfs:
        tentadas.append({"url": url,
                         "resultado": "PDF — não lido (sem parser)"})
    for _pontos, url, oficial in candidatos:
        host = urllib.parse.urlparse(url).netloc.replace("www.", "")
        nome_curto = "公式ページ" if oficial else host
        nome = (f"公式ページ（{host}）" if oficial
                else f"専門・報道（{host}）")
        try:
            res = busca.buscar(url)
            claims = _extrai_tudo(
                _segmentos_html(_texto_html(res["texto"])),
                regra_bloco=True)
            sel, conf = _seleciona_da_fonte(claims)
            fontes.append({"nome": nome, "nome_curto": nome_curto,
                           "url": url, "selecionados": sel,
                           "conflitos_internos": conf})
            tentadas.append({"url": url,
                             "resultado": f"{len(claims)} claims"})
        except Exception as e:
            tentadas.append({"url": url, "resultado": f"falhou: {e}"})
    resolucoes, duvidas = resolver(fontes)
    return fontes, tentadas, resolucoes, duvidas


# ------------------------------------------------------------------
# Montagem do duelo (formato do escritor de transporte)
# ------------------------------------------------------------------

def _resolvido(res, spec):
    r = res.get(spec)
    return r if r and r["nivel"] in ("primario", "secundario") else None


def _primario(res, spec):
    r = res.get(spec)
    return r if r and r["nivel"] == "primario" else None


def _celula(spec, r):
    if not r:
        return None
    v = r["valor"]
    if spec == "pitch_mm":
        texto = f"{v:,} mm"
    elif spec == "largura_mm":
        texto = f"{v} mm"
    elif spec == "layout":
        texto = v.replace("+", "列+") + "列"
    elif spec == "tomada":
        texto = TOMADA_ROTULO.get(v)
    elif spec == "mesa":
        texto = MESA_ROTULO.get(v)
    elif spec == "bagagem":
        texto = BAGAGEM_ROTULO.get(v)
    elif spec == "susp":
        texto = SUSP_ROTULO.get(v)
    elif spec == "mecanismo":
        texto = "・".join(v)
    elif spec == "velocidade_kmh":
        texto = f"{v} km/h"
    elif spec == "reclinio":
        texto = f"{v}度"
    elif spec == "panorama":
        texto = "展望席あり"
    else:  # inicio
        texto = str(v)
    if texto is None:
        return None
    if r["nivel"] == "secundario":
        texto += f"（出典：{r['fontes'][0]['nome_curto']}のみ）"
    return texto


def _comparacao_de(res):
    pitch = _primario(res, "pitch_mm")
    largura = _primario(res, "largura_mm")
    tomada = _primario(res, "tomada")
    susp = _primario(res, "susp")
    mesa = _primario(res, "mesa")
    bagagem = _primario(res, "bagagem")
    panorama = _primario(res, "panorama")
    return {
        "pitch_mm": pitch["valor"] if pitch else None,
        "largura_mm": largura["valor"] if largura else None,
        "tomada_todas": (tomada["valor"] == "todas") if tomada else None,
        "susp_rank": susp["valor"] if susp else None,
        "susp_rotulo": SUSP_ROTULO.get(susp["valor"], "") if susp else "",
        "mesa_pc": (mesa["valor"] == "grande") if mesa else False,
        "展望": bool(panorama and panorama["valor"]),
        "bagagem_rank": bagagem["valor"] if bagagem else 0,
    }


def _atencoes(nome, res):
    out = []
    if not _resolvido(res, "tomada"):
        out.append(
            f"{nome}のコンセントは、今回の自動収集では公開資料で"
            "確認できなかった（公式情報なし）。vereditoが根拠にする"
            "のは、確認できた側の条件だけ。")
    tom = _resolvido(res, "tomada")
    if tom and tom["nivel"] == "primario" \
            and tom["valor"] == "por-composição":
        out.append(
            f"{nome}のコンセントは編成によって違う（全席の編成と、"
            "窓側のみの編成がある）。乗る編成は選べないため、"
            "「全席あるはず」で電池を計画すると外れることがある。")
    for spec in MANCHETE:
        r = res.get(spec)
        if not r:
            continue
        if r["nivel"] == "secundario":
            out.append(
                f"{nome}の{ROTULO_SPEC[spec]}は、1つの出典"
                f"（{r['fontes'][0]['nome_curto']}）だけで確認した値。"
                "表では出典を明記しているが、複数出典で一致した値"
                "ではない。")
        elif r["nivel"] == "conflito":
            out.append(
                f"{nome}の{ROTULO_SPEC[spec]}は出典によって値が"
                "食い違うため、この対決では公式情報なしとした。"
                "食い違いは収集記録に残してある。")
    return out


_LINHAS = [
    ("シートピッチ（脚まわりの実測）", "pitch_mm"),
    ("座席配置", "layout"),
    ("座席幅", "largura_mm"),
    ("リクライニング角度", "reclinio"),
    ("座席の機構", "mecanismo"),
    ("電源コンセント", "tomada"),
    ("テーブル", "mesa"),
    ("荷物置場（大きな荷物）", "bagagem"),
    ("サスペンション（揺れ対策）", "susp"),
    ("最高速度", "velocidade_kmh"),
    ("営業運転開始（系列）", "inicio"),
]


def montar_duelo(pedido, res_a, res_b):
    va, vb = pedido["veiculo_a"], pedido["veiculo_b"]
    especificacoes = []
    for rotulo, spec in _LINHAS:
        especificacoes.append({
            "rotulo": rotulo,
            "a": _celula(spec, _resolvido(res_a, spec)),
            "b": _celula(spec, _resolvido(res_b, spec))})
    fontes, vistos = [], set()
    for res in (res_a, res_b):
        for r in res.values():
            for f in r.get("fontes", []):
                if f["url"] not in vistos:
                    vistos.add(f["url"])
                    fontes.append({"nome": f["nome"], "url": f["url"],
                                   "acesso": HOJE})
    return {
        "slug": pedido["slug"], "tipo": "duelo",
        "titulo": pedido["titulo"], "rota": pedido["rota"],
        "veiculos": [
            {"id": "a", "nome": va["nome"],
             "classe": pedido.get("classe_rotulo", "")},
            {"id": "b", "nome": vb["nome"],
             "classe": pedido.get("classe_rotulo", "")}],
        "especificacoes": especificacoes,
        "comparacao": {"a": _comparacao_de(res_a),
                       "b": _comparacao_de(res_b)},
        "precos": {"nao_diz": True,
                   "referencia": "料金は自動収集の対象外（公式情報なし）。"
                                 "公式料金表で確認を。"},
        "atencoes": (_atencoes(va["nome"], res_a)
                     + _atencoes(vb["nome"], res_b)),
        "fontes": fontes,
    }


# ------------------------------------------------------------------
# Validador pré-publicação: número sem procedência aborta
# ------------------------------------------------------------------

def validar(duelo, colheita):
    problemas = []
    for lado in ("a", "b"):
        res = colheita["veiculos"][lado]["specs"]
        comp = duelo["comparacao"][lado]
        for spec, chave in (("pitch_mm", "pitch_mm"),
                            ("largura_mm", "largura_mm"),
                            ("susp", "susp_rank")):
            if comp.get(chave) is not None:
                r = res.get(spec)
                if not r or r["nivel"] != "primario" \
                        or r["valor"] != comp[chave]:
                    problemas.append(
                        f"{lado}.{chave} na comparacao sem primario")
        if comp.get("tomada_todas") is not None:
            r = res.get("tomada")
            if not r or r["nivel"] != "primario":
                problemas.append(f"{lado}.tomada_todas sem primario")
        for linha in duelo["especificacoes"]:
            valor = linha[lado]
            if valor is None:
                continue
            spec = dict((r, s) for r, s in _LINHAS)[linha["rotulo"]]
            r = res.get(spec)
            if not r or r["nivel"] not in ("primario", "secundario"):
                problemas.append(
                    f"{lado}.{spec} na tabela sem resolucao")
            elif _celula(spec, r) != valor:
                problemas.append(
                    f"{lado}.{spec} na tabela difere da resolucao")
        urls_fontes = {f["url"] for f in duelo["fontes"]}
        for spec, r in res.items():
            for f in r.get("fontes", []):
                if f["url"] not in urls_fontes:
                    problemas.append(
                        f"{lado}.{spec}: fonte fora da pagina")
    if problemas:
        raise ValueError("validacao falhou: " + "; ".join(problemas))
    return True


# ------------------------------------------------------------------
# Main: a fila é a ordem inteira
# ------------------------------------------------------------------

MAX_TENTATIVAS = 3


def _registra_falha(pedido, erro):
    """B25(a): falha NÃO aposenta o pedido. Volta a 'pendente'
    com contador de tentativas; na 3ª falha, estaciona com o
    motivo gravado (visível, não silencioso)."""
    pedido["tentativas"] = int(pedido.get("tentativas") or 0) + 1
    pedido["ultimo_erro"] = f"{type(erro).__name__}: {erro}"
    if pedido["tentativas"] >= MAX_TENTATIVAS:
        pedido["estado"] = "estacionado"
        pedido["motivo"] = (f"falhou {pedido['tentativas']}x; "
                            f"último erro: {pedido['ultimo_erro']}")
    else:
        pedido["estado"] = "pendente"
        pedido["motivo"] = (f"tentativa {pedido['tentativas']}/"
                            f"{MAX_TENTATIVAS} falhou: "
                            f"{pedido['ultimo_erro']}")
    return pedido["estado"]


def _duvidas_de_conflitos_internos(fontes, veiculo_nome, slug):
    """B25(b): conflito INTERNO de uma fonte (ela se contradiz,
    _seleciona_da_fonte) viram entradas de dúvida no formato do
    duvidas-transporte.json — antes eram gravados em
    conflitos_internos e DESCARTADOS pelo main."""
    out = []
    for fonte in fontes or []:
        for conf in fonte.get("conflitos_internos") or []:
            out.append({
                "veiculo": veiculo_nome, "slug": slug, "em": HOJE,
                "spec": conf.get("spec"), "tipo": "conflito_interno",
                "detalhe": {
                    "fonte": fonte.get("nome_curto"),
                    "url": fonte.get("url"),
                    "valores": conf.get("valores")}})
    return out


def main():
    fila = _ler_json(FILA, {"pedidos": []})
    duvidas_doc = _ler_json(DUVIDAS, {"conflitos": []})
    colhidos, falhos = 0, 0
    for pedido in fila.get("pedidos", []):
        if pedido.get("estado") != "pendente":
            continue
        slug = pedido["slug"]
        destino = BASE / "dados" / f"transporte-{slug}.json"
        if destino.exists():
            pedido["estado"] = "ignorado"
            pedido["motivo"] = "arquivo de dados ja existe (curado)"
            _gravar_json(FILA, fila)
            continue
        try:
            resultado = {}
            todas_duvidas = []
            for lado, chave in (("a", "veiculo_a"), ("b", "veiculo_b")):
                veiculo = pedido[chave]
                _fontes, tentadas, res, duv = _colhe_veiculo(veiculo)
                resultado[lado] = {"nome": veiculo["nome"], "specs": res,
                                   "fontes_tentadas": tentadas}
                for d in duv:
                    todas_duvidas.append({"veiculo": veiculo["nome"],
                                          "slug": slug, "em": HOJE, **d})
                # B25(b): conflitos internos das fontes -> dúvidas
                todas_duvidas += _duvidas_de_conflitos_internos(
                    _fontes, veiculo["nome"], slug)
            duelo = montar_duelo(pedido,
                                 resultado["a"]["specs"],
                                 resultado["b"]["specs"])
            colheita = {"slug": slug, "em": HOJE, "veiculos": resultado}
            validar(duelo, colheita)
            _gravar_json(BASE / "dados" / f"colheita-{slug}.json",
                         colheita)
            _gravar_json(destino, duelo)
            duvidas_doc["conflitos"] += todas_duvidas
            pedido["estado"] = "feito"
            pedido["em"] = HOJE
            colhidos += 1
            print(f"OK colheita {slug} -> {destino}")
        except Exception as e:
            _registra_falha(pedido, e)
            falhos += 1
            print(f"FALHOU colheita {slug}: {e} "
                  f"(estado={pedido['estado']}, "
                  f"tentativas={pedido.get('tentativas')})")
        # B38 (parte do colhedor): fila e dúvidas gravadas a CADA
        # pedido — uma corrida morta no meio não perde o que já foi.
        _gravar_json(FILA, fila)
        _gravar_json(DUVIDAS, duvidas_doc)
    _gravar_json(FILA, fila)
    _gravar_json(DUVIDAS, duvidas_doc)
    print(f"colhedor: {colhidos} duelo(s) colhido(s), {falhos} falho(s); "
          f"dúvidas abertas: {len(duvidas_doc['conflitos'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
