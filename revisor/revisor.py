#!/usr/bin/env python3
"""
revisor.py — o REVISOR da frota: o segundo leitor independente.

Nasceu da ordem do Fabricio em 2026-12-03 ("criar um revisor
para te ajudar"): institucionaliza o gesto que, no mesmo dia,
pegou os dois quase-erros da frota — os fechamentos errados do
arrumador e os falsos amigos do piloto de marcadores foram
pegos por RELEITURA POR OUTRO CAMINHO, na conferência de
amostra do construtor. O revisor é esse gesto virado robô:
ninguém é juiz da própria entrega.

REGRAS DE OURO (inegociáveis, provadas em teste):
  1. O revisor NUNCA corrige fato nenhum, NUNCA altera arquivo
     de outra família e NUNCA apaga nada — este módulo não
     contém nenhuma primitiva de remoção e escreve SOMENTE
     dentro de revisor/ (RELATORIO.md, duvidas.json,
     registro.json). Ele ACUSA COM PROVA; quem decide é o
     Jarbas; quem corrige é a família de origem.
  2. Divergência nunca se resolve sozinha: vira DÚVIDA
     registrada (revisor/duvidas.json) com os DOIS lados —
     o que está no banco × o que a releitura achou, com as
     citações dos dois — e sobe pro Jarbas. Dúvida aberta não
     é fechada pelo revisor em rodada nenhuma.
  3. Orçamento declarado por rodada: TETO_ITENS itens
     (REVISOR_TETO_ITENS, padrão 24) e TETO_OLHO = 0 nesta v1 —
     a conferência é texto + olho de papel, determinística
     primeiro; o que o texto não decide vira "sem conferência"
     (declarado, com o motivo), NUNCA dúvida fabricada. A
     revisão não disputa a torneira das caças.

A AMOSTRA (regra publicada, nunca escolha a dedo):
  - ALTO RISCO — sempre dentro, sem sorteio: as correções
    ativas do arrumador desde a última rodada (mojibake e
    impacto não anuladas; as "divergencia" dele já são dúvidas
    registradas — não se duvida duas vezes do mesmo item).
    Se o alto risco passar do teto, o teto cede pra ele e o
    sorteio da rodada é zero (declarado no relatório).
  - SORTEIO — o restante da produção desde a última rodada
    (fatos novos do dataset em dados/dataset-v1.jsonl e
    respostas novas/alteradas de facts.json), ordenado por
    sha256(semente|chave) com semente = a data da rodada
    (pública e reproduzível), até completar o teto. Item com
    conferência concluída em rodada anterior (concorda ou
    duvida) sai da amostra — a amostra ROTACIONA sobre a
    produção. Item SEM CONFERÊNCIA não conta como revisado
    (v1.1, decisão do Jarbas de 2026-12-03): sem conferência
    é adiamento, não revisão — ele volta ao pool da rodada
    seguinte até ser conferido de fato.
  - A ficha (facts.json) é a fonte da verdade: fato do dataset
    cujo (url, campo) já está na amostra como ficha é pulado.

A CONFERÊNCIA (determinística primeiro, por caminho
independente — quem nasceu do olho é conferido por texto;
quem nasceu de texto, pela citação contra a fonte ao vivo):
  C1. PORTÃO VERBATIM — a citação guardada aparece, verbatim
      (a menos de espaços, sem caractere de substituição), no
      texto relido da fonte? Se não → dúvida
      "citacao_nao_confere".
  C2. VEREDITO × MARCADOR — o veredito gravado é o que o
      marcador/regra produz a partir da evidência? Nas
      correções e nas fichas, a regra da família roda sobre a
      fonte relida (fechamento com as guardas de contexto do
      arrumador: estrada não é o lugar, 定休日 é operação,
      condicional é hipótese); nas linhas do dataset, o
      veredito em prosa é extraído por regra e confrontado
      com os marcadores literais DA PRÓPRIA CITAÇÃO.
      Contradição → dúvida "veredito_contra_evidencia", com a
      força registrada (literal × mole).
  C3. CORREÇÃO APLICADA (só correções mojibake) — o
      facts.json mostra a citação nova, com corrigido_por do
      arrumador? Se não → dúvida "correcao_nao_aplicada".
  C4. NÃO DIZ × MARCADOR LITERAL — item gravado como nao_diz
      cuja fonte relida traz marcador LITERAL de proibição do
      campo (a classe de grade ○/×) ou de fechamento do lugar
      → dúvida "nao_diz_com_marcador". Presença mole
      (palavra-chave) NÃO duvida um nao_diz nesta v1: menção
      não é prova — a lição do piloto de marcadores (o
      "pet pode" literal teve 50% de precisão) está escrita
      aqui como assimetria deliberada.

Sem URL, fonte fora do ar ou campo sem marcador: o item sai
como "sem conferência", com o motivo — nunca como dúvida.
Duas guardas de cegueira do caminho de texto (lições da
estreia, 2026-12-03): página CASCA (texto curto demais —
portal que monta o conteúdo por script) não é conferível por
texto; e página em que o lugar NÃO É O ASSUNTO (o nome não
abre a página, não aparece no início nem se repete) não foi
alcançada — portal com parâmetro posicional pode passar a
detalhar OUTRO lugar na mesma URL, com o nome do item só
citado numa lista. Nos dois casos o item sai como sem
conferência, com o motivo, nunca como dúvida de citação.
Guarda só rebaixa dúvida; nunca promove.

Determinístico nas decisões, biblioteca padrão apenas.
Escreve SOMENTE dentro de revisor/:
  revisor/RELATORIO.md · revisor/duvidas.json ·
  revisor/registro.json
"""

