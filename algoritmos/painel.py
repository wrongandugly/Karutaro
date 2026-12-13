#!/usr/bin/env python3
"""Painel semanal dos algoritmos que substituem olhos — determinístico, zero LLM.

Mede, só a partir de evidências já gravadas no repo (nunca inventa número;
fonte ausente ou denominador zero = NÃO DIZ):
  1. % código puro x olho — fatias promovidas (enabled) / fatias medidas em
     sombra, por fase e no total; e, no piloto do leitor, critérios
     resolvidos só por texto / critérios totais.
  2. Chamadas de olho por tarefa — onde há contador gravado (piloto do
     leitor; evidências da visão por olho_usado). Sem contador = NÃO DIZ.
     Evidência gravada NÃO é chamada: os dois números nunca se misturam.
  3. Divergência código x olho em amostra — concordância, opostas e
     silêncios por fatia, sempre com denominador, e agregado ponderado
     dentro de cada fase (fases não se somam: amostras diferentes).

Fontes (inventário real, conferido em 2026-12-13):
  fase 1  molde_portais.json            (molde de pictogramas, Kanto)
  fase 2  parser_tabela_templates.json  (parser de tabela th/td)
  fase 3  gramatica_veredito_estado.json(gramática de veredito JP)
  leitor  leitor/relatorio-piloto.json  (texto-primeiro x olho, Aomori)
  visão   visao/evidencias.json         (olho_usado por evidência)
  contexto dados/metricas.json          (tamanho do dataset; não é % olho)

Uso: python3 -m algoritmos.painel [--data AAAA-MM-DD]
Grava algoritmos/painel.json, algoritmos/PAINEL.md e o retrato datado
algoritmos/retratos/<data>.json (histórico semanal comparável).
"""
import argparse
import collections
import datetime
import json
import os
import re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAO_DIZ = "NÃO DIZ"


def carrega(rel):
    caminho = os.path.join(RAIZ, rel)
    if not os.path.exists(caminho):
        return None
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def pct(num, den):
    if not den:
        return None
    return round(100.0 * num / den, 1)


def fatia(nome, fonte, enabled, amostra, concorda, opostas, silencios, motivo=None):
    return {
        "fatia": nome, "fonte": fonte, "promovida_codigo_puro": bool(enabled),
        "amostra": amostra, "concorda": concorda,
        "concordancia_pct": pct(concorda, amostra) if concorda is not None else None,
        "divergencias_opostas": opostas, "silencios": silencios,
        "motivo_sombra": motivo,
    }


def fase1_molde():
    d = carrega("molde_portais.json")
    if d is None:
        return {"fonte": "molde_portais.json", "estado": NAO_DIZ, "fatias": []}
    fatias = []
    for host, portal in sorted(d.get("portais", {}).items()):
        for criterio, s in sorted(portal.get("criterios", {}).items()):
            # agreement é texto gravado pelo portão: "concordancia 51/54 -
            # divergencias opostas 3"; extrai os inteiros, não recalcula.
            txt = s.get("agreement", "")
            m = re.search(r"concordancia (\d+)/(\d+)", txt)
            o = re.search(r"divergencias opostas (\d+)", txt)
            concorda, amostra = (int(m.group(1)), int(m.group(2))) if m else (None, s.get("tested_n"))
            if amostra == 0:
                concorda = None
            fatias.append(fatia(f"{host}:{criterio}", "molde_portais.json",
                                s.get("enabled"), amostra, concorda,
                                int(o.group(1)) if o else None, None))
    return {"fonte": "molde_portais.json", "gerado_em": d.get("gerado_em"), "fatias": fatias}


