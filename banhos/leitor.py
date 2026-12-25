#!/usr/bin/env python3
"""Leitor da fatia de BANHOS — onsen de uso diurno (日帰り温泉).

Fatia própria da frota (decisão do Fabricio, 2026-12-07): lê as
páginas OFICIAIS das casas de banho e monta a ficha no modelo da
página do Yorozuya — regra de tatuagem, banho privativo
(貸切風呂), horário de day-use e preço — cada fato com fonte,
data e citação verbatim. PODE / NÃO PODE / NÃO DIZ: campo sem
evidência é NÃO DIZ (nunca zero, nunca chute).

Motor: REUSA o motor da sala de análise (analise/motor) — a
camada de busca educada (busca.py: ≥4s/host, cache por corrida)
e a doutrina do colhedor multifontes (colhedor.py):

- escada de fontes: a página oficial da casa manda; páginas do
  mesmo site oficial (料金/案内/FAQ) corroboram;
- divergência entre páginas oficiais sobre o mesmo campo =
  NÃO DIZ no campo + dúvida gravada em banhos/duvidas.json;
- validador de procedência: número sem o trecho que o sustenta
  NÃO entra na ficha (aborta o campo, vira NÃO DIZ + dúvida);
- CAMADA ROTULADA (decisão do Fabricio, 2026-12-07): cada fato
  carrega a camada de onde veio — OFICIAL (página oficial da
  casa; o veredito forte) ou SEGUNDO A FONTE (fonte pública
  nomeada da fila — associação de turismo, portal, prefeitura
  — com nome + data). Campo que a página oficial NÃO declara
  pode ser preenchido pela fonte secundária da casa, DESDE
  que ela tenha passado no PORTÃO DE TERMOS (registro em
  banhos/fontes_secundarias.json: termos/robots checados;
  proibição expressa de coleta automatizada = REPROVADA —
  a Nifty Onsen está fora nominalmente). Resolução por campo:
  oficial sozinha manda; secundária preenche a lacuna;
  as duas concordando = fica a oficial; as duas DISCORDANDO
  = NÃO DIZ + dúvida gravada (a doutrina do colhedor aplicada
  entre camadas). O teto de 12 chamadas soma as duas camadas;
- Extração de TEXTO zero olho (LLM): determinística por
  padrão de texto, como o colhedor. A fatia não consome a
  cota de olho das estações — a repartição de capacidade é
  por CADÊNCIA (ver README.md e a função fase()). ÚNICA
  exceção, estreita e com gabarito (decisão do Fabricio,
  2026-12-09): o preço que só existe como IMAGEM de tabela
  na página oficial — o olho da frota transcreve a tabela e
  o extrator determinístico lê a transcrição
  (banhos/preco_imagem.py).

Orçamento por ficha: no máximo MAX_CHAMADAS (12) buscas de
página por casa e por corrida — teto da casa. Estouro de
orçamento ou fetch falho = casa ESTACIONADA com motivo no
estado (skip-and-retry da frota), nunca chute.

Fases (regra do Fabricio, 2026-12-07):
- até 2026-12-30 (a viagem): banhos = linha principal
  (lote LOTE_PRINCIPAL por corrida);
- depois de 30/12: reequilíbrio — lote cai pra LOTE_REEQ e a
  prioridade volta a ser fechar as estações;
- virada final: quando diretorio/resumo.json mostrar
  montadas >= registro (estações 1.234/1.234), a fatia volta a
  lote cheio (LOTE_CHEIO) — quem fechar primeiro, a frota
  inteira consolida no outro.
"""

import html as html_mod
import json
import os
import re
import sys
import urllib.parse
from pathlib import Path

BASE = Path(__file__).resolve().parent          # banhos/
RAIZ = BASE.parent                              # raiz do repo
sys.path.insert(0, str(RAIZ))

from analise.motor import busca                 # noqa: E402
from analise.motor.processa import HOJE         # noqa: E402
from analise.escritores.escritor import _gravar_json, _ler_json  # noqa: E402
from banhos import confianca                    # noqa: E402
from banhos import preco_imagem                 # noqa: E402

FILA = BASE / "fila.json"
ESTADO = BASE / "estado.json"
DUVIDAS = BASE / "duvidas.json"
DUPLICATAS = BASE / "duplicatas.json"  # registro da mescla (2026-12-25)
FICHAS = BASE / "fichas"
FONTES_SEC = BASE / "fontes_secundarias.json"
RESUMO_ESTACOES = RAIZ / "diretorio" / "resumo.json"

