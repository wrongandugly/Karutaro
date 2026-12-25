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
  - PDF desce pela camada compartilhada OLHO DE PAPEL (pacote
    papel/, 2026-12-03): texto embutido -> OCR com confiança ->
    estaciona. O portão continua o mesmo (citação verbatim no
    texto extraído) MAIS o portão de confiança do papel: trecho
    que só existe em OCR fraco não sustenta fato (estaciona com
    motivo OCR_FRACO). A procedência do fato grava o método em
    'metodo_leitura' (papel:texto / papel:ocr + página). PDF
    ilegível estaciona com motivo, como sempre — estaciona-e-
    segue, nunca trava a corrida. (TETO_OLHO segue 0: é o teto
    do olho de API/visão; o olho de papel é CPU nossa, sem cota.)
  - a decodificação das páginas respeita o CHARSET declarado
    (cabeçalho HTTP, depois <meta charset>, depois UTF-8 com
    reserva CP932) — páginas Shift_JIS de ministério (MIC) não
    saem mais como lixo pro leitor (ver decodificar_html);
  - desde 2026-12-03, as primitivas de texto/rede/portão e o
    registro de fontes moram no NÚCLEO compartilhado
    (leitor/nucleo.py), generalizadas deste arquivo; este
    leitor as consome com os mesmos nomes e o mesmo
    comportamento, fato a fato (a suíte da família é o portão
    da refatoração);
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
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlparse

try:
    from papel import olho as _papel
except Exception:  # pacote papel/ ausente: PDF estaciona
    _papel = None

# Núcleo compartilhado de leitor de texto (pacote leitor/,
# 2026-12-03): as primitivas de texto/rede/portão que nasceram
# NESTE arquivo foram generalizadas pra leitor/nucleo.py, e
# este leitor passa a consumi-las — os nomes públicos abaixo
# são os mesmos de sempre (a suíte da família e o licencas.py
# os usam) e o comportamento é o mesmo, fato a fato.
from leitor import nucleo as _nucleo

JST = timezone(timedelta(hours=9))
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "Chrome/120.0 Safari/537.36")

TETO_PAGINAS = 12        # páginas oficiais por corrida, no máximo
PAUSA_SEG = 1.0          # educação entre buscas
TETO_OLHO = 0            # olho de API/visão: nunca — PDF vai
                         # pelo olho de papel (CPU nossa, papel/)
TIMEOUT_SEG = 30

CAMPOS_OBRIGATORIOS = ("procedimento", "rotulo", "nivel", "orgao",
                       "campo", "valor", "veredito", "citacao",
                       "fonte", "url", "data_verificacao")
VEREDITOS = ("registrado", "nao_diz")
NIVEIS = ("nacional", "local")


# ---------- texto da página e rede: o núcleo compartilhado ----------
# As implementações moram em leitor/nucleo.py (generalizadas
# daqui em 2026-12-03); estes nomes são os aliases públicos
# que a família sempre expôs — comportamento idêntico.

texto_de = _nucleo.texto_de
normalizar = _nucleo.normalizar
citacao_presente = _nucleo.citacao_presente
decodificar_html = _nucleo.decodificar_html
buscar = _nucleo.buscar
buscar_bytes = _nucleo.buscar_bytes


def _registro(fontes):
    """O RegistroFontes do núcleo a partir do fontes.json da
    família: nível 'nacional' com os domínios dos órgãos,
    nível 'local' com o domínio do município do teste."""
    niveis = [{"nivel": "nacional",
               "dominios": dominios_nacionais(fontes)}]
    teste = fontes.get("fonte_do_teste") or {}
    if teste.get("dominio"):
        niveis.append({"nivel": "local",
                       "dominios": {teste["dominio"]}})
    return _nucleo.RegistroFontes(niveis)


def dominios_oficiais(fontes):
    return _registro(fontes).dominios()


def dominios_nacionais(fontes):
    return {urlparse(f["url_base"]).netloc
            for f in fontes.get("fontes_nacionais") or []}


def nivel_confere(nivel, url, fontes):
    """Portão do veredito EM CAMADAS: fato de nível local só
    nasce de página do município; fato de nível nacional só de
    órgão nacional. Nível e fonte divergentes = o nacional
    vazando pro local (ou o contrário) — estaciona, nunca funde.
    (A conferência é a do núcleo: RegistroFontes.nivel_confere.)"""
    return _registro(fontes).nivel_confere(nivel, url)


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

