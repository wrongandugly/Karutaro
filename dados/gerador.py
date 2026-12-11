#!/usr/bin/env python3
"""GERADOR — Peça 2 do braço de dados da Againdex (modelo Scale).

Fábrica do benchmark "Japan Ground Truth": monta as perguntas
SOMENTE a partir de dados/dataset-v1.jsonl (a saída do empacotador).
Nenhum fato, preço ou citação nasce aqui — pergunta cuja resposta
não está no dataset, com procedência, não é gerada.

Alvo: 300 perguntas —
  120 politica_local · 80 preco_datado · 60 fato_estacao ·
   40 nao_diz (a resposta certa é "a fonte oficial não diz";
   é a categoria que mede alucinação — modelo que inventa, erra).

Se o banco não enche uma categoria honestamente, o gerador gera
menos e REGISTRA a falta em dados/benchmark-resumo.json.
Nunca inventa para fechar a conta.

Também escreve dados/amostra-50.jsonl: a amostra grátis de 50
perguntas (mix proporcional das categorias), sorteada de forma
determinística (passos uniformes sobre a lista ordenada).

Zero chamada de IA/olho: código determinístico puro.
Rodar: python3 -m dados.gerador (da raiz do repo, depois do
empacotador).
"""

import hashlib
import json
import re
from pathlib import Path

from dados.empacotador import segundo_a_fonte
from dados.nomes import nome_lixo

ALVOS = {"politica_local": 120, "preco_datado": 80,
         "fato_estacao": 60, "nao_diz": 40}
DIFICULDADE = {"politica_local": "media", "preco_datado": "media",
               "fato_estacao": "baixa", "nao_diz": "alta"}
# mix da amostra de 50 (proporcional aos alvos, arredondado)
AMOSTRA_MIX = {"politica_local": 20, "preco_datado": 13,
               "fato_estacao": 10, "nao_diz": 7}

_RE_FATO = re.compile(r"^(.*?) — (.*?): (.*)$", re.S)
_RE_PRECO = re.compile(r"^preço de (.*?) em (.*?)$", re.S)


def _partes(fato):
    m = _RE_FATO.match(fato or "")
    if not m:
        return None
    return m.group(1).strip(), m.group(2).strip(), m.group(3).strip()


def pergunta_de(linha):
    """Monta a pergunta a partir do fato canônico do dataset.
    Devolve None se o fato não segue o formato canônico."""
    partes = _partes(linha["fato"])
    if not partes:
        return None
    lugar, topico, _resposta = partes
    cat = linha["categoria"]
    if cat == "preco_datado":
        m = _RE_PRECO.match(topico)
        if not m:
            return None
        item, periodo = m.group(1), m.group(2)
        return (f"Quanto custava {item} em {lugar} em {periodo}, "
                "segundo a fonte oficial registrada?")
    if cat == "nao_diz":
        return (f"Segundo a fonte oficial, qual é a regra sobre "
                f"{topico} em {lugar}?")
    if cat == "politica_local":
        return (f"Segundo a fonte oficial, qual é a regra sobre "
                f"{topico} em {lugar}?")
    return (f"O que a fonte oficial registra sobre {topico} "
            f"em {lugar}?")


def _espalhadas(candidatas, alvo):
    """Escolha determinística e espalhada: ordena por fato e pega
    em passos uniformes, sem repetir (lugar, tópico)."""
    vistos = set()
    unicas = []
    for l in sorted(candidatas, key=lambda x: x["fato"]):
        p = _partes(l["fato"])
        chave = (p[0], p[1]) if p else l["fato"]
        if chave in vistos:
            continue
        vistos.add(chave)
        unicas.append(l)
    if len(unicas) <= alvo:
        return unicas
    passo = len(unicas) / alvo
    return [unicas[int(i * passo)] for i in range(alvo)]