CAMADA_OFICIAL = "OFICIAL"
CAMADA_SECUNDARIA = "SEGUNDO_A_FONTE"

# Defesa extra do portão (além do registro): hosts proibidos
# nominalmente pela decisão do Fabricio de 2026-12-07 — os
# termos da Nifty Lifestyle (Art. 8º item 7) proíbem scraping/
# crawling sem permissão. NUNCA coletar destes hosts.
_HOSTS_PROIBIDOS = {"onsen.nifty.com", "www.nifty.com",
                    "nifty.com"}

MAX_CHAMADAS = 12          # teto de buscas de página por ficha
LOTE_PRINCIPAL = 4         # até 30/12: banhos = linha principal
LOTE_REEQ = 1              # depois de 30/12: reequilíbrio
LOTE_CHEIO = 10            # virada: estações fechadas
DATA_VIAGEM = "2026-12-30"

# Palavras que marcam página interna útil (preço/horário/regras)
_CHAVES_LINK = ("料金", "営業時間", "利用案内", "ご利用", "施設案内",
                "施設", "入浴", "案内", "よくある", "faq", "FAQ",
                "price", "guide", "onsen", "温泉")
_EXT_RUIM = (".pdf", ".jpg", ".jpeg", ".png", ".gif", ".css",
             ".js", ".zip", ".mp4", ".rdf", ".xml", ".txt")


# ------------------------------------------------------------------
# Fases e lote (a repartição mora aqui, só do lado dos banhos)
# ------------------------------------------------------------------

def fase(hoje=HOJE, resumo=None):
    """Devolve {nome, lote} conforme a data e o resumo das
    estações. BANHOS_LOTE no ambiente sobrescreve o lote."""
    if resumo and resumo.get("registro") and \
            resumo.get("montadas", 0) >= resumo["registro"]:
        f = {"nome": "consolidacao_banhos", "lote": LOTE_CHEIO}
    elif hoje <= DATA_VIAGEM:
        f = {"nome": "principal_ate_viagem", "lote": LOTE_PRINCIPAL}
    else:
        f = {"nome": "reequilibrio_estacoes", "lote": LOTE_REEQ}
    if os.environ.get("BANHOS_LOTE"):
        f["lote"] = int(os.environ["BANHOS_LOTE"])
    return f


# ------------------------------------------------------------------
# Busca com orçamento
# ------------------------------------------------------------------

class OrcamentoEstourado(Exception):
    pass


class Orcamento:
    """Conta as buscas de página de UMA ficha (teto MAX_CHAMADAS)."""

    def __init__(self, teto=MAX_CHAMADAS):
        self.teto = teto
        self.usadas = 0
        self.urls = []

    def buscar(self, url):
        if self.usadas >= self.teto:
            raise OrcamentoEstourado(
                f"teto de {self.teto} chamadas por ficha atingido")
        self.usadas += 1
        self.urls.append(url)
        return busca.buscar(url)


# ------------------------------------------------------------------
# Portão de termos das fontes secundárias (camada rotulada)
# ------------------------------------------------------------------

def _registro_fontes():
    """O registro do portão: {host: entrada}. Fonte sem entrada
    ou sem status APROVADA está FORA (default-deny)."""
    reg = _ler_json(FONTES_SEC, {"fontes": []})
    return {f.get("host"): f for f in reg.get("fontes", [])
            if f.get("host")}


def fonte_secundaria_aprovada(fonte_lista):
    """Portão de termos da fonte secundária de UMA casa (a
    fonte_lista da fila). Devolve (aprovada, nome_curto, motivo
    da recusa). Aprovada = host no registro com status APROVADA
    (termos/robots checados, sem proibição expressa de coleta
    automatizada). Nifty: reprovada nominal, em código e no
    registro — nunca coletar."""
    if not fonte_lista or not fonte_lista.get("url"):
        return False, None, "casa sem fonte_lista na fila"
    host = urllib.parse.urlparse(
        fonte_lista["url"]).netloc.lower()
    if host in _HOSTS_PROIBIDOS:
        return False, None, (
            "host proibido nominalmente (portão de termos: "
            "coleta automatizada proibida pelos termos da fonte)")
    entrada = _registro_fontes().get(host)
    if not entrada:
        return False, None, (
            "fonte fora do registro do portão (default-deny: "
            "sem checagem de termos registrada, não entra)")
    if entrada.get("status") != "APROVADA":
        return False, None, entrada.get("motivo") or \
            "reprovada no portão de termos"
    return True, entrada.get("nome") or fonte_lista.get("nome"), None


