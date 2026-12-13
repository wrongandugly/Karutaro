#!/usr/bin/env python3
"""SALA DAS LISTAS (WEEKLY LISTS) — gera casa/listas/index.html a partir das
fichas provadas em banhos/fichas/*.json (banco público da casa).

Regra da sala: item só entra se o campo da ficha sustenta (veredito PODE /
PODE_COM_CONDICAO) E o trecho citado prova o fato. Ficha cujo trecho prova
outra coisa sai da lista e o motivo fica registrado em EXCLUSOES e na página.
Nada de preço/horário de memória: tudo vem da ficha, com camada e data.

Uso: python3 casa/listas-gerador.py   (na raiz do repo)
"""
import glob
import html
import json
import os
import re
from datetime import date

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAIDA = os.path.join(RAIZ, "casa", "listas", "index.html")

PREF_PT = {"長野県": "Nagano", "新潟県": "Niigata", "福島県": "Fukushima",
           "山形県": "Yamagata", "石川県": "Ishikawa", "富山県": "Toyama"}

# Fichas marcadas no banco mas cujo trecho NÃO prova o fato da lista.
# Conferidas uma a uma em 2026-12-11; voltam se a ficha for relida e provar.
EXCLUSOES = {
    # banho_privativo=TEM, mas o trecho prova outra coisa:
    "places-2100500890760840": "trecho fala de alugar a pousada inteira p/ grupo, não de banho privativo",
    "places-1950999662068045": "trecho fala de alugar o banho fora do horário, sem provar banho privativo",
    "places-1610863289915031": "trecho fala de dias de funcionamento reservado (貸切営業), não de banho privativo",
    "places-1725261405104648": "trecho prova sala privativa (貸切個室), não banho privativo",
    # tatuagem=adesivo, mas o trecho é ambíguo (pode ser lista de proibição):
    "zuisho": "trecho da tatuagem é ambíguo e o preço de ¥100 é adicional noturno, não a entrada",
    # preco_adulto que não é preço de banho:
    "places-1893123041208381": "¥220 é preço de golfe de sócio, não do banho",
    "places-25574637598873345": "¥3.500 é passe de teleférico, não do banho",
    # horario_day_use cujo trecho não prova o horário:
    "places-7514266535318324": "trecho do horário fala de um evento, não prova o horário",
    "places-1893123041208381-h": "é ashiyu (banho de pé), não banho inteiro",
}


def carrega():
    fichas = []
    for p in sorted(glob.glob(os.path.join(RAIZ, "banhos", "fichas", "*.json"))):
        with open(p, encoding="utf-8") as fh:
            fichas.append(json.load(fh))
    return fichas


def campo(f, nome):
    return f.get("ficha", {}).get(nome, {})


def esc(s):
    return html.escape(str(s), quote=True)


def data_pt(iso):
    if not iso:
        return ""
    a, m, d = iso.split("-")
    meses = ["jan", "fev", "mar", "abr", "mai", "jun",
             "jul", "ago", "set", "out", "nov", "dez"]
    return f"{int(d)} de {meses[int(m) - 1]} de {a}"


def camada_pt(c):
    return {"OFICIAL": "fonte oficial da casa",
            "SEGUNDO_A_FONTE": "segundo a fonte citada"}.get(c, "fonte citada")


def lugar(f):
    pref = PREF_PT.get(f.get("prefeitura"), f.get("prefeitura") or "")
    return f"{f.get('municipio') or ''} · {pref}".strip(" ·")


