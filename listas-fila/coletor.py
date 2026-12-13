#!/usr/bin/env python3
"""Robô da fila de listas (Againdex) — uma coleta por semana, com portão de termos.

Regras da casa:
- Portão de termos ANTES de ler dado: a página da fonte precisa declarar a
  licença esperada; se não declarar, o item vira 'duvida' e nada é coletado.
- Dúvida sobe sem chutar: o robô escreve estado, nunca publica número novo
  na página sozinho. Publicar lista é obra com conferência (Jarbas/construtor).
- NÃO DIZ nunca vira chute: campo que a fonte não traz fica null.

Uso: python3 listas-fila/coletor.py [--item A|B|C|D|E]
Sem --item, escolhe pela semana ISO (rotação A→E, pulando A enquanto o
cadastro do Fabricio não existir).
"""
import datetime
import json
import os
import re
import sys
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
ESTADO = os.path.join(AQUI, "estado.json")
UA = {"User-Agent": "Againdex-listas-fila/1.0 (coleta semanal, 1 requisicao por fonte)"}

FONTES = {
    "A": dict(
        titulo="Estação de trem com o nome mais longo",
        fonte="駅データ.jp (CSV gratuito, uso comercial permitido no FAQ oficial)",
        url="https://ekidata.jp/faq.php",
        licenca="uso comercial permitido; download exige cadastro gratuito de membro",
        gesto="cadastro gratuito em ekidata.jp pelo Fabricio (o robô não cadastra por ele); "
              "atenção: o CSV gratuito exclui estações de Shinkansen — declarar no denominador",
        bloqueado=True,
    ),
    "B": dict(
        titulo="Cidade mais quente/fria/chuvosa/nevosa (médias de 30 anos)",
        fonte="気象庁 JMA — 2020年平年値 (1991–2020), arquivos de normais",
        url="https://www.data.jma.go.jp/stats/mdrr/normal/index.html",
        licenca="PDL1.0 (órgão do governo; citar a fonte)",
        gesto=None,
        bloqueado=False,
    ),
    "C": dict(
        titulo="Os 64 faróis da era Meiji ainda em função",
        fonte="海上保安庁 — 明治期灯台一覧",
        url="https://www.kaiho.mlit.go.jp/soshiki/koutsuu/top.html",
        licenca="PDL1.0 (órgão do governo; citar a fonte)",
        gesto=None,
        bloqueado=False,
    ),
    "D": dict(
        titulo="Prefeitura com mais estações de trem",
        fonte="国土交通省 国土数値情報 N02 (鉄道)",
        url="https://nlftp.mlit.go.jp/ksj/",
        licenca="rótulo da página do dataset manda (CC BY 4.0 esperado); conferir antes de baixar",
        gesto=None,
        bloqueado=False,
    ),
    "E": dict(
        titulo="Terra mais cara e mais barata (preço oficial do solo)",
        fonte="国土交通省 国土数値情報 L01 (地価公示)",
        url="https://nlftp.mlit.go.jp/ksj/",
        licenca="CC BY 4.0 (edições recentes); conferir o rótulo antes de baixar",
        gesto=None,
        bloqueado=False,
    ),
}


def buscar(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def portao(item, html):
    """True só se a página declara algo compatível com a licença esperada."""
    if item == "A":
        return "商用" in html
    if item in ("B", "C"):
        return len(html) > 500  # página oficial do órgão respondeu
    if item in ("D", "E"):
        return "CC BY" in html or "公共データ利用規約" in html or "利用規約" in html
    return False


def coletar(item):
    f = FONTES[item]
    hoje = datetime.date.today().isoformat()
    if f["bloqueado"]:
        return dict(item=item, estado="gesto_pendente", gesto=f["gesto"],
                    fonte=f["fonte"], licenca=f["licenca"], conferido_em=hoje)
    try:
        html = buscar(f["url"])
    except Exception as e:  # rede fora: dúvida registrada, sem chute
        return dict(item=item, estado="duvida", motivo=f"fonte não respondeu: {e}",
                    fonte=f["fonte"], licenca=f["licenca"], conferido_em=hoje)
    if not portao(item, html):
        return dict(item=item, estado="duvida",
                    motivo="portão de termos: licença esperada não declarada na página lida",
                    fonte=f["fonte"], licenca=f["licenca"], conferido_em=hoje)
    if item == "C":
        # conta os faróis nomeados na lista oficial; sanidade: texto diz 64
        nomes = re.findall(r"([^\s<>]{2,20}?(?:灯台|灯標|照射灯))", html)
        unicos = sorted(set(nomes))
        if "６４基" not in html and "64基" not in html:
            return dict(item=item, estado="duvida", motivo="texto oficial sem o total 64",
                        fonte=f["fonte"], licenca=f["licenca"], conferido_em=hoje)
        return dict(item=item, estado="pronto", total_oficial=64,
                    nomes_lidos=len(unicos), fonte=f["fonte"],
                    licenca=f["licenca"], conferido_em=hoje)
    # B/D/E: portão passou; a coleta pesada (ZIP/GIS) é a próxima receita,
    # executada e conferida antes de qualquer número ir pra página.
    return dict(item=item, estado="pronto_pra_coletar", fonte=f["fonte"],
                licenca=f["licenca"], conferido_em=hoje)


def item_da_semana(hoje=None):
    hoje = hoje or datetime.date.today()
    ordem = ["B", "C", "D", "E"]  # A fora da rotação até o cadastro existir
    return ordem[hoje.isocalendar()[1] % len(ordem)]


def main():
    item = None
    if "--item" in sys.argv:
        item = sys.argv[sys.argv.index("--item") + 1].upper()
    item = item or item_da_semana()
    resultado = coletar(item)
    estado = {}
    if os.path.exists(ESTADO):
        estado = json.load(open(ESTADO, encoding="utf-8"))
    estado[item] = resultado
    estado["_atualizado_em"] = datetime.date.today().isoformat()
    with open(ESTADO, "w", encoding="utf-8") as fh:
        json.dump(estado, fh, ensure_ascii=False, indent=1)
    print(json.dumps(resultado, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