import hashlib
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path

JST = timezone(timedelta(hours=9))
UA = "Mozilla/5.0 (againdex-revisor; conferencia independente)"
TIMEOUT_SEG = 30
SUBSTITUICAO = "�"

TETO_ITENS = int(os.environ.get("REVISOR_TETO_ITENS", "24"))
TETO_OLHO = 0  # v1 declarada: nenhuma chamada de olho (ver docstring)


def _agora_jst():
    return datetime.now(JST)


def _hoje_jst():
    return _agora_jst().date().isoformat()


# ------------------------------------------------------------------
# leitura de fonte: charset por conteúdo (a escada da casa —
# a mesma do arrumador e do conserto em procedimentos/coleta)
# ------------------------------------------------------------------

_CHARSETS_EQUIVALENTES = {
    "shift_jis": "cp932",
    "shift-jis": "cp932",
    "sjis": "cp932",
    "x-sjis": "cp932",
    "windows-31j": "cp932",
    "iso-8859-1": "cp1252",
}


def _charset_declarado(raw, content_type=None):
    if content_type:
        m = re.search(r"charset=([\w\-]+)", content_type, re.I)
        if m:
            return m.group(1)
    cabeca = raw[:4096].decode("ascii", errors="ignore")
    m = re.search(r"<meta[^>]+charset=[\"']?([\w\-]+)", cabeca, re.I)
    if m:
        return m.group(1)
    return None


def decodificar_html(raw, content_type=None):
    """Bytes de página -> texto. Declarado (HTTP/meta) primeiro;
    depois UTF-8, com reserva CP932. O primeiro decode limpo
    vence; o último recurso é UTF-8 com substituição."""
    candidatos = []
    declarado = _charset_declarado(raw, content_type)
    if declarado:
        candidatos.append(declarado)
    candidatos += ["utf-8", "cp932"]
    tentados = set()
    for cs in candidatos:
        norm = _CHARSETS_EQUIVALENTES.get(cs.lower(), cs.lower())
        if norm in tentados:
            continue
        tentados.add(norm)
        try:
            return raw.decode(norm)
        except (UnicodeDecodeError, LookupError):
            continue
    return raw.decode("utf-8", errors="replace")


def buscar_bytes(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=TIMEOUT_SEG) as r:
        return r.read(), r.headers.get("Content-Type")