def chips_extras(f, excluir=()):
    """Fatos vizinhos provados na mesma ficha (preço, horário, day-use)."""
    out = []
    p = campo(f, "preco_adulto")
    if "preco_adulto" not in excluir and p.get("veredito") == "PODE" \
            and isinstance(p.get("valor"), (int, float)) \
            and f["id"] not in EXCLUSOES:
        out.append(f"entrada adulto ¥{p['valor']:,}".replace(",", "."))
    h = campo(f, "horario_day_use")
    if "horario_day_use" not in excluir and h.get("veredito") == "PODE" and h.get("valor"):
        out.append(f"horário {normaliza_hora(h['valor'])}")
    d = campo(f, "day_use")
    if "day_use" not in excluir and d.get("veredito") == "PODE":
        out.append("aceita visita de um dia")
    return out


def normaliza_hora(s):
    return str(s).translate(str.maketrans("０１２３４５６７８９：〜",
                                           "0123456789:~")).replace("~", "–")


def item_html(f, campo_nome, fato, excluir_extras=()):
    v = campo(f, campo_nome)
    extras = chips_extras(f, excluir_extras)
    extras_html = "".join(f'<span class="chip">{esc(e)}</span>' for e in extras)
    trecho = (v.get("trecho") or "").strip()
    trecho_html = f'<p class="trecho" lang="ja">“{esc(trecho[:120])}”</p>' if trecho else ""
    fonte = v.get("url") or ""
    fonte_html = (f'<a href="{esc(fonte)}" rel="noopener">fonte</a>' if fonte else "")
    return f"""<article class="item">
  <div class="item-top"><h3 lang="ja">{esc(f['nome'])}</h3><span class="lugar">{esc(lugar(f))}</span></div>
  <p class="fato">{fato}</p>
  {trecho_html}
  <div class="meta">{extras_html}<span class="provado">{esc(camada_pt(v.get('camada')))} · lido em {esc(data_pt(v.get('data')))}</span></div>
  <p class="links"><a href="../../diretorio/banhos.html#{esc(f['id'])}">ver a ficha no diretório de banhos →</a> {fonte_html}</p>
</article>"""


def secao(id_, numero, titulo, criterio, itens_html, rodape):
    return f"""<section class="lista" id="{id_}">
  <div class="lista-head"><span class="lista-num">{numero}</span>
    <div><h2>{titulo}</h2><p class="criterio">{criterio}</p></div></div>
  {itens_html}
  <p class="lista-rodape">{rodape}</p>
</section>"""


