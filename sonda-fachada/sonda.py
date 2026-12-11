#!/usr/bin/env python3
"""Sonda da fachada — diária, confere a vitrine no ar e os números.

Complementa o sentinela (silêncio das famílias, validades, 200 básico):
a sonda cobre placar e bem-vindo e, principalmente, cruza os NÚMEROS
que o visitante lê — letreiro da casa × pulso dos diretórios ×
dados/metricas.json do repo. Divergência tipo 772×771 (letreiro diz
772 estações lidas, diretório diz 771) vira alerta com os dois
números medidos, nunca chute: número que não dá pra ler da página
é problema rotulado "não li", não zero inventado.

Grava sonda-fachada/relatorio.md + estado.json e sai 0 sempre;
quem abre/atualiza/fecha a UMA issue viva é o workflow.
"""
import json
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
JST = timezone(timedelta(hours=9))
BASE = "https://wrongandugly.github.io/Karutaro"

# nome -> (url, marcador de conteúdo esperado)
PAGINAS = [
    ("casa", f"{BASE}/casa/", "AGAINDEX"),
    ("empresa", f"{BASE}/empresa/", "Againdex"),
    ("placar JVGT", f"{BASE}/jvgt/placar.html", "placar"),
    ("diretório estações", f"{BASE}/diretorio/michi-no-eki.html",
     "lidas a fundo"),
    ("diretório banhos", f"{BASE}/diretorio/banhos.html", "ficha"),
    ("bem-vindo", f"{BASE}/bem-vindo/", "AGAINDEX"),
    ("karutaro (raiz)", f"{BASE}/", "Karutaro"),
]

# letreiro velho demais = número provavelmente esquecido
LETREIRO_MAX_DIAS = 14


def _num(texto):
    """'6.797' / '1,234' / '772' -> int; None se não for número."""
    if texto is None:
        return None
    limpo = texto.replace(".", "").replace(",", "").strip()
    return int(limpo) if limpo.isdigit() else None