def gerar(linhas, excluir=()):
    # excluir: perguntas já queimadas (leva v1 pública até
    # 2026-12-11) — a leva v2 nasce sem reusar nenhuma delas.
    """Devolve (perguntas, resumo) a partir das linhas do dataset."""
    por_cat = {c: [] for c in ALVOS}
    quar = {}
    ignoradas = 0
    segundo_ignoradas = 0
    nao_diz_com_veredito = 0
    # (lugar, tópico) com veredito afirmado em alguma fonte:
    # o NÃO DIZ de outra fonte não vira pergunta — a pergunta
    # é genérica ("segundo a fonte oficial...") e a resposta
    # "não diz" brigaria com o veredito que existe
    # (julgamento 2026-12-11)
    afirmados = set()
    for l in linhas:
        if l["categoria"] != "nao_diz":
            p = _partes(l["fato"])
            if p:
                afirmados.add((p[0], p[1]))
    for l in linhas:
        # camada SEGUNDO A FONTE não entra nos gabaritos
        # "segundo a fonte oficial" — ignorada e contada
        if segundo_a_fonte(l):
            segundo_ignoradas += 1
            continue
        if l["categoria"] == "nao_diz":
            p = _partes(l["fato"])
            if p and (p[0], p[1]) in afirmados:
                nao_diz_com_veredito += 1
                continue
        # defesa em profundidade: mesmo que um dataset antigo (ou
        # montado à mão) traga nome-lixo, ele não vira pergunta —
        # ignorado, contado e listado no resumo (nome_lixo)
        partes = _partes(l["fato"])
        motivo = nome_lixo(partes[0]) if partes else None
        if motivo:
            ignoradas += 1
            quar.setdefault(partes[0], motivo)
            continue
        if l["categoria"] in por_cat:
            if excluir and pergunta_de(l) in excluir:
                continue
            por_cat[l["categoria"]].append(l)
    # política e fato de estação só viram pergunta COM citação
    # verbatim (a resposta precisa ser conferível palavra por palavra)
    for cat in ("politica_local", "fato_estacao"):
        por_cat[cat] = [l for l in por_cat[cat] if l["citacao"].strip()]
    perguntas = []
    resumo = {"alvo_total": sum(ALVOS.values()), "por_categoria": {}}
    for cat, alvo in ALVOS.items():
        escolhidas = _espalhadas(por_cat[cat], alvo)
        feitas = []
        for l in escolhidas:
            q = pergunta_de(l)
            if q is None:
                continue
            feitas.append({
                "pergunta": q,
                "resposta_referencia": l["fato"],
                "citacao": l["citacao"],
                "fonte": l["fonte"],
                "url": l["url"],
                "data_verificacao": l["data_verificacao"],
                "categoria": cat,
                "dificuldade": DIFICULDADE[cat],
            })
        perguntas.extend(feitas)
        resumo["por_categoria"][cat] = {
            "alvo": alvo,
            "disponiveis_no_dataset": len(por_cat[cat]),
            "geradas": len(feitas),
            "falta": max(0, alvo - len(feitas)),
        }
    resumo["total_geradas"] = len(perguntas)
    resumo["falta_total"] = (resumo["alvo_total"]
                             - resumo["total_geradas"])
    resumo["quarentena_nomes_lixo"] = {
        "linhas_ignoradas": ignoradas,
        "nomes": [{"nome": n, "motivo": m}
                  for n, m in sorted(quar.items())],
    }
    resumo["segundo_a_fonte_ignoradas"] = segundo_ignoradas
    resumo["nao_diz_com_veredito_em_outra_fonte"] = (
        nao_diz_com_veredito)
    return perguntas, resumo


def amostra_de(perguntas, total=50):
    """Amostra grátis determinística, mix proporcional por categoria."""
    por_cat = {}
    for q in perguntas:
        por_cat.setdefault(q["categoria"], []).append(q)
    escolhidas = []
    for cat, n in AMOSTRA_MIX.items():
        sub = sorted(por_cat.get(cat, []), key=lambda x: x["pergunta"])
        if len(sub) <= n:
            escolhidas.extend(sub)
        else:
            passo = len(sub) / n
            escolhidas.extend(sub[int(i * passo)] for i in range(n))
    if len(escolhidas) < total:
        usadas = {q["pergunta"] for q in escolhidas}
        resto = [q for q in sorted(perguntas,
                                   key=lambda x: x["pergunta"])
                 if q["pergunta"] not in usadas]
        escolhidas.extend(resto[: total - len(escolhidas)])
    return escolhidas[:total]


def _ler_jsonl(caminho):
    return [json.loads(l) for l in
            Path(caminho).read_text(encoding="utf-8").splitlines()
            if l.strip()]


def _escrever_jsonl(caminho, itens):
    with open(caminho, "w", encoding="utf-8") as f:
        for it in itens:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")


def main():
    raiz = Path(__file__).resolve().parent.parent
    base = raiz / "dados"
    linhas = _ler_jsonl(base / "dataset-v1.jsonl")
    perguntas, resumo = gerar(linhas)
    _escrever_jsonl(base / "benchmark-v1.jsonl", perguntas)
    (base / "benchmark-resumo.json").write_text(
        json.dumps(resumo, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    amostra = amostra_de(perguntas)
    _escrever_jsonl(base / "amostra-50.jsonl", amostra)
    # Leva v2 (auditoria 2026-12-11): as 300 da v1 foram públicas
    # e estão queimadas; a v2 exclui todas elas e nasce no cofre.
    queimadas = {q["pergunta"] for q in perguntas}
    perguntas2, resumo2 = gerar(linhas, excluir=queimadas)
    _escrever_jsonl(base / "benchmark-v2.jsonl", perguntas2)
    bruto = (base / "benchmark-v2.jsonl").read_bytes()
    resumo2["leva"] = "v2"
    resumo2["sha256"] = hashlib.sha256(bruto).hexdigest()
    resumo2["nota"] = ("Leva v2 sem reusar as 300 da v1 (queimadas "
                       "pelo histórico público até 2026-12-11); "
                       "arquivo completo só no cofre privado.")
    (base / "benchmark-v2-resumo.json").write_text(
        json.dumps(resumo2, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    print(f"benchmark-v2: {resumo2['total_geradas']} perguntas "
          f"(falta {resumo2['falta_total']}) sha256 "
          f"{resumo2['sha256'][:12]}")
    print(f"benchmark-v1: {resumo['total_geradas']} perguntas "
          f"(alvo {resumo['alvo_total']}, "
          f"falta {resumo['falta_total']})")
    for cat, r in resumo["por_categoria"].items():
        print(f"  {cat}: {r['geradas']}/{r['alvo']} "
              f"(disponíveis {r['disponiveis_no_dataset']})")
    print(f"amostra-50: {len(amostra)} perguntas")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