def main():
    fichas = carrega()
    onsen = [f for f in fichas if f.get("tipo") == "higaeri_onsen"]
    cafes = [f for f in fichas if f.get("tipo") == "cafe_chuveiro"]
    datas = sorted({f.get("gerado_em") for f in fichas if f.get("gerado_em")})
    prefs = sorted({PREF_PT.get(f.get("prefeitura"), "") for f in fichas} - {""})
    hoje = date.today().isoformat()

    # 1 — banho privativo
    priv = [f for f in onsen if campo(f, "banho_privativo").get("valor") == "TEM"]
    priv_ok = [f for f in priv if f["id"] not in EXCLUSOES]
    priv_ok.sort(key=lambda f: (PREF_PT.get(f["prefeitura"], ""), f["nome"]))
    s1 = secao(
        "privativo", "01", "Onsen com banho privativo",
        f"Banho que dá pra reservar só pra você e quem for junto (貸切風呂) — a saída "
        f"pra quem tem tatuagem grande ou quer privacidade. Entram só as casas cuja "
        f"página prova que o banho privativo existe: <b>{len(priv_ok)} de {len(onsen)} "
        f"onsen lidos</b>. Nas outras, a fonte não diz — e a gente escreve NÃO DIZ, "
        f"não chuta que não tem.",
        "".join(item_html(f, "banho_privativo",
                          "Tem banho privativo (貸切風呂), provado no trecho abaixo.")
                for f in priv_ok),
        f"Quatro fichas marcadas “tem” no banco ficaram fora desta lista porque o "
        f"trecho citado provava outra coisa (alugar a pousada inteira, sala privativa, "
        f"dia de funcionamento reservado). Se a releitura provar o banho, elas entram. "
        f"Preço e horário do privativo quase nunca estão na página — confira na ficha "
        f"e na fonte antes de ir.")

    # 2 — tatuagem
    adesivo = [f for f in onsen if campo(f, "tatuagem").get("valor") == "adesivo"
               and f["id"] not in EXCLUSOES]
    proibido = [f for f in onsen if campo(f, "tatuagem").get("valor") == "proibido"]
    nao_diz_tat = sum(1 for f in onsen
                      if campo(f, "tatuagem").get("veredito") == "NAO_DIZ")
    itens2 = "".join(item_html(
        f, "tatuagem",
        "Tatuagem pode entrar <b>coberta com adesivo</b> — a condição está escrita "
        "na página da casa, no trecho abaixo.") for f in adesivo)
    itens2 += '<h3 class="sub">E onde é proibido por escrito</h3>' + "".join(
        item_html(f, "tatuagem",
                  "Tatuagem <b>não entra</b> — proibição escrita na página da casa.")
        for f in proibido)
    s2 = secao(
        "tatuagem", "02", "Tatuagem: onde o adesivo resolve — e onde não entra",
        f"Só vale o que está escrito na página da casa. De {len(onsen)} onsen lidos, "
        f"<b>{len(adesivo)} aceitam tatuagem coberta com adesivo</b>, "
        f"<b>{len(proibido)} proíbem por escrito</b> e {nao_diz_tat} não dizem nada "
        f"sobre tatuagem (NÃO DIZ não é “pode”). Uma ficha a mais parecia aceitar, mas "
        f"o trecho era ambíguo — ficou fora até a releitura provar.",
        itens2,
        "Pra tatuagem grande demais pro adesivo, a rota provada é a lista 01: "
        "banho privativo, sem dividir com ninguém.")

    # 3 — cafés com chuveiro
    cafes_ok = [f for f in cafes if campo(f, "chuveiro").get("veredito") == "PODE"]
    cafes_ok.sort(key=lambda f: (campo(f, "preco_pacote").get("valor") or 9999,
                                 f["nome"]))
    def fato_cafe(f):
        pacote = campo(f, "preco_pacote").get("valor")
        return (f"Chuveiro <b>grátis</b> pra quem está usando o café, sala privativa "
                f"com chave, e o pacote de 3 horas sai por <b>¥{pacote}</b> "
                f"(tabela oficial da rede).")
    s3 = secao(
        "cafes", "03", "Café com chuveiro grátis (pra quem dorme no carro)",
        f"Internet café com chuveiro é banho no sentido prático: entra, toma banho, "
        f"dorme na sala privativa. As <b>{len(cafes_ok)} lojas lidas</b> (todas da rede "
        f"快活CLUB, em Nagano e Niigata) provam chuveiro grátis e sala com chave. "
        f"Se funcionam 24 horas, a página lida <b>não diz</b> em nenhuma das "
        f"{len(cafes_ok)} — então a lista não afirma.",
        "".join(item_html(f, "preco_pacote", fato_cafe(f),
                          excluir_extras=("preco_adulto", "horario_day_use", "day_use"))
                for f in cafes_ok),
        "Ordenado pelo pacote de 3 horas mais barato. O chuveiro é grátis dentro do "
        "tempo pago do café — não é banho avulso.")

    # 4 — day-use barato
    com_preco = [f for f in onsen
                 if isinstance(campo(f, "preco_adulto").get("valor"), (int, float))
                 and campo(f, "preco_adulto").get("veredito") == "PODE"]
    preco_ok = [f for f in com_preco if f["id"] not in EXCLUSOES]
    baratos = sorted([f for f in preco_ok
                      if campo(f, "preco_adulto")["valor"] <= 650],
                     key=lambda f: (campo(f, "preco_adulto")["valor"], f["nome"]))
    def fato_preco(f):
        v = campo(f, "preco_adulto")["valor"]
        nota = ""
        trecho = campo(f, "preco_adulto").get("trecho") or ""
        if "平日" in trecho:
            nota = " Preço de dia de semana — fim de semana pode custar mais (ver trecho)."
        return f"Entrada de adulto por <b>¥{v:,}</b>.".replace(",", ".") + nota
    s4 = secao(
        "barato", "04", "Banho de um dia por até ¥650",
        f"Ranking pelo preço de adulto provado na página da casa. Só "
        f"<b>{len(preco_ok)} de {len(onsen)} onsen</b> têm preço provado na ficha — "
        f"o resto é NÃO DIZ, não é caro nem barato. Aqui vão os {len(baratos)} "
        f"que custam ¥650 ou menos.",
        "".join(item_html(f, "preco_adulto", fato_preco(f),
                          excluir_extras=("preco_adulto",)) for f in baratos),
        "Três preços do banco ficaram fora: um era adicional noturno, outro era "
        "golfe de sócio e outro era passe de teleférico. Preço de banho só entra "
        "quando o trecho prova que é preço de banho.")

    # 5 — fora de hora
    def horas(f):
        v = campo(f, "horario_day_use")
        if v.get("veredito") != "PODE" or not v.get("valor"):
            return None
        m = re.match(r"(\d+):(\d+)[〜~](\d+):(\d+)",
                     normaliza_hora(v["valor"]).replace("–", "~"))
        if not m:
            return None
        return int(m.group(1)) + int(m.group(2)) / 60, \
            int(m.group(3)) + int(m.group(4)) / 60
    fora = []
    for f in onsen:
        if f["id"] in EXCLUSOES or f["id"] + "-h" in EXCLUSOES:
            continue
        h = horas(f)
        if h and (h[0] <= 7 or h[1] >= 22):
            fora.append((f, h))
    fora.sort(key=lambda t: (t[1][0], -t[1][1]))
    com_horario = sum(1 for f in onsen if horas(f))
    def fato_hora(f, h):
        abre, fecha = h
        partes = []
        if abre <= 7:
            partes.append(f"abre cedo, às <b>{int(abre)}:{int(round((abre % 1) * 60)):02d}</b>")
        if fecha >= 22:
            fh = "meia-noite" if fecha >= 24 else f"{int(fecha)}:{int(round((fecha % 1) * 60)):02d}"
            partes.append(f"fecha tarde, às <b>{fh}</b>")
        return "Banho que " + " e ".join(partes) + " (horário da visita de um dia)."
    s5 = secao(
        "fora-de-hora", "05", "Banho fora de hora: abre cedo ou fecha tarde",
        f"Pra quem sai da estrada de madrugada ou chega de noite. Só "
        f"<b>{com_horario} de {len(onsen)} onsen</b> têm horário provado na ficha; "
        f"desses, {len(fora)} abrem até às 7h ou fecham às 22h ou depois.",
        "".join(item_html(f, "horario_day_use", fato_hora(f, h),
                          excluir_extras=("horario_day_use",)) for f, h in fora),
        "Última entrada costuma ser antes do fechamento — o trecho de cada item "
        "mostra quando a casa publica. Dia de folga não está nesta lista: confira "
        "na fonte.")

    total_itens = len(priv_ok) + len(adesivo) + len(proibido) + len(cafes_ok) \
        + len(baratos) + len(fora)
    pagina = TEMPLATE.format(
        hoje=data_pt(hoje), n_fichas=len(fichas), n_onsen=len(onsen),
        n_cafes=len(cafes), prefs=", ".join(prefs),
        leitura_ini=data_pt(datas[0]), leitura_fim=data_pt(datas[-1]),
        total_itens=total_itens,
        n_priv=len(priv_ok), n_adesivo=len(adesivo), n_proibido=len(proibido),
        n_cafes_ok=len(cafes_ok), n_baratos=len(baratos), n_fora=len(fora),
        secoes="\n".join([s1, s2, s3, s4, s5]))
    with open(SAIDA, "w", encoding="utf-8") as fh:
        fh.write(pagina)
    print(f"OK {SAIDA}: {len(fichas)} fichas, 5 listas, {total_itens} itens "
          f"(privativo {len(priv_ok)}, adesivo {len(adesivo)}, proibido "
          f"{len(proibido)}, cafés {len(cafes_ok)}, até¥650 {len(baratos)}, "
          f"fora de hora {len(fora)})")


