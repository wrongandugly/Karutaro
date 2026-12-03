#!/usr/bin/env python3
"""ARRUMADOR — o robô que executa os consertos da fila da faxina.

Família criada por ordem do Fabricio em 2026-12-03 ("um para vir
já arrumando logo após o faxineiro"): o FAXINEIRO detecta e
enfileira; o ARRUMADOR consome `faxina/fila-releitura.json` e
EXECUTA o conserto — relendo a fonte original pelo caminho normal
e produzindo o fato corrigido pelo portão de sempre.

Determinístico nas decisões; o trabalho de reler usa texto
primeiro (charset por conteúdo, como o conserto da família
`procedimentos`) e o olho de papel (`papel/`) quando a fonte é
PDF. Biblioteca padrão apenas.

REGRAS DE OURO (as da casa, valendo também aqui):
  1. O arrumador NUNCA apaga nada. Correção é fato novo com
     procedência (arrumador/correcoes.json) ou estado novo na
     fila — nunca deleção, nunca edição silenciosa: o valor
     anterior fica gravado no próprio registro (quote_anterior /
     citacao_anterior).
  2. Citação quebrada NUNCA é "consertada" digitando por cima:
     ela se resolve RELENDO a fonte. A citação nova só vale se
     for encontrada, verbatim, no texto relido (portão).
  3. Fato sem citação nova válida NÃO substitui o antigo: o item
     permanece na fila, com o motivo atualizado (estaciona-e-
     segue).
  4. Orçamento declarado por corrida: TETO_ITENS itens e
     TETO_OLHO = 0 chamadas de olho nesta v1 — o que só o olho
     resolveria fica na fila com o motivo `requer_olho`, sem
     forçar a torneira das caças.

Tipos de item da fila:
  - mojibake: a citação guardada (facts.json e a linha derivada
    do dataset) tem caractere de substituição. A correção entra
    na fonte da verdade (facts.json): a resposta do critério
    ganha a citação nova relida, com a anterior preservada no
    registro e a correção publicada em correcoes.json. A linha
    do dataset é gerada pelo empacotador e se regenera na
    próxima corrida dele — os dois itens da fila fecham juntos,
    com essa nota.
  - impacto: o vigia gravou uma virada de veredito; o arrumador
    relê a fonte e confere o veredito atual campo a campo, com
    marcadores determinísticos. Consistente → fecha como
    `conferido_sem_mudanca`. Contradição por marcador literal
    (proibição, fechamento — a classe de grade ○/×) → fato novo
    em correcoes.json e fecha `corrigido`. Contradição por
    evidência mole (palavra-chave sem marcador) → registra
    `divergencia` em correcoes.json e o item PERMANECE na fila
    pra decisão do leitor da família/Jarbas — robô de conserto
    não vira juiz de virada.
"""

import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path

UA = "Mozilla/5.0 (compatible; AgaindexArrumador/1.0)"
TIMEOUT_SEG = 25
TETO_ITENS = int(os.environ.get("ARRUMADOR_TETO_ITENS", "25"))
TETO_OLHO = 0  # v1 declarada: nenhuma chamada de olho (ver docstring)

SUBSTITUICAO = "�"

# ------------------------------------------------------------------
# tempo
# ------------------------------------------------------------------


def _agora_jst():
    return datetime.now(timezone(timedelta(hours=9)))


def _hoje_jst():
    return _agora_jst().strftime("%Y-%m-%d")