def _texto_de_html(html_txt):
    """HTML -> texto corrido (sem script/style), entidades abertas."""
    # comentário HTML não é página publicada: preço comentado
    # (zaospa 足湯 ¥100, 2026-12-22) nunca vira fato
    t = re.sub(r"(?s)<!--.*?-->", " ", html_txt)
    t = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", t)
    t = re.sub(r"(?i)<br\s*/?>", "\n", t)
    t = re.sub(r"(?i)</(p|div|tr|li|h\d|section|article)>", "\n", t)
    t = re.sub(r"(?i)</t[dh]>", "", t)  # células colam: "一般650円" fica contíguo
    t = re.sub(r"<[^>]+>", " ", t)
    t = html_mod.unescape(t)
    t = re.sub(r"[ \t　]+", " ", t)
    return t


def _fragmentos(texto):
    """Unidades de citação: linhas e frases (。), limpas."""
    frags = []
    for linha in texto.split("\n"):
        linha = linha.strip()
        if not linha:
            continue
        for parte in re.split(r"(?<=。)", linha):
            parte = parte.strip(" ｜|")
            if len(parte) >= 2:  # '料金' (2) é cabeçalho válido
                frags.append(parte)
    return frags


def _links_internos(html_txt, url_base):
    """Links do mesmo host com cara de página de preço/regra."""
    host = urllib.parse.urlparse(url_base).netloc
    vistos, saida = set(), []
    for href, ancora in re.findall(
            r'href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html_txt,
            flags=re.I | re.S):
        ancora_txt = re.sub(r"<[^>]+>", "", ancora).strip()
        url = urllib.parse.urljoin(url_base, href)
        p = urllib.parse.urlparse(url)
        if p.netloc != host or url in vistos:
            continue
        if p.path.lower().endswith(_EXT_RUIM):
            continue
        alvo = ancora_txt + " " + urllib.parse.unquote(p.path)
        if any(c in alvo for c in _CHAVES_LINK):
            url = url.split("#")[0]
            if url == url_base.split("#")[0] or url in vistos:
                continue
            vistos.add(url)
            saida.append(url)
    return saida


# ------------------------------------------------------------------
# Extração determinística (zero olho) — cada fato com citação
# ------------------------------------------------------------------

def _eh_pergunta(fr):
    """Fragmento interrogativo (FAQ: '…できますか？') é PERGUNTA,
    não regra — nunca sustenta veredito. (Provado na prova de
    2026-12-07: a pergunta do FAQ da あいそめの湯 casou como se
    fosse a resposta.)"""
    return bool(re.search(r"(ますか|ですか|でしょうか|ますか？|か？|か\?)\s*[？?。]?\s*$", fr)) \
        or ("？" in fr and "か" in fr)


def _fato(valor, veredito, url, trecho, casamento, ctx=None):
    """Um fato com a camada rotulada: ctx=None é a camada
    OFICIAL (página oficial da casa); ctx={'nome': ...} é a
    camada SEGUNDO A FONTE, com o nome da fonte pública."""
    nome_agr = confianca.nome_agregador(url)
    if nome_agr:
        # portal agregador nunca nasce OFICIAL nem SEGUNDO A
        # FONTE (regra de confiança, 2026-12-14)
        return {"valor": valor, "veredito": veredito,
                "fonte": nome_agr, "url": url,
                "trecho": trecho, "casamento": casamento,
                "data": HOJE, "fonte_unica": True,
                "camada": confianca.CAMADA_AGREGADOR}
    if ctx:
        return {"valor": valor, "veredito": veredito,
                "fonte": ctx["nome"], "url": url,
                "trecho": trecho, "casamento": casamento,
                "data": HOJE, "fonte_unica": True,
                "camada": CAMADA_SECUNDARIA}
    return {"valor": valor, "veredito": veredito,
            "fonte": "site oficial", "url": url,
            "trecho": trecho, "casamento": casamento,
            "data": HOJE, "fonte_unica": True,
            "camada": CAMADA_OFICIAL}


def _nao_diz():
    return {"valor": None, "veredito": "NAO_DIZ", "fonte": None,
            "url": None, "trecho": None, "casamento": None,
            "data": HOJE, "fonte_unica": True, "camada": None}


