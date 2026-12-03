#!/usr/bin/env python3
"""PILOTO — a medição da passada de texto nas estações
(Frente 1 da expansão de leitores, 2026-12-03).

O que ele faz: roda a passada de texto (leitor/marcadores.py)
em SOMBRA sobre uma fatia nomeada de estações JÁ lidas pelo
olho (o plano declara a onda e os números de QUERO), buscando
as MESMAS páginas oficiais que o olho leu (os read_pages da
camada oficial das entregas) e comparando, critério a critério:

  - o veredito do texto (marcador literal + citação verbatim
    conferida no texto buscado);
  - o veredito do olho na entrega (o gabarito: a mescla da
    montagem — veredito respondido com citação vence o NÃO
    DIZ; dois respondidos diferentes se anulam em NÃO DIZ;
    respostas via parser/molde ficam FORA do gabarito, porque
    o gabarito é o OLHO).

Mede (o que o portão de promoção cobra):
  - chamadas de olho por estação: a base real (eye_calls das
    entregas) x a estimativa texto-primeiro (a fórmula está
    declarada no relatório: por estação, as páginas oficiais
    até o texto resolver os 3 critérios da passada contam
    como lidas; o olho ainda lê 1 página pelo fechamento e
    pelo que sobrar — a economia é a fração de páginas
    poupadas aplicada às chamadas reais, com piso de 1
    chamada por estação);
  - estações concluídas: quantas a passada resolveria
    inteira nos 3 critérios dela (o fechamento é sempre do
    olho — regra da casa pros resolvedores determinísticos);
  - dúvidas: temas mencionados sem marcador inequívoco (o
    texto viu e calou) por 100 estações;
  - invalidações (proxy declarado): divergências OPOSITAS
    texto x olho (texto diz sim onde o olho disse nao, ou o
    contrário) — cada uma é listada nominalmente pro Jarbas;
    o portão cobra ZERO.

Portão de promoção (declarado em plano-piloto.json):
promove se, e só se: divergências opostas == 0 E
concordância (nos critérios em que olho e texto responderam)
>= concordancia_min_pct E economia estimada de chamadas
>= economia_min_pct E 100% das citações do texto conferem
verbatim nas páginas buscadas. Qualquer falha: a passada
PARA no piloto e o relatório diz o porquê — ninguém afrouxa
o portão de citação.

Saída: leitor/relatorio-piloto.json (a conta inteira) e o
resumo impresso. Rodar da raiz do repo:
    python3 -m leitor.piloto
"""

import json
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
JST = timezone(timedelta(hours=9))

if str(BASE) not in sys.path:
    sys.path.insert(0, str(BASE))

from leitor import marcadores, nucleo  # noqa: E402

CRITERIO_TEMA = {"onsen": "onsen", "dog": "dog",
                 "car_sleep": "shachuhaku"}
VIAS_DETERMINISTICAS = ("parser-icone", "molde-kanto", "texto")


def veredito_do_olho(entrega, criterio):
    """O veredito do OLHO num critério, com a regra de mescla
    da montagem (respondido com citação vence; dois distintos
    se anulam) e SEM as respostas determinísticas (parser/
    molde) — o gabarito é o olho."""
    achados = set()
    for p in entrega.get("places") or []:
        if p.get("layer") != "oficial":
            continue
        for a in p.get("answers") or []:
            if a.get("criterion") != criterio:
                continue
            if a.get("via") in VIAS_DETERMINISTICAS:
                continue
            v = a.get("verdict")
            if v and v != "nao_diz" and (a.get("quote") or "")\
                    .strip():
                achados.add(v)
    if len(achados) == 1:
        return next(iter(achados))
    return "nao_diz"


def paginas_oficiais(entrega):
    """As páginas que o olho leu na camada oficial, na ordem
    em que aparecem nas entregas, sem repetir."""
    urls = []
    for p in entrega.get("places") or []:
        if p.get("layer") != "oficial":
            continue
        for u in p.get("read_pages") or [p.get("url")]:
            if u and u not in urls:
                urls.append(u)
    return urls


