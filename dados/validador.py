#!/usr/bin/env python3
"""VALIDADOR — o portão de procedência do braço de dados.

Falha a corrida (exit 1) se:
  - qualquer linha do dataset não tiver os 6 campos obrigatórios
    preenchidos (fato, categoria, citacao, fonte, url,
    data_verificacao — url pode ser vazia SÓ em preco_datado de
    estatística oficial, cuja fonte nomeada é a procedência);
  - linha de politica_local/fato_estacao do dataset estiver sem
    citação verbatim;
  - qualquer pergunta do benchmark estiver sem citação E sem
    procedência completa (fonte + data de verificação), ou sem
    o campo url, ou com url vazia fora de preco_datado (B42a:
    url vazia só é admitida em preco_datado de estatística
    oficial, cuja fonte nomeada é a procedência). Perguntas
    nao_diz não têm citação por definição — a procedência é a
    fonte conferida + a data; preco_datado de estatística oficial
    idem (fonte nomeada + data + período na pergunta);
  - categoria ou dificuldade fora do vocabulário fechado;
  - nome de lugar que é LIXO (erro de página — "403 Forbidden" —,
    domínio, token interno, fragmento): string de erro NÃO é nome
    de lugar; a guarda é `nome_lixo` (dados/nomes.py) e ela barra
    dataset, benchmark e amostra (lição de 2026-12-02);
  - métrica do painel de qualidade (dados/painel-qualidade.json,
    quando presente) com valor e sem fonte_arquivo/data, ou NÃO
    DIZ sem motivo — o portão é `validar_painel`
    (dados/qualidade.py).

É o equivalente, neste braço, ao juiz calibrado da Scale: número
sem procedência não publica. Determinístico, zero IA/olho.
Rodar: python3 -m dados.validador (da raiz do repo).
"""

import json
import sys
from pathlib import Path

from dados import qualidade
from dados.nomes import lugar_do_fato, nome_lixo

CAMPOS_DATASET = ("fato", "categoria", "citacao", "fonte", "url",
                  "data_verificacao")
CAMPOS_PERGUNTA = ("pergunta", "resposta_referencia", "citacao",
                   "fonte", "url", "data_verificacao", "categoria",
                   "dificuldade")
CATEGORIAS = ("politica_local", "fato_estacao", "preco_datado",
              "nao_diz", "procedimento")
DIFICULDADES = ("baixa", "media", "alta")


def _ler_jsonl(caminho):
    itens = []
    for i, linha in enumerate(
            Path(caminho).read_text(encoding="utf-8").splitlines(), 1):
        if not linha.strip():
            continue
        try:
            itens.append(json.loads(linha))
        except json.JSONDecodeError as e:
            raise ValueError(f"{caminho}:{i}: JSON inválido: {e}")
    return itens


def validar_dataset(linhas):
    erros = []
    for i, l in enumerate(linhas, 1):
        for campo in CAMPOS_DATASET:
            if campo not in l:
                erros.append(f"dataset linha {i}: falta o campo "
                             f"'{campo}'")
        if erros and len(erros) > 20:
            break
        if not str(l.get("fato", "")).strip():
            erros.append(f"dataset linha {i}: fato vazio")
        motivo = nome_lixo(lugar_do_fato(l.get("fato", "")))
        if motivo:
            erros.append(f"dataset linha {i}: nome de lugar é "
                         f"lixo ({motivo}): "
                         f"{lugar_do_fato(l.get('fato', ''))!r} — "
                         "string de erro/domínio/token não é nome "
                         "de lugar (nome_lixo, dados/nomes.py)")
        if l.get("categoria") not in CATEGORIAS:
            erros.append(f"dataset linha {i}: categoria fora do "
                         f"vocabulário: {l.get('categoria')!r}")
        if not str(l.get("fonte", "")).strip():
            erros.append(f"dataset linha {i}: fonte vazia")
        if not str(l.get("data_verificacao", "")).strip():
            erros.append(f"dataset linha {i}: sem data_verificacao")
        if (l.get("categoria") in ("politica_local", "fato_estacao",
                                   "procedimento")
                and not str(l.get("citacao", "")).strip()):
            erros.append(f"dataset linha {i}: {l.get('categoria')} "
                         "sem citação verbatim")
        if (l.get("categoria") != "preco_datado"
                and not str(l.get("url", "")).strip()):
            erros.append(f"dataset linha {i}: sem url de procedência")
    return erros