def _buscar(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "againdex-sonda-fachada"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read().decode("utf-8", "ignore")


def ler_letreiro(html):
    """Números do letreiro da casa. Campo ausente = None (não li)."""
    def pega(padrao):
        m = re.search(padrao, html)
        return _num(m.group(1)) if m else None
    m_data = re.search(
        r"[Nn][úu]meros conferidos em (\d{2})/(\d{2})/(\d{4})", html)
    # formato atual (redesign 2026-12-11): <b><i>771</i> de 1.234</b>
    # <small>estações...; formato antigo: <b>771</b> de 1.234 estações.
    # Os dois têm de ler — senão a sonda acusa "não li" em tudo.
    return {
        "estacoes_lidas": pega(
            r"<b>(?:<i>)?([\d.,]+)(?:</i>)?(?:</b>)?\s+de\s+[\d.,]+"),
        "estacoes_total": pega(
            r"<b>(?:<i>)?[\d.,]+(?:</i>)?(?:</b>)?\s+de\s+([\d.,]+)"),
        "banhos_lidos": pega(
            r"<b>(?:<i>)?([\d.,]+)(?:</i>)?</b>\s*(?:<small>)?"
            r"banhos lidos"),
        "fatos": pega(
            r"<b>(?:<i>)?([\d.,]+)(?:</i>)?</b>\s*(?:<small>)?"
            r"fatos verificados"),
        "conferido_em": (
            f"{m_data.group(3)}-{m_data.group(2)}-{m_data.group(1)}"
            if m_data else None),
    }


def ler_pulso_estacoes(html):
    m = re.search(r"<b>([\d.,]+) fichas</b>", html)
    m2 = re.search(r"<b>([\d.,]+) lidas a fundo", html)
    return {"total": _num(m.group(1)) if m else None,
            "lidas": _num(m2.group(1)) if m2 else None}


def ler_pulso_banhos(html):
    m = re.search(r"<b>([\d.,]+) ficha\(s\) lida\(s\)</b>", html)
    return {"lidas": _num(m.group(1)) if m else None}


def cruzar(letreiro, estacoes, banhos, total_fatos_banco, hoje=None):
    """Compara os números; devolve (problemas, linhas)."""
    problemas, linhas = [], []
    pares = [
        ("estações lidas: letreiro da casa × diretório de estações",
         letreiro.get("estacoes_lidas"), estacoes.get("lidas")),
        ("total de estações: letreiro × diretório",
         letreiro.get("estacoes_total"), estacoes.get("total")),
        ("banhos lidos: letreiro × diretório de banhos",
         letreiro.get("banhos_lidos"), banhos.get("lidas")),
        ("fatos verificados: letreiro × dados/metricas.json",
         letreiro.get("fatos"), total_fatos_banco),
    ]
    for rotulo, a, b in pares:
        if a is None or b is None:
            problemas.append(
                f"{rotulo}: não li um dos lados "
                f"(letreiro={a}, outra fonte={b}) — página mudou "
                f"de formato ou fonte sumiu")
            linhas.append(f"- 🔴 {rotulo}: não li ({a} × {b})")
        elif a != b:
            problemas.append(f"{rotulo}: DIVERGE {a} × {b}")
            linhas.append(f"- 🔴 {rotulo}: {a} × {b} DIVERGE")
        else:
            linhas.append(f"- 🟢 {rotulo}: {a} = {b}")
    conf = letreiro.get("conferido_em")
    if conf:
        hoje = hoje or datetime.now(JST).date()
        idade = (hoje - datetime.strptime(conf, "%Y-%m-%d").date()).days
        if idade > LETREIRO_MAX_DIAS:
            problemas.append(
                f"letreiro conferido em {conf} ({idade} dias atrás, "
                f"limite {LETREIRO_MAX_DIAS}) — número esquecido?")
            linhas.append(f"- 🟡 letreiro de {conf} ({idade} dias)")
        else:
            linhas.append(f"- 🟢 letreiro conferido em {conf}")
    else:
        problemas.append("letreiro sem data 'números conferidos em'")
        linhas.append("- 🔴 letreiro sem data de conferência")
    return problemas, linhas


def sondar(buscador=None, raiz=RAIZ, hoje=None):
    buscador = buscador or _buscar
    problemas, linhas_pag = [], []
    corpos = {}
    for nome, url, marcador in PAGINAS:
        try:
            status, corpo = buscador(url)
        except Exception as e:
            problemas.append(f"página {nome}: não respondeu ({e})")
            linhas_pag.append(f"- 🔴 {nome}: sem resposta ({url})")
            continue
        corpos[nome] = corpo
        if status != 200 or marcador not in corpo:
            problemas.append(
                f"página {nome}: HTTP {status}, marcador "
                f"{marcador!r} "
                f"{'presente' if marcador in corpo else 'AUSENTE'}")
            linhas_pag.append(f"- 🔴 {nome}: HTTP {status}")
        else:
            linhas_pag.append(f"- 🟢 {nome}: 200 com marcador")
    # números: só cruza o que a página entregou; página fora do ar
    # já é problema acima, aqui o lado vira "não li" sem duplicar.
    letreiro = ler_letreiro(corpos.get("casa", ""))
    estacoes = ler_pulso_estacoes(corpos.get("diretório estações", ""))
    banhos = ler_pulso_banhos(corpos.get("diretório banhos", ""))
    total_banco = None
    try:
        metricas = json.loads(
            (raiz / "dados" / "metricas.json").read_text(
                encoding="utf-8"))
        total_banco = metricas.get("total_fatos")
    except Exception as e:
        problemas.append(f"dados/metricas.json ilegível: {e}")
    p_num, linhas_num = cruzar(
        letreiro, estacoes, banhos, total_banco, hoje)
    problemas += p_num
    return problemas, linhas_pag, linhas_num, {
        "letreiro": letreiro, "estacoes": estacoes,
        "banhos": banhos, "total_fatos_banco": total_banco}


def main():
    agora = datetime.now(JST)
    problemas, linhas_pag, linhas_num, numeros = sondar()
    cab = (f"# Sonda da fachada — {agora:%Y-%m-%d %H:%M} JST\n\n"
           + (f"**{len(problemas)} problema(s).**\n\n"
              + "\n".join(f"- {p}" for p in problemas) + "\n\n"
              if problemas else "**Tudo verde.**\n\n"))
    relatorio = (cab
                 + "## Páginas no ar (200 + marcador)\n"
                 + "\n".join(linhas_pag)
                 + "\n\n## Números cruzados (letreiro × fonte)\n"
                 + "\n".join(linhas_num) + "\n")
    destino = RAIZ / "sonda-fachada"
    destino.mkdir(exist_ok=True)
    (destino / "relatorio.md").write_text(relatorio, encoding="utf-8")
    (destino / "estado.json").write_text(json.dumps({
        "em": agora.isoformat(), "problemas": problemas,
        "verde": not problemas, "numeros": numeros},
        ensure_ascii=False, indent=1), encoding="utf-8")
    print(relatorio)
    return 0


if __name__ == "__main__":
    sys.exit(main())
