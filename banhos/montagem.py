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

Visual: o mesmo da página das estações (montagem.py da raiz)
— masthead AGAINDEX, .wrap de 680px, .pulse com o contador
honesto (lidas de quantas na fila), .qa com perguntas em
negrito, caixa .comment "KARUTARO, O CAÇADOR" e .seal de
fonte no fim de cada ficha.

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


def _secundaria(fato):
    return bool(fato) and fato.get("camada") == "SEGUNDO_A_FONTE"


def _quem(fato):
    """Quem declarou o fato, em linguagem da página: a página
    oficial da casa, ou a fonte pública nomeada (camada
    SEGUNDO A FONTE — nunca disfarçada de oficial)."""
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
    if not fato or fato.get("veredito") in (None, "NAO_DIZ"):
        return ""
    sec = _secundaria(fato)
    rotulo = "SEGUNDO A FONTE" if sec else "OFICIAL"
    partes = [f"[{rotulo}]"]
    if fato.get("fonte"):
        partes.append(_esc(fato["fonte"]))
    if _url_ok(fato.get("url")):
        link_txt = "página da fonte" if sec else "página oficial"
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


def _resp_preco(fato, consultou=False):
    fato = fato or {}
    valor = fato.get("valor")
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
        return r
    if consultou:
        return ("<b>NÃO DIZ</b> — o preço do adulto não ficou "
                "conclusivo em nenhuma das camadas lidas.")
    return ("<b>NÃO DIZ</b> — a página oficial foi lida, mas o "
            "preço do adulto não ficou conclusivo nela.")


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


def _bloco_casa(ficha, lugar):
    """O bloco completo de uma casa LIDA: título, .qa com os
    cinco campos e a caixa do Karutaro."""
    f = ficha["ficha"]
    nome = ficha.get("nome") or (lugar or {}).get("nome") or ficha["id"]
    pref = ficha.get("prefeitura") or (lugar or {}).get("prefeitura") or ""
    muni = ficha.get("municipio") or (lugar or {}).get("municipio") or ""
    url_of = (lugar or {}).get("url_oficial") or (
        (ficha.get("fontes") or [None])[0])
    maps = ("https://www.google.com/maps/search/?api=1&query="
            + _quote(f"{nome} {pref}{muni}"))
    h = [f'<h2 id="{_esc(ficha["id"])}">{_esc(nome)}</h2>']
    h.append(f'<div class="meta">日帰り温泉 · {_esc(pref)} '
             f'{_esc(PT_OF.get(pref, ""))} · {_esc(muni)}</div>')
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
    lido = _fmt_data(ficha.get("gerado_em"))
    txt = (f"Ficha lida na página oficial em {lido}: day-use, "
           "horário, preço, tatuagem e banho privativo conferidos "
           "na fonte, com as citações guardadas. O que a página "
           "não diz, continua NÃO DIZ.")
    secs = [f_.get("nome") for f_ in ficha.get("fontes_secundarias")
            or []]
    campos_sec = [c for c in CAMPOS
                  if _secundaria(f.get(c))]
    if campos_sec:
        txt += (" <b>Camada rotulada:</b> os campos marcados "
                "[SEGUNDO A FONTE] vieram da fonte pública "
                + ", ".join(_esc(s) for s in secs if s)
                + " — a página oficial da casa não os declara; "
                "quando a leitura oficial os alcançar, ela "
                "confirma ou corrige.")
    if ficha.get("duvidas"):
        txt += (" <b>Há divergência registrada nesta ficha</b> — "
                "os campos afetados ficam NÃO DIZ até a decisão "
                "do Jarbas.")
    h.append(f'<div class="comment"><div class="who">KARUTARO, '
             f'O CAÇADOR</div>{txt}</div>')
    return "\n".join(h)


