#!/usr/bin/env python3
"""Leitor da categoria CAFÉS COM CHUVEIRO da fatia de BANHOS.

Categoria própria (decisão do Fabricio, 2026-12-07): internet
cafés japoneses （ネットカフェ) com chuveiro — banho no sentido
prático (quem dorme no carro, 24h, rede com lista oficial de
lojas). Ficha adaptada, no mesmo modelo da casa:

- `chuveiro` — PODE / NAO_PODE / NAO_DIZ;
- `preco_chuveiro` — o preço avulso do chuveiro publicado em
  texto na página oficial da loja (0 = gratuito); tabela em
  imagem não é texto: NÃO DIZ honesto, nunca chute;
- `preco_pacote` — o menor pacote (pack) com preço, pela
  ESCADA de fontes oficiais: (1) o texto da página; (2) o
  JSON oficial de preços da rede (só 快活CLUB —
  banhos/preco_json.py); (3) a tabela em imagem, pelo olho
  (banhos/preco_imagem.py);
- `funcionamento_24h` — PODE / NAO_PODE / NAO_DIZ;
- `sala_privativa` — TEM / NAO_TEM / NAO_DIZ （鍵付完全個室).

Cada fato com fonte + data + citação verbatim. Campo sem
evidência é NÃO DIZ. Divergência entre páginas oficiais da
mesma loja = NÃO DIZ no campo + dúvida em duvidas-cafes.json.

PORTÃO DE TERMOS (passo zero, pergunta do Fabricio): só lê
rede APROVADA — termos do site lidos e robots.txt conferido,
sem proibição de coleta automatizada. O registro rede a rede
fica no README da fatia ("Portão de termos das redes"). A
fila (fila-cafes.json) só contém redes aprovadas; este leitor
não conhece outra fila.

Motor: o mesmo da fatia (analise/motor/busca.py — busca
educada ≥4s/host, cache por corrida) e as peças do leitor de
onsen (banhos/leitor.py: Orcamento, fragmentos, validador de
procedência por casamento). Extração determinística, zero
olho — com DUAS exceções estreitas e com gabarito, ambas no
preço do pacote quando o texto da página não o declara:
(1) o JSON oficial de preços da rede (快活CLUB publica um
por loja, em texto estruturado — banhos/preco_json.py;
determinístico, entra ANTES do olho); (2) a tabela em
IMAGEM: aí o olho da frota transcreve a tabela e o extrator
determinístico lê a transcrição (banhos/preco_imagem.py;
decisão do Fabricio, 2026-12-09).
Arquivos próprios (estado-cafes.json, duvidas-cafes.json)
pra não disputar escrita com o leitor de onsen; as fichas
moram na mesma pasta, com "tipo": "cafe_chuveiro".

Orçamento: MAX_CHAMADAS do leitor de onsen (12 por ficha).
A página de vagas (vacancy) da 快活CLUB é Disallow no
robots.txt da rede — nunca é buscada (bloqueio explícito
neste leitor, além do filtro de links).
"""

import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent          # banhos/
RAIZ = BASE.parent                              # raiz do repo
sys.path.insert(0, str(RAIZ))

from analise.motor import busca                 # noqa: E402
from analise.motor.processa import HOJE         # noqa: E402
from analise.escritores.escritor import _gravar_json, _ler_json  # noqa: E402
from banhos import preco_imagem, preco_json     # noqa: E402
from banhos.leitor import (MAX_CHAMADAS, Orcamento,  # noqa: E402
                           OrcamentoEstourado, _eh_pergunta,
                           _fato, _fragmentos, _links_internos,
                           _nao_diz, _texto_de_html, fase)

FILA = BASE / "fila-cafes.json"
ESTADO = BASE / "estado-cafes.json"
DUVIDAS = BASE / "duvidas-cafes.json"
FICHAS = BASE / "fichas"
RESUMO_ESTACOES = RAIZ / "diretorio" / "resumo.json"

# Palavras que marcam página interna útil pra esta categoria
_CHAVES_LINK_CAFE = ("料金", "営業時間", "利用案内", "ご利用",
                     "施設案内", "施設", "案内", "シャワー",
                     "よくある", "faq", "FAQ", "price", "guide")
# Nunca buscar (robots.txt da 快活CLUB: Disallow vacancy)
_BLOQUEADOS = ("vacancy",)


def _links_cafe(html_txt, url_base):
    """Links internos úteis, sem os bloqueados pelo robots."""
    saida = []
    for url in _links_internos(html_txt, url_base):
        alvo = url.lower()
        if any(b in alvo for b in _BLOQUEADOS):
            continue
        saida.append(url)
    # _links_internos usa as chaves do onsen; aqui basta o que
    # ele devolveu (料金/案内/施設 já cobrem a categoria) — as
    # páginas de loja da 快活CLUB são enxutas e a própria página
    # da loja carrega os serviços.
    return saida