def medir_estacao(entrega, buscar_fn):
    """A sombra de UMA estação: busca as páginas do olho (na
    ordem), aplica os marcadores página a página (o primeiro
    marcador de cada tema vence, como na produção) e compara
    com o gabarito. Devolve o dict da medição."""
    urls = paginas_oficiais(entrega)
    resolvidos = {}   # tema -> {verdict, quote, url, pagina_idx}
    ambiguos = set()
    citacoes_ok, citacoes_total = 0, 0
    paginas_buscadas = 0
    paginas_falha = 0
    for idx, url in enumerate(urls):
        try:
            texto = nucleo.texto_de(buscar_fn(url))
            paginas_buscadas += 1
        except Exception:
            paginas_falha += 1
            continue
        for r in marcadores.resolver(texto):
            citacoes_total += 1
            if nucleo.citacao_presente(r["quote"], texto):
                citacoes_ok += 1
            if r["tema"] not in resolvidos:
                resolvidos[r["tema"]] = {
                    "verdict": r["verdict"], "quote": r["quote"],
                    "url": url, "pagina": idx}
        for tema in marcadores.ambiguos(texto):
            if tema not in resolvidos:
                ambiguos.add(tema)
        if len(resolvidos) == len(CRITERIO_TEMA):
            break
    # a página (índice) em que o texto completou os 3 temas;
    # sem completar, todas as páginas contam
    if len(resolvidos) == len(CRITERIO_TEMA):
        ultima = max(v["pagina"] for v in resolvidos.values())
        paginas_texto = ultima + 1
    else:
        paginas_texto = max(paginas_buscadas, 1)
    comparacoes = []
    for criterio, tema in CRITERIO_TEMA.items():
        olho = veredito_do_olho(entrega, criterio)
        txt = resolvidos.get(tema)
        comparacoes.append({
            "criterio": criterio, "tema": tema,
            "olho": olho,
            "texto": txt["verdict"] if txt else None,
            "quote_texto": txt["quote"] if txt else None,
            "url_texto": txt["url"] if txt else None,
        })
    return {
        "want_number": entrega.get("want_number"),
        "nome": entrega.get("want_what"),
        "eye_calls_base": entrega.get("eye_calls") or 0,
        "paginas_olho": len(urls),
        "paginas_buscadas": paginas_buscadas,
        "paginas_falha": paginas_falha,
        "paginas_texto_primeiro": paginas_texto,
        "comparacoes": comparacoes,
        "ambiguos": sorted(ambiguos),
        "citacoes_ok": citacoes_ok,
        "citacoes_total": citacoes_total,
    }


def estimativa_chamadas(med):
    """A estimativa declarada: fração de páginas oficiais
    poupadas aplicada às chamadas reais do olho, piso de 1
    (o olho sempre lê ao menos a página do fechamento)."""
    base = med["eye_calls_base"]
    if med["paginas_olho"] <= 0 or base <= 0:
        return base
    fracao = med["paginas_texto_primeiro"] / med["paginas_olho"]
    return max(1, round(base * fracao))


