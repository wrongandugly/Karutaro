#!/usr/bin/env python3
"""GENEALOGIA — Peça 7 do braço de dados da Againdex (modelo Scale).

Robô de genealogia dos dados (data lineage): constrói o ÍNDICE
REVERSO de procedência do braço — dada uma página-fonte (URL),
responde o que nasceu dela: quais fatos do dataset foram
extraídos daquela página, quais fichas usam esses fatos, quais
conjuntos (dataset/benchmark/amostra) incluem essas informações
e quais métricas do painel são específicas daquela origem.
É a base da análise de impacto (dados/impacto.py): quando uma
página muda, é este índice que diz o que depende dela.

REGRA DE OURO (a mesma do braço inteiro): ligação só existe
quando o registro de origem CARREGA o campo. Nada de ligar por
nome parecido, vizinhança ou chute:
  - fato ↔ página: o campo `url` gravado na linha do dataset;
  - pergunta ↔ fato: o par (resposta_referencia, url) que o
    gerador grava em cada pergunta é exatamente o (fato, url)
    da linha do dataset — ligação por igualdade de campo
    gravado;
  - fato ↔ ficha: a ficha de origem (entrada do facts.json,
    estação de onda do diretório, ficha de hotel da análise)
    casa por (url gravada + nome gravado no prefixo do fato) —
    a mesma construção que o empacotador fez ao montar a
    linha; a ficha de hotel casa pela reconstrução exata da
    linha que o empacotador monta (nome + período + preço
    gravados na ficha);
  - fato ↔ arquivo-fonte (estatística oficial e-Stat/MAFF/
    ANRE): os fatos de precos-varejo.json / indice-vida.json
    nascem SEM url por desenho do empacotador (a procedência
    é a fonte nomeada + a data); a ligação com o arquivo de
    origem é pela reconstrução exata da linha a partir dos
    campos gravados nesses arquivos.
Fato que não casa com nenhuma origem por campo gravado entra
em `sem_ligacao`, contado e listado com o motivo — nunca
maquiado, nunca ligado por aproximação.

O índice é DERIVADO: regenerado a cada corrida a partir dos
artefatos, nunca editado à mão.

Zero chamada de IA/olho: código determinístico puro.
Rodar: python3 -m dados.genealogia (da raiz do repo, depois
do empacotador/gerador/painel/validade).
"""

import json
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

from dados.empacotador import MESES_PT, _mes_pt
from dados.nomes import nome_lixo

JST = timezone(timedelta(hours=9))

MOTIVOS = {
    "sem_url_sem_origem": (
        "fato sem url e sem origem identificável por campo "
        "gravado (nenhuma ficha reivindica a linha e nenhuma "
        "reconstrução de arquivo-fonte casa com ela)"),
    "url_sem_ficha": (
        "fato com url, mas nenhuma ficha dos arquivos-fonte "
        "(facts.json, ondas do diretório, fichas da análise) "
        "casa com (url + nome) gravados"),
}


# ---------- leitura tolerante ----------

