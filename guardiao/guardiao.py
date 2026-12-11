#!/usr/bin/env python3
"""Guardião de expirações + idade do banco (frota Againdex).

Complementa o sentinela (que já avisa as 2 validades conhecidas
em <= 30 dias): aqui o inventário é COMPLETO e se mantém sozinho.

1) INVENTÁRIO: varre .github/workflows/*.yml e lista todo NOME de
   secret referenciado (nunca valor — valor não existe no repo).
   Cruza com guardiao/inventario.json (editável à mão: expiração
   conhecida ou null = desconhecida) e classifica:
     vencido / <= 7 dias / <= 30 dias / ok / desconhecida
   DERIVA (vira alerta): secret novo no workflow sem entrada no
   inventário; entrada do inventário que nenhum workflow usa mais.
2) IDADE DO BANCO: lê os dados públicos dados/validade.json e
   dados/metricas.json (sem cofre) e resume o frescor: faixas
   fresco/vencendo/vencido/sem data, % dentro da validade, fato
   mais antigo. Arquivo ausente = limitação declarada, nunca chute.

Grava guardiao/relatorio.md + estado.json, sai 0 sempre (quem abre
a issue única é o workflow). Alerta (issue) só para: vencido,
<= 30 dias, ou deriva. Expiração desconhecida NÃO abre issue
sozinha — senão a issue nunca fecharia; ela fica listada no
relatório como pendência de registro.
"""
import json
import re
from datetime import datetime, date, timezone, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
JST = timezone(timedelta(hours=9))
PADRAO_SECRET = re.compile(r"secrets\.([A-Z_][A-Z0-9_]*)")


def varrer_workflows(raiz=RAIZ):
    """nome do secret -> lista de workflows que o referenciam."""
    uso = {}
    pasta = Path(raiz) / ".github" / "workflows"
    for arq in sorted(pasta.glob("*.yml")) + sorted(pasta.glob("*.yaml")):
        for nome in sorted(set(PADRAO_SECRET.findall(
                arq.read_text(encoding="utf-8", errors="replace")))):
            uso.setdefault(nome, []).append(arq.name)
    return uso


def carregar_inventario(raiz=RAIZ):
    caminho = Path(raiz) / "guardiao" / "inventario.json"
    if not caminho.exists():
        return {}
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    return dados.get("secrets", {})


def classificar(expira, hoje):
    """(faixa, dias_restantes|None). expira: 'AAAA-MM-DD' ou None."""
    if not expira:
        return "desconhecida", None
    faltam = (date.fromisoformat(expira) - hoje).days
    if faltam < 0:
        return "vencido", faltam
    if faltam <= 7:
        return "critico_7d", faltam
    if faltam <= 30:
        return "aviso_30d", faltam
    return "ok", faltam


def cruzar(uso, inventario, hoje):
    """Linhas do inventário completo + alertas acionáveis."""
    linhas, alertas = [], []
    nomes = sorted(set(uso) | set(inventario))
    for nome in nomes:
        entrada = inventario.get(nome)
        workflows = uso.get(nome, [])
        manual = bool(entrada and entrada.get("manual"))
        if entrada is None:
            linhas.append({"nome": nome, "faixa": "sem_inventario",
                           "expira": None, "dias": None,
                           "workflows": workflows, "nota": ""})
            alertas.append(f"{nome}: secret usado em "
                           f"{len(workflows)} workflow(s) sem entrada "
                           f"no inventário — registrar expiração")
            continue
        faixa, dias = classificar(entrada.get("expira"), hoje)
        if not workflows and not manual:
            faixa = "sem_uso"
            alertas.append(f"{nome}: no inventário mas nenhum "
                           f"workflow usa — remover ou conferir")
        linhas.append({"nome": nome, "faixa": faixa,
                       "expira": entrada.get("expira"), "dias": dias,
                       "workflows": workflows,
                       "nota": entrada.get("nota", "")})
        if faixa == "vencido":
            alertas.append(f"{nome}: VENCEU em {entrada['expira']} "
                           f"({-dias} dias atrás) — renovar")
        elif faixa in ("critico_7d", "aviso_30d"):
            alertas.append(f"{nome}: vence em {entrada['expira']} "
                           f"({dias} dias) — renovar")
    return linhas, alertas


