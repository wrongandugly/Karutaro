#!/usr/bin/env python3
"""
banhos/montagem.py — o montador da página pública dos banhos.

A página pública da fatia de banhos (aprovada pelo Fabricio em
2026-12-07): monta diretorio/banhos.html A PARTIR das fichas
lidas (banhos/fichas/*.json) e da fila (banhos/fila.json) —
nada de HTML escrito à mão. Cada casa lida entra com nome,
município/província, veredito por campo (day-use, horário,
preço, tatuagem, banho privativo), fonte + data + citação de
cada fato, no modelo PODE / NÃO PODE / NÃO DIZ da casa. Casa
da fila ainda não lida entra SÓ como nome na fila de leitura
— sem veredito nenhum (o que não foi lido não vira veredito).

Visual premium da casa: índice de províncias com contagem
e âncora no topo (província com mais fichas primeiro),
busca + filtros leves (day-use/tatuagem/privativo/preço),
cartão escaneável por casa (selos dos cinco campos,
romaji do município e do nome quando o id é a leitura)
e evidências completas recolhidas em <details>.

IDEMPOTENTE: a saída é função pura das entradas (as datas vêm
das fichas, nunca do relógio) — se nada mudou, nada é gravado.

Uso: python3 -m banhos.montagem [--dry-run]

A seção "Cafés com chuveiro" (categoria própria da fatia,
banhos/secao_cafes.py) entra na mesma página quando há fila
de cafés (banhos/fila-cafes.json): montar() recebe o par
(lugares, fichas) da categoria e anexa a seção renderizada
por banhos/secao_cafes.py — as fichas de café (tipo
cafe_chuveiro) NUNCA entram no fluxo dos onsen.

CAMADA ROTULADA (decisão do Fabricio, 2026-12-07): cada fato
mostra a camada de onde veio — OFICIAL (página oficial da
casa) ou SEGUNDO A FONTE (fonte pública nomeada, com nome e
data). A camada secundária nunca se disfarça de oficial: o
rótulo vai na linha de fonte de cada fato e o texto da
resposta nomeia quem declarou. Ficha antiga sem o campo
`camada` é OFICIAL por construção (a v1 só lia a oficial).
"""
import html
import json
import sys
from pathlib import Path
from urllib.parse import quote as _quote

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from banhos import confianca  # noqa: E402
import pwa_salas  # noqa: E402  versão do ícone mora lá (VERSAO_ICONE)

BASE = Path(__file__).resolve().parent          # banhos/
RAIZ = BASE.parent
FICHAS_DIR = BASE / "fichas"
FILA = BASE / "fila.json"
ESTADO = BASE / "estado.json"
SAIDA = RAIZ / "diretorio" / "banhos.html"

# ordem JIS (norte → sul), igual à página das estações.
# A página cobre as prefeituras PRESENTES nos dados (fila e
# fichas) — prefeitura nova entra sozinha quando a primeira
# casa dela é descoberta/lida, sem cirurgia neste arquivo
# (expansão de 2026-12-09: Yamagata, Fukushima, Toyama e
# Ishikawa somaram-se a Niigata e Nagano).
PREFS = [("山形県", "Yamagata"), ("福島県", "Fukushima"),
         ("茨城県", "Ibaraki"),
         ("新潟県", "Niigata"), ("富山県", "Toyama"),
         ("石川県", "Ishikawa"), ("長野県", "Nagano")]
PT_OF = dict(PREFS)

CAMPOS = ("day_use", "horario_day_use", "preco_adulto",
          "tatuagem", "banho_privativo")

BANDA_TATUAGEM = {
    "livre": "tatuagem liberada, sem condição publicada",
    "adesivo": "só com a tatuagem coberta por adesivo/seal",
    "so_no_privativo": "só no banho privativo",
    "proibido": "tatuagem proibida",
}


def _load(path, default=None):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return default


def _fmt_data(iso):
    if not iso:
        return ""
    parte = str(iso)[:10]
    a = parte.split("-")
    if len(a) == 3 and all(x.isdigit() for x in a):
        return f"{a[2]}/{a[1]}/{a[0]}"
    return str(iso)


def _esc(s):
    return html.escape(str(s if s is not None else ""), quote=True)


def carregar():
    """(lugares da fila, fichas por id) — fichas inválidas são
    ignoradas com aviso no stderr, nunca chutadas."""
    fila = _load(FILA, {}) or {}
    lugares = fila.get("lugares") or []
    fichas = {}
    for arq in sorted(FICHAS_DIR.glob("*.json")):
        ficha = _load(arq)
        if not ficha or not ficha.get("id") or not ficha.get("ficha"):
            print(f"montagem banhos: ficha ignorada ({arq.name})",
                  file=sys.stderr)
            continue
        if ficha.get("tipo") == "cafe_chuveiro":
            continue  # categoria própria: seção separada
        fichas[ficha["id"]] = ficha
    return lugares, fichas


def carregar_cafes():
    """(lugares da fila de cafés, fichas de café por id) —
    ([], {}) quando a categoria ainda não tem fila."""
    fila = _load(FICHAS_DIR.parent / "fila-cafes.json", {}) or {}
    lugares = fila.get("lugares") or []
    fichas = {}
    for arq in sorted(FICHAS_DIR.glob("*.json")):
        ficha = _load(arq)
        if not ficha or ficha.get("tipo") != "cafe_chuveiro" \
                or not ficha.get("id") or not ficha.get("ficha"):
            continue
        fichas[ficha["id"]] = ficha
    return lugares, fichas


def _render_cafes(lugares_c, fichas_c):
    """Renderiza a seção dos cafés (banhos/secao_cafes.py).
    Defensivo: módulo ausente/quebrado devolve ('', '') e a
    página dos onsen sai mesmo assim — a suíte dos cafés
    (banhos.teste_cafes) é o portão da seção."""
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "secao_cafes", BASE / "secao_cafes.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.render(lugares_c, fichas_c)
    except Exception as e:
        print(f"montagem banhos: secao de cafes falhou "
              f"({type(e).__name__}: {e}) — pagina sai sem ela",
              file=sys.stderr)
        return "", ""


def _camada(fato):
    return confianca.camada_do_fato(fato)


def _secundaria(fato):
    return _camada(fato) == "SEGUNDO_A_FONTE"


def _agregador(fato):
    return _camada(fato) == "AGREGADOR"


def _quem(fato):
    """Quem declarou o fato, em linguagem da página: a página
    oficial da casa, ou a fonte pública nomeada (camada
    SEGUNDO A FONTE — nunca disfarçada de oficial)."""
    if _agregador(fato):
        return f"o agregador {fato.get('fonte') or 'nomeado'}"
    if _secundaria(fato):
        return f"a fonte pública {fato.get('fonte') or 'nomeada'}"
    return "a página oficial"