def fase2_tabela():
    d = carrega("parser_tabela_templates.json")
    if d is None:
        return {"fonte": "parser_tabela_templates.json", "estado": NAO_DIZ, "fatias": []}
    fatias = []
    for template, t in sorted(d.get("templates", {}).items()):
        for campo, s in sorted(t.get("campos", {}).items()):
            amostra = s.get("amostra")
            # concorda derivado do % gravado x amostra (inteiro exato nas
            # fatias atuais); conferido contra opostas+parciais+silencios.
            concorda = round(s["concordancia_pct"] * amostra / 100) if amostra else None
            fatias.append(fatia(f"{template}:{campo}", "parser_tabela_templates.json",
                                s.get("enabled"), amostra, concorda,
                                s.get("opostas"), s.get("silencios"), s.get("motivo")))
    return {"fonte": "parser_tabela_templates.json", "gerado_em": d.get("gerado_em"), "fatias": fatias}


def fase3_gramatica():
    d = carrega("gramatica_veredito_estado.json")
    if d is None:
        return {"fonte": "gramatica_veredito_estado.json", "estado": NAO_DIZ, "fatias": []}
    fatias = []
    for tema, s in sorted(d.get("temas", {}).items()):
        teste = s.get("teste", {})
        fatias.append(fatia(tema, "gramatica_veredito_estado.json (teste)",
                            s.get("enabled"), teste.get("n"), teste.get("concorda"),
                            teste.get("oposta"), teste.get("silencio"), s.get("motivo")))
    return {"fonte": "gramatica_veredito_estado.json", "fatias": fatias}


def agregado(fatias):
    com_amostra = [f for f in fatias if f["amostra"] and f["concorda"] is not None]
    amostra = sum(f["amostra"] for f in com_amostra)
    concorda = sum(f["concorda"] for f in com_amostra)
    return {
        "fatias_medidas": len(fatias),
        "fatias_promovidas_codigo_puro": sum(1 for f in fatias if f["promovida_codigo_puro"]),
        "pct_fatias_codigo_puro": pct(sum(1 for f in fatias if f["promovida_codigo_puro"]), len(fatias)),
        "amostra_total": amostra, "concorda_total": concorda,
        "concordancia_ponderada_pct": pct(concorda, amostra),
        "divergencias_opostas_total": sum(f["divergencias_opostas"] or 0 for f in com_amostra),
        "silencios_total": (sum(f["silencios"] for f in com_amostra)
                            if all(f["silencios"] is not None for f in com_amostra) else None),
    }


def leitor():
    d = carrega("leitor/relatorio-piloto.json")
    if d is None:
        return {"fonte": "leitor/relatorio-piloto.json", "estado": NAO_DIZ}
    ambos = d.get("ambos_responderam", 0)
    return {
        "fonte": "leitor/relatorio-piloto.json", "gerado_em": d.get("gerado_em"),
        "estacoes": d.get("estacoes"),
        "chamadas_olho_base": d.get("chamadas_olho_base"),
        "chamadas_por_estacao_base": d.get("chamadas_olho_base_por_estacao"),
        "chamadas_estimadas_texto_primeiro": d.get("chamadas_estimadas_texto_primeiro"),
        "chamadas_por_estacao_texto_primeiro": d.get("chamadas_estimadas_por_estacao"),
        "economia_estimada_pct": d.get("economia_estimada_pct"),
        "criterios_resolvidos_so_texto": d.get("criterios_resolvidos_texto"),
        "criterios_total": d.get("criterios_total"),
        "pct_criterios_codigo_puro": pct(d.get("criterios_resolvidos_texto", 0), d.get("criterios_total", 0)),
        "estacoes_concluidas_so_texto": d.get("estacoes_concluidas_texto"),
        # concordancia_pct gravada é 100.0 com ambos_responderam=0: vácua.
        "ambos_responderam": ambos,
        "concordancia_codigo_x_olho_pct": d.get("concordancia_pct") if ambos else None,
        "divergencias_opostas": len(d.get("divergencias_opostas", [])),
        "promovido": d.get("promovido"), "motivos": d.get("motivos_se_parou"),
    }


