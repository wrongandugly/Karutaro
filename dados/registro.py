#!/usr/bin/env python3
"""REGISTRO DE EXECUÇÃO — o ajudante da AGAINDEX Control Tower.

A peça de ADOÇÃO do supervisor de fluxo: qualquer robô da
frota chama `registrar(...)` no fim da própria corrida e grava
UMA linha em `dados/torre/registro-execucoes.jsonl`:

  {run_id, familia, inicio, fim, estado, entradas, saidas,
   pendencias_geradas, nota}

com estado ∈ {completa, parcial, falha} e cada entrada/saída
como {arquivo, hash} — hash = sha256 do conteúdo do arquivo
(a mesma fórmula dos retratos da memória: sha256 sobre a
forma canônica do conteúdo; para um arquivo, o conteúdo são
os bytes dele). É esse livro que permite à torre responder
"qual versão dos dados alimentou este resultado?" sem
palpite: resultado → hash gravado → run_id que o produziu.

Na v1 quem adota é o próprio braço de dados: o pipeline
`dados.yml` roda `python3 -m dados.registro` como epílogo e
registra a própria execução (entradas = arquivos-fonte que
o braço consumiu; saídas = os artefatos que ele publicou,
com hashes). As demais famílias ganham o epílogo em
construções futuras — o caminho de adoção está no README.

Disciplina: o registro é APÊNDICE — nunca edita linha antiga,
nunca inventa corrida. Quem não registra, não aparece no
livro (a torre declara "sem registro", não fabrica saúde).
E o epílogo NUNCA derruba a corrida que observa: erro ao
registrar é impresso em voz alta no log, mas o processo sai
com 0 — supervisor que quebra o supervisionado virou o
problema que devia vigiar.

Determinístico, zero IA/olho. Rodar: python3 -m dados.registro
(da raiz do repo) para o autorregistro do braço de dados.
"""

import hashlib
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

JST = timezone(timedelta(hours=9))

DIR_TORRE = Path("dados") / "torre"
ARQ_REGISTRO = DIR_TORRE / "registro-execucoes.jsonl"

ESTADOS = ("completa", "parcial", "falha")

# Entradas do braço de dados (arquivos-fonte que o pipeline
# consome — os mesmos caminhos do gatilho do workflow).
ENTRADAS_BRACO = (
    "facts.json",
    "precos-varejo.json",
    "indice-vida.json",
)
PADRAO_ENTRADAS_BRACO = (
    "diretorio/wave-*.json",
    "analise/fatos/**/*.json",
)

# Saídas do braço de dados (os artefatos que o pipeline
# publica a cada corrida — a lista do passo de gravação
# do workflow).
SAIDAS_BRACO = (
    "dados/dataset-v1.jsonl",
    "dados/metricas.json",
    "dados/CHANGELOG.md",
    "dados/benchmark-v1.jsonl",
    "dados/benchmark-resumo.json",
    "dados/amostra-50.jsonl",
    "dados/painel-qualidade.json",
    "dados/PAINEL.md",
    "dados/validade.json",
    "dados/genealogia.json",
    "dados/relatorio-impacto.json",
    "dados/memoria/indice-retratos.json",
    "dados/memoria/eventos.json",
    "dados/grafo.json",
    "dados/GRAFO.md",
)


# ---------- hash ----------

def hash_conteudo(dados_bytes):
    """sha256 de um conteúdo em bytes (a fórmula dos
    retratos da memória, aplicada a bytes de arquivo)."""
    return hashlib.sha256(dados_bytes).hexdigest()


def hash_arquivo(caminho):
    """sha256 do conteúdo de um arquivo; None se ilegível
    (quem chama decide — o registro nunca inventa hash)."""
    try:
        return hash_conteudo(Path(caminho).read_bytes())
    except OSError:
        return None


def _assinatura(raiz, arquivo):
    h = hash_arquivo(raiz / arquivo)
    if h is None:
        return None
    return {"arquivo": arquivo, "hash": h}


def assinar_arquivos(raiz, arquivos):
    """[{arquivo, hash}] dos arquivos que EXISTEM sob a raiz;
    ausente não entra (ausência é fato da torre, não do
    registro — o registro só assina o que a corrida tocou)."""
    raiz = Path(raiz)
    saida = []
    for arq in arquivos:
        a = _assinatura(raiz, arq)
        if a is not None:
            saida.append(a)
    return saida


def expandir_entradas(raiz):
    """Entradas do braço: arquivos fixos + glob das ondas do
    diretório e das fichas da análise (ordenado, estável)."""
    raiz = Path(raiz)
    arquivos = [a for a in ENTRADAS_BRACO if (raiz / a).is_file()]
    for padrao in PADRAO_ENTRADAS_BRACO:
        for p in sorted(raiz.glob(padrao)):
            if p.is_file():
                arquivos.append(str(p.relative_to(raiz)))
    return arquivos


