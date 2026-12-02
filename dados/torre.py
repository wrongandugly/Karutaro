#!/usr/bin/env python3
"""AGAINDEX CONTROL TOWER — o supervisor de fluxo observador.

Observa a operação de TODAS as famílias da frota e publica o
relatório de saúde da infraestrutura. NÃO controla, NÃO
dispara, NÃO altera robô nenhum: lê o que a operação gravou
e responde — última execução e estado de cada família,
família muda há tempo demais, arquivo produzido que nenhum
robô consumiu (órfão), pendência envelhecida, falha ou
execução parcial recente, e qual versão dos dados alimentou
um resultado (resultado → hash → run_id).

Fontes (só leitura, nesta ordem de confiança):
  1. Histórico de execuções do GitHub Actions (todas as
     famílias): API de workflow runs do próprio repo, via
     GITHUB_TOKEN com permissão actions: read dentro do
     workflow — ou payload gravado apontado por
     TORRE_ACTIONS_JSON (testes e diagnóstico local). API
     inacessível/sem permissão → a torre DEGRADA para o
     livro de registros e DECLARA a degradação no relatório.
     Estado de corrida nunca é fabricado.
  2. Livro de registros (`dados/torre/
     registro-execucoes.jsonl`, do `dados.registro`): o
     detalhe fino das famílias que registram — na v1, só o
     braço de dados (autorregistro do pipeline). Família sem
     linha no livro aparece como "sem registro", nunca como
     saudável inventada.
  3. `dados/genealogia.json`: o mapa gravado de quem
     produz/consome no braço de dados — base da detecção de
     órfãos, cruzada com o mapa de fluxo declarado dos
     módulos do braço.
  4. Filas com idade: `dificeis.json` (pilha das estações,
     com `primeira_vez` por item) e `dificeis-resumo.json`
     (turnos de caça) — lê o que houver; ausência declarada.

Saídas: `dados/torre.json` (a conta) e `dados/TORRE.md`
(a janela humana, irmã do PAINEL.md e do GRAFO.md). O
painel de qualidade ganha 3 métricas da torre — sem
`torre.json`, NÃO DIZ declarado, no mesmo padrão da casa.

Determinístico, zero IA/olho. Rodar: python3 -m dados.torre
(da raiz do repo).
"""

import json
import os
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dados import registro as registro_mod  # noqa: E402

JST = timezone(timedelta(hours=9))

ARQ_TORRE_JSON = Path("dados") / "torre.json"
ARQ_TORRE_MD = Path("dados") / "TORRE.md"
ARQ_GENEALOGIA = Path("dados") / "genealogia.json"
ARQ_DIFICEIS = Path("dificeis.json")
ARQ_DIFICEIS_RESUMO = Path("dificeis-resumo.json")

# Limiares declarados (config da torre — mudar é decisão
# registrada aqui, nunca número solto no meio do código).
LIMIAR_SILENCIO_HORAS = 168        # 7 dias sem corrida = família muda
LIMIAR_PENDENCIA_DIAS = 7          # pendência mais velha que isso = envelhecida
JANELA_FALHAS_DIAS = 7             # janela das falhas/parciais "recentes"
LIMITE_RUNS_ACTIONS = 100          # teto de corridas lidas por varredura