def _url_ok(url):
    return str(url or "").startswith(("https://", "http://"))


def _evidencia(fato):
    """Linha de fonte de um fato, COM O RÓTULO DA CAMADA:
    [OFICIAL] ou [SEGUNDO A FONTE] + nome da fonte + link +
    data + citação verbatim. Fato NAO_DIZ não tem evidência
    — devolve ''."""
    if not fato or fato.get("veredito") is None:
        return ""
    if fato.get("veredito") == "NAO_DIZ" and not fato.get("trecho"):
        return ""
    sec = _secundaria(fato)
    agr = _agregador(fato)
    rotulo = "AGREGADOR" if agr else \
        "SEGUNDO A FONTE" if sec else "OFICIAL"
    partes = [f"[{rotulo}]"]
    if fato.get("fonte"):
        partes.append(_esc(fato["fonte"]))
    if _url_ok(fato.get("url")):
        link_txt = "página do agregador" if agr else \
            "página da fonte" if sec else "página oficial"
        partes.append(
            f'<a href="{_esc(fato["url"])}" target="_blank" '
            f'rel="noopener">{link_txt}</a>')
    if fato.get("data"):
        partes.append("lido em " + _fmt_data(fato["data"]))
    linha = " · ".join(partes)
    if fato.get("trecho"):
        linha += f'<br>Trecho: 「{_esc(fato["trecho"])}」'
    return f'<div class="note">Fonte: {linha}</div>'


def _qa(pergunta, resposta, fato=None):
    return (f'<div><span class="q">{pergunta}</span><br>{resposta}'
            f'{_evidencia(fato)}</div>')


def _resp_day_use(fato, consultou=False):
    v = (fato or {}).get("veredito")
    if v == "PODE":
        return (f"<b>PODE</b> — {_quem(fato)} anuncia visita sem "
                "pernoite （日帰り）.")
    if v == "NAO_PODE":
        return (f"<b>NÃO PODE</b> — {_quem(fato)} diz que não "
                "recebe visita sem pernoite.")
    if consultou:
        return ("<b>NÃO DIZ</b> — nem a página oficial nem a "
                "fonte pública nomeada resolvem o day-use.")
    return ("<b>NÃO DIZ</b> — a página oficial foi lida, mas não "
            "resolve o day-use.")


def _resp_horario(fato, consultou=False):
    fato = fato or {}
    if fato.get("veredito") == "PODE" and fato.get("valor"):
        return (f"<b>{_esc(fato['valor'])}</b> — horário do "
                f"day-use segundo {_quem(fato)}.")
    if consultou:
        return ("<b>NÃO DIZ</b> — nem a página oficial nem a "
                "fonte pública nomeada publicam o horário do "
                "day-use de forma conclusiva.")
    return ("<b>NÃO DIZ</b> — a página oficial foi lida, mas não "
            "publica o horário do day-use de forma conclusiva.")


_ROTULO_CONTEXTO = {
    "taxa_noturna": "taxa noturna",
    "ingresso_esqui": "ingresso de esqui",
    "outro_servico": "outro serviço/membro",
    "imposto_banho": "imposto do banho",
    "escalda_pes": "escalda-pés",
}


def _resp_preco(fato, consultou=False):
    fato = fato or {}
    valor = fato.get("valor")
    contextos = fato.get("precos_contexto") or {}
    extra = ""
    for nome_ctx in ("taxa_noturna", "ingresso_esqui",
                     "outro_servico", "imposto_banho", "escalda_pes"):
        item = contextos.get(nome_ctx) or {}
        if item.get("valor"):
            extra += (f" Preço à parte ({_ROTULO_CONTEXTO[nome_ctx]}): "
                      f"¥{int(item['valor']):,} (não é a entrada).")
    if fato.get("veredito") == "PODE" \
            and isinstance(valor, int) and not isinstance(valor, bool) \
            and valor > 0:
        r = f"<b>¥{valor:,}</b> (adulto)"
        alt = [x for x in (fato.get("preco_alternativo") or [])
               if isinstance(x, int) and not isinstance(x, bool) and x > 0]
        if alt:
            r += (f" — {_quem(fato)} publica também preço "
                  "noturno/de desconto: "
                  + ", ".join(f"¥{x:,}" for x in alt) + ".")
        return r + extra
    if consultou:
        return ("<b>NÃO DIZ</b> — o preço do adulto não ficou "
                "conclusivo em nenhuma das camadas lidas." + extra)
    return ("<b>NÃO DIZ</b> — a página oficial foi lida, mas o "
            "preço do adulto não ficou conclusivo nela." + extra)


def _resp_tatuagem(fato, consultou=False):
    fato = fato or {}
    v = fato.get("veredito")
    banda = BANDA_TATUAGEM.get(fato.get("valor") or "", "")
    if v == "PODE":
        return ("<b>PODE</b> — " + (banda or "tatuagem liberada")
                + f", segundo {_quem(fato)}.")
    if v == "PODE_COM_CONDICAO":
        return ("<b>PODE, COM CONDIÇÃO</b> — "
                + (banda or "há uma condição publicada")
                + f", segundo {_quem(fato)}.")
    if v == "NAO_PODE":
        return f"<b>NÃO PODE</b> — {_quem(fato)} proíbe tatuagem."
    if consultou:
        return ("<b>NÃO DIZ</b> — nem a página oficial nem a "
                "fonte pública nomeada publicam a regra de "
                "tatuagem.")
    return ("<b>NÃO DIZ</b> — a página oficial foi lida, mas não "
            "publica a regra de tatuagem.")


def _resp_privativo(fato, consultou=False):
    fato = fato or {}
    if fato.get("valor") == "TEM":
        return (f"<b>TEM</b> — {_quem(fato)} anuncia banho "
                "privativo （貸切風呂).")
    if fato.get("valor") == "NAO_TEM":
        return (f"<b>NÃO TEM</b> — {_quem(fato)} diz que não há "
                "banho privativo.")
    if consultou:
        return ("<b>NÃO DIZ</b> — nem a página oficial nem a "
                "fonte pública nomeada resolvem o banho "
                "privativo.")
    return ("<b>NÃO DIZ</b> — a página oficial foi lida, mas não "
            "resolve o banho privativo.")