# ---------- o livro ----------

def registrar(raiz, familia, run_id, inicio, fim, estado,
              entradas=(), saidas=(), pendencias_geradas=0,
              nota=""):
    """Acrescenta UMA linha ao livro de execuções e devolve
    o registro gravado. Levanta ValueError em estado fora do
    vocabulário — registro com estado inventado não entra."""
    if estado not in ESTADOS:
        raise ValueError(
            f"estado fora do vocabulário {ESTADOS}: {estado!r}")
    registro = {
        "run_id": str(run_id),
        "familia": familia,
        "inicio": inicio,
        "fim": fim,
        "estado": estado,
        "entradas": list(entradas),
        "saidas": list(saidas),
        "pendencias_geradas": int(pendencias_geradas),
        "nota": nota,
    }
    destino = Path(raiz) / ARQ_REGISTRO
    destino.parent.mkdir(parents=True, exist_ok=True)
    with destino.open("a", encoding="utf-8") as f:
        f.write(json.dumps(registro, ensure_ascii=False) + "\n")
    return registro


def ler_registros(raiz):
    """Todas as linhas do livro, em ordem de gravação.
    Livro ausente → lista vazia (a torre declara a ausência;
    aqui, vazio é só vazio). Linha ilegível é pulada e
    contada em `ilegíveis` — nunca reinterpretada."""
    caminho = Path(raiz) / ARQ_REGISTRO
    registros, ilegíveis = [], 0
    try:
        linhas = caminho.read_text(encoding="utf-8").splitlines()
    except OSError:
        return {"registros": registros, "ilegíveis": ilegíveis,
                "existe": False}
    for linha in linhas:
        linha = linha.strip()
        if not linha:
            continue
        try:
            registros.append(json.loads(linha))
        except ValueError:
            ilegíveis += 1
    return {"registros": registros, "ilegíveis": ilegíveis,
            "existe": True}


# ---------- autorregistro do braço de dados ----------

def _pendencias_da_validade(raiz):
    """Pendências geradas nesta corrida = tamanho da fila de
    revisita que o robô de validade publicou. Arquivo ausente
    ou sem a fila → 0 declarado pela nota, nunca estimado."""
    try:
        v = json.loads(
            (Path(raiz) / "dados" / "validade.json")
            .read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return 0
    fila = v.get("fila_revisita")
    if isinstance(fila, list):
        return len(fila)
    return 0


def autorregistro_braco(raiz, agora=None):
    """O epílogo do pipeline `dados.yml`: registra a própria
    execução do braço de dados. Chegar até aqui = a corrida
    completou (falha no meio do pipeline não alcança o
    epílogo — quem conta as falhas é o histórico do Actions,
    que a torre lê em paralelo; a cegueira é declarada no
    relatório da torre, não escondida)."""
    raiz = Path(raiz)
    agora = agora or datetime.now(JST)
    run_id = (os.environ.get("GITHUB_RUN_ID")
              or f"local-{agora.strftime('%Y%m%dT%H%M%S')}")
    inicio = (os.environ.get("REGISTRO_INICIO")
              or agora.isoformat(timespec="seconds"))
    entradas = assinar_arquivos(raiz, expandir_entradas(raiz))
    saidas = assinar_arquivos(raiz, SAIDAS_BRACO)
    return registrar(
        raiz, "braco-de-dados", run_id, inicio,
        agora.isoformat(timespec="seconds"), "completa",
        entradas=entradas, saidas=saidas,
        pendencias_geradas=_pendencias_da_validade(raiz),
        nota="Autorregistro do pipeline dados.yml (epílogo): "
             "estado 'completa' porque o epílogo só é "
             "alcançado quando a corrida inteira passa; "
             "falhas do pipeline vivem no histórico do "
             "GitHub Actions, que a torre lê em paralelo.")


def main():
    raiz = Path(__file__).resolve().parent.parent
    try:
        reg = autorregistro_braco(raiz)
    except Exception as exc:  # epílogo nunca derruba a corrida
        print(f"REGISTRO: FALHA ao gravar o registro de "
              f"execução ({exc!r}) — a corrida segue; a torre "
              f"vai declarar a ausência.", file=sys.stderr)
        return 0
    print(f"REGISTRO: execução do braço de dados gravada "
          f"(run_id={reg['run_id']}, "
          f"{len(reg['entradas'])} entradas, "
          f"{len(reg['saidas'])} saídas assinadas, "
          f"{reg['pendencias_geradas']} pendências geradas).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