# Mapa de fluxo do braço de dados, declarado a partir do
# código dos módulos (2026-12-02) e cruzado com as
# `fontes_lidas` que genealogia/grafo gravam a cada corrida.
# natureza: "intermediaria" (insumo de outro robô) ·
# "produto" (o consumidor é gente/sistema externo, por
# desenho) · "janela_humana" (render pra olho humano).
# ÓRFÃ = intermediária com consumidor-robô nenhum.
MAPA_FLUXO = (
    {"arquivo": "dados/dataset-v1.jsonl", "produtor": "empacotador",
     "consumidores": ["gerador", "validador", "validade",
                      "genealogia", "memoria", "grafo"],
     "natureza": "produto"},
    {"arquivo": "dados/metricas.json", "produtor": "empacotador",
     "consumidores": ["qualidade"], "natureza": "intermediaria"},
    {"arquivo": "dados/CHANGELOG.md", "produtor": "empacotador",
     "consumidores": [], "natureza": "janela_humana"},
    {"arquivo": "dados/benchmark-v1.jsonl", "produtor": "gerador",
     "consumidores": ["genealogia", "grafo"],
     "natureza": "intermediaria"},
    {"arquivo": "dados/benchmark-resumo.json", "produtor": "gerador",
     "consumidores": ["qualidade"], "natureza": "intermediaria"},
    {"arquivo": "dados/amostra-50.jsonl", "produtor": "gerador",
     "consumidores": ["genealogia", "grafo"],
     "natureza": "produto"},
    {"arquivo": "dados/painel-qualidade.json", "produtor": "qualidade",
     "consumidores": [], "natureza": "produto"},
    {"arquivo": "dados/PAINEL.md", "produtor": "qualidade",
     "consumidores": [], "natureza": "janela_humana"},
    {"arquivo": "dados/validade.json", "produtor": "validade",
     "consumidores": ["genealogia", "impacto", "registro"],
     "natureza": "intermediaria"},
    {"arquivo": "dados/genealogia.json", "produtor": "genealogia",
     "consumidores": ["grafo", "qualidade", "impacto"],
     "natureza": "intermediaria"},
    {"arquivo": "dados/relatorio-impacto.json", "produtor": "impacto",
     "consumidores": [], "natureza": "intermediaria"},
    {"arquivo": "dados/memoria/indice-retratos.json",
     "produtor": "memoria",
     "consumidores": ["memoria", "qualidade"],
     "natureza": "intermediaria"},
    {"arquivo": "dados/memoria/eventos.json", "produtor": "memoria",
     "consumidores": ["grafo", "qualidade"],
     "natureza": "intermediaria"},
    {"arquivo": "dados/memoria/retratos/", "produtor": "memoria",
     "consumidores": ["memoria"], "natureza": "intermediaria"},
    {"arquivo": "dados/grafo.json", "produtor": "grafo",
     "consumidores": ["qualidade"], "natureza": "intermediaria"},
    {"arquivo": "dados/GRAFO.md", "produtor": "grafo",
     "consumidores": [], "natureza": "janela_humana"},
    {"arquivo": "dados/torre/registro-execucoes.jsonl",
     "produtor": "registro (famílias que adotam)",
     "consumidores": ["torre"], "natureza": "intermediaria"},
    {"arquivo": "dados/torre.json", "produtor": "torre",
     "consumidores": ["qualidade"], "natureza": "intermediaria"},
    {"arquivo": "dados/TORRE.md", "produtor": "torre",
     "consumidores": [], "natureza": "janela_humana"},
)

# Convenção de estado a partir do GitHub Actions:
# success → completa · failure/timed_out → falha ·
# cancelled → parcial (nesta frota, cancelada é quase
# sempre corrida substituída por push mais novo — parcial,
# nunca sucesso) · demais conclusões ficam com o nome cru.
CONCLUSAO_ESTADO = {
    "success": "completa",
    "failure": "falha",
    "timed_out": "falha",
    "cancelled": "parcial",
    "action_required": "parcial",
    "skipped": "parcial",
    "stale": "parcial",
}


# ---------- leitura ----------

def _ler_json(caminho):
    try:
        return json.loads(Path(caminho).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _instante(texto):
    """ISO 8601 (com Z ou com fuso) → datetime com fuso.
    Ilegível → None (nunca chuta data)."""
    if not texto or not isinstance(texto, str):
        return None
    t = texto.strip().replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(t)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=JST)
    return dt


# ---------- fonte 1: GitHub Actions ----------