def avaliar(medicoes, portao):
    """A conta do piloto e o veredito do portão."""
    n = len(medicoes)
    base_calls = sum(m["eye_calls_base"] for m in medicoes)
    est_calls = sum(estimativa_chamadas(m) for m in medicoes)
    economia = (100.0 * (base_calls - est_calls) / base_calls
                if base_calls else 0.0)
    resolvidos = respondidos = concordam = 0
    opostas, alem_do_olho = [], []
    concluidas = 0
    ambiguos_total = 0
    cit_ok = cit_tot = 0
    for m in medicoes:
        cit_ok += m["citacoes_ok"]
        cit_tot += m["citacoes_total"]
        ambiguos_total += len(m["ambiguos"])
        temas_resolvidos = 0
        for c in m["comparacoes"]:
            if c["texto"] is None:
                continue
            resolvidos += 1
            temas_resolvidos += 1
            if c["olho"] in ("sim", "nao"):
                respondidos += 1
                if c["olho"] == c["texto"]:
                    concordam += 1
                else:
                    opostas.append({
                        "want_number": m["want_number"],
                        "nome": m["nome"], "criterio": c["criterio"],
                        "olho": c["olho"], "texto": c["texto"],
                        "quote_texto": c["quote_texto"],
                        "url_texto": c["url_texto"]})
            else:
                alem_do_olho.append({
                    "want_number": m["want_number"],
                    "nome": m["nome"], "criterio": c["criterio"],
                    "texto": c["texto"],
                    "quote_texto": c["quote_texto"],
                    "url_texto": c["url_texto"]})
        if temas_resolvidos == len(CRITERIO_TEMA):
            concluidas += 1
    concordancia = (100.0 * concordam / respondidos
                    if respondidos else 100.0)
    cit_pct = (100.0 * cit_ok / cit_tot if cit_tot else 100.0)
    falhas = []
    if len(opostas) > portao["divergencias_opostas_max"]:
        falhas.append(
            f"divergências opostas texto×olho: {len(opostas)} "
            f"(o portão cobra no máximo "
            f"{portao['divergencias_opostas_max']})")
    if concordancia < portao["concordancia_min_pct"]:
        falhas.append(
            f"concordância {concordancia:.1f}% < "
            f"{portao['concordancia_min_pct']}%")
    if economia < portao["economia_min_pct"]:
        falhas.append(
            f"economia estimada {economia:.1f}% < "
            f"{portao['economia_min_pct']}%")
    if cit_pct < 100.0:
        falhas.append(
            f"citações do texto conferindo: {cit_pct:.1f}% "
            f"(o portão cobra 100%)")
    return {
        "estacoes": n,
        "chamadas_olho_base": base_calls,
        "chamadas_olho_base_por_estacao": (
            round(base_calls / n, 2) if n else 0),
        "chamadas_estimadas_texto_primeiro": est_calls,
        "chamadas_estimadas_por_estacao": (
            round(est_calls / n, 2) if n else 0),
        "economia_estimada_pct": round(economia, 1),
        "criterios_resolvidos_texto": resolvidos,
        "criterios_total": n * len(CRITERIO_TEMA),
        "estacoes_concluidas_texto": concluidas,
        "ambos_responderam": respondidos,
        "concordancia_pct": round(concordancia, 1),
        "divergencias_opostas": opostas,
        "texto_alem_do_olho": alem_do_olho,
        "duvidas_por_100_estacoes": (
            round(100.0 * ambiguos_total / n, 1) if n else 0),
        "citacoes_conferem_pct": round(cit_pct, 1),
        "portao": portao,
        "promovido": not falhas,
        "motivos_se_parou": falhas,
    }


def rodar(plano, buscar_fn=nucleo.buscar, base=BASE,
          pausa=1.0):
    medicoes = []
    for numero in plano["fatia"]["wants"]:
        caminho = base / f"results-{numero}.json"
        entrega = json.loads(caminho.read_text(encoding="utf-8"))
        med = medir_estacao(entrega, buscar_fn)
        medicoes.append(med)
        if buscar_fn is nucleo.buscar:
            time.sleep(pausa)
    resultado = avaliar(medicoes, plano["portao"])
    resultado["fatia"] = plano["fatia"]
    resultado["gerado_em"] = datetime.now(JST).isoformat(
        timespec="seconds")
    resultado["medicoes"] = medicoes
    return resultado


def main():
    plano = json.loads((BASE / "leitor" / "plano-piloto.json")
                       .read_text(encoding="utf-8"))
    resultado = rodar(plano)
    (BASE / "leitor" / "relatorio-piloto.json").write_text(
        json.dumps(resultado, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    print(f"piloto: {resultado['estacoes']} estações | "
          f"olho/estação {resultado['chamadas_olho_base_por_estacao']} "
          f"-> {resultado['chamadas_estimadas_por_estacao']} "
          f"(economia {resultado['economia_estimada_pct']}%) | "
          f"concordância {resultado['concordancia_pct']}% | "
          f"opostas {len(resultado['divergencias_opostas'])} | "
          f"concluídas pelo texto "
          f"{resultado['estacoes_concluidas_texto']} | "
          f"dúvidas/100 {resultado['duvidas_por_100_estacoes']} | "
          f"PROMOVIDO: {resultado['promovido']}")
    for f in resultado["motivos_se_parou"]:
        print(f"  portão: {f}")
    return 0 if resultado["promovido"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