# Romaji do município (leitura padrão do nome do lugar) e do
# nome da casa quando o identificador da ficha já é a leitura
# (ex.: kaede-no-yu). Leitura automática de kanji erra nome
# próprio (湯涌 = Yuwaku, não "yu yuu") — o que não tem
# leitura sustentada fica sem romaji, nunca inventado.
ROMAJI_MUNI = {
    "下新川郡朝日町": "Asahi", "富山市": "Toyama", "高岡市": "Takaoka",
    "黒部市": "Kurobe", "天童市": "Tendo", "尾花沢市": "Obanazawa",
    "山形市": "Yamagata", "新庄市": "Shinjo", "東村山郡中山町": "Nakayama",
    "東田川郡庄内町": "Shonai", "米沢市": "Yonezawa",
    "飽海郡遊佐町": "Yuza", "鶴岡市": "Tsuruoka", "三条市": "Sanjo",
    "上越市": "Joetsu", "佐渡市": "Sado", "十日町市": "Tokamachi",
    "南魚沼市": "Minamiuonuma", "南魚沼郡湯沢町": "Yuzawa",
    "妙高市": "Myoko", "岩船郡関川村": "Sekikawa", "弥彦村": "Yahiko",
    "新潟市": "Niigata", "新潟市秋葉区": "Niigata (Akiha)",
    "新潟市西蒲区": "Niigata (Nishikan)", "新発田市": "Shibata",
    "村上市": "Murakami", "柏崎市": "Kashiwazaki", "湯沢町": "Yuzawa",
    "糸魚川市": "Itoigawa", "胎内市": "Tainai", "長岡市": "Nagaoka",
    "阿賀野市": "Agano", "魚沼市": "Uonuma", "七尾市": "Nanao",
    "小松市": "Komatsu", "珠洲市": "Suzu",
    "羽咋郡宝達志水町": "Hodatsushimizu", "能美市": "Nomi",
    "金沢市": "Kanazawa", "いわき市": "Iwaki", "二本松市": "Nihonmatsu",
    "大沼郡会津美里町": "Aizumisato", "安達郡大玉村": "Otama",
    "福島市": "Fukushima", "耶麻郡北塩原村": "Kitashiobara",
    "西白河郡矢吹町": "Yabuki", "郡山市": "Koriyama", "上田市": "Ueda",
    "上高井郡高山村": "Takayama", "伊那市": "Ina",
    "北安曇郡": "Kitaazumi", "北安曇郡小谷村": "Otari",
    "千曲市": "Chikuma", "大町市": "Omachi", "安曇野市": "Azumino",
    "小布施町": "Obuse", "小諸市": "Komoro", "山ノ内町": "Yamanouchi",
    "東御市": "Tomi", "東筑摩郡筑北村": "Chikuhoku",
    "松本市": "Matsumoto", "白馬村": "Hakuba", "茅野市": "Chino",
    "諏訪市": "Suwa", "諏訪郡下諏訪町": "Shimosuwa",
    "軽井沢町": "Karuizawa", "長野市": "Nagano", "阿智村": "Achi",
    "須坂市": "Suzaka", "飯山市": "Iiyama", "駒ヶ根市": "Komagane",
}


def _romaji_nome(ficha_id):
    """Romaji do nome só quando o id da ficha é a leitura
    (slug sem dígitos nem prefixo de província/places)."""
    if not ficha_id or any(c.isdigit() for c in ficha_id):
        return ""
    return " ".join(p.capitalize() for p in ficha_id.split("-"))


def _slug(pt, pref):
    base = (pt or pref or "provincia").lower()
    base = "".join(c if c.isalnum() else "-" for c in base)
    return base.strip("-") or "provincia"


def _estado(fato):
    v = (fato or {}).get("veredito")
    if v == "PODE":
        return "pode"
    if v == "PODE_COM_CONDICAO":
        return "cond"
    if v == "NAO_PODE":
        return "nao"
    return "naodiz"


def _selo(rotulo, texto, estado):
    return (f'<span class="selo selo-{estado}">'
            f'<span class="selo-rot">{rotulo}</span>'
            f'<span class="selo-val">{texto}</span></span>')


def _selos_casa(f):
    """Fileira escaneável da ficha: os cinco campos em selos
    curtos (o detalhe com fonte/citação fica nas evidências)."""
    du = f.get("day_use") or {}
    ho = f.get("horario_day_use") or {}
    pr = f.get("preco_adulto") or {}
    ta = f.get("tatuagem") or {}
    pv = f.get("banho_privativo") or {}
    selos = []
    v = du.get("veredito")
    selos.append(_selo("Day-use",
                       "PODE" if v == "PODE" else
                       "NÃO PODE" if v == "NAO_PODE" else "NÃO DIZ",
                       _estado(du)))
    selos.append(_selo("Horário",
                       _esc(ho["valor"]) if ho.get("veredito") == "PODE"
                       and ho.get("valor") else "NÃO DIZ",
                       _estado(ho)))
    selos.append(_selo("Adulto",
                       f"¥{int(pr['valor']):,}"
                       if pr.get("veredito") == "PODE"
                       and pr.get("valor") is not None else "NÃO DIZ",
                       _estado(pr)))
    tv = ta.get("veredito")
    selos.append(_selo("Tatuagem",
                       "PODE" if tv == "PODE" else
                       "COM CONDIÇÃO" if tv == "PODE_COM_CONDICAO" else
                       "NÃO PODE" if tv == "NAO_PODE" else "NÃO DIZ",
                       _estado(ta)))
    selos.append(_selo("Privativo",
                       "TEM" if pv.get("valor") == "TEM" else
                       "NÃO TEM" if pv.get("valor") == "NAO_TEM"
                       else "NÃO DIZ",
                       "pode" if pv.get("valor") == "TEM" else
                       "nao" if pv.get("valor") == "NAO_TEM"
                       else "naodiz"))
    return "".join(selos)