# ------------------------------------------------------------------
# Extração determinística (zero olho) — cada fato com citação
# ------------------------------------------------------------------

def _extrai_chuveiro(paginas):
    """Tem chuveiro? PODE (grátis ou pago) / NAO_PODE / NAO_DIZ.
    O selo de serviço da página oficial da loja （シャワー（無料）
    / シャワー（有料）) é a evidência primária."""
    achados = {}
    for url, frags in paginas:
        for fr in frags:
            if "シャワー" not in fr:
                continue
            if _eh_pergunta(fr):
                continue
            limpo = fr.replace(" ", "")
            if any(n in limpo for n in
                   ("シャワーなし", "シャワーはございません",
                    "シャワー設備はございません", "シャワー完備なし")):
                achados.setdefault(False, (fr, url))
            elif "シャワー（無料）" in limpo or "シャワー(無料)" in limpo:
                achados.setdefault(True, (fr, url))
            elif "シャワー（有料）" in limpo or "シャワー(有料)" in limpo:
                achados.setdefault(True, (fr, url))
            elif re.search(r"シャワー[^。]{0,16}(完備|利用可能|使えます|"
                           r"ご利用いただけます|あります)", fr):
                achados.setdefault(True, (fr, url))
    if not achados:
        return _nao_diz(), []
    if len(achados) > 1:
        return _nao_diz(), [{
            "campo": "chuveiro",
            "motivo": "páginas oficiais divergem sobre o chuveiro",
            "valores": sorted(str(k) for k in achados),
            "fontes": sorted({v[1] for v in achados.values()})}]
    valor, (fr, url) = next(iter(achados.items()))
    return _fato(valor, "PODE" if valor else "NAO_PODE",
                 url, fr, fr), []


def _extrai_preco_chuveiro(paginas):
    """Preço avulso do chuveiro, em texto: gratuito (0), valor
    em ienes, ou NÃO DIZ. （シャワー（有料） sem valor em texto
    NÃO sustenta preço — a tabela da rede é imagem.)"""
    valores = {}
    gratis = None
    for url, frags in paginas:
        for fr in frags:
            if "シャワー" not in fr:
                continue
            if _eh_pergunta(fr):
                continue
            limpo = fr.replace(" ", "")
            if "シャワー（無料）" in limpo or "シャワー(無料)" in limpo \
                    or re.search(r"シャワー[^。]{0,10}無料", limpo):
                gratis = gratis or (fr, url)
                continue
            m = re.search(
                r"シャワー[^。]{0,24}?(\d{1,3}(?:,\d{3})|\d{2,5})\s*円", fr)
            if m:
                v = int(m.group(1).replace(",", ""))
                valores.setdefault(v, (fr, m.group(0), url))
    if gratis and not valores:
        fr, url = gratis
        return _fato(0, "PODE", url, fr, fr), []
    if len(valores) == 1 and not gratis:
        v, (fr, cas, url) = next(iter(valores.items()))
        return _fato(v, "PODE", url, fr, cas), []
    if valores or gratis:
        return _nao_diz(), [{
            "campo": "preco_chuveiro",
            "motivo": "evidências de preço do chuveiro divergem",
            "valores": sorted(valores) + ([0] if gratis else []),
            "fontes": sorted({v[2] for v in valores.values()}
                             | ({gratis[1]} if gratis else set()))}]
    return _nao_diz(), []


def _extrai_preco_pacote(paginas):
    """Menor pacote (pack) com preço EM TEXTO na página oficial.
    Tabela em imagem não entra: NÃO DIZ honesto (os degraus
    seguintes da escada — o JSON oficial da rede, em
    banhos/preco_json.py, e a imagem, em banhos/preco_imagem.py
    — leem as linhas da tabela com este MESMO extrator). Linha de ACRÉSCIMO não é preço de
    pacote: '土日・祝日はパック料金に220円が加算されます' diz
    que 220円 se SOMAM ao pacote — sem a guarda, os 220円
    venciam como 'menor pacote' (provado no gabarito do leitor
    de imagem, 2026-12-09, loja 長野昭和通り)."""
    valores = {}
    for url, frags in paginas:
        for fr in frags:
            if "パック" not in fr or "円" not in fr:
                continue
            if _eh_pergunta(fr):
                continue
            if "加算" in fr:
                continue
            for m in re.finditer(
                    r"[^。]{0,28}?パック[^。]{0,24}?"
                    r"(\d{1,3}(?:,\d{3})|\d{3,5})\s*円", fr):
                v = int(m.group(1).replace(",", ""))
                valores.setdefault(v, (fr, m.group(0), url))
    if not valores:
        return _nao_diz(), []
    v = min(valores)
    fr, cas, url = valores[v]
    return _fato(v, "PODE", url, fr, cas), []