def montar(lugares, fichas, cafes=None, estacionados=None):
    """Função pura: (fila, fichas) → HTML da página.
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

    corpo = []
    for pref, pt in prefs:
        do_pref = [f for f in lidas if f.get("prefeitura") == pref]
        fila_pref = [c for c in na_fila
                     if c.get("prefeitura") == pref
                     and c.get("id") not in estacionados]
        paradas_pref = [c for c in na_fila
                        if c.get("prefeitura") == pref
                        and c.get("id") in estacionados]
        if not do_pref and not fila_pref and not paradas_pref:
            continue
        corpo.append(f"<h2>{_esc(pref)} {pt}</h2>")
        meta_pref = (f'{len(do_pref)} lida(s) · '
                     f'{len(fila_pref)} na fila de leitura')
        if paradas_pref:
            meta_pref += f' · {len(paradas_pref)} sem leitura'
        corpo.append(f'<div class="meta">{meta_pref}</div>')
        for f in do_pref:
            corpo.append(_bloco_casa(f, por_id.get(f["id"])))
        if fila_pref:
            corpo.append('<div class="meta" style="margin-top:10px">'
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
        if paradas_pref:
            corpo.append('<div class="meta" style="margin-top:10px">'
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
    cafes_html, cafes_pulse = "", ""
    if cafes is not None:
        cafes_html, cafes_pulse = _render_cafes(cafes[0], cafes[1])

    if orfas:
        corpo.append("<h2>Outras leituras</h2>")
        for f in orfas:
            corpo.append(_bloco_casa(f, None))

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
        "associações de onsen), registradas casa a casa em "
        "banhos/fila.json. Onde a página oficial não diz, a "
        "ficha diz NÃO DIZ — a gente não inventa. "
        "<b>Camadas:</b> fato [OFICIAL] veio da página oficial "
        "da casa; fato [SEGUNDO A FONTE] veio da fonte pública "
        "nomeada na evidência (a oficial não declara aquele "
        "campo) — a leitura oficial, quando chega, confirma ou "
        "corrige a camada secundária. Fonte que proíbe coleta "
        "automatizada nos termos fica fora da leitura (registro "
        "em banhos/fontes_secundarias.json)."
        + (f" Página montada automaticamente pelo Karutaro a "
           f"partir do próprio banco de leituras, em {montado_em}."
           if montado_em else ""))

    return f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AGAINDEX — Banhos: onsen de uso diurno ({nomes_prefs})</title>
<style>{CSS}</style></head><body><div class="wrap">
<div class="mast">AGAINDEX</div>
<nav class="agxnav" aria-label="Navegação Againdex"><a class="agxlogo" href="../casa/">AGAINDEX</a><span class="agxlinks"><a href="../casa/">Casa</a><a href="../casa/#salas">Salas</a><a href="../diretorio/michi-no-eki.html">Estações</a><a href="../diretorio/banhos.html" aria-current="page">Banhos</a><a href="../jvgt/placar.html">Placar</a><a class="agxemp" href="../empresa/">Para empresas →</a></span></nav>

<h1>Banhos — onsen de uso diurno</h1>
<div class="meta">O painel dos onsen de excursão （日帰り温泉） de {nomes_prefs}: recebe sem pernoite? quanto custa? tatuagem pode? tem banho privativo? — cada ficha responde com fonte e data, no modelo PODE / NÃO PODE / NÃO DIZ.</div>
<div class="pulse">{pulse}</div>
<div class="meta" style="margin:10px 0">Estações de estrada: <a href="michi-no-eki.html">Michi-no-eki — o diretório das 1.234 estações →</a></div>

{chr(10).join(corpo)}

<div class="seal">{seal}</div>
<div class="agxfoot"><a href="../casa/">Casa</a><a href="../casa/#salas">Salas</a><a href="../diretorio/michi-no-eki.html">Estações</a><a href="../diretorio/banhos.html">Banhos</a><a href="../jvgt/placar.html">Placar</a><a href="../dados/amostra-50.jsonl">Amostra grátis</a><a href="../empresa/">Para empresas</a><a href="../empresa/terms.html">Termos</a><a href="../empresa/privacy.html">Privacidade</a><a href="../empresa/legal.html">Legal</a></div>
</div>
</body></html>
"""


