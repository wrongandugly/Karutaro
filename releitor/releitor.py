#!/usr/bin/env python3
"""Releitor de frescor — o laço de releitura que faltava na frota.

O guardião mede a idade do banco e o robô de validade monta a
fila de revisita (dados/validade.json -> fila_revisita), mas
ninguém relia a fonte. Este robô fecha o laço, em MODO SEGURO:

1) CANDIDATOS: fatos vencidos (fila_revisita pública) e, quando
   dados/dataset-v1.jsonl está presente no checkout, também os
   vencendo (>= 80% da janela), calculados com as MESMAS janelas
   de dados/validade.py. Preço velho primeiro: categoria
   preco_datado na frente, depois mais dias vencido primeiro.
   Limitação declarada: sem o dataset local, a lista pública só
   expõe vencidos — vencendo entra na fila quando vence (ou
   quando a validade passar a publicar a lista).
2) RELEITURA: relê a URL oficial pela escada existente
   (analise/motor/busca.py::buscar — direto/Jina/Arquivo), com
   teto de chamadas por corrida (RELEITOR_CAP, padrão 20) e uma
   busca por URL (fatos da mesma página reusam o texto).
3) VEREDITO determinístico, sem olho e sem chute. A âncora de
   conferência é, nesta ordem: a citação verbatim do fato
   (quando o dataset local a traz) ou os valores em ¥ escritos
   no próprio fato. Resultados possíveis (PROPOSTAS, nunca
   escrita no banco nesta v1):
     - confirmar: âncora inteira presente na página relida ->
       proposta de atualizar data_verificacao para hoje.
     - revisar_valor: valor ¥ do fato sumiu da página, mas a
       página mostra outros valores ¥ -> proposta com a
       evidência listada; o valor novo NÃO é escolhido por
       regra (quem decide é o Jarbas/olho) e até lá o fato
       fica NÃO DIZ registrado.
     - nao_diz: busca falhou, âncora ausente, ou fato sem
       âncora verificável -> NÃO DIZ com o motivo gravado.
       Dúvida nunca vira confirmação.
4) SAÍDA: releitor/propostas.json + relatorio.md + estado.json.
   O workflow mantém UMA issue viva [releitor] enquanto houver
   proposta pendente e a fecha quando a fila zerar. O banco
   (dataset/validade) NÃO é reescrito por este robô na v1 —
   aplicar proposta é passo separado, com aval.

Sai 0 sempre que conseguiu relatar (quem abre issue é o
workflow); limitação de entrada vira registro, não exceção.
"""
import html
import json
import os
import re
import sys
from datetime import datetime, date, timezone, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
JST = timezone(timedelta(hours=9))
CAP_PADRAO = 20

# Janelas espelhadas de dados/validade.py (fonte da verdade lá;
# aqui só para classificar vencendo quando o dataset está local).
JANELAS_DIAS = {"preco_datado": 30, "politica_local": 180,
                "nao_diz": 180, "fato_estacao": 365,
                "procedimento": 365}
JANELA_DESCONHECIDA_DIAS = 30

PADRAO_IENE = re.compile(r"[¥￥]\s?([0-9][0-9,]*)")
PADRAO_TAG = re.compile(r"<[^>]+>")
PADRAO_ESPACO = re.compile(r"\s+")


def normalizar(texto):
    """Texto comparável: sem tags, entidades resolvidas, espaços
    colapsados, largura cheia -> meia (¥/números inclusos)."""
    if not texto:
        return ""
    t = PADRAO_TAG.sub(" ", str(texto))
    t = html.unescape(t)
    t = t.translate({0xFF10 + i: 0x30 + i for i in range(10)})
    t = t.replace("￥", "¥").replace("，", ",").replace("　", " ")
    return PADRAO_ESPACO.sub(" ", t).strip()


def valores_iene(texto):
    """Valores ¥ como inteiros, na ordem, sem repetir."""
    vistos, saida = set(), []
    for bruto in PADRAO_IENE.findall(normalizar(texto)):
        valor = int(bruto.replace(",", ""))
        if valor not in vistos:
            vistos.add(valor)
            saida.append(valor)
    return saida


def _parse_data(texto):
    try:
        return date.fromisoformat(str(texto)[:10])
    except (ValueError, TypeError):
        return None


def candidatos_da_validade(raiz=RAIZ):
    """Vencidos da fila pública. (lista, limitação|None)"""
    caminho = Path(raiz) / "dados" / "validade.json"
    if not caminho.exists():
        return [], "dados/validade.json ausente no checkout"
    try:
        v = json.loads(caminho.read_text(encoding="utf-8"))
    except (ValueError, OSError) as erro:
        return [], f"validade.json ilegível: {erro}"
    lista = []
    for item in v.get("fila_revisita") or []:
        lista.append({
            "fato": item.get("fato"), "categoria": item.get("categoria"),
            "fonte": item.get("fonte"), "url": item.get("url"),
            "data_verificacao": item.get("data_verificacao"),
            "citacao": item.get("citacao"),
            "estado": "vencido",
            "dias_vencido": item.get("dias_vencido") or 0,
            "pagina_alterada": item.get("pagina_alterada"),
        })
    return lista, None