def _extrai_preco(paginas, ctx=None):
    """Preço do adulto. Devolve (fato, duvidas). Mais de um preço
    base distinto entre páginas oficiais = divergência.

    Por casamento: o contexto local (do fim do casamento anterior
    ao começo deste) decide base x alternativo — '夜間/割引/
    サービス/夕方' no contexto manda o preço pro alternativo
    (a tabela da casa lista o base primeiro; desconto vem depois
    com o marcador escrito)."""
    base, noturno, contextos = {}, {}, {}
    for url, frags in paginas:
        for i, fr in enumerate(frags):
            if "円" not in fr:
                continue
            # contexto: o fragmento e o anterior (o cabeçalho da
            # tabela — '料金' — costuma vir na linha de cima),
            # comparados sem espaços ('料 金' também casa).
            # janela de 2 pra trás: "料金 / お湯処 / 大人1,000円" —
            # o cabeçalho pode estar duas linhas acima (zaospa)
            janela = "".join(frags[max(0, i - 2):i]) + fr
            contexto_kw = janela.replace(" ", "")
            if not any(k in contexto_kw for k in
                       ("入浴", "入館", "料金", "利用料", "入湯")):
                continue
            fim_ant = 0
            for m in re.finditer(
                    r"(?:大人|一般)[^。]{0,24}?"
                    r"(\d{1,3}(?:,\d{3})|\d{3,5})\s*円", fr):
                contexto = fr[fim_ant:m.start()]
                fim_ant = m.end()
                valor = int(m.group(1).replace(",", ""))
                # preço por contexto (2026-12-14): taxa noturna,
                # ingresso de esqui e outro serviço/membro têm
                # campo próprio, nunca viram entrada de adulto
                ctx_preco = confianca.contexto_preco(janela, valor)
                if ctx_preco != "entrada":
                    contextos.setdefault(ctx_preco, {
                        "valor": valor, "trecho": fr,
                        "casamento": m.group(0), "url": url,
                        "fonte": None, "data": HOJE,
                        "camada": confianca.camada_do_fato(
                            {"url": url, "camada": CAMADA_OFICIAL})})
                    continue
                destino = noturno if any(
                    k in contexto for k in
                    ("夜間", "割引", "サービス", "夕方")) else base
                destino.setdefault(valor, (fr, m.group(0), url))
    duvidas = []
    if contextos and not base:
        fato = _nao_diz()
        fato["precos_contexto"] = contextos
        return fato, duvidas
    if len(base) > 1:
        duvidas.append({
            "campo": "preco_adulto",
            "motivo": "preços base distintos nas páginas oficiais",
            "valores": sorted(base),
            "fontes": sorted({v[2] for v in base.values()})})
        return _nao_diz(), duvidas
    if not base:
        return _nao_diz(), duvidas
    valor, (fr, cas, url) = next(iter(base.items()))
    fato = _fato(valor, "PODE", url, fr, cas, ctx)
    if noturno:
        fato["preco_alternativo"] = sorted(noturno)
    if contextos:
        fato["precos_contexto"] = contextos
    return fato, duvidas


_RE_HORA_COLON = re.compile(
    r"(\d{1,2})[:：](\d{2})\s*[〜~～\-–]\s*(\d{1,2})[:：](\d{2})")
_RE_HORA_AMPM = re.compile(
    r"(午前|午後)\s*(\d{1,2})時(?:(\d{2})分)?\s*[〜~～\-–]\s*"
    r"(午前|午後)\s*(\d{1,2})時(?:(\d{2})分)?")
_RE_HORA_AMPM_COLON = re.compile(
    r"(午前|午後)\s*(\d{1,2})[:：](\d{2})\s*[〜~～\-–]\s*"
    r"(午前|午後)\s*(\d{1,2})[:：](\d{2})")
_RE_HORA_JI = re.compile(
    r"(\d{1,2})時(?:(\d{2})分)?\s*[〜~～\-–]\s*(\d{1,2})時(?:(\d{2})分)?")


def _norm_hora(ap, h, m):
    h = int(h)
    if ap == "午後" and h < 12:
        h += 12
    if ap == "午前" and h == 12:
        h = 0
    return f"{h:02d}:{int(m or 0):02d}"


_SUB_HORARIO = ("年末年始", "年末", "年始", "特別", "レストラン",
                "食堂", "岩盤浴", "ホール", "交流室", "売店", "喫茶",
                "福祉風呂", "個室", "プール", "サウナ", "宴会")