def _bloco_casa(ficha, lugar):
    """Cartão de uma casa LIDA: nome, município, selos dos
    cinco campos de relance e, recolhidas, as evidências
    completas (pergunta/resposta + fonte, data e citação de
    cada fato) e a caixa do Karutaro."""
    f = ficha["ficha"]
    nome = ficha.get("nome") or (lugar or {}).get("nome") or ficha["id"]
    pref = ficha.get("prefeitura") or (lugar or {}).get("prefeitura") or ""
    muni = ficha.get("municipio") or (lugar or {}).get("municipio") or ""
    url_of = (lugar or {}).get("url_oficial") or (
        (ficha.get("fontes") or [None])[0])
    maps = ("https://www.google.com/maps/search/?api=1&query="
            + _quote(f"{nome} {pref}{muni}"))
    du = (f.get("day_use") or {}).get("veredito")
    ta = (f.get("tatuagem") or {}).get("veredito")
    pv = (f.get("banho_privativo") or {}).get("valor")
    pr = f.get("preco_adulto") or {}
    romaji = _romaji_nome(ficha["id"])
    muni_romaji = ROMAJI_MUNI.get(muni, "")
    busca = _esc(f"{nome} {muni} {pref} {PT_OF.get(pref, '')} "
                 f"{romaji} {muni_romaji}".lower())
    h = [f'<article class="ficha" id="{_esc(ficha["id"])}" '
         f'data-busca="{busca}" '
         f'data-dayuse="{"pode" if du == "PODE" else "nao" if du == "NAO_PODE" else "naodiz"}" '
         f'data-tatuagem="{"pode" if ta in ("PODE", "PODE_COM_CONDICAO") else "nao" if ta == "NAO_PODE" else "naodiz"}" '
         f'data-privativo="{"tem" if pv == "TEM" else "nao" if pv == "NAO_TEM" else "naodiz"}" '
         f'data-preco="{"sim" if pr.get("veredito") == "PODE" and pr.get("valor") is not None else "nao"}">']
    h.append(f'<h3 class="ficha-nome">{_esc(nome)}</h3>')
    if romaji:
        h.append(f'<div class="ficha-romaji">{_esc(romaji)}</div>')
    lugar_romaji = (f"{muni_romaji} · " if muni_romaji else "")
    h.append(f'<div class="ficha-lugar">{lugar_romaji}{_esc(muni)} '
             f'· {_esc(pref)} {_esc(PT_OF.get(pref, ""))} · '
             f'<a href="{_esc(maps)}" target="_blank" '
             f'rel="noopener">mapa →</a></div>')
    h.append(f'<div class="selos">{_selos_casa(f)}</div>')
    lido = _fmt_data(ficha.get("gerado_em"))
    campos_sec = [c for c in CAMPOS if _secundaria(f.get(c))]
    campos_agr = [c for c in CAMPOS if _agregador(f.get(c))]
    camada = ('<span class="camada camada-agr">AGREGADOR</span>'
              if campos_agr else
              '<span class="camada camada-sec">SEGUNDO A FONTE</span>'
              if campos_sec else
              '<span class="camada">OFICIAL</span>')
    h.append(f'<div class="ficha-fonte">{camada} lido em {lido}</div>')
    h.append('<details class="evid"><summary>Evidências — fonte, '
             'data e citação de cada campo</summary>')
    h.append('<div class="qa">')
    h.append(_qa("Onde fica?",
                 f'{_esc(muni)} ({_esc(pref)}) — '
                 f'<a href="{_esc(maps)}" target="_blank" '
                 f'rel="noopener">Abrir no Google Maps →</a>'))
    if _url_ok(url_of):
        curto = url_of.replace("https://", "").replace("http://", "")
        h.append(_qa("Site oficial",
                     f'<a href="{_esc(url_of)}" target="_blank" '
                     f'rel="noopener">{_esc(curto)}</a>'))
    else:
        h.append(_qa("Site oficial",
                     "Não consta — a leitura partiu das fontes "
                     "guardadas na ficha."))
    consultou = bool(ficha.get("fontes_secundarias"))
    h.append(_qa("Recebe visita sem pernoite (day-use)?",
                 _resp_day_use(f.get("day_use"), consultou),
                 f.get("day_use")))
    h.append(_qa("Horário do day-use?",
                 _resp_horario(f.get("horario_day_use"), consultou),
                 f.get("horario_day_use")))
    h.append(_qa("Quanto custa (adulto)?",
                 _resp_preco(f.get("preco_adulto"), consultou),
                 f.get("preco_adulto")))
    h.append(_qa("Tatuagem pode?",
                 _resp_tatuagem(f.get("tatuagem"), consultou),
                 f.get("tatuagem")))
    h.append(_qa("Tem banho privativo （貸切風呂)?",
                 _resp_privativo(f.get("banho_privativo"), consultou),
                 f.get("banho_privativo")))
    h.append("</div>")
    txt = (f"Ficha lida na página oficial em {lido}: day-use, "
           "horário, preço, tatuagem e banho privativo conferidos "
           "na fonte, com as citações guardadas. O que a página "
           "não diz, continua NÃO DIZ.")
    secs = [f_.get("nome") for f_ in ficha.get("fontes_secundarias")
            or []]
    if campos_sec or campos_agr:
        txt += (" <b>Camada rotulada:</b> os campos marcados "
                "[SEGUNDO A FONTE] vieram da fonte pública "
                + ", ".join(_esc(s) for s in secs if s)
                + " — a página oficial da casa não os declara; "
                "quando a leitura oficial os alcançar, ela "
                "confirma ou corrige. Campos [AGREGADOR] vieram "
                "de portal que lista muitas casas, não da página "
                "da casa.")
    if ficha.get("duvidas"):
        campos_div = []
        for d in ficha["duvidas"]:
            nome_campo = confianca.NOMES_CAMPO.get(
                d.get("campo"), d.get("campo") or "")
            if nome_campo and nome_campo not in campos_div:
                campos_div.append(nome_campo)
        txt += (" <b>Há divergência registrada nesta ficha no "
                "campo " + ", ".join(_esc(c) for c in campos_div)
                + "</b> — esse campo fica NÃO DIZ até a decisão "
                "do Jarbas.")
    h.append(f'<div class="comment"><div class="who">KARUTARO, '
             f'O CAÇADOR</div>{txt}</div>')
    h.append("</details></article>")
    return "\n".join(h)



def _rank_day_use(ficha):
    v = ((ficha.get("ficha") or {}).get("day_use") or {}).get("veredito")
    return {"PODE": 0, "NAO_PODE": 2}.get(v, 1)