# ------------------------------------------------------------------
# leitura de fonte: charset por conteúdo (a escada da casa —
# a mesma do conserto em procedimentos/coleta.decodificar_html)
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
    vence; o último recurso é UTF-8 com substituição (declarado
    pelo chamador quando o resultado ainda tem caractere de
    substituição em excesso)."""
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
        if tag in ("script", "style", "noscript") and self._ignora:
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


def passa_portao(citacao, texto_fonte):
    """A citação só vale se aparecer, verbatim (a menos de
    espaços), no texto relido — e sem caractere de substituição."""
    if not citacao or SUBSTITUICAO in citacao:
        return False
    return normalizar(citacao) in normalizar(texto_fonte)


def segmentos(texto):
    return [s.strip() for s in texto.split("\n") if s.strip()]


def reler_fonte(url, buscar=buscar_bytes):
    """Relê a fonte oficial e devolve (texto, metodo).
    PDF passa pelo olho de papel, quando ele está disponível.
    Levanta exceção quando a fonte não responde — o chamador
    estaciona o item com o motivo."""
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
# mojibake: achar a citação certa na fonte relida
# ------------------------------------------------------------------

_RE_HORAS = re.compile(
    r"\d{1,2}[:：]\d{2}\s*[～~〜\-－]\s*\d{1,2}[:：]\d{2}"
    r"|\d{1,2}時(?:\d{1,2}分)?\s*[～~〜\-－]\s*"
    r"\d{1,2}時(?:\d{1,2}分)?")
_PALAVRAS_HORARIO = ("営業時間", "開館時間", "受付時間", "利用時間",
                     "開園時間", "営業案内", "開場時間")
_MARCADORES_FECHAMENTO = ("閉館", "閉鎖", "休館", "臨時休業", "廃止",
                          "営業を終了", "閉業", "営業終了")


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


_PALAVRAS_ESTRADA = ("国道", "県道", "道路", "通行", "路線",
                     "インターチェンジ")


def evidenciar_fechamento(texto):
    """Evidência determinística pro critério `closed` (estação
    fechada?): devolve (veredito, citacao) — 'nao' quando há
    horário de funcionamento ou dia de fechamento REGULAR
    (定休日 é prova de operação, não de fechamento); 'sim'
    quando há marcador literal de fechamento DO LUGAR sem
    horário; (None, None) quando inconclusivo.

    Guardas de contexto (lições da estreia, 2026-12-03):
    marcador em segmento de ESTRADA (国道冬期閉鎖 etc.) é da
    via, não do lugar — não conta; segmento com 定休日 é
    operação regular — não conta como fechamento; aviso
    CONDICIONAL (臨時休業となる場合があります — "pode fechar
    em alguns casos") é hipótese, não fechamento — não conta;
    horário e fechamento forte juntos = inconclusivo (fica
    pro leitor da família), nunca um chute. O horário aceita
    os dois formatos das páginas oficiais: 9:00～18:00 e
    9時～17時."""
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
                                  "場合がございます")):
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


# ------------------------------------------------------------------
# impacto: evidência por campo (marcadores determinísticos)
# ------------------------------------------------------------------

_CAMPOS = {
    "status": "status", "closed": "status",
    "onsen": "onsen",
    "dog": "dog", "cachorro": "dog",
    "car_sleep": "car_sleep", "shachuhaku": "car_sleep",
    "child": "child", "crianca": "child",
    # campos sem marcador determinístico nesta v1:
    "best_time": None, "access": None, "acesso": None,
}

_SIM = {
    "onsen": ("温泉", "入浴施設", "日帰り温泉", "日帰り入浴"),
    "dog": ("ペット同伴", "ペット可", "ドッグラン", "犬同伴"),
    "car_sleep": ("車中泊",),
    "child": ("キッズ", "子供", "子ども", "お子様", "遊具",
              "児童", "授乳室"),
}
_NAO_LITERAL = {
    "onsen": ("温泉はありません", "入浴施設はありません",
              "温泉施設はございません"),
    "dog": ("ペット不可", "ペット同伴不可", "ペット禁止",
            "犬の入場はできません", "ペット同伴はできません"),
    "car_sleep": ("車中泊禁止", "車中泊はできません", "車中泊不可",
                  "車中泊はご遠慮"),
    "child": ("お子様不可", "子供不可", "児童不可"),
}


def evidenciar_campo(texto, campo):
    """Devolve (evidencia, citacao, literal):
    evidencia ∈ 'sim' | 'nao' | 'nenhuma'; literal=True quando a
    evidência é marcador de grade (proibição/fechamento) — a
    única classe que autoriza correção automática de virada."""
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


_RE_FLIP = re.compile(r"(\w+):\s*(\w+)\s*→\s*(\w+)")


def _flips_do_motivo(motivo):
    return [(campo, depois)
            for campo, _antes, depois in _RE_FLIP.findall(motivo or "")]


# ------------------------------------------------------------------
# arquivos da casa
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


def _urls_quebradas_dataset(raiz):
    """url -> {lugar, citacao} das linhas do dataset cuja citação
    tem caractere de substituição (a faxina varre o mesmo)."""
    saida = {}
    caminho = raiz / "dados" / "dataset-v1.jsonl"
    if not caminho.exists():
        return saida
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        if SUBSTITUICAO not in linha:
            continue
        try:
            d = json.loads(linha)
        except Exception:
            continue
        if SUBSTITUICAO in (d.get("citacao") or "") and d.get("url"):
            lugar = (d.get("fato") or "").split(" — ")[0]
            saida[d["url"]] = {"lugar": lugar,
                               "citacao": d.get("citacao") or ""}
    return saida


def _entradas_quebradas_facts(facts):
    """url -> entrada (o objeto da própria lista carregada, pra
    correção gravar na mesma estrutura) com citação quebrada."""
    saida = {}
    for e in facts:
        for a in e.get("answers") or []:
            if SUBSTITUICAO in (a.get("quote") or ""):
                saida[e.get("url")] = e
                break
    return saida


# ------------------------------------------------------------------
# o trabalho
# ------------------------------------------------------------------


class Corrida:
    def __init__(self, raiz, buscar=buscar_bytes, hoje=None,
                 teto_itens=TETO_ITENS):
        self.raiz = Path(raiz)
        self.buscar = buscar
        self.hoje = hoje or _hoje_jst()
        self.teto_itens = teto_itens
        self.fetches = 0
        self.processados = 0
        self.consertados = []      # dicts pro relatório
        self.conferidos = []
        self.restantes = []
        self.correcoes_novas = []

    # ---------------- mojibake ----------------

    def _corrigir_facts(self, entrada, criterio, veredito_novo,
                        citacao_nova, metodo):
        """Aplica a correção na entrada do facts.json preservando
        o valor anterior no próprio registro (nada some)."""
        for a in entrada.get("answers") or []:
            if a.get("criterion") != criterio:
                continue
            if SUBSTITUICAO not in (a.get("quote") or ""):
                continue
            a["quote_anterior"] = a.get("quote")
            a["quote"] = citacao_nova
            if veredito_novo and veredito_novo != a.get("verdict"):
                a["verdict_anterior"] = a.get("verdict")
                a["verdict"] = veredito_novo
            a["corrigido_por"] = "arrumador"
            a["corrigido_em"] = self.hoje
            a["metodo_correcao"] = f"releitura da fonte ({metodo})"
            return True
        return False

    def trabalhar_mojibake(self, itens):
        """itens: os itens mojibake pendentes (dataset + facts).
        Agrupa por URL da fonte e resolve o grupo de uma vez."""
        facts_path = self.raiz / "facts.json"
        facts = _ler_json(facts_path, [])
        quebradas_facts = _entradas_quebradas_facts(facts)
        quebradas_dataset = _urls_quebradas_dataset(self.raiz)

        # lugar -> urls candidatas (das duas varreduras)
        urls_por_lugar = {}
        for url, info in quebradas_dataset.items():
            urls_por_lugar.setdefault(info["lugar"], set()).add(url)
        for url, e in quebradas_facts.items():
            urls_por_lugar.setdefault(e.get("name"), set()).add(url)

        grupos = {}
        for item in itens:
            urls = urls_por_lugar.get(item.get("lugar")) or set()
            chave = sorted(urls)[0] if urls else None
            grupos.setdefault(chave, []).append(item)

        facts_mudou = False
        for url, grupo in grupos.items():
            if self.processados >= self.teto_itens:
                for item in grupo:
                    self.restantes.append(
                        (item, "teto de itens da corrida — fica pra próxima"))
                continue
            if not url:
                for item in grupo:
                    self.restantes.append(
                        (item, "fonte não localizada nos arquivos varridos"))
                self.processados += len(grupo)
                continue
            try:
                self.fetches += 1
                texto, metodo = reler_fonte(url, self.buscar)
            except Exception as e:
                for item in grupo:
                    self.restantes.append(
                        (item, f"fonte não respondeu na releitura: {e}"))
                self.processados += len(grupo)
                continue
            veredito, citacao = evidenciar_fechamento(texto)
            entrada = quebradas_facts.get(url)
            if veredito is None or not citacao or \
                    not passa_portao(citacao, texto):
                for item in grupo:
                    self.restantes.append(
                        (item, "releitura sem evidência válida do critério "
                               "(sem horário nem marcador de fechamento)"))
                self.processados += len(grupo)
                continue
            # a correção na fonte da verdade (facts.json)
            aplicado = False
            if entrada is not None:
                aplicado = self._corrigir_facts(
                    entrada, "closed", veredito, citacao, metodo)
                if aplicado:
                    facts_mudou = True
            registro = {
                "tipo": "mojibake",
                "lugar": grupo[0].get("lugar"),
                "url": url,
                "criterio": "closed",
                "citacao_anterior": grupo[0].get("detalhe"),
                "citacao_nova": citacao,
                "veredito": veredito,
                "fonte": f"site oficial ({url.split('/')[2]})",
                "data_verificacao": self.hoje,
                "metodo": f"releitura ({metodo})",
                "aplicado_em": "facts.json" if aplicado else None,
                "nota": ("a linha do dataset é gerada pelo "
                         "empacotador a partir do facts.json e se "
                         "regenera na próxima corrida dele"),
            }
            self.correcoes_novas.append(registro)
            for item in grupo:
                self.consertados.append({
                    "item": item, "antes": item.get("detalhe"),
                    "depois": citacao, "desfecho": "corrigido"})
                item["status"] = "resolvido"
                item["resolvido_em"] = self.hoje
                item["resolvido_por"] = "arrumador"
                item["desfecho"] = "corrigido"
            self.processados += len(grupo)
        if facts_mudou:
            _gravar_json(facts_path, facts)
        return facts_mudou

    # ---------------- impacto ----------------

    def trabalhar_impacto(self, item):
        if self.processados >= self.teto_itens:
            self.restantes.append(
                (item, "teto de itens da corrida — fica pra próxima"))
            return
        self.processados += 1
        url = item.get("referencia") or ""
        flips = _flips_do_motivo(item.get("motivo"))
        if not flips:
            self.restantes.append(
                (item, "motivo sem virada legível (campo: antes → depois)"))
            return
        try:
            self.fetches += 1
            texto, metodo = reler_fonte(url, self.buscar)
        except Exception as e:
            self.restantes.append(
                (item, f"fonte não respondeu na releitura: {e}"))
            return
        notas = []
        desfecho = "conferido_sem_mudanca"
        for campo_bruto, atual in flips:
            campo = _CAMPOS.get(campo_bruto, campo_bruto)
            if campo is None or campo not in _SIM and campo != "status":
                notas.append(f"{campo_bruto}: sem marcador determinístico "
                             f"nesta v1 — requer o leitor da família")
                desfecho = "permanece"
                continue
            ev, cit, literal = evidenciar_campo(texto, campo)
            if ev == atual or (atual == "nao_diz" and ev == "nenhuma"):
                notas.append(f"{campo_bruto}: releitura consistente "
                             f"com '{atual}'")
                continue
            if atual == "nao_diz" and ev in ("sim", "nao"):
                # a fonte voltou a dizer: contradição
                if literal:
                    self.correcoes_novas.append({
                        "tipo": "impacto", "lugar": item.get("lugar"),
                        "url": url, "campo": campo_bruto,
                        "veredito_registrado": atual,
                        "veredito_da_releitura": ev,
                        "citacao": cit, "data_verificacao": self.hoje,
                        "metodo": f"releitura ({metodo})",
                        "nota": "marcador literal na fonte relida; "
                                "o consumo pela família de origem é o "
                                "passo seguinte registrado"})
                    notas.append(f"{campo_bruto}: fonte voltou a dizer "
                                 f"'{ev}' (marcador literal) — fato novo "
                                 f"em correcoes.json")
                    if desfecho == "conferido_sem_mudanca":
                        desfecho = "corrigido"
                else:
                    self.correcoes_novas.append({
                        "tipo": "divergencia", "lugar": item.get("lugar"),
                        "url": url, "campo": campo_bruto,
                        "veredito_registrado": atual,
                        "veredito_da_releitura": ev,
                        "citacao": cit, "data_verificacao": self.hoje,
                        "metodo": f"releitura ({metodo})",
                        "nota": "evidência mole contra o veredito "
                                "registrado — decisão do leitor da "
                                "família/Jarbas; item permanece na fila"})
                    notas.append(f"{campo_bruto}: divergência mole "
                                 f"('{ev}') — registrada, item fica")
                    desfecho = "permanece"
                continue
            if ev == "nenhuma":
                notas.append(f"{campo_bruto}: releitura sem evidência "
                             f"pro veredito '{atual}' — inconclusivo")
                desfecho = "permanece"
                continue
            # ev é o oposto de um veredito positivo registrado
            if literal:
                self.correcoes_novas.append({
                    "tipo": "impacto", "lugar": item.get("lugar"),
                    "url": url, "campo": campo_bruto,
                    "veredito_registrado": atual,
                    "veredito_da_releitura": ev,
                    "citacao": cit, "data_verificacao": self.hoje,
                    "metodo": f"releitura ({metodo})",
                    "nota": "marcador literal na fonte relida; "
                            "o consumo pela família de origem é o "
                            "passo seguinte registrado"})
                notas.append(f"{campo_bruto}: marcador literal diz "
                             f"'{ev}' contra o registrado '{atual}' — "
                             f"fato novo em correcoes.json")
                if desfecho == "conferido_sem_mudanca":
                    desfecho = "corrigido"
            else:
                self.correcoes_novas.append({
                    "tipo": "divergencia", "lugar": item.get("lugar"),
                    "url": url, "campo": campo_bruto,
                    "veredito_registrado": atual,
                    "veredito_da_releitura": ev,
                    "citacao": cit, "data_verificacao": self.hoje,
                    "metodo": f"releitura ({metodo})",
                    "nota": "evidência mole contra o veredito "
                            "registrado — decisão do leitor da "
                            "família/Jarbas; item permanece na fila"})
                notas.append(f"{campo_bruto}: divergência mole "
                             f"('{ev}' × '{atual}') — registrada, item fica")
                desfecho = "permanece"
        item["nota_arrumador"] = "; ".join(notas)
        item["ultima_tentativa"] = self.hoje
        if desfecho == "conferido_sem_mudanca":
            item["status"] = "resolvido"
            item["resolvido_em"] = self.hoje
            item["resolvido_por"] = "arrumador"
            item["desfecho"] = "conferido_sem_mudanca"
            self.conferidos.append({"item": item, "notas": notas})
        elif desfecho == "corrigido":
            item["status"] = "resolvido"
            item["resolvido_em"] = self.hoje
            item["resolvido_por"] = "arrumador"
            item["desfecho"] = "corrigido"
            self.consertados.append({
                "item": item, "antes": item.get("motivo"),
                "depois": "; ".join(notas), "desfecho": "corrigido"})
        else:
            self.restantes.append((item, "; ".join(notas)))

    # ---------------- a corrida ----------------

    def rodar(self):
        fila_path = self.raiz / "faxina" / "fila-releitura.json"
        fila = _ler_json(fila_path, [])
        pendentes = [e for e in fila if e.get("status") == "pendente"]
        mojibake = [e for e in pendentes if e.get("origem") == "mojibake"]
        impacto = [e for e in pendentes if e.get("origem") == "impacto"]
        outros = [e for e in pendentes
                  if e.get("origem") not in ("mojibake", "impacto")]
        for item in outros:
            self.restantes.append(
                (item, f"origem '{item.get('origem')}' sem tratador "
                       f"nesta v1"))
        if mojibake:
            self.trabalhar_mojibake(mojibake)
        for item in impacto:
            self.trabalhar_impacto(item)
        _gravar_json(fila_path, fila)

        # correções acumuladas (nunca removidas; dedupe por chave)
        corr_path = self.raiz / "arrumador" / "correcoes.json"
        correcoes = _ler_json(corr_path, [])
        chaves = {(c.get("tipo"), c.get("lugar"), c.get("url"),
                   c.get("campo") or c.get("criterio"),
                   c.get("data_verificacao")) for c in correcoes}
        for c in self.correcoes_novas:
            chave = (c.get("tipo"), c.get("lugar"), c.get("url"),
                     c.get("campo") or c.get("criterio"),
                     c.get("data_verificacao"))
            if chave not in chaves:
                correcoes.append(c)
                chaves.add(chave)
        _gravar_json(corr_path, correcoes)

        resumo = {
            "inicio": _agora_jst().isoformat(timespec="seconds"),
            "itens_pendentes_na_fila": len(pendentes),
            "processados": self.processados,
            "consertados": len(self.consertados),
            "conferidos_sem_mudanca": len(self.conferidos),
            "restantes": len(self.restantes),
            "fetches": self.fetches,
            "olho_chamadas": 0,
            "teto_itens": self.teto_itens,
            "teto_olho": TETO_OLHO,
        }
        reg_path = self.raiz / "arrumador" / "registro.json"
        registro = _ler_json(reg_path, {"corridas": []})
        registro.setdefault("corridas", []).append(resumo)
        _gravar_json(reg_path, registro)
        (self.raiz / "arrumador" / "RELATORIO.md").write_text(
            self._relatorio(resumo), encoding="utf-8")
        return resumo

    def _relatorio(self, resumo):
        L = []
        L.append("# ARRUMADOR — relatório da corrida")
        L.append("")
        L.append(f"_Corrida de {resumo['inicio']} (JST) — o arrumador "
                 f"executa os consertos da fila do faxineiro "
                 f"(`faxina/fila-releitura.json`). Regras de ouro: "
                 f"nunca apaga; correção é fato novo com procedência "
                 f"ou estado novo na fila; citação quebrada só se "
                 f"resolve relendo a fonte._")
        L.append("")
        L.append(f"- Pendentes na fila ao abrir: "
                 f"**{resumo['itens_pendentes_na_fila']}** · "
                 f"processados: **{resumo['processados']}** · "
                 f"consertados: **{resumo['consertados']}** · "
                 f"conferidos sem mudança: "
                 f"**{resumo['conferidos_sem_mudanca']}** · "
                 f"restantes: **{resumo['restantes']}**")
        L.append(f"- Leituras de fonte: {resumo['fetches']} · "
                 f"chamadas de olho: {resumo['olho_chamadas']} "
                 f"(teto {resumo['teto_olho']}) · teto de itens: "
                 f"{resumo['teto_itens']}")
        L.append("")
        if self.consertados:
            L.append("## Consertados")
            L.append("")
            for c in self.consertados:
                it = c["item"]
                L.append(f"- **{it.get('lugar')}** "
                         f"({it.get('origem')}, {it.get('referencia')})")
                L.append(f"  - antes: `{c['antes']}`")
                L.append(f"  - depois: `{c['depois']}`")
            L.append("")
        if self.conferidos:
            L.append("## Conferidos sem mudança")
            L.append("")
            for c in self.conferidos:
                it = c["item"]
                L.append(f"- **{it.get('lugar')}** ({it.get('referencia')})"
                         f" — {'; '.join(c['notas'])}")
            L.append("")
        if self.restantes:
            L.append("## Os que ficam (com o motivo)")
            L.append("")
            for item, motivo in self.restantes:
                L.append(f"- **{item.get('lugar')}** "
                         f"({item.get('origem')}, "
                         f"{item.get('referencia')}) — {motivo}")
            L.append("")
        L.append("As correções completas, com procedência, estão em "
                 "`arrumador/correcoes.json`; os estados da fila, em "
                 "`faxina/fila-releitura.json` (nada é removido — "
                 "resolvido é estado, não deleção).")
        L.append("")
        return "\n".join(L)


def main():
    raiz = Path(__file__).resolve().parent.parent
    resumo = Corrida(raiz).rodar()
    print(json.dumps(resumo, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