def _extrai_horario(paginas, ctx=None):
    """Horário de funcionamento/day-use. Preferência de escopo
    (como o colhedor): o intervalo da linha GERAL da casa
    (営業時間/開館時間 sem marcador de sub-facility nem de
    temporada) manda; horários de restaurante/岩盤浴/年末年始
    não disputam com ele. Conflito DENTRO do mesmo escopo =
    NÃO DIZ + dúvida."""
    geral, outros = {}, {}
    for url, frags in paginas:
        for fr in frags:
            if not any(k in fr for k in
                       ("営業時間", "開館時間", "利用時間",
                        "入浴時間", "受付")):
                continue
            v = cas = None
            m = _RE_HORA_COLON.search(fr)
            if m:
                v = (f"{int(m.group(1)):02d}:{m.group(2)}〜"
                     f"{int(m.group(3)):02d}:{m.group(4)}")
                cas = m.group(0)
            if v is None:
                m = _RE_HORA_AMPM_COLON.search(fr)
                if m:
                    v = (f"{_norm_hora(m.group(1), m.group(2), m.group(3))}〜"
                         f"{_norm_hora(m.group(4), m.group(5), m.group(6))}")
                    cas = m.group(0)
            if v is None:
                m = _RE_HORA_AMPM.search(fr)
                if m:
                    v = (f"{_norm_hora(m.group(1), m.group(2), m.group(3))}〜"
                         f"{_norm_hora(m.group(4), m.group(5), m.group(6))}")
                    cas = m.group(0)
            if v is None:
                m = _RE_HORA_JI.search(fr)
                if m:
                    v = (f"{int(m.group(1)):02d}:{int(m.group(2) or 0):02d}〜"
                         f"{int(m.group(3)):02d}:{int(m.group(4) or 0):02d}")
                    cas = m.group(0)
            if v is None:
                continue
            eh_geral = any(k in fr for k in ("営業時間", "開館時間")) \
                and not any(s in fr for s in _SUB_HORARIO)
            (geral if eh_geral else outros).setdefault(v, (fr, cas, url))
    for nome_escopo, balde in (("geral", geral), ("outros", outros)):
        if len(balde) > 1:
            return _nao_diz(), [{
                "campo": "horario_day_use",
                "motivo": f"intervalos distintos no escopo {nome_escopo}",
                "valores": sorted(balde),
                "fontes": sorted({v[2] for v in balde.values()})}]
        if len(balde) == 1:
            valor, (fr, cas, url) = next(iter(balde.items()))
            return _fato(valor, "PODE", url, fr, cas, ctx), []
    return _nao_diz(), []


_TATUAGEM = ("タトゥー", "刺青", "入れ墨", "イレズミ")
_NEG_TAT = ("お断り", "禁止", "不可", "できません", "出来ません",
            "ご遠慮", "入館できませ", "入浴できませ", "お断わり")
_COND_TAT = ("カバーシール", "シール", "隠し", "覆っ", "覆う", "ラッシュガード")


def _extrai_tatuagem(paginas, ctx=None):
    """Regra de tatuagem: PODE / PODE_COM_CONDICAO / NAO_PODE /
    NAO_DIZ — classificações conflitantes = NÃO DIZ + dúvida."""
    classes = {}
    for url, frags in paginas:
        for fr in frags:
            if not any(t in fr for t in _TATUAGEM):
                continue
            if _eh_pergunta(fr):
                continue
            if any(n in fr for n in _NEG_TAT):
                classe = ("NAO_PODE", "proibido")
            elif "貸切" in fr and any(
                    k in fr for k in ("のみ", "だけ", "限り")):
                classe = ("PODE_COM_CONDICAO", "so_no_privativo")
            elif any(c in fr for c in _COND_TAT):
                classe = ("PODE_COM_CONDICAO", "adesivo")
            elif any(k in fr for k in
                     ("OK", "可です", "可能です", "もご利用",
                      "も入浴でき", "でも入浴でき", "歓迎")):
                classe = ("PODE", "livre")
            else:
                continue
            classes.setdefault(classe, (fr, url))
    if not classes:
        return _nao_diz(), []
    if len(classes) > 1:
        return _nao_diz(), [{
            "campo": "tatuagem",
            "motivo": "classificações conflitantes nas páginas oficiais",
            "valores": sorted(c[0] for c in classes),
            "fontes": sorted({v[1] for v in classes.values()})}]
    (veredito, banda), (fr, url) = next(iter(classes.items()))
    fato = _fato(banda, veredito, url, fr, fr, ctx)
    return fato, []