def idade_do_banco(raiz=RAIZ):
    """Frescor a partir dos JSON públicos; limitação se ausentes."""
    raiz = Path(raiz)
    resultado = {"disponivel": False, "limitacao": None}
    caminho = raiz / "dados" / "validade.json"
    if not caminho.exists():
        resultado["limitacao"] = ("dados/validade.json ausente — sem "
                                  "idade pública do banco nesta corrida")
        return resultado
    try:
        v = json.loads(caminho.read_text(encoding="utf-8"))
    except (ValueError, OSError) as erro:
        resultado["limitacao"] = f"validade.json ilegível: {erro}"
        return resultado
    contagens = v.get("contagens", {})
    resultado.update({
        "disponivel": True,
        "gerado_em": v.get("gerado_em"),
        "total_fatos": v.get("total_fatos"),
        "fresco": contagens.get("fresco"),
        "vencendo": contagens.get("vencendo"),
        "vencido": contagens.get("vencido"),
        "sem_data": contagens.get("sem_data_verificacao"),
        "pct_dentro_da_validade": v.get("pct_dentro_da_validade"),
        "janelas_dias": v.get("janelas_dias", {}),
        "fato_mais_antigo": {
            k: (v.get("fato_mais_antigo") or {}).get(k)
            for k in ("categoria", "data_verificacao", "idade_dias")},
        "fila_revisita": len(v.get("fila_revisita") or []),
        "por_categoria": {
            cat: {k: d.get(k) for k in
                  ("fresco", "vencendo", "vencido",
                   "sem_data_verificacao")}
            for cat, d in (v.get("por_categoria") or {}).items()},
    })
    metricas = raiz / "dados" / "metricas.json"
    if metricas.exists():
        try:
            m = json.loads(metricas.read_text(encoding="utf-8"))
            resultado["pct_com_citacao_verbatim"] = \
                m.get("pct_com_citacao_verbatim")
        except (ValueError, OSError):
            pass
    return resultado


SIMBOLO = {"vencido": "🔴", "critico_7d": "🔴", "aviso_30d": "🟡",
           "ok": "🟢", "desconhecida": "⚪", "sem_inventario": "🟠",
           "sem_uso": "🟠"}


def montar_relatorio(linhas, alertas, banco, hoje):
    desconhecidas = [l for l in linhas if l["faixa"] == "desconhecida"]
    partes = [f"# Guardião — expirações e idade do banco ({hoje})", ""]
    if alertas:
        partes += ["## ⚠️ Alertas acionáveis", ""]
        partes += [f"- {a}" for a in alertas] + [""]
    else:
        partes += ["Sem alerta acionável: nada vencido, nada vencendo "
                   "em 30 dias, nenhuma deriva de inventário.", ""]
    partes += ["## Inventário de secrets (só nomes, nunca valores)", "",
               "| secret | expira | faixa | workflows | nota |",
               "|---|---|---|---|---|"]
    for l in linhas:
        partes.append(
            f"| {SIMBOLO[l['faixa']]} `{l['nome']}` "
            f"| {l['expira'] or 'desconhecida'} | {l['faixa']} "
            f"| {len(l['workflows'])} | {l['nota']} |")
    partes += ["",
               f"Expiração desconhecida: {len(desconhecidas)} de "
               f"{len(linhas)} — registrar em "
               f"`guardiao/inventario.json` quando souber (campo "
               f"`expira`, formato AAAA-MM-DD).", "",
               "## Idade do banco (dados públicos, sem cofre)", ""]
    if not banco["disponivel"]:
        partes.append(f"Limitação: {banco['limitacao']}.")
    else:
        antigo = banco["fato_mais_antigo"]
        partes += [
            f"- Fatos: {banco['total_fatos']} "
            f"(validade gerada em {banco['gerado_em']})",
            f"- Fresco {banco['fresco']} · vencendo "
            f"{banco['vencendo']} · vencido {banco['vencido']} · "
            f"sem data {banco['sem_data']}",
            f"- Dentro da validade: "
            f"{banco['pct_dentro_da_validade']}%",
            f"- Fato mais antigo: {antigo['idade_dias']} dias "
            f"({antigo['categoria']}, verificado em "
            f"{antigo['data_verificacao']})",
            f"- Fila de revisita: {banco['fila_revisita']} fato(s)",
            f"- Janelas por categoria (dias): "
            f"{json.dumps(banco['janelas_dias'], ensure_ascii=False)}",
        ]
        if banco.get("pct_com_citacao_verbatim") is not None:
            partes.append("- Com citação verbatim: "
                          f"{banco['pct_com_citacao_verbatim']}%")
    partes.append("")
    return "\n".join(partes)


def main(raiz=RAIZ, hoje=None):
    hoje = hoje or datetime.now(JST).date()
    uso = varrer_workflows(raiz)
    inventario = carregar_inventario(raiz)
    linhas, alertas = cruzar(uso, inventario, hoje)
    banco = idade_do_banco(raiz)
    relatorio = montar_relatorio(linhas, alertas, banco, hoje)
    pasta = Path(raiz) / "guardiao"
    pasta.mkdir(exist_ok=True)
    (pasta / "relatorio.md").write_text(relatorio, encoding="utf-8")
    estado = {"verde": not alertas, "data": str(hoje),
              "alertas": alertas,
              "total_secrets": len(linhas),
              "desconhecidas": sum(1 for l in linhas
                                   if l["faixa"] == "desconhecida"),
              "banco": banco}
    (pasta / "estado.json").write_text(
        json.dumps(estado, ensure_ascii=False, indent=1),
        encoding="utf-8")
    print(relatorio)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