_RE_24H = re.compile(r"24\s*時間\s*営業|年中無休")


def _extrai_24h(paginas):
    """É 24h? Só vale declaração da PRÓPRIA loja. O cabeçalho
    genérico de 'lojas vizinhas' （近隣店舗のご案内) NÃO é
    evidência desta loja — é ignorado de propósito."""
    for url, frags in paginas:
        for fr in frags:
            if "近隣" in fr:
                continue
            if _RE_24H.search(fr) and not _eh_pergunta(fr):
                return _fato(True, "PODE", url, fr,
                             _RE_24H.search(fr).group(0)), []
    # Horário declarado que NÃO é 24h (ex.: 営業時間 9:00〜26:00
    # sem o selo 24時間）: NAO_PODE com o intervalo como valor.
    for url, frags in paginas:
        for fr in frags:
            if "営業時間" not in fr or "近隣" in fr:
                continue
            m = re.search(
                r"営業時間[^。]{0,10}?(\d{1,2}[:：]\d{2}\s*[〜~～\-–]\s*"
                r"\d{1,2}[:：]\d{2})", fr)
            if m:
                return _fato(m.group(1), "NAO_PODE", url, fr,
                             m.group(0)), []
    return _nao_diz(), []


def _extrai_sala_privativa(paginas):
    """Sala privativa （鍵付完全個室): TEM / NAO_TEM / NAO_DIZ —
    mesmo formato do banho_privativo do onsen."""
    achados = {}
    for url, frags in paginas:
        for fr in frags:
            if "完全個室" not in fr:
                continue
            if _eh_pergunta(fr):
                continue
            if any(n in fr for n in
                   ("ございません", "ありません", "なし")):
                achados.setdefault("NAO_TEM", (fr, url))
            elif "鍵付完全個室" in fr or "完全個室" in fr:
                achados.setdefault("TEM", (fr, url))
    if not achados:
        return _nao_diz(), []
    if len(achados) > 1:
        return _nao_diz(), [{
            "campo": "sala_privativa",
            "motivo": "páginas oficiais divergem sobre sala privativa",
            "valores": sorted(achados),
            "fontes": sorted({v[1] for v in achados.values()})}]
    valor, (fr, url) = next(iter(achados.items()))
    return _fato(valor, "PODE" if valor == "TEM" else "NAO_PODE",
                 url, fr, fr), []


# ------------------------------------------------------------------
# Validador de procedência (doutrina do colhedor)
# ------------------------------------------------------------------

def validar(ficha):
    """Casamento fora do trecho = campo cai pra NÃO DIZ +
    dúvida. Preço precisa do número (ou do selo de gratuito)
    dentro do trecho citado."""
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
        if nome in ("preco_chuveiro", "preco_pacote") \
                and fato.get("valor") is not None:
            bruto = str(fato["valor"])
            com_virgula = f"{fato['valor']:,}"
            if fato["valor"] == 0:
                ok = "無料" in fato["trecho"]
            else:
                ok = bruto in fato["trecho"] or \
                    com_virgula in fato["trecho"]
            if not ok:
                duvidas.append({
                    "campo": nome,
                    "motivo": "preço sem procedência no trecho",
                    "valores": [fato["valor"]],
                    "fontes": [fato.get("url")]})
                campos[nome] = _nao_diz()
    return duvidas


# ------------------------------------------------------------------
# Leitura de UMA loja
# ------------------------------------------------------------------