def _extrai_privativo(paginas, ctx=None):
    """Banho privativo (貸切風呂): TEM / NAO_TEM / NAO_DIZ."""
    achados = {}
    for url, frags in paginas:
        for fr in frags:
            if "貸切" not in fr:
                continue
            if _eh_pergunta(fr):
                continue
            if any(n in fr for n in
                   ("ございません", "ありません", "なし", "ないです")):
                achados.setdefault("NAO_TEM", (fr, url))
            elif any(k in fr for k in
                     ("あり", "ございます", "ご用意", "利用可能",
                      "可能です", "貸切風呂が")):
                achados.setdefault("TEM", (fr, url))
    if not achados:
        return _nao_diz(), []
    if len(achados) > 1:
        return _nao_diz(), [{
            "campo": "banho_privativo",
            "motivo": "páginas oficiais divergem sobre 貸切風呂",
            "valores": sorted(achados),
            "fontes": sorted({v[1] for v in achados.values()})}]
    valor, (fr, url) = next(iter(achados.items()))
    return _fato(valor, "PODE" if valor == "TEM" else "NAO_PODE",
                 url, fr, fr, ctx), []


def _extrai_day_use(paginas, ctx=None):
    """A casa recebe visita sem pernoite? (o universo da fatia)"""
    for url, frags in paginas:
        for fr in frags:
            if "日帰り" in fr and any(
                    n in fr for n in ("実施しておりません",
                                      "行っておりません",
                                      "お受けしておりません")):
                return _fato(False, "NAO_PODE", url, fr, fr, ctx), []
    for url, frags in paginas:
        for fr in frags:
            # só trecho que AFIRMA day-use (frase/horário/tarifa);
            # título de página e rótulo solto não contam
            # (regra de confiança, 2026-12-14)
            if confianca.day_use_substantivo(fr):
                return _fato(True, "PODE", url, fr, fr, ctx), []
    return _nao_diz(), []


# ------------------------------------------------------------------
# Validador de procedência (doutrina do colhedor)
# ------------------------------------------------------------------

def validar(ficha):
    """Número sem o trecho que o sustenta NÃO entra: o campo cai
    pra NÃO DIZ e a dúvida fica gravada. Devolve as dúvidas."""
    duvidas = []
    campos = ficha["ficha"]
    for nome, fato in campos.items():
        if fato.get("trecho") is None:
            continue
        cas = fato.get("casamento") or ""
        if cas and cas not in fato["trecho"]:
            duvidas.append({
                "campo": nome,
                "motivo": "casamento fora do trecho citado",
                "valores": [fato.get("valor")],
                "fontes": [fato.get("url")]})
            campos[nome] = _nao_diz()
            continue
        if nome == "preco_adulto" and fato.get("valor") is not None:
            bruto = str(fato["valor"])
            com_virgula = f"{fato['valor']:,}"
            if bruto not in fato["trecho"] and \
                    com_virgula not in fato["trecho"]:
                duvidas.append({
                    "campo": nome,
                    "motivo": "preço sem procedência no trecho",
                    "valores": [fato["valor"]],
                    "fontes": [fato.get("url")]})
                campos[nome] = _nao_diz()
    return duvidas


# ------------------------------------------------------------------
# Resolução entre camadas (a doutrina aplicada campo a campo)
# ------------------------------------------------------------------

_EXTRATORES = (("day_use", _extrai_day_use),
               ("horario_day_use", _extrai_horario),
               ("preco_adulto", _extrai_preco),
               ("tatuagem", _extrai_tatuagem),
               ("banho_privativo", _extrai_privativo))


def _concordam(a, b):
    """Duas camadas concordam quando veredito E valor batem."""
    return a.get("veredito") == b.get("veredito") and \
        a.get("valor") == b.get("valor")


def _resolver_campo(nome, fato_of, fato_sec):
    """Resolve UM campo entre as camadas. Devolve (fato, duvidas):
    - secundária calada (ou nem consultada): fica a oficial;
    - oficial calada: a secundária preenche, rotulada;
    - as duas falando e concordando: fica a OFICIAL
      (precedência — a oficial confirma a secundária);
    - as duas falando e DISCORDANDO: NÃO DIZ + dúvida
      (divergência entre camadas, doutrina do colhedor)."""
    if fato_sec is None or fato_sec.get("veredito") == "NAO_DIZ":
        return fato_of, []
    if fato_of.get("veredito") == "NAO_DIZ":
        return fato_sec, []
    if _concordam(fato_of, fato_sec):
        return fato_of, []
    return _nao_diz(), [{
        "campo": nome,
        "motivo": "divergência entre camadas "
                  "(oficial × segundo a fonte)",
        "valores": [fato_of.get("valor"), fato_sec.get("valor")],
        "vereditos": [fato_of.get("veredito"),
                      fato_sec.get("veredito")],
        "fontes": [fato_of.get("url"), fato_sec.get("url")]}]