def validar_benchmark(perguntas):
    erros = []
    for i, q in enumerate(perguntas, 1):
        for campo in CAMPOS_PERGUNTA:
            if campo not in q:
                erros.append(f"benchmark linha {i}: falta o campo "
                             f"'{campo}'")
        if not str(q.get("pergunta", "")).strip():
            erros.append(f"benchmark linha {i}: pergunta vazia")
        if not str(q.get("resposta_referencia", "")).strip():
            erros.append(f"benchmark linha {i}: sem "
                         "resposta_referencia")
        motivo = nome_lixo(
            lugar_do_fato(q.get("resposta_referencia", "")))
        if motivo:
            erros.append(f"benchmark linha {i}: nome de lugar é "
                         f"lixo ({motivo}): "
                         f"{lugar_do_fato(q.get('resposta_referencia', ''))!r}"
                         " — string de erro/domínio/token não é "
                         "nome de lugar (nome_lixo, dados/nomes.py)")
        if q.get("categoria") not in CATEGORIAS:
            erros.append(f"benchmark linha {i}: categoria fora do "
                         f"vocabulário: {q.get('categoria')!r}")
        if q.get("dificuldade") not in DIFICULDADES:
            erros.append(f"benchmark linha {i}: dificuldade fora "
                         f"do vocabulário: {q.get('dificuldade')!r}")
        # B42a: url é procedência obrigatória em toda categoria,
        # EXCETO preco_datado de estatística oficial, cuja
        # procedência é a fonte nomeada + data (por desenho).
        if (q.get("categoria") != "preco_datado"
                and not str(q.get("url", "")).strip()):
            erros.append(f"benchmark linha {i}: sem url de "
                         "procedência (url vazia só é admitida "
                         "em preco_datado)")
        tem_citacao = bool(str(q.get("citacao", "")).strip())
        tem_procedencia = (bool(str(q.get("fonte", "")).strip())
                           and bool(str(
                               q.get("data_verificacao", "")).strip()))
        if not tem_citacao and not tem_procedencia:
            erros.append(f"benchmark linha {i}: sem citação e sem "
                         "procedência (fonte + data)")
        if (q.get("categoria") in ("politica_local", "fato_estacao")
                and not tem_citacao):
            erros.append(f"benchmark linha {i}: "
                         f"{q.get('categoria')} sem citação verbatim")
    return erros


def main():
    base = Path(__file__).resolve().parent
    erros = []
    try:
        linhas = _ler_jsonl(base / "dataset-v1.jsonl")
        perguntas = _ler_jsonl(base / "benchmark-v1.jsonl")
        amostra = _ler_jsonl(base / "amostra-50.jsonl")
    except (OSError, ValueError) as e:
        print(f"VALIDADOR: {e}")
        return 1
    erros += validar_dataset(linhas)
    erros += validar_benchmark(perguntas)
    erros += [f"amostra: {e}" for e in validar_benchmark(amostra)]
    # o painel de qualidade, quando já existe no repo, passa pelo
    # mesmo portão: métrica com valor sem fonte/data (ou NÃO DIZ
    # sem motivo) derruba a corrida — número sem procedência não
    # publica nem no painel (a geração em si se auto-valida em
    # dados/qualidade.py)
    painel_arq = base / "painel-qualidade.json"
    if painel_arq.exists():
        try:
            painel = json.loads(
                painel_arq.read_text(encoding="utf-8"))
            erros += qualidade.validar_painel(painel)
        except ValueError as e:
            erros.append(f"painel: JSON inválido: {e}")
    if len(amostra) > 50:
        erros.append(f"amostra com {len(amostra)} perguntas (> 50)")
    if erros:
        print(f"VALIDADOR: {len(erros)} erro(s)")
        for e in erros[:20]:
            print("  -", e)
        return 1
    print(f"VALIDADOR OK: dataset {len(linhas)} linhas, "
          f"benchmark {len(perguntas)} perguntas, "
          f"amostra {len(amostra)} — tudo com procedência.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