class _SemRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def buscar_runs_actions(repo=None, token=None):
    """Payload de workflow runs do repo. Devolve
    (payload, None) ou (None, motivo) — motivo é a
    degradação declarada, nunca exceção engolida."""
    caminho = os.environ.get("TORRE_ACTIONS_JSON")
    if caminho:
        try:
            return (json.loads(Path(caminho)
                               .read_text(encoding="utf-8")), None)
        except (OSError, ValueError) as exc:
            return None, (f"TORRE_ACTIONS_JSON ilegível "
                          f"({exc!r})")
    repo = repo or os.environ.get("GITHUB_REPOSITORY")
    token = token or os.environ.get("GITHUB_TOKEN")
    if not repo or not token:
        return None, ("sem GITHUB_REPOSITORY/GITHUB_TOKEN no "
                      "ambiente — histórico do Actions "
                      "inacessível nesta corrida")
    url = (f"https://api.github.com/repos/{repo}/actions/runs"
           f"?per_page={LIMITE_RUNS_ACTIONS}")
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "againdex-control-tower",
    })
    try:
        opener = urllib.request.build_opener(_SemRedirect())
        with opener.open(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8")), None
    except Exception as exc:
        return None, (f"API do Actions inacessível "
                      f"({type(exc).__name__}: {exc})")


def resumir_familias(payload, agora):
    """Agrupa as corridas por workflow (a família):
    última execução, estado, horas de silêncio, e as
    falhas/parciais dentro da janela declarada."""
    familias = {}
    falhas_recentes = []
    corte = agora - timedelta(days=JANELA_FALHAS_DIAS)
    for run in (payload or {}).get("workflow_runs") or []:
        chave = run.get("path") or run.get("name") or "?"
        criado = _instante(run.get("created_at"))
        fam = familias.setdefault(chave, {
            "familia": chave,
            "nome": run.get("name") or chave,
            "ultima_execucao": None,
            "ultimo_run_id": None,
            "estado": None,
            "corridas_na_janela_lida": 0,
            "falhas_na_janela": 0,
            "parciais_na_janela": 0,
        })
        fam["corridas_na_janela_lida"] += 1
        if run.get("status") != "completed":
            estado = "em_execucao"
        else:
            estado = CONCLUSAO_ESTADO.get(
                run.get("conclusion"),
                run.get("conclusion") or "desconhecido")
        if estado == "falha":
            fam["falhas_na_janela"] += 1
        elif estado == "parcial":
            fam["parciais_na_janela"] += 1
        if (estado in ("falha", "parcial") and criado is not None
                and criado >= corte):
            falhas_recentes.append({
                "familia": chave, "nome": fam["nome"],
                "run_id": run.get("id"),
                "em": run.get("created_at"),
                "estado": estado,
                "conclusao": run.get("conclusion"),
            })
        atual = _instante(fam["ultima_execucao"])
        if criado is not None and (atual is None or criado > atual):
            fam["ultima_execucao"] = run.get("created_at")
            fam["ultimo_run_id"] = run.get("id")
            fam["estado"] = estado
    for fam in familias.values():
        ultima = _instante(fam["ultima_execucao"])
        if ultima is None:
            fam["horas_de_silencio"] = None
        else:
            fam["horas_de_silencio"] = round(
                (agora - ultima).total_seconds() / 3600, 1)
        fam["muda"] = (
            fam["horas_de_silencio"] is not None
            and fam["horas_de_silencio"] > LIMIAR_SILENCIO_HORAS
            and fam["estado"] != "em_execucao")
    falhas_recentes.sort(key=lambda f: f["em"] or "", reverse=True)
    return familias, falhas_recentes


# ---------- fonte 3+4: fluxo, órfãos, filas ----------

def detectar_orfas(raiz, mapa=None):
    """Saídas intermediárias com consumidor-robô nenhum.
    Cruzamento de existência: item do mapa ausente no repo
    é declarado à parte (mapa velho ≠ órfão)."""
    raiz = Path(raiz)
    orfas, ausentes = [], []
    for item in (mapa if mapa is not None else MAPA_FLUXO):
        arq = item["arquivo"]
        existe = (raiz / arq).exists()
        if not existe:
            ausentes.append(arq)
            continue
        if (item["natureza"] == "intermediaria"
                and not item["consumidores"]):
            orfas.append({
                "arquivo": arq, "produtor": item["produtor"],
                "nota": "produzido a cada corrida e lido por "
                        "nenhum robô — hoje só olho humano "
                        "(Jarbas no chat) consome este arquivo",
            })
    return {"orfas": orfas, "ausentes_no_repo": ausentes}


def pendencias_dificeis(raiz, agora):
    """A pilha das estações estacionadas, com idade por
    `primeira_vez`. Arquivo ausente → declarado, não zero
    disfarçado."""
    dados = _ler_json(Path(raiz) / ARQ_DIFICEIS)
    if not isinstance(dados, dict):
        return {"fonte": str(ARQ_DIFICEIS), "existe": False,
                "total": None, "acima_do_limiar": None,
                "mais_velha": None}
    itens = []
    for it in dados.get("itens") or []:
        desde = _instante(it.get("primeira_vez")
                          or it.get("estacionada_em"))
        if desde is None:
            continue
        dias = (agora - desde).total_seconds() / 86400
        itens.append({
            "nome": it.get("nome"),
            "want_number": it.get("want_number"),
            "motivo": it.get("motivo"),
            "desde": it.get("primeira_vez")
                     or it.get("estacionada_em"),
            "dias": round(dias, 1),
        })
    itens.sort(key=lambda i: i["dias"], reverse=True)
    return {
        "fonte": str(ARQ_DIFICEIS), "existe": True,
        "total": len(dados.get("itens") or []),
        "acima_do_limiar": sum(
            1 for i in itens if i["dias"] > LIMIAR_PENDENCIA_DIAS),
        "mais_velha": itens[0] if itens else None,
        "itens": itens,
    }


def ultimo_turno_caca(raiz):
    res = _ler_json(Path(raiz) / ARQ_DIFICEIS_RESUMO)
    if not isinstance(res, dict) or not res.get("corridas"):
        return None
    return res["corridas"][-1]


# ---------- rastreio de versão ----------

def rastrear_resultado(raiz, arquivo, registros=None):
    """resultado → hash → run_id: procura no livro a linha
    mais recente que assinou `arquivo` e confere o hash
    contra o conteúdo atual do arquivo. Sem linha →
    (None, motivo) declarado."""
    if registros is None:
        registros = registro_mod.ler_registros(raiz)["registros"]
    hash_atual = registro_mod.hash_arquivo(Path(raiz) / arquivo)
    for reg in reversed(registros):
        for saida in reg.get("saidas") or []:
            if saida.get("arquivo") == arquivo:
                return {
                    "arquivo": arquivo,
                    "run_id": reg.get("run_id"),
                    "familia": reg.get("familia"),
                    "registrado_em": reg.get("fim"),
                    "hash_da_corrida": saida.get("hash"),
                    "hash_atual": hash_atual,
                    "confere": (hash_atual is not None
                                and hash_atual
                                == saida.get("hash")),
                }, None
    return None, (f"nenhuma linha do livro de registros "
                  f"assinou {arquivo} ainda — o rastreio "
                  f"começa quando a primeira corrida "
                  f"registrada o produz")


# ---------- montagem ----------

def montar(raiz, agora=None, payload_actions=None,
           motivo_actions=None):
    raiz = Path(raiz)
    agora = agora or datetime.now(JST)
    degradacoes = []

    if payload_actions is None and motivo_actions is None:
        payload_actions, motivo_actions = buscar_runs_actions()
    if payload_actions is None:
        degradacoes.append(
            f"Histórico do GitHub Actions indisponível: "
            f"{motivo_actions} — a saúde por família vem só "
            f"do livro de registros nesta corrida.")
        familias, falhas_recentes = {}, []
    else:
        familias, falhas_recentes = resumir_familias(
            payload_actions, agora)

    livro = registro_mod.ler_registros(raiz)
    registros = livro["registros"]
    por_familia_reg = {}
    for reg in registros:
        por_familia_reg[reg.get("familia")] = reg
    detalhe_braco = por_familia_reg.get("braco-de-dados")
    if not livro["existe"]:
        degradacoes.append(
            "Livro de registros ainda não existe — nenhuma "
            "família adotou o epílogo de registro; detalhe "
            "fino de entradas/saídas indisponível.")

    fluxo = detectar_orfas(raiz)
    pend = pendencias_dificeis(raiz, agora)
    if not pend["existe"]:
        degradacoes.append(
            "dificeis.json não encontrado — pendências da "
            "pilha de estações fora desta varredura.")
    gen = _ler_json(raiz / ARQ_GENEALOGIA)
    rastreio, motivo_rastreio = rastrear_resultado(
        raiz, "dados/dataset-v1.jsonl", registros)
    if rastreio is None:
        degradacoes.append(f"Rastreio de versão: "
                           f"{motivo_rastreio}.")

    recentes = sum(
        1 for f in familias.values() if not f["muda"])
    torre = {
        "robo": "torre",
        "nome": "AGAINDEX Control Tower",
        "gerado_em": agora.isoformat(timespec="seconds"),
        "regra": "A torre OBSERVA: nunca controla, nunca "
                 "dispara, nunca altera outro robô. Estado "
                 "só de fonte gravada (Actions, livro de "
                 "registros, genealogia, filas) — o que não "
                 "tem fonte entra como degradação/cegueira "
                 "declarada, nunca como número inventado.",
        "config": {
            "limiar_silencio_horas": LIMIAR_SILENCIO_HORAS,
            "limiar_pendencia_dias": LIMIAR_PENDENCIA_DIAS,
            "janela_falhas_dias": JANELA_FALHAS_DIAS,
        },
        "familias_actions": familias,
        "resumo_familias": {
            "observadas": len(familias),
            "com_corrida_recente": recentes,
            "mudas": sum(1 for f in familias.values()
                         if f["muda"]),
            "em_falha": sum(1 for f in familias.values()
                            if f["estado"] == "falha"),
        },
        "falhas_parciais_recentes": falhas_recentes,
        "registro_execucoes": {
            "existe": livro["existe"],
            "linhas": len(registros),
            "ilegíveis": livro["ilegíveis"],
            "familias_que_registram": sorted(
                k for k in por_familia_reg if k),
            "ultima_do_braco": (
                {k: detalhe_braco.get(k) for k in
                 ("run_id", "inicio", "fim", "estado",
                  "pendencias_geradas")}
                if detalhe_braco else None),
        },
        "saidas_orfas": fluxo["orfas"],
        "mapa_ausentes_no_repo": fluxo["ausentes_no_repo"],
        "pendencias": {
            "limiar_dias": LIMIAR_PENDENCIA_DIAS,
            "pilha_dificeis": {
                "existe": pend["existe"],
                "total": pend["total"],
                "acima_do_limiar": pend["acima_do_limiar"],
                "mais_velha": pend["mais_velha"],
            },
            "ultimo_turno_caca": ultimo_turno_caca(raiz),
        },
        "rastreio_exemplo": rastreio,
        "genealogia_gerada_em": (gen or {}).get("gerado_em"),
        "degradacoes": degradacoes,
        "cegueiras": [
            "Famílias sem epílogo de registro (todas exceto "
            "o braço de dados, na v1): a torre vê a corrida "
            "(Actions), mas não as entradas/saídas assinadas "
            "dela — rastreio de versão só existe onde há "
            "registro.",
            "O histórico do Actions é uma janela (as "
            f"{LIMITE_RUNS_ACTIONS} corridas mais recentes "
            "do repo): família que não corre há mais tempo "
            "que a janela some da vista — silêncio além da "
            "janela é declarado aqui, não medido.",
            "Famílias sob demanda (push manual, sem agenda) "
            "podem ficar mudas legitimamente: 'muda' é "
            "sinal pra olhar, não veredito de quebra.",
            "Pendências fora da pilha de difíceis (QUERO "
            "sem entrega, filas internas de outras "
            "famílias) ainda não têm arquivo de idade "
            "legível pela torre na v1.",
        ],
    }
    return torre


# ---------- janela humana ----------

def renderizar_md(torre):
    linhas = [
        "# AGAINDEX Control Tower — saúde da infraestrutura",
        "",
        f"_Gerado em {torre['gerado_em']} — a torre observa: "
        "nunca controla, nunca dispara, nunca altera outro "
        "robô. Estado só de fonte gravada; o que não tem "
        "fonte está declarado em Degradações e cegueiras._",
        "",
        "## Famílias (histórico do GitHub Actions)",
        "",
    ]
    fams = torre["familias_actions"]
    if not fams:
        linhas.append("- Sem leitura do Actions nesta "
                      "corrida — ver Degradações.")
    for chave in sorted(fams):
        f = fams[chave]
        marca = " ⚠️ MUDA" if f["muda"] else ""
        sil = f["horas_de_silencio"]
        sil_txt = (f"{sil}h de silêncio" if sil is not None
                   else "silêncio não medido")
        linhas.append(
            f"- **{f['nome']}** (`{chave}`): última "
            f"execução {f['ultima_execucao']} — estado "
            f"**{f['estado']}** · {sil_txt}{marca} · "
            f"{f['falhas_na_janela']} falha(s) e "
            f"{f['parciais_na_janela']} parcial(is) nas "
            f"últimas {torre['config']['janela_falhas_dias']}"
            " dias lidos")
    linhas += ["", "## Falhas e parciais recentes", ""]
    fr = torre["falhas_parciais_recentes"]
    if not fr:
        linhas.append("- Nenhuma na janela lida.")
    for f in fr[:20]:
        linhas.append(
            f"- {f['em']} — **{f['nome']}**: {f['estado']} "
            f"(conclusão do Actions: {f['conclusao']}, "
            f"run {f['run_id']})")
    linhas += ["", "## Saídas órfãs (produzido, nenhum robô consome)", ""]
    orfas = torre["saidas_orfas"]
    if not orfas:
        linhas.append("- Nenhuma: toda saída intermediária "
                      "do braço de dados tem consumidor.")
    for o in orfas:
        linhas.append(f"- **{o['arquivo']}** (produtor: "
                      f"{o['produtor']}) — {o['nota']}")
    if torre["mapa_ausentes_no_repo"]:
        linhas.append("")
        linhas.append("Fora do repo nesta varredura (mapa "
                      "sem o arquivo): "
                      + ", ".join(torre["mapa_ausentes_no_repo"]))
    linhas += ["", "## Pendências envelhecidas", ""]
    p = torre["pendencias"]["pilha_dificeis"]
    if not p["existe"]:
        linhas.append("- Pilha de difíceis não encontrada "
                      "nesta varredura.")
    elif p["mais_velha"] is None:
        linhas.append(f"- Pilha de difíceis vazia "
                      f"(limiar: {LIMIAR_PENDENCIA_DIAS} "
                      "dias).")
    else:
        mv = p["mais_velha"]
        linhas.append(
            f"- Pilha de difíceis: {p['total']} item(ns), "
            f"{p['acima_do_limiar']} acima do limiar de "
            f"{LIMIAR_PENDENCIA_DIAS} dias. Mais velha: "
            f"**{mv['nome']}** — {mv['dias']} dia(s) "
            f"(desde {mv['desde']}, motivo {mv['motivo']}).")
    linhas += ["", "## Rastreio de versão (exemplo)", ""]
    r = torre["rastreio_exemplo"]
    if r is None:
        linhas.append("- Ainda sem linha de registro para "
                      "rastrear — ver Degradações.")
    else:
        linhas.append(
            f"- `{r['arquivo']}` ← run `{r['run_id']}` "
            f"({r['familia']}, registrada em "
            f"{r['registrado_em']}): hash da corrida "
            f"`{str(r['hash_da_corrida'])[:12]}…` · hash "
            f"atual confere: "
            f"**{'sim' if r['confere'] else 'NÃO — o arquivo mudou depois da corrida registrada'}**")
    linhas += ["", "## Registro de execuções (livro)", ""]
    reg = torre["registro_execucoes"]
    if not reg["existe"]:
        linhas.append("- Livro ainda não existe: nenhuma "
                      "família registrou execução.")
    else:
        linhas.append(
            f"- {reg['linhas']} linha(s) gravada(s); "
            f"famílias que registram: "
            f"{', '.join(reg['familias_que_registram']) or 'nenhuma'}.")
        if reg["ultima_do_braco"]:
            u = reg["ultima_do_braco"]
            linhas.append(
                f"- Última do braço de dados: run "
                f"`{u['run_id']}` — {u['estado']}, fim "
                f"{u['fim']}, {u['pendencias_geradas']} "
                "pendência(s) gerada(s).")
    linhas += ["", "## Degradações e cegueiras", ""]
    for d in torre["degradacoes"]:
        linhas.append(f"- ⚠️ {d}")
    for c in torre["cegueiras"]:
        linhas.append(f"- {c}")
    linhas.append("")
    return "\n".join(linhas)


def main():
    raiz = Path(__file__).resolve().parent.parent
    torre = montar(raiz)
    (raiz / ARQ_TORRE_JSON).write_text(
        json.dumps(torre, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    (raiz / ARQ_TORRE_MD).write_text(
        renderizar_md(torre), encoding="utf-8")
    res = torre["resumo_familias"]
    print(f"TORRE: {res['observadas']} família(s) observada(s) "
          f"({res['mudas']} muda(s), {res['em_falha']} em "
          f"falha), {len(torre['saidas_orfas'])} saída(s) "
          f"órfã(s), {len(torre['degradacoes'])} "
          f"degradação(ões) declarada(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