def ler_loja(loja, orc=None):
    """Busca a página oficial da loja (+ internas úteis dentro
    do orçamento), extrai os campos e monta a ficha validada."""
    orc = orc or Orcamento()
    res = orc.buscar(loja["url_oficial"])
    paginas = [(loja["url_oficial"],
                _fragmentos(_texto_de_html(res["texto"])))]
    paginas_html = [(loja["url_oficial"], res["texto"])]
    for url in _links_cafe(res["texto"], loja["url_oficial"]):
        if orc.usadas >= orc.teto:
            break
        try:
            r2 = orc.buscar(url)
        except Exception:
            continue  # interno morto não estaciona a loja
        paginas.append((url, _fragmentos(_texto_de_html(r2["texto"]))))
        paginas_html.append((url, r2["texto"]))

    ficha = {
        "id": loja["id"],
        "nome": loja["nome"],
        "rede": loja.get("rede"),
        "prefeitura": loja.get("prefeitura"),
        "municipio": loja.get("municipio"),
        "tipo": "cafe_chuveiro",
        "gerado_em": HOJE,
        "modo": "fatia_banhos_cafes_v1",
        "fontes": [u for u, _ in paginas],
        "chamadas": orc.usadas,
        "ficha": {},
        "duvidas": [],
    }
    duvidas = []
    for nome, extrator in (("chuveiro", _extrai_chuveiro),
                           ("preco_chuveiro", _extrai_preco_chuveiro),
                           ("preco_pacote", _extrai_preco_pacote),
                           ("funcionamento_24h", _extrai_24h),
                           ("sala_privativa", _extrai_sala_privativa)):
        fato, duv = extrator(paginas)
        ficha["ficha"][nome] = fato
        duvidas += duv
    # A escada do preço do pacote quando o TEXTO da página não
    # o declara — degrau 2: o JSON oficial de preços da rede
    # (só 快活CLUB; banhos/preco_json.py), determinístico e
    # sem cota de visão. Divergência JSON × página é terminal:
    # NÃO DIZ + dúvida, sem cair pro olho.
    ficha["chamadas_olho"] = 0
    if ficha["ficha"]["preco_pacote"]["veredito"] == "NAO_DIZ":
        fato_json, duv_json, divergiu = \
            preco_json.ler_preco_json(
                loja, paginas, _extrai_preco_pacote,
                buscar_fn=orc.buscar)
        duvidas += duv_json
        if fato_json is not None:
            ficha["ficha"]["preco_pacote"] = fato_json
            if fato_json["url"] not in ficha["fontes"]:
                ficha["fontes"].append(fato_json["url"])
            ficha["chamadas"] = orc.usadas
        if fato_json is None and not divergiu:
            # Degrau 3: a tabela em IMAGEM (a 料金表 da rede) —
            # o olho transcreve e o MESMO extrator determinístico
            # lê a transcrição (banhos/preco_imagem.py). Fora
            # deste gatilho, a categoria segue zero olho.
            fato_img, duv_img, chamadas_olho = \
                preco_imagem.ler_preco_imagem(
                    paginas_html, _extrai_preco_pacote,
                    bloqueados=_BLOQUEADOS)
            ficha["chamadas_olho"] = chamadas_olho
            duvidas += duv_img
            if fato_img is not None:
                ficha["ficha"]["preco_pacote"] = fato_img
                if fato_img["imagem"] not in ficha["fontes"]:
                    ficha["fontes"].append(fato_img["imagem"])
    duvidas += validar(ficha)
    for d in duvidas:
        d["casa"] = loja["id"]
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

    pendentes = [c for c in fila.get("lugares", [])
                 if c["id"] not in estado["feitos"]
                 and c["id"] not in estado["estacionados"]]
    if so_id:
        pendentes = [c for c in fila.get("lugares", [])
                     if c["id"] == so_id]
    alvo = pendentes[:lote]
    print(f"[cafes] fase={f['nome']} lote={lote} "
          f"pendentes={len(pendentes)} alvo={len(alvo)}")
    lidos = 0
    for loja in alvo:
        try:
            ficha = ler_loja(loja)
        except (busca.BuscaFalhou, OrcamentoEstourado,
                Exception) as e:  # estaciona com motivo, nunca chuta
            estado["estacionados"][loja["id"]] = {
                "motivo": f"{type(e).__name__}: {e}", "em": HOJE}
            _gravar_json(ESTADO, estado)
            print(f"[cafes] ESTACIONADO {loja['id']}: {e}")
            continue
        FICHAS.mkdir(parents=True, exist_ok=True)
        _gravar_json(FICHAS / f"{loja['id']}.json", ficha)
        estado["feitos"][loja["id"]] = {
            "em": HOJE,
            "campos": {k: v["veredito"]
                       for k, v in ficha["ficha"].items()},
            "chamadas": ficha["chamadas"]}
        duvidas_arq += ficha["duvidas"]
        _gravar_json(DUVIDAS, duvidas_arq)
        _gravar_json(ESTADO, estado)
        lidos += 1
        print(f"[cafes] LIDO {loja['id']}: "
              f"{estado['feitos'][loja['id']]['campos']}")
    estado["ultima_corrida"] = {
        "em": HOJE, "fase": f["nome"], "lote": lote, "lidos": lidos,
        "estacoes": (f"{resumo['montadas']}/{resumo['registro']}"
                     if resumo else None)}
    _gravar_json(ESTADO, estado)
    print(f"[cafes] corrida fechada: {lidos} ficha(s)")


if __name__ == "__main__":
    main()