def candidatos_do_dataset(raiz=RAIZ, hoje=None):
    """Vencendo+vencidos do dataset local, com citação.
    (lista|None, limitação|None) — None = dataset ausente."""
    caminho = Path(raiz) / "dados" / "dataset-v1.jsonl"
    if not caminho.exists():
        return None, ("dataset-v1.jsonl fora do checkout: só "
                      "vencidos da fila pública; vencendo não "
                      "listado publicamente")
    hoje = hoje or datetime.now(JST).date()
    lista = []
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        if not linha.strip():
            continue
        try:
            f = json.loads(linha)
        except ValueError:
            continue
        dv = _parse_data(f.get("data_verificacao"))
        if dv is None:
            continue  # sem data é classe do robô de validade
        janela = JANELAS_DIAS.get(f.get("categoria"),
                                  JANELA_DESCONHECIDA_DIAS)
        idade = (hoje - dv).days
        if idade >= janela:
            estado = "vencido"
        elif idade >= 0.8 * janela:
            estado = "vencendo"
        else:
            continue
        lista.append({
            "fato": f.get("fato"), "categoria": f.get("categoria"),
            "fonte": f.get("fonte"), "url": f.get("url"),
            "data_verificacao": f.get("data_verificacao"),
            "citacao": f.get("citacao"), "estado": estado,
            "dias_vencido": idade - janela,
            "pagina_alterada": None,
        })
    return lista, None


def ordenar(candidatos):
    """Preço velho primeiro; página alterada pula; mais vencido
    primeiro; desempate determinístico pelo fato."""
    return sorted(candidatos, key=lambda c: (
        0 if c.get("categoria") == "preco_datado" else 1,
        0 if c.get("pagina_alterada") else 1,
        0 if c.get("estado") == "vencido" else 1,
        -(c.get("dias_vencido") or 0),
        str(c.get("fato"))))


def julgar(candidato, texto_pagina, hoje):
    """Veredito determinístico sobre a página relida.

    texto_pagina None = busca falhou (motivo vem em 'erro_busca'
    do chamador). Devolve a proposta completa."""
    base = {k: candidato.get(k) for k in (
        "fato", "categoria", "fonte", "url", "data_verificacao",
        "estado", "dias_vencido")}
    base["releitura_em"] = hoje.isoformat()
    if texto_pagina is None:
        base.update(veredito="nao_diz",
                    motivo=candidato.get("erro_busca")
                    or "busca_falhou")
        return base
    pagina = normalizar(texto_pagina)
    citacao = normalizar(candidato.get("citacao"))
    if citacao:
        if citacao in pagina:
            base.update(veredito="confirmar", ancora="citacao",
                        motivo="citação verbatim presente na "
                               "página relida",
                        proposta={"data_verificacao": hoje.isoformat()})
        else:
            base.update(veredito="nao_diz", ancora="citacao",
                        motivo="citação verbatim ausente da página "
                               "relida (página mudou ou saiu)")
        return base
    valores = valores_iene(candidato.get("fato"))
    if not valores:
        base.update(veredito="nao_diz", ancora=None,
                    motivo="sem_ancora: fato sem citação pública "
                           "e sem valor ¥ conferível por regra")
        return base
    na_pagina = set(valores_iene(pagina))
    presentes = [v for v in valores if v in na_pagina]
    ausentes = [v for v in valores if v not in na_pagina]
    if not ausentes:
        base.update(veredito="confirmar", ancora="valor_iene",
                    motivo=f"valor(es) ¥ {presentes} presentes na "
                           f"página relida",
                    proposta={"data_verificacao": hoje.isoformat()})
    elif na_pagina:
        base.update(veredito="revisar_valor", ancora="valor_iene",
                    motivo=f"valor(es) ¥ {ausentes} ausentes da "
                           f"página relida; NÃO DIZ até decisão",
                    evidencia={"valores_na_pagina":
                               sorted(na_pagina)[:20]})
    else:
        base.update(veredito="nao_diz", ancora="valor_iene",
                    motivo=f"valor(es) ¥ {ausentes} ausentes e "
                           f"nenhum valor ¥ na página relida")
    return base


def _buscar_padrao(url):
    """Escada existente da casa. Import preguiçoso: a suíte roda
    sem rede e sem importar o motor."""
    if str(RAIZ) not in sys.path:
        sys.path.insert(0, str(RAIZ))
    from analise.motor.busca import buscar
    return buscar(url)["texto"]