def _eh_pdf(url):
    try:
        return urlparse(url or "").path.lower().endswith(".pdf")
    except Exception:
        return False


def executar(plano, fontes, buscar_fn=buscar,
             buscar_bytes_fn=buscar_bytes, hoje=None):
    """Executa o plano: devolve (fatos, estacionados, stats).
    buscar_fn/buscar_bytes_fn são injetáveis (o teste usa
    fixture, sem rede). URL terminada em .pdf desce pelo olho de
    papel: paginas[url] guarda (texto, resultado_do_papel)."""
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
                paginas[url] = (None, None)
            else:
                stats["paginas"] += 1
                try:
                    if _eh_pdf(url):
                        if _papel is None:
                            raise RuntimeError(
                                "pacote papel/ indisponível")
                        res = _papel.extrair(buscar_bytes_fn(url))
                        legiveis = [p for p in res["paginas"]
                                    if p["metodo"] != "vazio"]
                        if not legiveis:
                            paginas[url] = (None, res)
                            estacionados.append({
                                "item": "(PDF inteiro)",
                                "procedimento":
                                    item.get("procedimento"),
                                "url": url,
                                "motivo": "PAPEL_SEM_TEXTO",
                                "detalhe": (
                                    "o olho de papel não extraiu "
                                    "texto legível (nem camada "
                                    "embutida nem OCR): " +
                                    "; ".join(res["avisos"])),
                            })
                        else:
                            paginas[url] = (
                                _papel.texto_para_portao(res), res)
                    else:
                        paginas[url] = (
                            texto_de(buscar_fn(url)), None)
                except Exception as e:
                    paginas[url] = (None, None)
                    estacionados.append({
                        "item": "(página inteira)",
                        "procedimento": item.get("procedimento"),
                        "url": url,
                        "motivo": "ERRO_DE_REDE",
                        "detalhe": f"{type(e).__name__}: {e}",
                    })
                if buscar_fn is buscar:
                    time.sleep(PAUSA_SEG)
        texto, res_papel = paginas.get(url) or (None, None)
        if texto is None:
            continue
        rec = dict(item)
        rec["data_verificacao"] = hoje
        fato, est = conferir_item(rec, texto)
        if fato is not None and res_papel is not None:
            # fonte em PDF: vale TAMBÉM o portão de confiança do
            # olho de papel, e a procedência grava o método
            if fato["veredito"] == "registrado":
                if not _papel.sustenta_fato(
                        res_papel, fato["citacao"]):
                    fato, est = None, {
                        "item": rec.get("campo"),
                        "procedimento": rec.get("procedimento"),
                        "url": url,
                        "motivo": "OCR_FRACO",
                        "detalhe": (
                            "a citação só aparece em trecho de "
                            "OCR com confiança abaixo do mínimo "
                            "do olho de papel — trecho fraco não "
                            "sustenta fato; NÃO DIZ ou revisão "
                            "manual, nunca veredito"),
                    }
                else:
                    metodo, pagina, conf = \
                        _papel.metodo_do_trecho(
                            res_papel, fato["citacao"])
                    fato["metodo_leitura"] = (
                        f"papel:{metodo} (página {pagina}"
                        + (f", confiança {conf}"
                           if conf is not None else "")
                        + ")")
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
            # a onda de Tóquio (coleta_toquio.py) tem arquivo
            # próprio e a união a preserva: regenerar Gyoda
            # nunca apaga fato de Tóquio já lido
            toquio = _ler_lista(base / "fatos-toquio.json")
            _gravar(base / "fatos.json",
                    _sem_duplicados(fatos + nacionais + toquio))
            est_nac = _ler_lista(
                base / "estacionados-nacionais.json")
            est_toquio = _ler_lista(
                base / "estacionados-toquio.json")
            _gravar(base / "estacionados.json",
                    _sem_duplicados(
                        estacionados + est_nac + est_toquio))
        resultados.append((plano_nome, stats, estacionados))
    return resultados


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    base = Path(__file__).resolve().parent
    # Cofre degradado (402/cota): arquivo do cofre nao baixado
    # degrada DECLARADO, nunca FileNotFound (classe 2026-12-25).
    if not (base / "fontes.json").exists():
        print("DEGRADADO DECLARADO: cofre nao baixado "
              "(fontes.json) — turno nao roda, nada sobrescrito")
        return 0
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