def main():
    dry = "--dry-run" in sys.argv
    lugares, fichas = carregar()
    cafes = carregar_cafes()
    estado = _load(ESTADO, {}) or {}
    estacionados = set((estado.get("estacionados") or {}).keys())
    pagina = montar(lugares, fichas, cafes, estacionados)
    print(f"montagem banhos: {len(fichas)} ficha(s) lida(s), "
          f"{len(lugares)} casa(s) na fila; cafés com chuveiro: "
          f"{len(cafes[1])} lida(s) de {len(cafes[0])} loja(s)")
    if dry:
        print("dry-run: nada gravado")
        return 0
    atual = SAIDA.read_text(encoding="utf-8") if SAIDA.exists() else None
    if atual == pagina:
        print("sem mudança: página idêntica, nada gravado")
        return 0
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text(pagina, encoding="utf-8")
    print(f"gravado: {SAIDA.relative_to(RAIZ)}")
    return 0


CSS = """
 body{font-family:Arial,Helvetica,sans-serif;margin:0;color:#000;background:#fff;font-size:15px;line-height:1.45}
 .wrap{max-width:680px;margin:0 auto;padding:14px 16px 40px}
 .mast{font-weight:bold;letter-spacing:2px;font-size:13px;border-bottom:3px solid #000;padding-bottom:6px}
 h1{font-size:22px;margin:12px 0 2px} h2{font-size:16px;margin:18px 0 4px}
 .pulse{color:#333;font-size:13px;border:1px dashed #999;padding:6px 8px;margin:10px 0}
 a{color:#00e;text-decoration:underline;cursor:pointer}
 .cols{columns:2;column-gap:28px}.cols div{break-inside:avoid;padding:2px 0}
 .line{padding:7px 0;border-bottom:1px solid #ddd}
 .meta{font-size:13px;color:#333}
 .tag{display:inline-block;background:#000;color:#fff;font-size:11px;padding:1px 6px;margin-right:4px}
 .qa{margin:10px 0}.qa div{padding:6px 0;border-bottom:1px solid #eee}
 .q{font-weight:bold}
 .comment{border:2px solid #000;padding:10px 12px;margin:16px 0}
 .comment .who{font-weight:bold;font-size:12px;letter-spacing:1px}
 .seal{border:1px solid #999;padding:8px 10px;font-size:12.5px;color:#333;margin-top:14px}
 .back{font-size:13px}.note{font-size:12.5px;color:#555}
 .big{font-size:17px;font-weight:bold}
 @media (min-width:900px){
  .wrap{max-width:1080px;padding:22px 28px 56px}
  h1{font-size:28px} h2{font-size:19px;margin-top:26px}
  .cols{columns:3}
  body{font-size:15.5px}
 }

/* navegacao unificada Againdex */
.agxnav{position:sticky;top:0;z-index:50;display:flex;align-items:center;gap:14px;padding:9px 2px;margin:0 0 6px;background:rgba(244,244,242,.92);backdrop-filter:blur(6px);border-bottom:2px solid #111;font-family:-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif}
.agxnav .agxlogo{font-weight:900;letter-spacing:2px;font-size:14px;color:#111;text-decoration:none;white-space:nowrap}
.agxnav .agxlinks{display:flex;gap:14px;overflow-x:auto;scrollbar-width:none;font-size:13px;font-weight:700;white-space:nowrap;padding:2px 0}
.agxnav .agxlinks::-webkit-scrollbar{display:none}
.agxnav a{color:#333;text-decoration:none}
.agxnav a:hover{color:#bb141d}
.agxnav a[aria-current="page"]{color:#111;border-bottom:3px solid #bb141d;padding-bottom:1px}
.agxnav a.agxemp{color:#bb141d}
.agxfoot{margin-top:26px;padding-top:14px;border-top:2px solid #111;font-size:13px;line-height:2;text-align:center;font-family:-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif}
.agxfoot a{color:#333;font-weight:700;text-decoration:none;margin:0 7px;white-space:nowrap}
.agxfoot a:hover{color:#bb141d}
html{scroll-behavior:smooth}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
"""


if __name__ == "__main__":
    sys.exit(main())
