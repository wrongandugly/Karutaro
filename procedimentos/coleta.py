#!/usr/bin/env python3
"""COLETA — o leitor da família PROCEDIMENTOS (Piloto 'Chegar e
Morar', Againdex, 2026-12-03).

O que ele faz: executa um PLANO DE LEITURA (plano-<municipio>.json)
contra as páginas oficiais registradas em fontes.json e produz
fatos estruturados de procedimento público. O plano traz, por
campo, a citação verbatim esperada; o robô BUSCA a página ao vivo e
CONFERE a citação no texto extraído — citação que não está na
página não vira fato (é o portão de citação da frota, mecânico).

Portões (os mesmos da frota, sem exceção):
  - só página oficial: a URL do plano precisa pertencer a um
    domínio registrado em fontes.json (.go.jp, órgão oficial ou o
    site oficial do município do teste);
  - fato afirmado exige citação verbatim PRESENTE na página
    (comparação com espaços normalizados — a frase é da fonte,
    palavra por palavra);
  - campo que a página não declara entra como veredito 'nao_diz'
    (procedência = página conferida + data), nunca chutado;
  - veredito EM CAMADAS: nível nacional e nível local nunca se
    fundem — fato local só nasce de página do município; o que a
    cidade não diz é nao_diz NO NÍVEL LOCAL, com o quadro nacional
    intacto (o esquema separa os níveis e o empacotador emite o
    nao_diz local como categoria nao_diz);
  - PDF e imagem NÃO são lidos nesta v1 (TETO_OLHO = 0): item cuja
    fonte é PDF vai para a pilha da família (estacionados.json)
    com motivo PDF — estaciona-e-segue, nunca trava a corrida;
  - orçamento declarado: TETO_PAGINAS páginas por corrida, pausa
    educada entre buscas; erro de rede numa página estaciona os
    itens dela com motivo e a corrida segue.

Esquema do fato (validado por validar_fato e pelo teste):
  procedimento, rotulo, nivel ('nacional'|'local'), orgao, campo,
  valor, veredito ('registrado'|'nao_diz'), citacao, fonte, url,
  data_verificacao.

Saídas: fatos.json (fatos validados) e estacionados.json (pilha da
família). Zero IA no portão: a conferência é determinística.
Rodar: python3 -m procedimentos.coleta [plano] (da raiz do repo).

Ondas (2026-12-03): sem argumento, o leitor roda TODOS os planos
presentes — plano-gyoda.json (o teste municipal) e
plano-nacional.json (a onda nacional). Cada onda tem o seu próprio
orçamento de páginas (TETO_PAGINAS por plano). A onda nacional
grava também os seus arquivos próprios (fatos-nacionais.json e
estacionados-nacionais.json); a UNIÃO da família mora em
fatos.json + estacionados.json, que é o que o empacotador lê —
fato nacional e fato local convivem no mesmo arquivo, separados
pelo campo 'nivel', nunca fundidos.
"""

import json
import re
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

JST = timezone(timedelta(hours=9))
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "Chrome/120.0 Safari/537.36")

TETO_PAGINAS = 12        # páginas oficiais por corrida, no máximo
PAUSA_SEG = 1.0          # educação entre buscas
TETO_OLHO = 0            # v1: olho nunca — PDF/imagem estaciona
TIMEOUT_SEG = 30

CAMPOS_OBRIGATORIOS = ("procedimento", "rotulo", "nivel", "orgao",
                       "campo", "valor", "veredito", "citacao",
                       "fonte", "url", "data_verificacao")
VEREDITOS = ("registrado", "nao_diz")
NIVEIS = ("nacional", "local")


# ---------- texto da página ----------