def reler(candidatos, hoje, cap=CAP_PADRAO, buscar=None):
    """Relê até `cap` URLs distintas; o resto fica registrado
    como nao_diz/cap_excedido (nunca some em silêncio)."""
    buscar = buscar or _buscar_padrao
    cache, propostas, chamadas = {}, [], 0
    for cand in ordenar(candidatos):
        url = cand.get("url")
        if not url:
            propostas.append(julgar(
                dict(cand, erro_busca="sem_url"), None, hoje))
            continue
        if url not in cache:
            if chamadas >= cap:
                cache[url] = (None, "cap_excedido")
            else:
                chamadas += 1
                try:
                    cache[url] = (buscar(url), None)
                except Exception as erro:  # BuscaFalhou e afins
                    cache[url] = (None,
                                  f"busca_falhou: {erro}"[:200])
        texto, erro = cache[url]
        propostas.append(julgar(
            dict(cand, erro_busca=erro), texto, hoje))
    return propostas, chamadas


def montar_relatorio(propostas, meta, hoje):
    cont = {}
    for p in propostas:
        cont[p["veredito"]] = cont.get(p["veredito"], 0) + 1
    partes = [f"# Releitor de frescor — propostas ({hoje})", "",
              "Modo seguro: este robô **não reescreve o banco**. "
              "Cada linha é uma proposta com evidência; aplicar é "
              "passo separado, com aval. Dúvida = NÃO DIZ "
              "registrado, nunca confirmação.", "",
              f"- Candidatos: {meta['candidatos']} "
              f"(vencidos {meta['vencidos']} · vencendo "
              f"{meta['vencendo']})",
              f"- Chamadas de busca: {meta['chamadas']}/"
              f"{meta['cap']} (teto por corrida)",
              f"- Confirmar: {cont.get('confirmar', 0)} · "
              f"revisar valor: {cont.get('revisar_valor', 0)} · "
              f"NÃO DIZ: {cont.get('nao_diz', 0)}"]
    if meta.get("limitacao"):
        partes.append(f"- Limitação: {meta['limitacao']}")
    partes.append("")
    if not propostas:
        partes += ["Fila vazia: nenhum fato vencido/vencendo para "
                   "reler nesta corrida. Banco dentro da "
                   "validade.", ""]
    for p in propostas:
        icone = {"confirmar": "🟢", "revisar_valor": "🟡",
                 "nao_diz": "⚪"}[p["veredito"]]
        partes += [
            f"## {icone} {p['veredito']} — {p['categoria']} "
            f"({p['estado']}, verificado em "
            f"{p['data_verificacao']})",
            f"- Fato: {p['fato']}",
            f"- Fonte: {p['fonte']} · {p['url']}",
            f"- Motivo: {p['motivo']}"]
        if p.get("proposta"):
            partes.append(
                f"- Proposta: data_verificacao -> "
                f"{p['proposta']['data_verificacao']}")
        if p.get("evidencia"):
            partes.append(
                f"- Evidência (valores ¥ na página): "
                f"{p['evidencia']['valores_na_pagina']}")
        partes.append("")
    return "\n".join(partes)


def main(raiz=RAIZ, hoje=None, cap=None, buscar=None):
    raiz = Path(raiz)
    hoje = hoje or datetime.now(JST).date()
    if cap is None:
        cap = int(os.environ.get("RELEITOR_CAP", CAP_PADRAO))
    do_dataset, limitacao = candidatos_do_dataset(raiz, hoje)
    if do_dataset is not None:
        candidatos = do_dataset
    else:
        candidatos, lim2 = candidatos_da_validade(raiz)
        limitacao = "; ".join(x for x in (limitacao, lim2) if x) \
            or None
    propostas, chamadas = reler(candidatos, hoje, cap=cap,
                                buscar=buscar)
    meta = {"candidatos": len(candidatos),
            "vencidos": sum(1 for c in candidatos
                            if c["estado"] == "vencido"),
            "vencendo": sum(1 for c in candidatos
                            if c["estado"] == "vencendo"),
            "chamadas": chamadas, "cap": cap,
            "limitacao": limitacao}
    pasta = raiz / "releitor"
    pasta.mkdir(exist_ok=True)
    (pasta / "propostas.json").write_text(json.dumps(
        {"gerado_em": datetime.now(JST).isoformat(
            timespec="seconds"),
         "modo": "seguro_propostas", "meta": meta,
         "propostas": propostas},
        ensure_ascii=False, indent=1), encoding="utf-8")
    (pasta / "relatorio.md").write_text(
        montar_relatorio(propostas, meta, hoje), encoding="utf-8")
    estado = {"data": hoje.isoformat(), "modo": "seguro_propostas",
              "pendentes": len(propostas), **meta,
              "vereditos": {v: sum(1 for p in propostas
                                   if p["veredito"] == v)
                            for v in ("confirmar", "revisar_valor",
                                      "nao_diz")}}
    (pasta / "estado.json").write_text(
        json.dumps(estado, ensure_ascii=False, indent=1),
        encoding="utf-8")
    print(f"RELEITOR: {meta['candidatos']} candidato(s), "
          f"{chamadas} chamada(s), vereditos "
          f"{estado['vereditos']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