def _ler_json(caminho):
    try:
        return json.loads(Path(caminho).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _ler_jsonl(caminho):
    try:
        return [json.loads(l) for l in
                Path(caminho).read_text(
                    encoding="utf-8").splitlines() if l.strip()]
    except (OSError, ValueError):
        return None


def _data(texto):
    return (texto or "")[:10]


# ---------- reivindicação de origem (campo gravado, nunca chute) --

def _reivindicacoes(fontes):
    """Monta as regras de reivindicação a partir das fontes.

    Devolve (prefixos, exatos, fichas):
      prefixos: lista de (url, prefixo_do_fato, ficha_id,
                arquivo_origem) — casa fato por (url igual +
                fato começando com "<nome> — "), a construção
                que o empacotador fez;
      exatos: dict fato -> set de origens ("ficha:<id>" ou
                "arquivo:<arquivo>") — casa pela reconstrução
                exata da linha (hotéis da análise e estatísticas
                oficiais);
      fichas: dict ficha_id -> arquivo_origem, de TODAS as
                fichas lidas (para contar as que não
                reivindicaram fato nenhum).
    """
    prefixos = []
    exatos = {}
    fichas = {}

    def exato(fato, origem):
        if fato:
            exatos.setdefault(fato, set()).add(origem)

    # --- facts.json: uma entrada = uma ficha de lugar ---
    for e in fontes.get("facts") or []:
        nome = (e.get("name") or "").strip()
        url = e.get("url") or ""
        if not nome or not url or not _data(e.get("read_at")):
            continue
        if nome_lixo(nome):
            continue  # quarentena do empacotador: nada entra
        fid = f"facts.json::{nome}"
        fichas[fid] = "facts.json"
        prefixos.append((url, f"{nome} — ", fid, "facts.json"))

    # --- ondas do diretório: uma estação = uma ficha ---
    for arquivo, onda in fontes.get("waves") or []:
        data_onda = _data(onda.get("gerado_em"))
        for st in onda.get("stations") or []:
            nome = (st.get("name") or "").strip()
            url = st.get("source") or ""
            data = _data(st.get("lido_em")) or data_onda
            if not nome or not url or not data:
                continue
            if nome_lixo(nome):
                continue
            fid = f"diretorio/{arquivo}::{nome}"
            fichas[fid] = f"diretorio/{arquivo}"
            prefixos.append(
                (url, f"{nome} — ", fid, f"diretorio/{arquivo}"))

    # --- análise: uma ficha de hotel; a linha do dataset é
    # reconstruída exatamente como o empacotador a monta ---
    for rel, d in fontes.get("analise") or []:
        ota = d.get("ota") or {}
        candidatos = [((ota.get(k) or {}).get("nome") or "").strip()
                      for k in ("jalan", "rakuten")]
        nome = next((n for n in candidatos
                     if n and not nome_lixo(n)), None)
        preco = d.get("preco_min_pessoa")
        data = _data(d.get("gerado_em"))
        if not nome or not preco or not data:
            continue
        fid = rel
        fichas[fid] = rel
        periodo = f"{MESES_PT[int(data[5:7])]} de {int(data[:4])}"
        exato(f"{nome} — preço de hospedagem (mínimo por "
              f"pessoa) em {periodo}: ¥{preco:,.0f}",
              f"ficha:{fid}")

    # --- precos-varejo.json: estatística oficial, sem url por
    # desenho; origem = o arquivo, pela linha reconstruída ---
    for e in fontes.get("precos") or []:
        periodo = _mes_pt(e.get("mes"))
        area = e.get("area") or ""
        unidades = {}
        for p in e.get("precos") or []:
            unidades[p.get("item")] = p.get("unidade")

        def fato_preco(lugar, item, valor):
            rotulo = item + (f" ({unidades.get(item)})"
                             if unidades.get(item) else "")
            return (f"{lugar} — preço de {rotulo} em "
                    f"{periodo}: ¥{valor:,.0f}")

        for p in e.get("precos") or []:
            if p.get("preco_yen") is None or not area:
                continue
            exato(fato_preco(area, p.get("item"),
                             p.get("preco_yen")),
                  "arquivo:precos-varejo.json")
        for cidade, itens in (e.get("cidades") or {}).items():
            for item, valor in itens.items():
                if valor is None:
                    continue
                exato(fato_preco(cidade, item, valor),
                      "arquivo:precos-varejo.json")

    # --- indice-vida.json: idem (MAFF/ANRE) ---
    for e in fontes.get("indice") or []:
        arroz = e.get("arroz") or {}
        semana = arroz.get("semana") or ""
        for chave, rotulo in (("preco_5kg", "arroz 5kg"),
                              ("marca_5kg", "arroz de marca 5kg"),
                              ("mistura_5kg",
                               "arroz mistura 5kg")):
            if arroz.get(chave) is not None:
                exato(f"Japão (nacional) — preço de {rotulo} "
                      f"em {semana}: ¥{arroz[chave]:,.0f}",
                      "arquivo:indice-vida.json")
        comb = e.get("combustivel_saitama") or {}
        lev = comb.get("levantamento") or ""
        for chave, rotulo in (("gasolina_l", "gasolina (1L)"),
                              ("diesel_l", "diesel (1L)"),
                              ("haioku_l",
                               "gasolina premium (1L)"),
                              ("lampiao_18l", "querosene (18L)"),
                              ("lampiao_entrega_18l",
                               "querosene entregue (18L)")):
            if comb.get(chave) is not None:
                exato(f"Saitama — preço de {rotulo} em {lev}: "
                      f"¥{comb[chave]:,.1f}",
                      "arquivo:indice-vida.json")

    return prefixos, exatos, fichas


# ---------- indexação ----------

def indexar(linhas, perguntas_b, perguntas_a, fontes, painel):
    """Monta (indice_por_url, cobertura) só com campos gravados.

    linhas: linhas do dataset; perguntas_b/perguntas_a: linhas
    do benchmark/amostra; fontes: dict de _carregar_fontes;
    painel: painel-qualidade.json (ou None)."""
    prefixos, exatos, fichas_todas = _reivindicacoes(fontes)
    por_url_prefixo = {}
    for url, prefixo, fid, arquivo in prefixos:
        por_url_prefixo.setdefault(url, []).append(
            (prefixo, fid, arquivo))

    metricas = ((painel or {}).get("metricas") or {})
    rotulo_por_fonte = {}
    for m in metricas.values():
        if isinstance(m, dict) and m.get("rotulo"):
            rotulo_por_fonte.setdefault(
                m.get("fonte_arquivo"), []).append(m["rotulo"])

    chaves_dataset = {(l["fato"], l.get("url") or "")
                      for l in linhas}

    indice = {}
    sem_ligacao = []
    com_cadeia = 0
    fichas_usadas = set()
    arquivos_por_url = {}

    def entrada(url):
        return indice.setdefault(url, {
            "fatos": [], "fichas": [], "datasets": [],
            "perguntas_benchmark": [], "perguntas_amostra": [],
            "metricas_painel": []})

    for l in linhas:
        fato = l["fato"]
        url = l.get("url") or ""
        origens = set(exatos.get(fato) or ())
        if url:
            for prefixo, fid, arquivo in \
                    por_url_prefixo.get(url, []):
                if fato.startswith(prefixo):
                    origens.add(f"ficha:{fid}")
        fichas_do_fato = sorted(
            o[len("ficha:"):] for o in origens
            if o.startswith("ficha:"))
        arquivos_do_fato = sorted(
            o[len("arquivo:"):] for o in origens
            if o.startswith("arquivo:"))
        if origens:
            com_cadeia += 1
        else:
            sem_ligacao.append({
                "fato": fato, "url": url,
                "categoria": l.get("categoria"),
                "motivo": ("url_sem_ficha" if url
                           else "sem_url_sem_origem")})
        fichas_usadas.update(fichas_do_fato)
        if url:
            e = entrada(url)
            e["fatos"].append(fato)
            for fid in fichas_do_fato:
                if fid not in e["fichas"]:
                    e["fichas"].append(fid)
            arquivos = arquivos_por_url.setdefault(url, set())
            arquivos.update(arquivos_do_fato)
            for fid in fichas_do_fato:
                arquivos.add(fichas_todas[fid])

    def liga_perguntas(perguntas, campo):
        ligadas = 0
        ligadas_sem_url = 0
        orfas = []
        for q in perguntas:
            chave = (q.get("resposta_referencia"),
                     q.get("url") or "")
            if chave not in chaves_dataset:
                orfas.append(q.get("pergunta"))
                continue
            ligadas += 1
            if not chave[1]:
                ligadas_sem_url += 1
                continue
            e = entrada(chave[1])
            if q.get("pergunta") not in e[campo]:
                e[campo].append(q.get("pergunta"))
        return ligadas, ligadas_sem_url, orfas

    lb, lb_sem_url, orfas_b = liga_perguntas(
        perguntas_b, "perguntas_benchmark")
    la, la_sem_url, orfas_a = liga_perguntas(
        perguntas_a, "perguntas_amostra")

    for url, e in indice.items():
        e["fatos"].sort()
        e["fichas"].sort()
        conjuntos = {"dados/dataset-v1.jsonl"}
        if e["perguntas_benchmark"]:
            conjuntos.add("dados/benchmark-v1.jsonl")
        if e["perguntas_amostra"]:
            conjuntos.add("dados/amostra-50.jsonl")
        e["datasets"] = sorted(conjuntos)
        mets = []
        for arquivo in sorted(arquivos_por_url.get(url, ())):
            for rotulo in rotulo_por_fonte.get(arquivo, []):
                if rotulo not in mets:
                    mets.append(rotulo)
        e["metricas_painel"] = mets

    total = len(linhas)
    cobertura = {
        "total_fatos": total,
        "fatos_com_cadeia_completa": com_cadeia,
        "cobertura_cadeia_pct": (
            round(100.0 * com_cadeia / total, 1) if total
            else None),
        "fatos_sem_ligacao": len(sem_ligacao),
        "sem_ligacao_por_motivo": dict(Counter(
            s["motivo"] for s in sem_ligacao)),
        "urls_indexadas": len(indice),
        "fichas_indexadas": len(fichas_usadas),
        "fichas_lidas_sem_fato_no_dataset": len(
            set(fichas_todas) - fichas_usadas),
        "perguntas_benchmark": {
            "total": len(perguntas_b),
            "ligadas": lb,
            "ligadas_a_fato_sem_url": lb_sem_url,
            "sem_ligacao": len(orfas_b),
            "sem_ligacao_lista": orfas_b},
        "perguntas_amostra": {
            "total": len(perguntas_a),
            "ligadas": la,
            "ligadas_a_fato_sem_url": la_sem_url,
            "sem_ligacao": len(orfas_a),
            "sem_ligacao_lista": orfas_a},
        "metricas_painel_ligadas_a_alguma_url": sum(
            1 for e in indice.values() if e["metricas_painel"]),
        "nota_metricas": (
            "metricas_painel por URL só lista métricas cuja "
            "fonte_arquivo é o arquivo-origem dos fatos daquela "
            "URL; as métricas agregadas do braço (dataset, "
            "benchmark, painel) não são específicas de uma "
            "página e aparecem no relatório de impacto, não "
            "aqui."),
    }
    return indice, cobertura, sem_ligacao


# ---------- montagem ----------

def _carregar_fontes(raiz):
    fontes = {"facts": _ler_json(raiz / "facts.json") or [],
              "waves": [], "analise": [],
              "precos": _ler_json(raiz / "precos-varejo.json")
              or [],
              "indice": _ler_json(raiz / "indice-vida.json")
              or []}
    lidas = [{"arquivo": "facts.json",
              "itens": len(fontes["facts"])}]
    for caminho in sorted((raiz / "diretorio").glob("wave-*.json")):
        onda = _ler_json(caminho)
        if onda is not None:
            fontes["waves"].append((caminho.name, onda))
            lidas.append({"arquivo": f"diretorio/{caminho.name}",
                          "itens": len(onda.get("stations")
                                       or [])})
    base = raiz / "analise" / "fatos"
    if base.exists():
        for caminho in sorted(base.glob("*/*.json")):
            d = _ler_json(caminho)
            if d is not None:
                rel = (f"analise/fatos/{caminho.parent.name}/"
                       f"{caminho.name}")
                fontes["analise"].append((rel, d))
                lidas.append({"arquivo": rel, "itens": 1})
    lidas.append({"arquivo": "precos-varejo.json",
                  "itens": len(fontes["precos"])})
    lidas.append({"arquivo": "indice-vida.json",
                  "itens": len(fontes["indice"])})
    return fontes, lidas


def montar(raiz):
    """Monta o índice de genealogia do banco sob `raiz`."""
    raiz = Path(raiz)
    linhas = _ler_jsonl(raiz / "dados" / "dataset-v1.jsonl")
    if linhas is None:
        raise ValueError("dados/dataset-v1.jsonl ilegível")
    perguntas_b = _ler_jsonl(
        raiz / "dados" / "benchmark-v1.jsonl") or []
    perguntas_a = _ler_jsonl(
        raiz / "dados" / "amostra-50.jsonl") or []
    painel = _ler_json(raiz / "dados" / "painel-qualidade.json")
    fontes, lidas = _carregar_fontes(raiz)
    indice, cobertura, sem_ligacao = indexar(
        linhas, perguntas_b, perguntas_a, fontes, painel)
    return {
        "robo": "genealogia",
        "gerado_em": datetime.now(JST).isoformat(
            timespec="seconds"),
        "regra": (
            "Ligação só com campo gravado: fato↔página pelo "
            "campo url da linha; pergunta↔fato pelo par "
            "(resposta_referencia, url) que o gerador grava; "
            "fato↔ficha por (url + nome) da ficha de origem ou "
            "pela reconstrução exata da linha; fato↔arquivo-"
            "fonte (estatística oficial, que nasce sem url) "
            "pela reconstrução exata da linha. Nada é ligado "
            "por nome parecido ou chute — o que não casa por "
            "campo gravado está em sem_ligacao, contado e "
            "listado com o motivo."),
        "fontes_lidas": lidas,
        "motivos_sem_ligacao": MOTIVOS,
        "cobertura": cobertura,
        "sem_ligacao": sem_ligacao,
        "indice": indice,
    }


def main():
    base = Path(__file__).resolve().parent
    raiz = base.parent
    try:
        rel = montar(raiz)
    except (OSError, ValueError) as e:
        print(f"GENEALOGIA: entrada ilegível: {e}")
        return 1
    (base / "genealogia.json").write_text(
        json.dumps(rel, ensure_ascii=False, indent=1),
        encoding="utf-8")
    cob = rel["cobertura"]
    print(f"GENEALOGIA OK: {cob['total_fatos']} fatos — "
          f"cadeia completa {cob['fatos_com_cadeia_completa']} "
          f"({cob['cobertura_cadeia_pct']}%) · "
          f"sem ligação {cob['fatos_sem_ligacao']} "
          f"{cob['sem_ligacao_por_motivo']} · "
          f"{cob['urls_indexadas']} URLs indexadas · "
          f"{cob['fichas_indexadas']} fichas ligadas · "
          f"benchmark {cob['perguntas_benchmark']['ligadas']}/"
          f"{cob['perguntas_benchmark']['total']} ligadas · "
          f"amostra {cob['perguntas_amostra']['ligadas']}/"
          f"{cob['perguntas_amostra']['total']} ligadas — "
          "genealogia.json gravado.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