def montar(lugares, fichas, cafes=None, estacionados=None, lang='pt'):
    """Função pura: (fila, fichas) → HTML da página.
    Organização por província: índice no topo com contagem
    por província e âncora suave pra cada seção; busca e
    filtros leves (JS puro) sobre os cartões; dentro da
    província, day-use PODE primeiro.
    cafes=(lugares, fichas) da categoria café com chuveiro
    anexa a seção própria ao fim dos blocos de onsen.
    estacionados = conjunto de ids que o leitor tentou e não
    conseguiu ler (banhos/estado.json) — essas casas aparecem
    com o aviso próprio ("o robô não conseguiu ler este
    site"), separadas das que só aguardam na fila."""
    estacionados = set(estacionados or ())
    por_id = {c.get("id"): c for c in lugares}
    lidas = [fichas[i] for i in sorted(fichas)
             if i in por_id and fichas[i].get("prefeitura")]
    orfas = [fichas[i] for i in sorted(fichas)
             if i not in por_id or not fichas[i].get("prefeitura")]
    na_fila = [c for c in lugares if c.get("id") not in fichas]
    n_lidas = len(lidas) + len(orfas)
    datas = [f.get("gerado_em") or "" for f in fichas.values()]
    montado_em = _fmt_data(max(datas)) if datas else ""

    # prefeituras presentes nos dados, na ordem JIS de PREFS;
    # prefeitura fora do mapa entra no fim, por nome
    presentes = {c.get("prefeitura") for c in lugares}
    presentes |= {f.get("prefeitura") for f in fichas.values()}
    prefs = [(p, pt) for p, pt in PREFS if p in presentes]
    prefs += [(p, "") for p in sorted(presentes - set(PT_OF))
              if p]
    nomes_prefs = " · ".join(pt or p for p, pt in prefs)

    secoes = []          # (pref, pt, lidas, fila, paradas)
    for pref, pt in prefs:
        do_pref = sorted(
            (f for f in lidas if f.get("prefeitura") == pref),
            key=lambda f: (_rank_day_use(f), f.get("nome") or ""))
        fila_pref = [c for c in na_fila
                     if c.get("prefeitura") == pref
                     and c.get("id") not in estacionados]
        paradas_pref = [c for c in na_fila
                        if c.get("prefeitura") == pref
                        and c.get("id") in estacionados]
        if do_pref or fila_pref or paradas_pref:
            secoes.append((pref, pt, do_pref, fila_pref,
                           paradas_pref))

    secoes.sort(key=lambda s: -len(s[2]))
    nomes_prefs = " · ".join(pt or p for p, pt, *_ in secoes)

    cafes_html, cafes_pulse = "", ""
    if cafes is not None:
        cafes_html, cafes_pulse = _render_cafes(cafes[0], cafes[1])

    # ---- índice de províncias (contagem + âncora) ----
    indice = ['<nav class="indice" id="indice" '
              'aria-label="Províncias">']
    for pref, pt, do_pref, fila_pref, paradas_pref in secoes:
        n_pode = sum(1 for f in do_pref if _rank_day_use(f) == 0)
        extra = f"{len(fila_pref)} na fila" if fila_pref else ""
        if paradas_pref:
            extra = (extra + " · " if extra else "") + \
                f"{len(paradas_pref)} sem leitura"
        indice.append(
            f'<a class="indice-card" href="#prov-{_slug(pt, pref)}">'
            f'<span class="indice-jp">{_esc(pref)}</span>'
            f'<span class="indice-pt">{_esc(pt or pref)}</span>'
            f'<span class="indice-n"><b>{len(do_pref)}</b> '
            f'ficha(s) lida(s)</span>'
            f'<span class="indice-meta">{n_pode} com day-use PODE'
            + (f" · {extra}" if extra else "") + "</span></a>")
    if cafes_html:
        indice.append(
            '<a class="indice-card indice-cafes" href="#cafes">'
            '<span class="indice-jp">ネットカフェ</span>'
            '<span class="indice-pt">Cafés com chuveiro</span>'
            f'<span class="indice-n"><b>{len(cafes[1])}</b> '
            'loja(s) lida(s)</span>'
            '<span class="indice-meta">categoria própria, por '
            'província</span></a>')
    indice.append("</nav>")
    indice_html = "\n".join(indice) if secoes else ""

    corpo = []
    for pref, pt, do_pref, fila_pref, paradas_pref in secoes:
        n_pode = sum(1 for f in do_pref if _rank_day_use(f) == 0)
        meta_pref = (f'{len(do_pref)} lida(s) · {n_pode} com '
                     f'day-use PODE · {len(fila_pref)} na fila '
                     'de leitura')
        if paradas_pref:
            meta_pref += f' · {len(paradas_pref)} sem leitura'
        corpo.append(
            f'<section class="prov" id="prov-{_slug(pt, pref)}">')
        corpo.append(
            '<div class="prov-head">'
            f'<h2>{_esc(pref)} {pt}</h2>'
            f'<div class="prov-meta">{meta_pref}</div>'
            '<a class="voltar" href="#indice">↑ províncias</a>'
            '</div>')
        if do_pref:
            corpo.append('<div class="grade">')
            for f in do_pref:
                corpo.append(_bloco_casa(f, por_id.get(f["id"])))
            corpo.append("</div>")
        if fila_pref:
            corpo.append('<div class="fila-bloco"><div class="meta">'
                         '<b>Na fila de leitura</b> — nome e site '
                         'oficial da lista pública; nenhum veredito '
                         'ainda:</div>')
            for c in fila_pref:
                link = ""
                if _url_ok(c.get("url_oficial")):
                    link = (f' · <a href="{_esc(c["url_oficial"])}" '
                            f'target="_blank" rel="noopener">site '
                            f'oficial</a>')
                corpo.append(
                    f'<div class="line">{_esc(c.get("nome"))} '
                    f'<span class="meta">{_esc(c.get("municipio"))}'
                    f'{link}</span></div>')
            corpo.append("</div>")
        if paradas_pref:
            corpo.append('<div class="fila-bloco"><div class="meta">'
                         '<b>O robô não conseguiu ler o site</b> '
                         '— nosso robô tentou e o site não deixou '
                         '(ou não respondeu); nenhum veredito — '
                         'para maiores informações, acesse o site '
                         'oficial:</div>')
            for c in paradas_pref:
                link = ""
                if _url_ok(c.get("url_oficial")):
                    link = (f' · <a href="{_esc(c["url_oficial"])}" '
                            f'target="_blank" rel="noopener">site '
                            f'oficial</a>')
                corpo.append(
                    f'<div class="line">{_esc(c.get("nome"))} '
                    f'<span class="meta">{_esc(c.get("municipio"))}'
                    f'{link}</span></div>')
            corpo.append("</div>")
        corpo.append("</section>")

    if orfas:
        corpo.append('<section class="prov" id="prov-outras">'
                     '<div class="prov-head"><h2>Outras leituras'
                     '</h2></div><div class="grade">')
        for f in orfas:
            corpo.append(_bloco_casa(f, None))
        corpo.append("</div></section>")

    if cafes_html:
        corpo.append(cafes_html)

    pulse = (f"hoje · <b>{n_lidas} ficha(s) lida(s)</b> · "
             f"<b>de {len(lugares)} casas na fila</b> · "
             f"{_esc(nomes_prefs)} · camada verificada crescendo "
             "casa a casa" + cafes_pulse)
    seal = (
        "Fonte de cada ficha: a página oficial da própria casa, "
        "lida e carimbada pelo Karutaro — cada fato traz fonte, "
        "data e citação. NÃO existe registro oficial único de "
        "onsen: a fila desta página nasce de listas públicas "
        "nomeáveis (turismo oficial das províncias e municípios, "
        "associações de onsen). Onde a página oficial não diz, a "
        "ficha diz NÃO DIZ — a gente não inventa. "
        "<b>Camadas:</b> fato [OFICIAL] veio da página oficial "
        "da casa ou de órgão público; fato [SEGUNDO A FONTE] "
        "veio da fonte pública nomeada na evidência; fato "
        "[AGREGADOR] veio de portal que lista muitas casas — "
        "a leitura oficial, quando chega, confirma ou corrige "
        "as outras camadas. Fonte que proíbe coleta "
        "automatizada nos termos fica fora da leitura."
        + (f" Página atualizada em {montado_em}."
           if montado_em else ""))

    pagina = f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="manifest" href="../pwa/banhos-pt.webmanifest?v={pwa_salas.VERSAO_ICONE}"><meta name="theme-color" content="#17616b"><link rel="apple-touch-icon" href="../icons/salas/banhos-apple-{pwa_salas.VERSAO_ICONE}.png"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Banhos"><script>if('serviceWorker' in navigator)navigator.serviceWorker.register('../sw.js').catch(function(){{}});</script>