def visao():
    d = carrega("visao/evidencias.json")
    if d is None:
        return {"fonte": "visao/evidencias.json", "estado": NAO_DIZ}
    ev = d.get("evidencias", [])
    por_olho = collections.Counter(e.get("olho_usado") or NAO_DIZ for e in ev)
    proc = d.get("processadas", [])
    return {
        "fonte": "visao/evidencias.json", "atualizado_em": d.get("atualizado_em"),
        "evidencias_gravadas": len(ev), "estacoes_processadas": len(proc),
        "evidencias_por_estacao": round(len(ev) / len(proc), 2) if proc else None,
        "evidencias_por_olho_usado": dict(sorted(por_olho.items())),
        "chamadas_de_olho": None,
        "nota": "evidência gravada não é chamada: o arquivo não conta chamadas, "
                "só evidências que sobreviveram; chamadas = NÃO DIZ",
    }


def contexto():
    d = carrega("dados/metricas.json")
    if d is None:
        return {"fonte": "dados/metricas.json", "estado": NAO_DIZ}
    return {"fonte": "dados/metricas.json", "total_fatos": d.get("total_fatos"),
            "pct_com_citacao_verbatim": d.get("pct_com_citacao_verbatim"),
            "nota": "contexto do dataset; não mede código x olho"}


def monta(data):
    fases = {"fase1_molde": fase1_molde(), "fase2_tabela": fase2_tabela(),
             "fase3_gramatica": fase3_gramatica()}
    for f in fases.values():
        f["agregado"] = agregado(f["fatias"])
    todas = [x for f in fases.values() for x in f["fatias"]]
    return {
        "painel": "algoritmos-semanal", "data": data,
        "regra": "só evidência gravada no repo; fonte ausente ou denominador "
                 "zero = NÃO DIZ; nenhum número inventado",
        "codigo_puro_x_olho": {
            "global_producao_pct": None,
            "global_producao_estado": NAO_DIZ + " — não há contador global de "
                "produção código x olho no repo; o mensurável é fatia a fatia",
            "fatias_medidas_total": len(todas),
            "fatias_promovidas_total": sum(1 for f in todas if f["promovida_codigo_puro"]),
            "pct_fatias_promovidas": pct(sum(1 for f in todas if f["promovida_codigo_puro"]), len(todas)),
        },
        "fases": fases,
        "leitor_texto_primeiro": leitor(),
        "visao_olho_usado": visao(),
        "chamadas_por_tarefa": {
            "leitor_estacao": "ver leitor_texto_primeiro (contador gravado)",
            "visao_foto": NAO_DIZ + " — só evidências gravadas, sem contador de chamadas",
            "demais_tarefas": NAO_DIZ + " — sem contador gravado no repo",
        },
        "contexto_dataset": contexto(),
    }


def _v(x):
    return NAO_DIZ if x is None else str(x)