class _ExtratorTexto(HTMLParser):
    """HTML -> texto corrido, sem script/style. Stdlib."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.partes = []
        self._ignora = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript"):
            self._ignora += 1
        if tag in ("p", "div", "br", "li", "tr", "h1", "h2", "h3",
                   "h4", "td", "th", "dt", "dd"):
            self.partes.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._ignora:
            self._ignora -= 1

    def handle_data(self, data):
        if not self._ignora:
            self.partes.append(data)


def html_para_texto(html):
    ext = _ExtratorTexto()
    try:
        ext.feed(html)
    except Exception:
        pass
    texto = "".join(ext.partes)
    texto = re.sub(r"[ \t\r\f\v]+", " ", texto)
    texto = re.sub(r"\n\s*\n+", "\n", texto)
    return texto.strip()


def normalizar(txt):
    """Normalização do portão: espaços colapsados (a mesma
    tolerância do portão verbatim da casa)."""
    return re.sub(r"\s+", " ", txt or "").strip()


def _sem_espacos(txt):
    return re.sub(r"\s+", "", txt or "")


def passa_portao(citacao, texto_fonte):
    """A citação só vale se aparecer, verbatim, no texto
    relido — e sem caractere de substituição. A comparação
    ignora TODO o espaço de layout (quebras e espaços
    removidos dos dois lados): o revisor lê por caminho
    diferente de quem produziu (texto estático × página
    renderizada), e a segmentação em células/linhas muda os
    espaços sem mudar o conteúdo — os CARACTERES têm de ser
    os mesmos, na mesma ordem."""
    if not citacao or SUBSTITUICAO in citacao:
        return False
    return _sem_espacos(citacao) in _sem_espacos(texto_fonte)


def segmentos(texto):
    return [s.strip() for s in texto.split("\n") if s.strip()]


def reler_fonte(url, buscar=buscar_bytes):
    """Relê a fonte oficial e devolve (texto, metodo).
    PDF passa pelo olho de papel, quando ele está disponível.
    Levanta exceção quando a fonte não responde — o chamador
    marca o item como sem conferência, com o motivo."""
    raw, content_type = buscar(url)
    if raw[:4] == b"%PDF" or (content_type and "pdf" in content_type):
        try:
            raiz_repo = Path(__file__).resolve().parent.parent
            if str(raiz_repo) not in sys.path:
                sys.path.insert(0, str(raiz_repo))
            from papel.olho import extrair, texto_para_portao
            resultado = extrair(raw)
            return texto_para_portao(resultado), "papel"
        except Exception as e:
            raise RuntimeError(f"pdf_sem_papel: {e}") from e
    html = decodificar_html(raw, content_type)
    return html_para_texto(html), "texto"


# ------------------------------------------------------------------
# evidência determinística (as regras da família — as mesmas do
# arrumador, com as guardas de contexto da estreia dele)
# ------------------------------------------------------------------

_RE_HORAS = re.compile(
    r"\d{1,2}[:：]\d{2}\s*[～~〜\-－]\s*\d{1,2}[:：]\d{2}"
    r"|\d{1,2}時(?:\d{1,2}分)?\s*[～~〜\-－]\s*"
    r"\d{1,2}時(?:\d{1,2}分)?"
    r"|24時間(?:利用|営業|受付|対応)")
_PALAVRAS_HORARIO = ("営業時間", "開館時間", "受付時間", "利用時間",
                     "開園時間", "営業案内", "開場時間")
_MARCADORES_FECHAMENTO = ("閉館", "閉鎖", "休館", "臨時休業", "廃止",
                          "営業を終了", "閉業", "営業終了")
_PALAVRAS_ESTRADA = ("国道", "県道", "道路", "通行", "路線",
                     "インターチェンジ")


def _segmento_com(texto, padrao, palavras=()):
    """O melhor segmento (linha) que casa o padrão: prefere o que
    também carrega uma das palavras de contexto."""
    candidatos = []
    for seg in segmentos(texto):
        if padrao.search(seg):
            candidatos.append(seg)
    if not candidatos:
        return None
    for seg in candidatos:
        if any(p in seg for p in palavras):
            return seg
    return candidatos[0]


def _recorte(seg, limite=160):
    seg = normalizar(seg)
    return seg[:limite]


def evidenciar_fechamento(texto):
    """Evidência determinística pro campo status (o lugar
    fechou?): devolve (veredito, citacao) — 'nao' quando há
    horário de funcionamento ou dia de fechamento REGULAR
    (定休日 é prova de operação, não de fechamento); 'sim'
    quando há marcador literal de fechamento DO LUGAR sem
    horário; (None, None) quando inconclusivo.

    Guardas de contexto (lições da estreia do arrumador,
    2026-12-03): marcador em segmento de ESTRADA é da via, não
    do lugar; segmento com 定休日 é operação regular; aviso
    CONDICIONAL ("pode fechar em alguns casos") é hipótese,
    não fechamento; horário e fechamento forte juntos =
    inconclusivo, nunca um chute. Refinamento do revisor, da
    mesma lição: marcador de fechamento que só aparece dentro
    de EXCEÇÃO ("…を除く" — "exceto em caso de…") também é
    hipótese, não fechamento; e "24時間利用できます" é
    evidência de operação."""
    seg_horas = _segmento_com(texto, _RE_HORAS, _PALAVRAS_HORARIO)
    seg_regular = None
    seg_fecha = None
    for seg in segmentos(texto):
        if "定休日" in seg and seg_regular is None:
            seg_regular = seg
        if any(p in seg for p in _PALAVRAS_ESTRADA):
            continue
        if "定休日" in seg:
            continue
        if any(h in seg for h in ("場合があります",
                                  "ことがあります",
                                  "場合がございます",
                                  "を除く", "除きます")):
            continue
        if any(m in seg for m in _MARCADORES_FECHAMENTO):
            seg_fecha = seg
            break
    if seg_horas and seg_fecha:
        return None, None
    if seg_horas:
        return "nao", _recorte(seg_horas)
    if seg_fecha:
        return "sim", _recorte(seg_fecha)
    if seg_regular:
        return "nao", _recorte(seg_regular)
    return None, None


_CAMPOS = {
    "status": "status", "closed": "status",
    "onsen": "onsen",
    "dog": "dog", "cachorro": "dog",
    "car_sleep": "car_sleep", "shachuhaku": "car_sleep",
    "child": "child", "crianca": "child",
    "tattoo": "tattoo", "tatuagem": "tattoo",
    # campos sem marcador determinístico nesta v1:
    "best_time": None, "access": None, "acesso": None,
}

_SIM = {
    "onsen": ("温泉", "入浴施設", "日帰り温泉", "日帰り入浴"),
    "dog": ("ペット同伴", "ペット可", "ドッグラン", "犬同伴"),
    "car_sleep": ("車中泊",),
    "child": ("キッズ", "子供", "子ども", "お子様", "遊具",
              "児童", "授乳室"),
    "tattoo": ("タトゥー", "刺青", "入れ墨"),
}
_NAO_LITERAL = {
    "onsen": ("温泉はありません", "入浴施設はありません",
              "温泉施設はございません"),
    "dog": ("ペット不可", "ペット同伴不可", "ペット禁止",
            "犬の入場はできません", "ペット同伴はできません"),
    "car_sleep": ("車中泊禁止", "車中泊はできません", "車中泊不可",
                  "車中泊はご遠慮"),
    "child": ("お子様不可", "子供不可", "児童不可"),
    "tattoo": ("タトゥー不可", "タトゥー禁止", "刺青禁止",
               "入れ墨禁止", "タトゥーのある方は入浴できません"),
}


def campo_canonico(campo):
    return _CAMPOS.get(campo)


def evidenciar_campo(texto, campo):
    """Devolve (evidencia, citacao, literal):
    evidencia ∈ 'sim' | 'nao' | 'nenhuma'; literal=True quando a
    evidência é marcador de grade (proibição/fechamento) — a
    classe forte. Presença por palavra-chave é evidência mole
    (literal=False): menção não é prova."""
    if campo == "status":
        v, cit = evidenciar_fechamento(texto)
        if v == "sim":
            return "sim", cit, True
        if v == "nao":
            return "nao", cit, False
        return "nenhuma", None, False
    for marca in _NAO_LITERAL.get(campo, ()):
        seg = _segmento_com(texto, re.compile(re.escape(marca)))
        if seg:
            return "nao", _recorte(seg), True
    for palavra in _SIM.get(campo, ()):
        seg = _segmento_com(texto, re.compile(re.escape(palavra)))
        if seg:
            return "sim", _recorte(seg), False
    return "nenhuma", None, False


# ------------------------------------------------------------------
# arquivos da casa (leitura) e da família (leitura/escrita)
# ------------------------------------------------------------------


def _ler_json(caminho, padrao):
    try:
        return json.loads(Path(caminho).read_text(encoding="utf-8"))
    except Exception:
        return padrao


def _gravar_json(caminho, dados):
    Path(caminho).write_text(
        json.dumps(dados, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")


def _chave(*partes):
    bruto = "|".join(str(p) for p in partes)
    return hashlib.sha1(bruto.encode("utf-8")).hexdigest()[:16]


# ------------------------------------------------------------------
# a amostra: coleta da produção e sorteio pela regra publicada
# ------------------------------------------------------------------

_ROTULOS_CAMPO_FATO = (
    ("fechamento", "status"),
    ("dormir no carro", "car_sleep"),
    ("pernoite", "car_sleep"),
    ("banho", "onsen"),
    ("onsen", "onsen"),
    ("cachorro", "dog"),
    ("tatuagem", "tattoo"),
    ("criança", "child"),
)


def _campo_do_fato(fato):
    """O campo de uma linha do dataset, pelo rótulo em prosa que
    o empacotador usa ('fechamento:', 'banho no local:', ...).
    None quando o rótulo não é de campo conferível."""
    trecho = (fato or "").split("—", 1)[-1].lower()
    for rotulo, campo in _ROTULOS_CAMPO_FATO:
        if rotulo in trecho:
            return campo
    return None


def _veredito_do_fato(fato):
    """O veredito em prosa de uma linha do dataset, por regra
    (as formas que o empacotador escreve). None quando a prosa
    não declara veredito conferível."""
    f = fato or ""
    if "a fonte oficial não diz" in f or "não diz" in f.split("—", 1)[-1]:
        return "nao_diz"
    if "NÃO FECHOU" in f:
        return "nao"
    if "FECHOU" in f:
        return "sim"
    if "NÃO PODE" in f:
        return "nao"
    if "NÃO TEM" in f:
        return "nao"
    if "PODE" in f:
        return "sim"
    return None


def coletar_producao(raiz, corte):
    """Toda a produção conferível desde o corte, em itens
    normalizados. Cada item: {chave, tipo, risco, rotulo, url,
    campo, veredito_banco, citacao_banco, detalhe}."""
    itens = []

    # 1) correções do arrumador — alto risco
    correcoes = _ler_json(raiz / "arrumador" / "correcoes.json", [])
    pares_correcao = set()
    for c in correcoes:
        if c.get("anulado"):
            continue
        if c.get("tipo") not in ("mojibake", "impacto"):
            continue  # "divergencia" já é dúvida registrada dele
        if (c.get("data_verificacao") or "") < corte:
            continue
        campo_bruto = c.get("criterio") or c.get("campo") or ""
        pares_correcao.add((c.get("url"), campo_bruto))
        chave = "corr|" + _chave(c.get("tipo"), c.get("lugar"),
                                 c.get("url"), campo_bruto,
                                 c.get("data_verificacao"))
        itens.append({
            "chave": chave, "tipo": "correcao", "risco": "alto",
            "rotulo": f"correção {c.get('tipo')} — {c.get('lugar')}",
            "url": c.get("url") or "",
            "campo": campo_canonico(campo_bruto),
            "campo_bruto": campo_bruto,
            "veredito_banco": c.get("veredito")
                              or c.get("veredito_da_releitura"),
            "citacao_banco": c.get("citacao_nova") or c.get("citacao")
                             or "",
            "detalhe": c,
        })

    # 2) fichas (facts.json) — a fonte da verdade
    facts = _ler_json(raiz / "facts.json", [])
    pares_ficha = set()
    for entrada in facts:
        url = entrada.get("url") or ""
        lido_em = (entrada.get("read_at") or "")[:10]
        for a in entrada.get("answers", []):
            criterio = a.get("criterion") or ""
            if (url, criterio) in pares_correcao:
                continue  # a correção já cobre esta resposta (C3)
            if lido_em < corte and not a.get("corrigido_por"):
                continue
            pares_ficha.add((url, campo_canonico(criterio)))
            chave = "ficha|" + _chave(url, criterio,
                                      entrada.get("read_at"))
            itens.append({
                "chave": chave, "tipo": "ficha", "risco": "normal",
                "rotulo": f"ficha — {entrada.get('name')} "
                          f"({a.get('label') or criterio})",
                "url": url,
                "campo": campo_canonico(criterio),
                "campo_bruto": criterio,
                "veredito_banco": a.get("verdict"),
                "citacao_banco": a.get("quote") or "",
                "detalhe": {"name": entrada.get("name"),
                            "read_at": entrada.get("read_at")},
            })

    # 3) dataset — gerado das fichas; (url, campo) já coberto
    #    por ficha é pulado (a ficha é a fonte da verdade)
    caminho_ds = raiz / "dados" / "dataset-v1.jsonl"
    try:
        linhas = [json.loads(l) for l in
                  caminho_ds.read_text(encoding="utf-8").splitlines()
                  if l.strip()]
    except Exception:
        linhas = []
    for l in linhas:
        if (l.get("data_verificacao") or "") < corte:
            continue
        campo = _campo_do_fato(l.get("fato"))
        if (l.get("url"), campo) in pares_ficha:
            continue
        chave = "ds|" + _chave(l.get("fato"), l.get("url"),
                                l.get("citacao"))
        itens.append({
            "chave": chave, "tipo": "dataset", "risco": "normal",
            "rotulo": f"dataset — {l.get('fato')}",
            "url": l.get("url") or "",
            "campo": campo,
            "campo_bruto": campo,
            "veredito_banco": _veredito_do_fato(l.get("fato")),
            "citacao_banco": l.get("citacao") or "",
            "detalhe": {"categoria": l.get("categoria"),
                        "fonte": l.get("fonte"),
                        "data_verificacao":
                            l.get("data_verificacao")},
        })
    return itens


def sortear(itens, revisados, teto, semente):
    """Aplica a regra publicada: alto risco sempre (o teto cede
    pra ele); sorteio determinístico por sha256(semente|chave)
    pro restante, até o teto. Devolve (amostra, n_candidatos)."""
    frescos = [i for i in itens if i["chave"] not in revisados]
    alto = [i for i in frescos if i["risco"] == "alto"]
    resto = [i for i in frescos if i["risco"] != "alto"]
    resto.sort(key=lambda i: hashlib.sha256(
        f"{semente}|{i['chave']}".encode("utf-8")).hexdigest())
    vagas = max(0, teto - len(alto))
    return alto + resto[:vagas], len(frescos)


# ------------------------------------------------------------------
# a conferência de um item
# ------------------------------------------------------------------


def _duvida(item, tipo, banco, releitura, forca=None):
    return {
        "id": _chave(item["chave"], tipo),
        "tipo": tipo,
        "item": item["rotulo"],
        "url": item["url"],
        "campo": item.get("campo_bruto"),
        "banco": banco,
        "releitura": releitura,
        **({"forca": forca} if forca else {}),
    }


def conferir(item, texto, metodo, facts):
    """Confere um item contra o texto relido da fonte.
    Devolve (resultado, duvida_ou_None, nota):
    resultado ∈ 'concorda' | 'duvida' | 'sem_conferencia'."""
    veredito = item["veredito_banco"]
    citacao = item["citacao_banco"]
    campo = item["campo"]

    # C4 — nao_diz: a fonte relida diz, com marcador literal?
    if veredito == "nao_diz":
        if campo is None:
            return ("sem_conferencia", None,
                    "campo sem marcador determinístico nesta v1")
        ev, cit, literal = evidenciar_campo(texto, campo)
        if literal and ev in ("sim", "nao"):
            return ("duvida", _duvida(
                item, "nao_diz_com_marcador",
                {"veredito": "nao_diz",
                 "citacao": citacao},
                {"evidencia": ev, "citacao": cit,
                 "metodo": metodo}, forca="literal"),
                "fonte traz marcador literal e o banco diz nao_diz")
        return ("concorda", None,
                "sem marcador literal na releitura — o nao_diz "
                "se sustenta pelo caminho independente")

    # C1 — portão verbatim
    if citacao:
        if not passa_portao(citacao, texto):
            return ("duvida", _duvida(
                item, "citacao_nao_confere",
                {"veredito": veredito, "citacao": citacao},
                {"citacao": None, "metodo": metodo,
                 "nota": "a citação guardada não aparece verbatim "
                         "no texto relido da fonte"}),
                "citação não confere verbatim na fonte relida")
    else:
        return ("sem_conferencia", None,
                "item sem citação guardada e sem veredito "
                "conferível por marcador nesta v1")

    # C2 — veredito × evidência
    if campo is not None and veredito in ("sim", "nao"):
        if item["tipo"] == "correcao" or item["tipo"] == "ficha":
            base = texto          # a regra roda sobre a fonte
        else:
            base = citacao        # no dataset, sobre a citação
        ev, cit, literal = evidenciar_campo(base, campo)
        if ev in ("sim", "nao") and ev != veredito:
            return ("duvida", _duvida(
                item, "veredito_contra_evidencia",
                {"veredito": veredito, "citacao": citacao},
                {"evidencia": ev, "citacao": cit,
                 "metodo": metodo},
                forca="literal" if literal else "mole"),
                "a evidência relida contradiz o veredito gravado")

    # C3 — correção mojibake aplicada no facts.json?
    if item["tipo"] == "correcao" and \
            item["detalhe"].get("tipo") == "mojibake":
        url = item["url"]
        criterio = item["campo_bruto"]
        achou = None
        for entrada in facts:
            if (entrada.get("url") or "") != url:
                continue
            for a in entrada.get("answers", []):
                if a.get("criterion") == criterio:
                    achou = a
                    break
        if achou is None or \
                normalizar(achou.get("quote") or "") != \
                normalizar(citacao) or \
                achou.get("corrigido_por") != "arrumador":
            return ("duvida", _duvida(
                item, "correcao_nao_aplicada",
                {"veredito": veredito, "citacao": citacao,
                 "aplicado_em": item["detalhe"].get("aplicado_em")},
                {"citacao": (achou or {}).get("quote"),
                 "corrigido_por": (achou or {}).get("corrigido_por"),
                 "nota": "o facts.json não mostra a correção como "
                         "o registro do arrumador declara"}),
                "a correção não aparece aplicada no facts.json")
    return ("concorda", None, "citação verbatim na fonte relida"
            + ("; veredito consistente com a evidência"
               if campo is not None and veredito in ("sim", "nao")
               else ""))


# ------------------------------------------------------------------
# guardas de cegueira do caminho de texto (estreia, 2026-12-03)
# ------------------------------------------------------------------

CASCA_MIN_CARACTERES = 100  # as cascas reais da estreia
# mediram 38–59 caracteres; as menores páginas oficiais
# conferíveis passam de 150


def _nome_do_item(item):
    if item["tipo"] == "ficha":
        return (item.get("detalhe") or {}).get("name") or ""
    if item["tipo"] == "dataset":
        fato = item["rotulo"].split("— ", 1)[-1]
        return fato.split(" — ")[0]
    return ""


def _alcancou_lugar(item, texto):
    """A releitura alcançou o lugar do item? Só ficha/dataset
    (a correção usa a URL escolhida por quem corrigiu — C1/C3
    são as conferências dela). Nome ilegível (mojibake) ou
    curto demais não julga: devolve True (não bloqueia)."""
    nome = _nome_do_item(item)
    if not nome or SUBSTITUICAO in nome:
        return True
    nucleo = nome.strip()
    mudou = True
    while mudou:
        mudou = False
        for prefixo in ("道の駅", "RVパークsmart", "RVパーク"):
            if nucleo.startswith(prefixo):
                nucleo = nucleo[len(prefixo):].strip()
                mudou = True
    candidatos = [nucleo]
    for sep in ("（", "("):
        if sep in nucleo:
            candidatos.append(nucleo.split(sep)[0].strip())
    for dentro in re.findall(r"[（(]([^）)]+)[）)]", nome):
        candidatos.append(dentro.strip())
    texto_limpo = _sem_espacos(texto)
    segs = segmentos(texto)
    cabeca = _sem_espacos(" ".join(segs[:3])) if segs else ""
    julgaveis = [c for c in candidatos
                 if len(_sem_espacos(c)) >= 3]
    if not julgaveis:
        return True  # nome curto demais não julga alcance
    # o lugar tem de ser o ASSUNTO da página: o nome abre a
    # página (primeiros segmentos — título/cabeçalho), aparece
    # logo no início (até 15% do texto) ou se repete. Menção
    # única e funda é lista de portal — a página é de outro
    # lugar (a lição do portal Kantō na estreia: a URL com
    # parâmetro posicional passou a detalhar outra estação, e
    # o nome do item só aparecia uma vez, na lista de estações).
    for cand in julgaveis:
        c = _sem_espacos(cand)
        if c in cabeca or texto_limpo.count(c) >= 2:
            return True
        pos = texto_limpo.find(c)
        if pos >= 0 and pos <= 0.15 * max(1, len(texto_limpo)):
            return True
    return False


# ------------------------------------------------------------------
# a rodada
# ------------------------------------------------------------------


def rodar(raiz, agora=None, buscar=buscar_bytes, teto_itens=None):
    raiz = Path(raiz)
    agora = agora or _agora_jst()
    hoje = agora.date().isoformat()
    teto = TETO_ITENS if teto_itens is None else teto_itens
    fam = raiz / "revisor"
    fam.mkdir(parents=True, exist_ok=True)

    registro = _ler_json(fam / "registro.json",
                         {"rodadas": [], "revisados": {}})
    duvidas_doc = _ler_json(fam / "duvidas.json", {"duvidas": []})
    rodadas = registro.get("rodadas", [])
    revisados = registro.get("revisados", {})
    corte = rodadas[-1]["inicio"][:10] if rodadas else hoje

    producao = coletar_producao(raiz, corte)
    # v1.1 — reconciliação do legado: a v1 marcava como
    # revisado até quem saiu "sem_conferencia" (na estreia,
    # 12 de 24). O histórico das rodadas guarda o desfecho de
    # cada item (por rótulo): quem tem sem_conferencia como
    # último resultado sai do mapa de revisados e volta ao
    # pool desta rodada.
    ultimo_resultado = {}
    for rodada_antiga in rodadas:
        for it in rodada_antiga.get("itens", []):
            ultimo_resultado[it["rotulo"]] = it["resultado"]
    for item in producao:
        if ultimo_resultado.get(item["rotulo"]) == \
                "sem_conferencia":
            revisados.pop(item["chave"], None)
    amostra, n_candidatos = sortear(producao, revisados, teto, hoje)
    facts = _ler_json(raiz / "facts.json", [])

    # releitura com cache por URL (uma busca por fonte)
    cache = {}
    fetches = 0

    def texto_de(url):
        nonlocal fetches
        if url in cache:
            return cache[url]
        if not url:
            cache[url] = (None, "sem_url")
            return cache[url]
        fetches += 1
        try:
            cache[url] = reler_fonte(url, buscar=buscar)
        except Exception as e:
            cache[url] = (None, f"fonte_nao_respondeu: {e}")
        return cache[url]

    resultados = []
    novas_duvidas = []
    ids_existentes = {d["id"] for d in duvidas_doc["duvidas"]}
    for item in amostra:
        texto, metodo = texto_de(item["url"])
        if texto is None:
            resultado, duvida, nota = (
                "sem_conferencia", None,
                metodo if metodo != "sem_url" else
                "fonte sem URL — nada a reler nesta v1")
        elif len(normalizar(texto)) < CASCA_MIN_CARACTERES and \
                not (item["citacao_banco"] and
                     passa_portao(item["citacao_banco"], texto)):
            resultado, duvida, nota = (
                "sem_conferencia", None,
                "página casca — o texto relido é curto demais "
                "pra conferir (o conteúdo é montado por script); "
                "requer navegador/olho")
        elif item["tipo"] in ("ficha", "dataset") and \
                not _alcancou_lugar(item, texto):
            resultado, duvida, nota = (
                "sem_conferencia", None,
                "a releitura não alcançou o lugar — o lugar "
                "não é o assunto da página relida (a URL pode "
                "ter mudado de conteúdo)")
        else:
            resultado, duvida, nota = conferir(
                item, texto, metodo, facts)
        resultados.append({"item": item, "resultado": resultado,
                           "nota": nota})
        if duvida is not None:
            duvida = {"aberta_em": hoje, "rodada": hoje,
                      "estado": "aberta", **duvida}
            if duvida["id"] not in ids_existentes:
                novas_duvidas.append(duvida)
                ids_existentes.add(duvida["id"])
        if resultado != "sem_conferencia":
            revisados[item["chave"]] = hoje
        # v1.1: "sem_conferencia" NÃO marca o item como
        # revisado — só concorda e duvida rotacionam pra
        # fora; o sem-conferência volta ao pool da rodada
        # seguinte até ser conferido de fato

    n_concorda = sum(1 for r in resultados
                     if r["resultado"] == "concorda")
    n_duvida = sum(1 for r in resultados
                   if r["resultado"] == "duvida")
    n_sem = sum(1 for r in resultados
                if r["resultado"] == "sem_conferencia")
    conferidos = n_concorda + n_duvida
    concordancia = (round(100.0 * n_concorda / conferidos, 1)
                    if conferidos else None)

    resumo = {
        "inicio": agora.isoformat(timespec="seconds"),
        "corte_producao": corte,
        "candidatos": n_candidatos,
        "amostra": len(amostra),
        "alto_risco": sum(1 for i in amostra
                          if i["risco"] == "alto"),
        "concorda": n_concorda,
        "duvidas_novas": n_duvida,
        "sem_conferencia": n_sem,
        "concordancia_pct": concordancia,
        "fetches": fetches,
        "olho_chamadas": 0,
        "teto_itens": teto,
        "teto_olho": TETO_OLHO,
    }

    duvidas_doc["duvidas"].extend(novas_duvidas)
    rodadas.append({**resumo,
                    "itens": [{"rotulo": r["item"]["rotulo"],
                               "resultado": r["resultado"],
                               "nota": r["nota"]}
                              for r in resultados]})
    registro = {"rodadas": rodadas, "revisados": revisados}

    _gravar_json(fam / "duvidas.json", duvidas_doc)
    _gravar_json(fam / "registro.json", registro)
    (fam / "RELATORIO.md").write_text(
        _relatorio(resumo, resultados, duvidas_doc, rodadas),
        encoding="utf-8")
    return resumo


def _relatorio(resumo, resultados, duvidas_doc, rodadas):
    hoje = resumo["inicio"][:10]
    abertas = [d for d in duvidas_doc["duvidas"]
               if d.get("estado") == "aberta"]
    conc = resumo["concordancia_pct"]
    conc_txt = f"{conc}%" if conc is not None else "—"
    L = []
    L.append("# REVISOR — relatório da rodada")
    L.append("")
    L.append(f"Rodada de **{hoje}** (corte de produção: "
             f"{resumo['corte_producao']}). O revisor é o segundo "
             "leitor independente da frota: relê uma amostra da "
             "produção por caminho independente e registra "
             "dúvidas com os dois lados. **Ele nunca corrige "
             "nada** — quem decide é o Jarbas; quem corrige é a "
             "família de origem.")
    L.append("")
    L.append("## A rodada")
    L.append("")
    L.append(f"- Candidatos na produção desde o corte: "
             f"**{resumo['candidatos']}**")
    L.append(f"- Amostra revisada: **{resumo['amostra']}** "
             f"(alto risco: {resumo['alto_risco']} · teto da "
             f"rodada: {resumo['teto_itens']})")
    L.append(f"- Leituras de fonte: {resumo['fetches']} · "
             f"chamadas de olho: {resumo['olho_chamadas']} "
             f"(teto {resumo['teto_olho']})")
    L.append(f"- **Concordância: {conc_txt}** "
             f"({resumo['concorda']} concordam · "
             f"{resumo['duvidas_novas']} viraram dúvida · "
             f"{resumo['sem_conferencia']} sem conferência)")
    L.append("")
    L.append("## A amostra, item a item")
    L.append("")
    for r in resultados:
        marca = {"concorda": "✓ concorda",
                 "duvida": "⚠ DÚVIDA",
                 "sem_conferencia": "· sem conferência"}[
                     r["resultado"]]
        L.append(f"- {marca} — {r['item']['rotulo']} "
                 f"({r['nota']})")
    L.append("")
    L.append(f"## Dúvidas abertas ({len(abertas)})")
    L.append("")
    if not abertas:
        L.append("Nenhuma dúvida aberta.")
        L.append("")
    for n, d in enumerate(abertas, 1):
        L.append(f"### {n}. [{d['tipo']}] {d['item']}")
        L.append("")
        L.append(f"- Aberta em {d['aberta_em']} · campo: "
                 f"{d.get('campo')} · fonte: {d['url']}")
        banco = d.get("banco") or {}
        rel = d.get("releitura") or {}
        L.append(f"- **No banco:** veredito "
                 f"`{banco.get('veredito')}` · citação: "
                 f"{banco.get('citacao') or '—'}")
        L.append(f"- **Na releitura:** evidência "
                 f"`{rel.get('evidencia')}` · citação: "
                 f"{rel.get('citacao') or '—'}"
                 + (f" · força: {d['forca']}"
                    if d.get("forca") else "")
                 + (f" · nota: {rel['nota']}"
                    if rel.get("nota") else ""))
        L.append("")
    L.append("## Histórico de rodadas")
    L.append("")
    L.append("| data | amostra | concorda | dúvidas | sem conf. "
             "| concordância |")
    L.append("|---|---|---|---|---|---|")
    for r in rodadas:
        c = r.get("concordancia_pct")
        L.append(f"| {r['inicio'][:10]} | {r['amostra']} | "
                 f"{r['concorda']} | {r['duvidas_novas']} | "
                 f"{r['sem_conferencia']} | "
                 f"{c if c is not None else '—'}"
                 f"{'%' if c is not None else ''} |")
    L.append("")
    L.append("## Limites declarados")
    L.append("")
    L.append("- TETO_OLHO = 0 nesta v1: a conferência é texto + "
             "olho de papel; o que o texto não decide sai como "
             "sem conferência, nunca como dúvida fabricada.")
    L.append("- Presença mole (palavra-chave) não duvida um "
             "nao_diz: menção não é prova. Só marcador literal "
             "de proibição/fechamento duvida.")
    L.append("- Dúvida aberta não é fechada pelo revisor: a "
             "decisão é do Jarbas e a correção, da família de "
             "origem.")
    L.append("- A amostra é sorteada por regra publicada "
             "(alto risco sempre; sha256 da data|chave pro "
             "restante) — nunca escolhida a dedo.")
    L.append("")
    return "\n".join(L)


def main():
    raiz = Path(__file__).resolve().parent.parent
    resumo = rodar(raiz)
    print(json.dumps(resumo, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