<title>AGAINDEX — Banhos: onsen de uso diurno ({nomes_prefs})</title>
<style>{CSS}</style></head><body><div class="wrap">
<nav class="agxnav" aria-label="Navegação Againdex"><a class="agxlogo" href="../casa/">AGAINDEX</a><span class="agxlinks"><a href="../casa/">Casa</a><a href="../casa/#salas">Salas</a><a href="../diretorio/michi-no-eki.html">Estações</a><a href="../diretorio/banhos.html" aria-current="page">Banhos</a><a href="../jvgt/placar.html">Placar</a><a class="agxemp" href="../empresa/" title="Para empresas">Empresas ↗</a></span></nav>

<header class="hero">
<h1>Banhos — onsen de uso diurno</h1>
<p class="lede">O painel dos onsen de excursão （日帰り温泉） de {nomes_prefs}: recebe sem pernoite? quanto custa? tatuagem pode? tem banho privativo? — cada ficha responde com fonte e data, no modelo PODE / NÃO PODE / NÃO DIZ.</p>
<div class="pulse">{pulse}</div>
<div class="legenda-evidencia" style="margin:14px 0;padding:12px 14px;border:1px solid rgba(127,127,127,.35);border-radius:12px;font-size:14px;line-height:1.55"><b>Como ler os selos:</b> <b>OFICIAL</b> — informação na página oficial do estabelecimento ou órgão. <b>SEGUNDO A FONTE</b> — fonte pública nomeada, não a página oficial principal. <b>AGREGADOR</b> — portal que lista muitas casas (turismo, guia, associação de área); não é a página da casa. <b>NÃO DIZ</b> — a fonte foi lida, mas não informa o campo; não é “não pode”. <b>NÃO LIDO</b> — ficha ainda não analisada. <b>FONTE INACESSÍVEL</b> — o robô não conseguiu consultar a fonte. <b>DIVERGÊNCIA</b> — fontes ou registros conflitantes. Revisão recomendada após 90 dias da leitura.</div>
<div class="meta">Estações de estrada: <a href="michi-no-eki.html">Michi-no-eki — o diretório das 1.234 estações →</a></div>
</header>

{indice_html}

<div class="ferramentas">
<input id="busca" type="search" placeholder="Buscar por nome, cidade ou província… (ex.: Nagano, Ueda, kaede, 別所）" aria-label="Buscar casa ou município">
<div class="filtros" role="group" aria-label="Filtros">
<button type="button" class="filtro on" data-filtro="todos">Todas</button>
<button type="button" class="filtro" data-filtro="dayuse">Day-use PODE</button>
<button type="button" class="filtro" data-filtro="tatuagem">Tatuagem pode</button>
<button type="button" class="filtro" data-filtro="privativo">Tem privativo</button>
<button type="button" class="filtro" data-filtro="preco">Preço conhecido</button>
</div>
<div class="meta" id="conta-resultados" aria-live="polite"></div>
</div>

{chr(10).join(corpo)}