# ------------------------------------------------------------------
# Leitura de UMA casa
# ------------------------------------------------------------------

def ler_casa(casa, orc=None):
    """Busca a página oficial (+ internas de preço/regra dentro
    do orçamento), extrai os campos e monta a ficha validada.
    Campo que a camada oficial deixa NÃO DIZ pode ser buscado
    na camada SEGUNDO A FONTE (a fonte_lista da casa, se ela
    passou no portão de termos) — dentro do MESMO orçamento
    de 12 chamadas somando as duas camadas."""
    orc = orc or Orcamento()
    # Procedência: página lida pela foto do Arquivo da Internet
    # (terceira rota da busca) entra na ficha com a data da foto —
    # o fato é da página oficial, mas da data da foto, não de hoje.
    leitura_arquivo = []

    def _nota_arquivo(res_busca, url):
        if res_busca.get("via") == "arquivo":
            leitura_arquivo.append(
                {"url": url, "foto_em": res_busca.get("foto_em")})

    res = orc.buscar(casa["url_oficial"])
    _nota_arquivo(res, casa["url_oficial"])
    paginas = [(casa["url_oficial"],
                _fragmentos(_texto_de_html(res["texto"])))]
    paginas_html = [(casa["url_oficial"], res["texto"])]
    for url in _links_internos(res["texto"], casa["url_oficial"]):
        if orc.usadas >= orc.teto:
            break
        try:
            r2 = orc.buscar(url)
        except Exception:
            # Link interno morto/bloqueado NÃO estaciona a casa:
            # a página oficial já foi lida; o interno é corroboração.
            # (Provado na prova de 2026-12-07: um interno 404 levava
            # ao fallback Jina, cujo 429 derrubava a ficha inteira.)
            continue
        _nota_arquivo(r2, url)
        paginas.append((url, _fragmentos(_texto_de_html(r2["texto"]))))
        paginas_html.append((url, r2["texto"]))

    ficha = {
        "id": casa["id"],
        "nome": casa["nome"],
        "prefeitura": casa.get("prefeitura"),
        "municipio": casa.get("municipio"),
        "tipo": "higaeri_onsen",
        "gerado_em": HOJE,
        "modo": "fatia_banhos_v2",
        "fontes": [u for u, _ in paginas],
        "leitura_arquivo": leitura_arquivo,
        "fontes_secundarias": [],
        "chamadas": orc.usadas,
        "ficha": {},
        "duvidas": [],
    }
    duvidas = []
    oficiais = {}
    for nome, extrator in _EXTRATORES:
        fato, duv = extrator(paginas)
        oficiais[nome] = fato
        duvidas += duv

    # Gatilho do leitor de tabela em imagem: o preço não está
    # em texto em nenhuma página oficial, mas pode estar como
    # IMAGEM de tabela — o olho transcreve e o MESMO extrator
    # determinístico lê a transcrição (banhos/preco_imagem.py).
    # O fato é da camada OFICIAL (é a tabela da própria casa);
    # fora deste gatilho, a leitura segue zero olho.
    ficha["chamadas_olho"] = 0
    if oficiais["preco_adulto"]["veredito"] == "NAO_DIZ":
        fato_img, duv_img, chamadas_olho = \
            preco_imagem.ler_preco_imagem(
                paginas_html, _extrai_preco)
        ficha["chamadas_olho"] = chamadas_olho
        duvidas += duv_img
        if fato_img is not None:
            oficiais["preco_adulto"] = fato_img
            if fato_img["imagem"] not in ficha["fontes"]:
                ficha["fontes"].append(fato_img["imagem"])

    # --- camada SEGUNDO A FONTE: só se sobrou lacuna e a fonte
    # da casa passou no portão de termos ---
    lacunas = [n for n, f in oficiais.items()
               if f["veredito"] == "NAO_DIZ"]
    secundarios = {}
    if lacunas:
        aprovada, nome_fonte, _motivo = \
            fonte_secundaria_aprovada(casa.get("fonte_lista"))
        if aprovada:
            url_sec = casa["fonte_lista"]["url"]
            frags_sec = None
            for u, fr in paginas:
                if u == url_sec:
                    frags_sec = fr     # já lida como oficial
                    break
            if frags_sec is None and orc.usadas < orc.teto:
                try:
                    r3 = orc.buscar(url_sec)
                    _nota_arquivo(r3, url_sec)
                    frags_sec = _fragmentos(
                        _texto_de_html(r3["texto"]))
                except Exception:
                    frags_sec = None   # fonte fora do ar: lacuna fica
            if frags_sec is not None:
                ctx = {"nome": nome_fonte}
                ficha["fontes_secundarias"].append(
                    {"nome": nome_fonte, "url": url_sec})
                if url_sec not in ficha["fontes"]:
                    ficha["fontes"].append(url_sec)
                for nome, extrator in _EXTRATORES:
                    fato_s, duv_s = extrator(
                        [(url_sec, frags_sec)], ctx)
                    secundarios[nome] = fato_s
                    for d in duv_s:
                        d["camada"] = CAMADA_SECUNDARIA
                    duvidas += duv_s
    for nome, _extrator in _EXTRATORES:
        fato, duv = _resolver_campo(
            nome, oficiais[nome], secundarios.get(nome))
        ficha["ficha"][nome] = fato
        duvidas += duv
    ficha["chamadas"] = orc.usadas
    duvidas += validar(ficha)
    for d in duvidas:
        d["casa"] = casa["id"]
    ficha["duvidas"] = duvidas
    return ficha