def markdown(p):
    cp, lei, vis = p["codigo_puro_x_olho"], p["leitor_texto_primeiro"], p["visao_olho_usado"]
    linhas = [
        f"# Painel semanal dos algoritmos — retrato de {p['data']}", "",
        "Código puro × olho, chamadas por tarefa e divergência código×olho,",
        "só de evidência gravada no repo. Fonte ausente ou denominador zero",
        "= **NÃO DIZ**. Gerado por `algoritmos/painel.py` (determinístico, zero LLM).", "",
        "## Código puro × olho", "",
        f"- % global de produção: **{_v(cp['global_producao_pct'])}** ({cp['global_producao_estado']})",
        f"- Fatias medidas em sombra (fases 1–3): **{cp['fatias_promovidas_total']}/{cp['fatias_medidas_total']} "
        f"promovidas a código puro ({_v(cp['pct_fatias_promovidas'])}%)**",
        f"- Leitor texto-primeiro: **{lei.get('criterios_resolvidos_so_texto')}/{lei.get('criterios_total')} "
        f"critérios resolvidos só por texto ({_v(lei.get('pct_criterios_codigo_puro'))}%)**; "
        f"estações concluídas só por texto: {lei.get('estacoes_concluidas_so_texto')}/{lei.get('estacoes')}", "",
        "## Divergência código × olho em amostra (por fatia, com denominador)", "",
        "| fase | fatia | promovida | amostra | concorda | concordância | opostas | silêncios |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for nome, fase in p["fases"].items():
        for f in fase["fatias"]:
            linhas.append(
                f"| {nome} | {f['fatia']} | {'sim' if f['promovida_codigo_puro'] else 'não (sombra)'} "
                f"| {_v(f['amostra'])} | {_v(f['concorda'])} | {str(f['concordancia_pct'])+'%' if f['concordancia_pct'] is not None else NAO_DIZ} "
                f"| {_v(f['divergencias_opostas'])} | {_v(f['silencios'])} |")
        a = fase["agregado"]
        linhas.append(
            f"| **{nome} (agregado)** | {a['fatias_promovidas_codigo_puro']}/{a['fatias_medidas']} promovidas "
            f"| | {a['amostra_total']} | {a['concorda_total']} | {_v(a['concordancia_ponderada_pct'])}% "
            f"| {a['divergencias_opostas_total']} | {_v(a['silencios_total'])} |")
    linhas += [
        "", "## Chamadas de olho por tarefa", "",
        f"- Leitor (por estação, {lei.get('estacoes')} estações, {lei.get('gerado_em')}): "
        f"base **{lei.get('chamadas_olho_base')} chamadas ({lei.get('chamadas_por_estacao_base')}/estação)**; "
        f"texto-primeiro estimado {lei.get('chamadas_estimadas_texto_primeiro')} "
        f"({lei.get('chamadas_por_estacao_texto_primeiro')}/estação), economia estimada "
        f"{lei.get('economia_estimada_pct')}%. Concordância código×olho: "
        f"**{_v(lei.get('concordancia_codigo_x_olho_pct'))}** (ambos responderam em "
        f"{lei.get('ambos_responderam')} critérios — % gravada sem denominador não vale).",
        f"- Visão (fotos): **{vis.get('evidencias_gravadas')} evidências gravadas** em "
        f"{vis.get('estacoes_processadas')} estações ({vis.get('evidencias_por_estacao')}/estação), "
        f"por olho_usado: {vis.get('evidencias_por_olho_usado')}. Chamadas: **NÃO DIZ** "
        f"({vis.get('nota')}). Atualizado em {vis.get('atualizado_em')}.",
        "- Demais tarefas: **NÃO DIZ** — sem contador gravado no repo.", "",
        "## Contexto", "",
        f"- Dataset: {p['contexto_dataset'].get('total_fatos')} fatos, "
        f"{p['contexto_dataset'].get('pct_com_citacao_verbatim')}% com citação verbatim "
        f"(`dados/metricas.json`; não mede código × olho).", "",
        "## Limites honestos", "",
        "- Sem contador global de produção, o % código puro × olho da casa é NÃO DIZ;",
        "  o painel mede fatias promovidas e amostras em sombra, que é o que existe.",
        "- Amostras das fases são de datas e universos diferentes: agregado só dentro",
        "  de cada fase, nunca somando fases.",
        "- Evidência de visão ≠ chamada de olho; economia do leitor é estimada no piloto.",
        "",
    ]
    return "\n".join(linhas)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=datetime.date.today().isoformat())
    args = ap.parse_args()
    painel = monta(args.data)
    base = os.path.join(RAIZ, "algoritmos")
    os.makedirs(os.path.join(base, "retratos"), exist_ok=True)
    texto_json = json.dumps(painel, ensure_ascii=False, indent=1, sort_keys=True) + "\n"
    for caminho in (os.path.join(base, "painel.json"),
                    os.path.join(base, "retratos", f"{args.data}.json")):
        with open(caminho, "w", encoding="utf-8") as f:
            f.write(texto_json)
    with open(os.path.join(base, "PAINEL.md"), "w", encoding="utf-8") as f:
        f.write(markdown(painel))
    cp = painel["codigo_puro_x_olho"]
    print(f"painel {args.data}: {cp['fatias_promovidas_total']}/{cp['fatias_medidas_total']} "
          f"fatias promovidas ({cp['pct_fatias_promovidas']}%)")


if __name__ == "__main__":
    main()