<div class="seal">{seal}</div>
<div class="agxfoot"><a href="../casa/">Casa</a><a href="../casa/#salas">Salas</a><a href="../diretorio/michi-no-eki.html">Estações</a><a href="../diretorio/banhos.html">Banhos</a><a href="../jvgt/placar.html">Placar</a><a href="../dados/amostra-50.jsonl">Amostra grátis</a><a href="../empresa/">Para empresas</a><a href="../empresa/terms.html">Termos</a><a href="../empresa/privacy.html">Privacidade</a><a href="../empresa/legal.html">Legal</a></div>
</div>
<script>{JS}</script>
</body></html>
"""
    if lang in ("en", "ja"):
        # moldura nativa sobre o mesmo dado (diretorio/linguas.py)
        import importlib.util as _ilu
        _spec = _ilu.spec_from_file_location(
            "diretorio_linguas", RAIZ / "diretorio" / "linguas.py")
        _ling = _ilu.module_from_spec(_spec)
        _spec.loader.exec_module(_ling)
        pagina = _ling.transformar(pagina, lang, "banhos.html")
    return pagina


JS = """
(function(){
  var busca=document.getElementById('busca');
  var conta=document.getElementById('conta-resultados');
  var botoes=[].slice.call(document.querySelectorAll('.filtro'));
  var fichas=[].slice.call(document.querySelectorAll('.ficha'));
  var secoes=[].slice.call(document.querySelectorAll('.prov'));
  var filtro='todos';
  function casa(f){
    if(filtro==='dayuse'&&f.dataset.dayuse!=='pode')return false;
    if(filtro==='tatuagem'&&f.dataset.tatuagem!=='pode')return false;
    if(filtro==='privativo'&&f.dataset.privativo!=='tem')return false;
    if(filtro==='preco'&&f.dataset.preco!=='sim')return false;
    var q=(busca.value||'').trim().toLowerCase();
    if(q&&(f.dataset.busca||'').indexOf(q)===-1)return false;
    return true;
  }
  function aplicar(){
    var ativo=filtro!=='todos'||(busca.value||'').trim()!=='';
    var visiveis=0;
    fichas.forEach(function(f){
      var ok=casa(f);
      f.style.display=ok?'':'none';
      if(ok)visiveis++;
    });
    secoes.forEach(function(s){
      var alguma=[].some.call(s.querySelectorAll('.ficha'),
        function(f){return f.style.display!=='none';});
      s.style.display=(!ativo||alguma)?'':'none';
      [].forEach.call(s.querySelectorAll('.fila-bloco'),
        function(b){b.style.display=ativo?'none':'';});
    });
    conta.textContent=ativo
      ? visiveis+' ficha(s) no filtro — limpe a busca ou volte '
        +'a "Todas" pra ver o diretório inteiro.'
      : '';
  }
  busca.addEventListener('input',aplicar);
  botoes.forEach(function(b){
    b.addEventListener('click',function(){
      botoes.forEach(function(x){x.classList.remove('on');});
      b.classList.add('on');
      filtro=b.dataset.filtro;
      aplicar();
    });
  });
})();
"""



def main():
    dry = "--dry-run" in sys.argv
    lugares, fichas = carregar()
    cafes = carregar_cafes()
    estado = _load(ESTADO, {}) or {}
    estacionados = set((estado.get("estacionados") or {}).keys())
    paginas = {SAIDA: montar(lugares, fichas, cafes, estacionados),
               RAIZ / "diretorio" / "en" / "banhos.html":
                   montar(lugares, fichas, cafes, estacionados,
                          lang="en"),
               RAIZ / "diretorio" / "ja" / "banhos.html":
                   montar(lugares, fichas, cafes, estacionados,
                          lang="ja")}
    print(f"montagem banhos: {len(fichas)} ficha(s) lida(s), "
          f"{len(lugares)} casa(s) na fila; cafés com chuveiro: "
          f"{len(cafes[1])} lida(s) de {len(cafes[0])} loja(s)")
    if dry:
        print("dry-run: nada gravado")
        return 0
    mudaram = 0
    for destino, pagina in paginas.items():
        atual = (destino.read_text(encoding="utf-8")
                 if destino.exists() else None)
        if atual == pagina:
            continue
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(pagina, encoding="utf-8")
        mudaram += 1
        print(f"gravado: {destino.relative_to(RAIZ)}")
    if not mudaram:
        print("sem mudança: páginas idênticas, nada gravado")
    return 0


CSS = """
 :root{--tinta:#111;--papel:#fff;--cinza:#5a5a5a;--linha:#e3e3e0;--acento:#bb141d;--pode:#0a6b2d;--nao:#b3261e;--cond:#8a5a00}
 *{box-sizing:border-box}
 body{font-family:-apple-system,"Hiragino Sans","Noto Sans JP","Segoe UI",sans-serif;margin:0;color:var(--tinta);background:var(--papel);font-size:15.5px;line-height:1.55;-webkit-font-smoothing:antialiased}
 .wrap{max-width:760px;margin:0 auto;padding:18px 18px 48px}
 .mast{font-weight:900;letter-spacing:3px;font-size:13px}
 h1{font-size:30px;line-height:1.15;margin:18px 0 8px;letter-spacing:-.5px}
 h2{font-size:24px;margin:0;letter-spacing:-.3px}
 .lede{font-size:16.5px;color:#333;margin:0 0 14px;max-width:62ch}
 .pulse{font-size:13.5px;color:#333;border-top:2px solid var(--tinta);border-bottom:1px solid var(--linha);padding:9px 0;margin:14px 0 10px}
 a{color:var(--acento);text-decoration:none}
 a:hover{text-decoration:underline}
 .meta{font-size:13px;color:var(--cinza)}
 .note{font-size:12.5px;color:var(--cinza)}
 /* índice de províncias */
 .indice{display:grid;grid-template-columns:repeat(2,1fr);gap:10px;margin:22px 0 8px}
 .indice-card{display:flex;flex-direction:column;gap:1px;border:1.5px solid var(--tinta);padding:14px 16px;color:var(--tinta);background:#fff}
 .indice-card:hover{text-decoration:none;background:#111;color:#fff}
 .indice-card:hover .indice-meta{color:#ccc}
 .indice-jp{font-size:13px;color:var(--cinza)}
 .indice-card:hover .indice-jp{color:#ccc}
 .indice-pt{font-size:21px;font-weight:800;letter-spacing:-.3px}
 .indice-n{font-size:14px;margin-top:4px}
 .indice-n b{font-size:20px}
 .indice-meta{font-size:12.5px;color:var(--cinza)}
 /* busca e filtros */
 .ferramentas{position:sticky;top:45px;z-index:40;background:#fff;padding:12px 0 10px;border-bottom:1px solid var(--linha);margin-bottom:6px}
 #busca{width:100%;padding:12px 14px;font-size:16px;border:1.5px solid var(--tinta);border-radius:0;background:#fff;color:var(--tinta)}
 .filtros{display:flex;flex-wrap:wrap;gap:7px;margin-top:10px}
 .filtro{line-height:1.3;border:1.5px solid var(--tinta);background:#fff;color:var(--tinta);padding:7px 13px;font-size:13.5px;font-weight:700;cursor:pointer;border-radius:999px;font-family:inherit}
 .filtro.on{background:var(--tinta);color:#fff}
 #conta-resultados{margin-top:8px;min-height:1em}
 /* seções por província */
 .prov{margin-top:40px;scroll-margin-top:130px}
 .prov-head h2{white-space:nowrap}
 .prov-head{display:flex;align-items:baseline;flex-wrap:wrap;gap:6px 14px;border-bottom:3px solid var(--tinta);padding-bottom:8px;margin-bottom:16px}
 .prov-meta{font-size:13.5px;color:var(--cinza)}
 .voltar{margin-left:auto;font-size:13px;font-weight:700;white-space:nowrap}
 .grade{display:grid;grid-template-columns:1fr;gap:14px}
 /* cartão da ficha */
 .ficha{border:1px solid var(--linha);border-top:3px solid var(--tinta);padding:16px 18px 14px;background:#fff}
 .ficha-nome{font-size:19px;margin:0;line-height:1.3}
 .ficha-romaji{font-size:14px;font-weight:700;color:#333;margin-top:2px}
 .ficha-lugar{font-size:13.5px;color:var(--cinza);margin:3px 0 12px}
 .selos{display:flex;flex-wrap:wrap;gap:7px}
 .selo{display:inline-flex;flex-direction:column;border:1.5px solid var(--tinta);padding:5px 10px 6px;min-width:76px}
 .selo-rot{font-size:10.5px;font-weight:700;letter-spacing:.6px;text-transform:uppercase;color:var(--cinza)}
 .selo-val{font-size:14.5px;font-weight:800;line-height:1.25}
 .selo-pode{border-color:var(--pode);background:#eef7f0}
 .selo-pode .selo-val{color:var(--pode)}
 .selo-nao{border-color:var(--nao);background:#fdf0ef}
 .selo-nao .selo-val{color:var(--nao)}
 .selo-cond{border-color:var(--cond);background:#fdf6e3}
 .selo-cond .selo-val{color:var(--cond)}
 .selo-naodiz{border-color:#c9c9c4;background:#fafafa}
 .selo-naodiz .selo-val{color:#8a8a85}
 .ficha-fonte{font-size:12.5px;color:var(--cinza);margin-top:12px;display:flex;align-items:center;gap:8px;flex-wrap:wrap}
 .camada{font-size:10.5px;font-weight:800;letter-spacing:.8px;border:1.5px solid var(--tinta);padding:2px 7px;color:var(--tinta)}
 .camada-sec{border-color:var(--cond);color:var(--cond)}
 .camada-agr{border-color:#6b4fa1;color:#6b4fa1}
 .evid{margin-top:10px;border-top:1px solid var(--linha);padding-top:10px}
 .evid summary{cursor:pointer;font-size:13.5px;font-weight:700;color:var(--acento)}
 .qa{margin:8px 0}
 .qa>div{padding:8px 0;border-bottom:1px solid #f0f0ec}
 .q{font-weight:700}
 .comment{border:2px solid var(--tinta);padding:12px 14px;margin:14px 0 4px;font-size:14px}
 .comment .who{font-weight:800;font-size:11.5px;letter-spacing:1.2px;margin-bottom:4px}
 .fila-bloco{margin-top:18px}
 .prov-sub{font-size:19px;margin:26px 0 4px;scroll-margin-top:130px}
 .line{padding:8px 0;border-bottom:1px solid var(--linha)}
 .seal{border:1px solid #c9c9c4;padding:14px 16px;font-size:13px;color:#444;margin-top:44px;line-height:1.6}
 @media (min-width:900px){
  .wrap{max-width:1120px;padding:26px 32px 64px}
  h1{font-size:40px}
  .indice{grid-template-columns:repeat(3,1fr)}
  .grade{grid-template-columns:1fr 1fr}
 }
 @media (max-width:520px){
  .indice{grid-template-columns:1fr 1fr}
  .indice-pt{font-size:18px}
  .selo{min-width:calc(33.3% - 7px);flex:1}
 }
 html{scroll-behavior:smooth}
 @media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
 /* navegação unificada Againdex (sólida, sem blur) */
 .agxnav{position:sticky;top:0;z-index:50;display:flex;align-items:center;gap:16px;padding:10px 0;margin:6px 0 4px;background:#fff;border-bottom:2px solid var(--tinta)}
 .agxnav .agxlogo{font-weight:900;letter-spacing:2px;font-size:14px;color:var(--tinta);white-space:nowrap}
 .agxnav .agxlinks{display:flex;gap:16px;overflow-x:auto;scrollbar-width:none;font-size:13.5px;font-weight:700;white-space:nowrap;padding:2px 0}
 .agxnav .agxlinks::-webkit-scrollbar{display:none}
 .agxnav a{color:#444}
 .agxnav a:hover{color:var(--acento);text-decoration:none}
 .agxnav a[aria-current="page"]{color:var(--tinta);border-bottom:3px solid var(--acento);padding-bottom:1px}
 .agxnav a.agxemp{color:var(--acento)}

/* menu Againdex v2 — pilulas, estado atual preto, toque 44px (12/12) */
.agxnav{position:sticky;top:0;z-index:50;display:flex;flex-wrap:wrap;align-items:center;
  gap:4px 12px;padding:10px 0 8px;background:#fbfbfa;border-bottom:1px solid rgba(17,17,17,.1);
  font-family:-apple-system,BlinkMacSystemFont,"SF Pro Text","Hiragino Sans","Noto Sans JP","Segoe UI",sans-serif}
.agxnav .linha1{display:flex;align-items:center;justify-content:space-between;gap:10px;width:100%}
.agxnav .agxlogo{display:inline-flex;align-items:center;min-height:44px;font-weight:800;
  letter-spacing:.14em;font-size:14.5px;color:#111;text-decoration:none;white-space:nowrap}
.agxnav .agxlogo::after{content:".";color:#bb141d;letter-spacing:0}
.agxnav .agxlang{display:inline-flex;gap:2px;background:rgba(17,17,17,.06);border-radius:14px;
  padding:3px;margin-left:auto}
.agxnav .agxlang a{display:inline-flex;align-items:center;justify-content:center;min-width:46px;
  min-height:44px;padding:0 11px;font-size:12.5px;white-space:nowrap;font-weight:600;color:#5c5c60;text-decoration:none;border-radius:11px}
.agxnav .agxlang a:hover{color:#111}
.agxnav .agxlang a[aria-current="true"]{background:#111;color:#fff;box-shadow:none}
.agxnav .agxlinks{display:flex;gap:6px;flex:1 1 100%;order:3;overflow-x:auto;scrollbar-width:none;
  padding:4px 0 2px;-webkit-mask-image:linear-gradient(90deg,#000 93%,transparent);
  mask-image:linear-gradient(90deg,#000 93%,transparent)}
.agxnav .agxlinks::-webkit-scrollbar{display:none}
.agxnav .agxlinks a{display:inline-flex;align-items:center;justify-content:center;min-height:44px;
  padding:0 14px;border-radius:14px;background:rgba(17,17,17,.05);color:#111;font-size:13.5px;
  font-weight:600;text-decoration:none;white-space:nowrap;border-bottom:0;transition:background .15s ease}
.agxnav .agxlinks a:hover{background:rgba(17,17,17,.1);color:#111;text-decoration:none}
.agxnav .agxlinks a[aria-current="page"]{background:#111;color:#fff;box-shadow:none;border-bottom:0}
.agxnav .agxlinks a.agxemp,.agxnav a.agxemp{background:transparent;color:#5c5c60;
  box-shadow:inset 0 0 0 1px rgba(17,17,17,.18);font-weight:600}
.agxnav a.agxemp:hover{color:#111;background:rgba(17,17,17,.05)}
@media (prefers-reduced-motion:reduce){.agxnav .agxlinks a{transition:none}}
.agxnav .agxlinks:not(:has(>a:nth-child(7))){overflow-x:visible;-webkit-mask-image:none;mask-image:none}
.agxnav .agxlinks:not(:has(>a:nth-child(7))) a{flex:1 1 auto;padding:0 2px;font-size:12.5px}
@media (min-width:900px){.agxnav .agxlinks a{flex:0 1 auto;padding:0 16px}}


 .agxfoot{margin-top:34px;padding-top:16px;border-top:2px solid var(--tinta);font-size:13px;line-height:2.1;text-align:center}
 .agxfoot a{color:#444;font-weight:700;margin:0 8px;white-space:nowrap}
 .agxfoot a:hover{color:var(--acento)}
"""


if __name__ == "__main__":
    sys.exit(main())