class _Extrator(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.partes = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript"):
            self._skip += 1
        if tag in ("p", "div", "li", "tr", "h1", "h2", "h3", "h4",
                   "td", "th", "br"):
            self.partes.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript") and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip:
            self.partes.append(data)


def texto_de(html):
    """HTML -> texto corrido (sem script/estilo), linhas limpas."""
    e = _Extrator()
    e.feed(html)
    t = "".join(e.partes)
    t = re.sub(r"[ \t　]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n", t)
    return "\n".join(l.strip() for l in t.splitlines() if l.strip())


def normalizar(txt):
    """Colapsa qualquer sequência de espaços (inclui quebras de
    linha) num espaço só — a citação é verbatim na frase; a
    diagramação da página não faz parte da frase."""
    return re.sub(r"\s+", " ", txt or "").strip()


def citacao_presente(citacao, texto_pagina):
    """O portão: a citação (normalizada) é trecho do texto
    (normalizado) da página oficial?"""
    c = normalizar(citacao)
    if not c:
        return False
    return c in normalizar(texto_pagina)


# ---------- rede ----------

def buscar(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=TIMEOUT_SEG) as r:
        return r.read().decode("utf-8", errors="replace")


def dominios_oficiais(fontes):
    doms = set()
    for f in fontes.get("fontes_nacionais") or []:
        doms.add(urlparse(f["url_base"]).netloc)
    teste = fontes.get("fonte_do_teste") or {}
    if teste.get("dominio"):
        doms.add(teste["dominio"])
    return doms


def dominios_nacionais(fontes):
    return {urlparse(f["url_base"]).netloc
            for f in fontes.get("fontes_nacionais") or []}


def nivel_confere(nivel, url, fontes):
    """Portão do veredito EM CAMADAS: fato de nível local só
    nasce de página do município; fato de nível nacional só de
    órgão nacional. Nível e fonte divergentes = o nacional
    vazando pro local (ou o contrário) — estaciona, nunca funde."""
    try:
        dom = urlparse(url or "").netloc
    except Exception:
        return False
    if nivel == "local":
        return dom == (fontes.get("fonte_do_teste") or {}).get(
            "dominio")
    if nivel == "nacional":
        return dom in dominios_nacionais(fontes)
    return False


def url_oficial(url, dominios):
    try:
        return urlparse(url or "").netloc in dominios
    except Exception:
        return False


# ---------- esquema e portões ----------

def validar_fato(rec):
    """Devolve a lista de erros do registro (vazia = válido)."""
    erros = []
    for campo in CAMPOS_OBRIGATORIOS:
        if campo not in rec:
            erros.append(f"falta o campo '{campo}'")
    if erros:
        return erros
    if rec["veredito"] not in VEREDITOS:
        erros.append(f"veredito fora do vocabulário: "
                     f"{rec['veredito']!r}")
    if rec["nivel"] not in NIVEIS:
        erros.append(f"nivel fora do vocabulário: {rec['nivel']!r}")
    if not str(rec["url"]).strip():
        erros.append("sem url de procedência")
    if not str(rec["data_verificacao"]).strip():
        erros.append("sem data_verificacao")
    if rec["veredito"] == "registrado":
        if not str(rec["valor"]).strip():
            erros.append("fato registrado sem valor")
        if not str(rec["citacao"]).strip():
            erros.append("fato registrado sem citação verbatim "
                         "(portão de citação)")
    return erros


def conferir_item(item, texto_pagina):
    """Aplica os portões a um item do plano contra o texto já
    extraído da página. Devolve (fato|None, estacionado|None)."""
    rec = dict(item)
    if rec.get("veredito") == "registrado":
        if not citacao_presente(rec.get("citacao", ""), texto_pagina):
            return None, {
                "item": rec.get("campo"),
                "procedimento": rec.get("procedimento"),
                "url": rec.get("url"),
                "motivo": "CITACAO_NAO_CONFERE",
                "detalhe": ("a citação do plano não foi encontrada "
                            "no texto da página oficial — o fato "
                            "NÃO entra; revisar a leitura"),
            }
    erros = validar_fato(rec)
    if erros:
        return None, {
            "item": rec.get("campo"),
            "procedimento": rec.get("procedimento"),
            "url": rec.get("url"),
            "motivo": "ESQUEMA",
            "detalhe": "; ".join(erros),
        }
    return rec, None


# ---------- a corrida ----------

def executar(plano, fontes, buscar_fn=buscar, hoje=None):
    """Executa o plano: devolve (fatos, estacionados, stats).
    buscar_fn é injetável (o teste usa fixture, sem rede)."""
    hoje = hoje or datetime.now(JST).strftime("%Y-%m-%d")
    dominios = dominios_oficiais(fontes)
    fatos, estacionados = [], []
    stats = {"paginas": 0, "fatos": 0, "nao_diz": 0,
             "estacionados": 0}
    paginas = {}
    for item in plano.get("itens") or []:
        url = item.get("url") or ""
        if item.get("motivo_estacionado"):
            estacionados.append({
                "item": item.get("campo"),
                "procedimento": item.get("procedimento"),
                "url": url,
                "motivo": item["motivo_estacionado"],
                "detalhe": item.get("detalhe_estacionado", ""),
            })
            continue
        if not url_oficial(url, dominios):
            estacionados.append({
                "item": item.get("campo"),
                "procedimento": item.get("procedimento"),
                "url": url,
                "motivo": "FONTE_NAO_OFICIAL",
                "detalhe": "domínio fora do registro de fontes",
            })
            continue
        if not nivel_confere(item.get("nivel"), url, fontes):
            estacionados.append({
                "item": item.get("campo"),
                "procedimento": item.get("procedimento"),
                "url": url,
                "motivo": "NIVEL_FONTE_DIVERGE",
                "detalhe": ("veredito em camadas: o nível declarado "
                            "não corresponde à fonte (local = "
                            "página do município; nacional = órgão "
                            "nacional) — nunca fundir os níveis"),
            })
            continue
        if url not in paginas:
            if stats["paginas"] >= TETO_PAGINAS:
                paginas[url] = None
            else:
                stats["paginas"] += 1
                try:
                    paginas[url] = texto_de(buscar_fn(url))
                except Exception as e:
                    paginas[url] = None
                    estacionados.append({
                        "item": "(página inteira)",
                        "procedimento": item.get("procedimento"),
                        "url": url,
                        "motivo": "ERRO_DE_REDE",
                        "detalhe": f"{type(e).__name__}: {e}",
                    })
                if buscar_fn is buscar:
                    time.sleep(PAUSA_SEG)
        texto = paginas.get(url)
        if texto is None:
            continue
        rec = dict(item)
        rec["data_verificacao"] = hoje
        fato, est = conferir_item(rec, texto)
        if fato is not None:
            fatos.append(fato)
        if est is not None:
            estacionados.append(est)
    stats["fatos"] = len(fatos)
    stats["nao_diz"] = sum(1 for f in fatos
                           if f["veredito"] == "nao_diz")
    stats["estacionados"] = len(estacionados)
    return fatos, estacionados, stats


# plano -> nada (a saída é derivada no rodar): a união da família
# mora em fatos.json/estacionados.json; a onda nacional grava
# também fatos-nacionais.json/estacionados-nacionais.json
ONDAS = ("plano-gyoda.json", "plano-nacional.json")
PLANO_NACIONAL = "plano-nacional.json"


def _ler_lista(caminho):
    if caminho.exists():
        return json.loads(caminho.read_text(encoding="utf-8"))
    return []


def _gravar(caminho, registros):
    caminho.write_text(
        json.dumps(registros, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")


def _sem_duplicados(registros):
    vistos, saida = set(), []
    for r in registros:
        chave = json.dumps(r, ensure_ascii=False, sort_keys=True)
        if chave not in vistos:
            vistos.add(chave)
            saida.append(r)
    return saida


def rodar(base, nomes=None, buscar_fn=buscar):
    """Roda as ondas pedidas (ou todas as presentes) e mantém a
    união da família em fatos.json + estacionados.json. Devolve a
    lista de stats por onda. buscar_fn é injetável (testes)."""
    fontes = json.loads((base / "fontes.json").read_text(
        encoding="utf-8"))
    if not nomes:
        nomes = [n for n in ONDAS if (base / n).exists()]
    resultados = []
    for plano_nome in nomes:
        plano = json.loads((base / plano_nome).read_text(
            encoding="utf-8"))
        fatos, estacionados, stats = executar(
            plano, fontes, buscar_fn=buscar_fn)
        if plano_nome == PLANO_NACIONAL:
            antigos_est = _ler_lista(
                base / "estacionados-nacionais.json")
            _gravar(base / "fatos-nacionais.json", fatos)
            _gravar(base / "estacionados-nacionais.json",
                    estacionados)
            locais = [r for r in _ler_lista(base / "fatos.json")
                      if r.get("nivel") == "local"]
            _gravar(base / "fatos.json",
                    _sem_duplicados(locais + fatos))
            uniao_est = [e for e in _ler_lista(
                base / "estacionados.json") if e not in antigos_est]
            _gravar(base / "estacionados.json",
                    _sem_duplicados(uniao_est + estacionados))
        else:
            nacionais = _ler_lista(base / "fatos-nacionais.json")
            _gravar(base / "fatos.json",
                    _sem_duplicados(fatos + nacionais))
            est_nac = _ler_lista(
                base / "estacionados-nacionais.json")
            _gravar(base / "estacionados.json",
                    _sem_duplicados(estacionados + est_nac))
        resultados.append((plano_nome, stats, estacionados))
    return resultados


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    base = Path(__file__).resolve().parent
    for plano_nome, stats, estacionados in rodar(
            base, argv or None):
        print(f"procedimentos [{plano_nome}]: {stats['fatos']} "
              f"fatos ({stats['nao_diz']} NÃO DIZ) | "
              f"{stats['estacionados']} estacionados | "
              f"{stats['paginas']} páginas oficiais lidas")
        for e in estacionados:
            print(f"  estacionado: {e['procedimento']} / "
                  f"{e['item']} — {e['motivo']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