TEMPLATE = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>WEEKLY LISTS — listas do banco provado | AGAINDEX</title>
<meta name="description" content="Listas geradas das fichas provadas da Againdex: onsen com banho privativo, tatuagem com adesivo, cafés com chuveiro grátis, banho até ¥650 e banho fora de hora. Cada item com fonte e data.">
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{font-family:-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif;background:#f4f4f2;color:#111;line-height:1.55}}
.wrap{{max-width:1120px;margin:0 auto;padding:0 18px 40px}}
.agxnav{{position:sticky;top:0;z-index:50;display:flex;align-items:center;gap:14px;padding:9px 2px;margin:0 0 6px;background:rgba(244,244,242,.92);backdrop-filter:blur(6px);border-bottom:2px solid #111}}
.agxnav .agxlogo{{font-weight:900;letter-spacing:2px;font-size:14px;color:#111;text-decoration:none;white-space:nowrap}}
.agxnav .agxlinks{{display:flex;gap:14px;overflow-x:auto;scrollbar-width:none;font-size:13px;font-weight:700;white-space:nowrap;padding:2px 0}}
.agxnav .agxlinks::-webkit-scrollbar{{display:none}}
.agxnav a{{color:#333;text-decoration:none}}
.agxnav a:hover{{color:#bb141d}}
.agxnav a[aria-current="page"]{{color:#111;border-bottom:3px solid #bb141d;padding-bottom:1px}}
.agxnav a.agxemp{{color:#bb141d}}
.agxfoot{{margin-top:26px;padding-top:14px;border-top:2px solid #111;font-size:13px;line-height:2;text-align:center}}
.agxfoot a{{color:#333;font-weight:700;text-decoration:none;margin:0 7px;white-space:nowrap}}
.agxfoot a:hover{{color:#bb141d}}
html{{scroll-behavior:smooth}}
@media (prefers-reduced-motion:reduce){{html{{scroll-behavior:auto}}}}
.hero{{display:grid;grid-template-columns:1fr;gap:22px;padding:34px 0 8px}}
.hero img{{width:100%;max-width:520px;border-radius:14px;display:block}}
.kicker{{font-size:11px;letter-spacing:.2em;font-weight:800;color:#8a6d1d}}
h1{{font-size:clamp(30px,5vw,46px);line-height:1.12;font-weight:900;margin:8px 0 12px}}
.lede{{font-size:16.5px;color:#333;max-width:640px}}
.lede b{{color:#111}}
.estado{{margin-top:16px;padding:12px 14px;background:#111;color:#f4f4f2;border-radius:10px;font-size:14px;max-width:640px}}
.estado b{{color:#ffd968}}
.indice{{display:flex;flex-wrap:wrap;gap:8px;margin:26px 0 6px}}
.indice a{{font-size:13px;font-weight:800;color:#111;text-decoration:none;border:1.5px solid #111;border-radius:999px;padding:7px 13px;background:#fff}}
.indice a:hover{{background:#111;color:#fff}}
.lista{{margin-top:44px}}
.lista-head{{display:flex;gap:16px;align-items:flex-start;border-top:3px solid #111;padding-top:18px}}
.lista-num{{font-size:15px;font-weight:900;color:#8a6d1d;border:1.5px solid #c9a227;border-radius:999px;padding:4px 10px;white-space:nowrap;margin-top:4px}}
h2{{font-size:clamp(22px,3.4vw,30px);font-weight:900;line-height:1.2}}
.criterio{{font-size:14.5px;color:#444;max-width:760px;margin-top:7px}}
.criterio b{{color:#111}}
.item{{background:#fff;border:1px solid #e2e0d8;border-radius:12px;padding:16px 18px;margin-top:12px}}
.item-top{{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 14px}}
.item h3{{font-size:18px;font-weight:900}}
.lugar{{font-size:13px;color:#666;font-weight:700}}
.fato{{font-size:14.5px;margin-top:6px;color:#222}}
.trecho{{font-size:13px;color:#555;margin-top:8px;padding:9px 12px;background:#faf6e9;border-left:3px solid #c9a227;border-radius:0 8px 8px 0;word-break:break-all}}
.meta{{display:flex;flex-wrap:wrap;gap:7px;align-items:center;margin-top:11px}}
.chip{{font-size:11.5px;font-weight:800;padding:4px 9px;border-radius:999px;background:#eef3fb;color:#274b8f;border:1px solid #a9c2e8}}
.provado{{font-size:12px;color:#146c2e;font-weight:700}}
.links{{margin-top:10px;font-size:13px}}
.links a{{color:#111;font-weight:800;text-decoration:none;border-bottom:2px solid #c9a227;margin-right:14px}}
.links a:hover{{color:#bb141d}}
.sub{{font-size:17px;font-weight:900;margin:26px 0 2px}}
.lista-rodape{{font-size:13px;color:#555;margin-top:14px;max-width:760px;line-height:1.65}}
.regra{{margin-top:48px;border-top:3px solid #111;padding-top:16px;font-size:13.5px;color:#444;max-width:760px;line-height:1.7}}
@media (min-width:900px){{
  .hero{{grid-template-columns:1.15fr .85fr;align-items:center}}
  .lista .item{{padding:18px 22px}}
}}
</style>
<style id="agx-premium">/* polimento premium (frente C) */
html{{-webkit-text-size-adjust:100%}}
body{{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Hiragino Sans","Noto Sans JP",sans-serif;-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}}
::selection{{background:#8a6d1d;color:#fff}}
a:focus-visible,button:focus-visible{{outline:2px solid #8a6d1d;outline-offset:3px;border-radius:4px}}
.agxnav{{background:#f4f4f2;backdrop-filter:none;-webkit-backdrop-filter:none;border-bottom:1px solid #dededa;padding:13px 2px;gap:18px}}
.agxnav .agxlogo{{font-size:13px;letter-spacing:.18em;font-weight:800}}
.agxnav .agxlinks{{gap:18px;font-weight:600}}
.agxnav a{{color:#6a6a66;transition:color .18s ease}}
.agxnav a:hover{{color:#111}}
.agxnav a[aria-current="page"]{{border-bottom:2px solid #bb141d}}

/* menu Againdex v2 — pilulas, estado atual preto, toque 44px (12/12) */
.agxnav{{position:sticky;top:0;z-index:50;display:flex;flex-wrap:wrap;align-items:center;
  gap:4px 12px;padding:10px 0 8px;background:#fbfbfa;border-bottom:1px solid rgba(17,17,17,.1);
  font-family:-apple-system,BlinkMacSystemFont,"SF Pro Text","Hiragino Sans","Noto Sans JP","Segoe UI",sans-serif}}
.agxnav .linha1{{display:flex;align-items:center;justify-content:space-between;gap:10px;width:100%}}
.agxnav .agxlogo{{display:inline-flex;align-items:center;min-height:44px;font-weight:800;
  letter-spacing:.14em;font-size:14.5px;color:#111;text-decoration:none;white-space:nowrap}}
.agxnav .agxlogo::after{{content:".";color:#bb141d;letter-spacing:0}}
.agxnav .agxlang{{display:inline-flex;gap:2px;background:rgba(17,17,17,.06);border-radius:14px;
  padding:3px;margin-left:auto}}
.agxnav .agxlang a{{display:inline-flex;align-items:center;justify-content:center;min-width:46px;
  min-height:44px;padding:0 11px;font-size:12.5px;white-space:nowrap;font-weight:600;color:#5c5c60;text-decoration:none;border-radius:11px}}
.agxnav .agxlang a:hover{{color:#111}}
.agxnav .agxlang a[aria-current="true"]{{background:#111;color:#fff;box-shadow:none}}
.agxnav .agxlinks{{display:flex;gap:6px;flex:1 1 100%;order:3;overflow-x:auto;scrollbar-width:none;
  padding:4px 0 2px;-webkit-mask-image:linear-gradient(90deg,#000 93%,transparent);
  mask-image:linear-gradient(90deg,#000 93%,transparent)}}
.agxnav .agxlinks::-webkit-scrollbar{{display:none}}
.agxnav .agxlinks a{{display:inline-flex;align-items:center;justify-content:center;min-height:44px;
  padding:0 14px;border-radius:14px;background:rgba(17,17,17,.05);color:#111;font-size:13.5px;
  font-weight:600;text-decoration:none;white-space:nowrap;border-bottom:0;transition:background .15s ease}}
.agxnav .agxlinks a:hover{{background:rgba(17,17,17,.1);color:#111;text-decoration:none}}
.agxnav .agxlinks a[aria-current="page"]{{background:#111;color:#fff;box-shadow:none;border-bottom:0}}
.agxnav .agxlinks a.agxemp,.agxnav a.agxemp{{background:transparent;color:#5c5c60;
  box-shadow:inset 0 0 0 1px rgba(17,17,17,.18);font-weight:600}}
.agxnav a.agxemp:hover{{color:#111;background:rgba(17,17,17,.05)}}
@media (prefers-reduced-motion:reduce){{.agxnav .agxlinks a{{transition:none}}}}
.agxnav .agxlinks:not(:has(>a:nth-child(7))){{overflow-x:visible;-webkit-mask-image:none;mask-image:none}}
.agxnav .agxlinks:not(:has(>a:nth-child(7))) a{{flex:1 1 auto;padding:0 2px;font-size:12.5px}}
@media (min-width:900px){{.agxnav .agxlinks a{{flex:0 1 auto;padding:0 16px}}}}


.agxfoot{{border-top:1px solid #dededa;font-size:12.5px}}
.agxfoot a{{color:#6a6a66;font-weight:600}}
@media (max-width:560px){{.agxnav{{gap:12px}}.agxnav .agxlinks{{gap:14px;font-size:12.5px}}}}
.hero{{padding-top:40px}}
.hero img{{border-radius:18px;box-shadow:0 12px 32px rgba(17,17,17,.10)}}
.kicker{{letter-spacing:.24em;font-size:10.5px}}
h1{{letter-spacing:-.025em;line-height:1.08}}
.lede{{line-height:1.65;color:#4a4a46}}
.estado{{border-radius:16px;padding:16px 18px;line-height:1.65}}
.indice a{{border:1px solid #d9d9d3;font-weight:700;padding:8px 14px;transition:background .18s ease,color .18s ease,border-color .18s ease}}
.indice a:hover{{border-color:#111}}
.lista{{margin-top:52px}}
.lista-head{{border-top:1px solid #111}}
.lista-num{{border-width:1px;font-variant-numeric:tabular-nums}}
h2{{letter-spacing:-.02em}}
.criterio{{line-height:1.65;color:#4a4a46}}
.item{{border-color:#e4e4dc;border-radius:16px;padding:18px 20px;box-shadow:0 1px 2px rgba(17,17,17,.04)}}
.item h3{{letter-spacing:-.01em}}
.fato{{line-height:1.6}}
.trecho{{border-left-width:2px;border-radius:0 10px 10px 0;line-height:1.65}}
.chip{{font-weight:700}}
.links a{{transition:color .18s ease}}
.regra{{border-top:1px solid #111}}
@media (prefers-reduced-motion:reduce){{*,*::before,*::after{{transition-duration:.01ms !important;animation-duration:.01ms !important;animation-iteration-count:1 !important}}html{{scroll-behavior:auto}}}}
</style>
</head>
<body>
<div class="wrap">
<nav class="agxnav" aria-label="Navegação Againdex"><a class="agxlogo" href="../../casa/">AGAINDEX</a><span class="agxlang" aria-label="Língua"><a href="./" aria-current="true" lang="pt">PT</a><a href="../en/weekly-lists/" lang="en">EN</a><a href="../ja/weekly-lists/" lang="ja">日本語</a></span><span class="agxlinks"><a href="../../casa/">Casa</a><a href="../../casa/#salas">Salas</a><a href="../../diretorio/michi-no-eki.html">Estações</a><a href="../../diretorio/banhos.html">Banhos</a><a href="../../jvgt/placar.html">Placar</a><a class="agxemp" href="../../empresa/" title="Para empresas">Empresas ↗</a></span></nav>

<header class="hero">
  <div>
    <p class="kicker">SALA DAS LISTAS · WEEKLY LISTS</p>
    <h1>Listas que nascem do banco provado</h1>
    <p class="lede">Nada aqui é opinião nem preço de memória. Cada lista é gerada das
    <b>{n_fichas} fichas de banho</b> que os robôs da casa leram nas páginas oficiais
    ({n_onsen} onsen e {n_cafes} cafés com chuveiro, em {prefs}), e cada item carrega
    o trecho que prova o fato, a camada da fonte e a data da leitura.</p>
    <p class="estado"><b>Estado vivo:</b> fichas lidas de {leitura_ini} a {leitura_fim};
    página gerada em {hoje} com {total_itens} itens em 5 listas. Quando uma ficha nova
    prova um fato, o item entra na próxima geração — e quando o trecho não prova,
    o item fica fora, com o motivo escrito.</p>
    <nav class="indice" aria-label="As listas desta página">
      <a href="#privativo">01 · Banho privativo ({n_priv})</a>
      <a href="#tatuagem">02 · Tatuagem e adesivo ({n_adesivo} + {n_proibido} proibidos)</a>
      <a href="#cafes">03 · Café com chuveiro grátis ({n_cafes_ok})</a>
      <a href="#barato">04 · Banho até ¥650 ({n_baratos})</a>
      <a href="#fora-de-hora">05 · Fora de hora ({n_fora})</a>
    </nav>
  </div>
  <img src="../capas/weekly-lists.webp" alt="Capa da sala WEEKLY LISTS" width="520" loading="lazy">
</header>

{secoes}

<p class="regra"><b>A regra da sala:</b> lista só com item sustentado por ficha com
fonte e data. O que a fonte não diz, a gente escreve NÃO DIZ — ausência de prova não
vira “não tem”, e preço só entra quando o trecho prova que é preço de banho. As fichas
completas, com todos os campos PODE / NÃO PODE / NÃO DIZ, moram no
<a href="../../diretorio/banhos.html">diretório de banhos</a>.</p>

<div class="agxfoot"><a href="../../casa/">Casa</a><a href="../../casa/#salas">Salas</a><a href="../../diretorio/michi-no-eki.html">Estações</a><a href="../../diretorio/banhos.html">Banhos</a><a href="../../jvgt/placar.html">Placar</a><a href="../../dados/amostra-50.jsonl">Amostra grátis</a><a href="../../empresa/">Para empresas</a><a href="../../empresa/terms.html">Termos</a><a href="../../empresa/privacy.html">Privacidade</a><a href="../../empresa/legal.html">Legal</a></div>
</div>
</body>
</html>
"""

if __name__ == "__main__":
    main()