# ------------------------------------------------------------------
# Corrida
# ------------------------------------------------------------------

def main():
    so_id = None
    if "--id" in sys.argv:
        so_id = sys.argv[sys.argv.index("--id") + 1]
    fila = _ler_json(FILA, {"lugares": []})
    estado = _ler_json(ESTADO, {"feitos": {}, "estacionados": {}})
    estado.setdefault("feitos", {})
    estado.setdefault("estacionados", {})
    duvidas_arq = _ler_json(DUVIDAS, [])
    resumo = _ler_json(RESUMO_ESTACOES, None)
    f = fase(HOJE, resumo)
    lote = 1 if so_id else f["lote"]

    # Duplicata registrada pela mescla nunca volta pra fila,
    # mesmo se a fila do cofre ainda trouxer o candidato.
    duplicatas = _ler_json(DUPLICATAS, {})
    pendentes = [c for c in fila.get("lugares", [])
                 if c["id"] not in estado["feitos"]
                 and c["id"] not in estado["estacionados"]
                 and c["id"] not in duplicatas]
    if so_id:
        pendentes = [c for c in fila.get("lugares", [])
                     if c["id"] == so_id]
    alvo = pendentes[:lote]
    print(f"[banhos] fase={f['nome']} lote={lote} "
          f"pendentes={len(pendentes)} alvo={len(alvo)}")
    lidos = 0
    for casa in alvo:
        try:
            ficha = ler_casa(casa)
        except (busca.BuscaFalhou, OrcamentoEstourado,
                Exception) as e:  # estaciona com motivo, nunca chuta
            estado["estacionados"][casa["id"]] = {
                "motivo": f"{type(e).__name__}: {e}", "em": HOJE}
            _gravar_json(ESTADO, estado)
            print(f"[banhos] ESTACIONADO {casa['id']}: {e}")
            continue
        FICHAS.mkdir(parents=True, exist_ok=True)
        _gravar_json(FICHAS / f"{casa['id']}.json", ficha)
        estado["feitos"][casa["id"]] = {
            "em": HOJE,
            "campos": {k: v["veredito"]
                       for k, v in ficha["ficha"].items()},
            "chamadas": ficha["chamadas"]}
        duvidas_arq += ficha["duvidas"]
        _gravar_json(DUVIDAS, duvidas_arq)
        _gravar_json(ESTADO, estado)
        lidos += 1
        print(f"[banhos] LIDO {casa['id']}: "
              f"{estado['feitos'][casa['id']]['campos']}")
    estado["ultima_corrida"] = {
        "em": HOJE, "fase": f["nome"], "lote": lote, "lidos": lidos,
        "estacoes": (f"{resumo['montadas']}/{resumo['registro']}"
                     if resumo else None)}
    _gravar_json(ESTADO, estado)
    print(f"[banhos] corrida fechada: {lidos} ficha(s)")


if __name__ == "__main__":
    main()
