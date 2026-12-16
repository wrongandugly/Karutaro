#!/usr/bin/env python3
"""
dificeis.py — o sistema ESTACIONA E SEGUE da frota de leitura de
estações (aprovado pelo Fabricio em 2026-12-01: "acho que ficaremos
mais ágeis").

O problema que ele resolve: uma estação difícil (site fora do ar,
PDF ilegível, informação escondida em anexo, olhos divergindo)
comia o turno inteiro — o robô moía nela e três estações fáceis
ficavam sem leitura. Agora cada estação tem ORÇAMENTO de chamadas
de olho; estourou sem completar a leitura, o robô ESTACIONA a
estação na pilha (dificeis.json) com o motivo, e SEGUE pra próxima.
No fim do turno sai a conta (lidas OK / concluídas 100% NÃO DIZ /
estacionadas por motivo) — SEMPRE, inclusive num turno que abortou
tudo por cota: turno zerado também é turno, e fica no livro com a
marca do aborto (correção B32 da auditoria de 2026-12-02; antes, o
turno 100% falho não deixava linha nenhuma e era indistinguível
de "não houve turno"). Uma passada separada (refaz-dificeis.yml,
semanal + push em dificeis.json) pega SÓ a pilha, com orçamento
MAIOR e o livro de lições aplicado; quem completa sai da pilha.

REGRA DE OURO (a distinção que o Fabricio aprovou):
- NÃO DIZ é VEREDITO COMPLETO: a página oficial foi lida e ela
  simplesmente não diz. Leitura concluída NUNCA é estacionada.
- Estacionar é só pra "NÃO CONSEGUI LER": a leitura não completou
  (sem lugares lidos, erro do olho, orçamento estourado, parcial).
A ficha da estação estacionada aparece no diretório como LEITURA
PENDENTE — nunca um veredito inventado, nunca NÃO DIZ fingido.

Medida do orçamento: CHAMADAS DE OLHO por estação (o contador
_EYE_CALLS do hunter). É a medida que o código já conta por
entrega (results['eye_calls']) e é o recurso escasso de verdade
(cota grátis diária dos olhos). Valores: 12 na passada normal
(uma leitura funda típica usa 5–6; 12 é o dobro — generoso, só
estaciona quem é difícil de verdade) e 24 na passada de refazer.
Ajustáveis por ambiente: DIFICEIS_ORCAMENTO / DIFICEIS_ORCAMENTO_REFAZ.

Este módulo é puro (só stdlib, sem rede, sem olho): o hunter o usa
e os testes o exercitam direto.
"""
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

JST = timezone(timedelta(hours=9))

PILHA_FILE = "dificeis.json"
RESUMO_FILE = "dificeis-resumo.json"

# Motivos de estacionamento (códigos estáveis; rótulos pro Fabricio).
MOTIVOS = {
    "SITE_FORA": "site oficial inacessível ou fora do ar",
    "PDF_ILEGIVEL": "a informação mora num PDF que não deu pra ler",
    "ANEXO": "a informação mora num anexo/subpágina que a leitura "
             "não capturou",
    "DIVERGENCIA": "os olhos (ou olho × parser/molde) divergiram "
                   "nesta estação",
    "TEMPO": "orçamento de chamadas de olho da estação estourou",
    "OUTRO": "outro motivo (ver a nota)",
}

ORCAMENTO_NORMAL = 12
ORCAMENTO_REFAZ = 24


def _agora():
    return datetime.now(JST).isoformat(timespec="seconds")


def orcamento(redo=False):
    """Orçamento de chamadas de olho por estação."""
    env = "DIFICEIS_ORCAMENTO_REFAZ" if redo else "DIFICEIS_ORCAMENTO"
    try:
        v = int(os.environ.get(env, ""))
        if v > 0:
            return v
    except Exception:
        pass
    return ORCAMENTO_REFAZ if redo else ORCAMENTO_NORMAL


def estourado(usadas, limite):
    """True quando as chamadas de olho usadas atingem o limite."""
    return usadas >= limite


# ---------------------------------------------------------------- pilha

def carregar(base):
    """A pilha: {'atualizado_em':..., 'itens':[...]}. Tolera
    arquivo ausente/ilegível (pilha vazia) — a pilha nunca pode
    derrubar a caça."""
    try:
        d = json.loads((Path(base) / PILHA_FILE).read_text(
            encoding="utf-8"))
    except Exception:
        return {"atualizado_em": None, "itens": []}
    if not isinstance(d, dict) or not isinstance(d.get("itens"), list):
        return {"atualizado_em": None, "itens": []}
    return d


def salvar(base, pilha):
    pilha = dict(pilha)
    pilha["atualizado_em"] = _agora()
    (Path(base) / PILHA_FILE).write_text(
        json.dumps(pilha, ensure_ascii=False, indent=1),
        encoding="utf-8")
    return pilha


def _item(pilha, want_number):
    for it in pilha.get("itens", []):
        if it.get("want_number") == want_number:
            return it
    return None


def esta_estacionada(base, want_number):
    return _item(carregar(base), want_number) is not None


def estacionar(base, want_number, nome, motivo, nota="", agora=None):
    """Estaciona (ou re-estaciona) uma estação. Re-estacionar soma
    uma tentativa e atualiza motivo/nota/data — a primeira vez
    fica registrada. Motivo fora da tabela vira OUTRO."""
    if motivo not in MOTIVOS:
        nota = (nota + f" [motivo bruto: {motivo}]").strip()
        motivo = "OUTRO"
    agora = agora or _agora()
    pilha = carregar(base)
    it = _item(pilha, want_number)
    if it is None:
        it = {"want_number": want_number, "nome": nome or "",
              "motivo": motivo, "nota": nota or "",
              "primeira_vez": agora, "estacionada_em": agora,
              "tentativas": 1}
        pilha["itens"].append(it)
    else:
        it["tentativas"] = int(it.get("tentativas") or 0) + 1
        it["motivo"] = motivo
        it["nota"] = nota or it.get("nota") or ""
        it["estacionada_em"] = agora
        if nome:
            it["nome"] = nome
    salvar(base, pilha)
    return it


def desestacionar(base, want_number):
    """Tira a estação da pilha (a leitura completou — qualquer
    veredito vale, inclusive NÃO DIZ lido de verdade). Devolve
    True se ela estava na pilha."""
    pilha = carregar(base)
    it = _item(pilha, want_number)
    if it is None:
        return False
    pilha["itens"] = [x for x in pilha["itens"]
                      if x.get("want_number") != want_number]
    salvar(base, pilha)
    return True


def por_motivo(pilha):
    out = {}
    for it in pilha.get("itens", []):
        m = it.get("motivo") or "OUTRO"
        out[m] = out.get(m, 0) + 1
    return out


def reconciliacao_pilha(pilha, wants):
    """Reconciliação da pilha (correção B14 da auditoria de
    2026-12-02, SÓ a parte de reconciliação — nenhum estado
    terminal/teto foi criado): separa as estacionadas ACIONÁVEIS
    (QUERO ativo — as que a passada de refazer alcança, as mesmas
    de fila_refazer) das ÓRFÃS (QUERO desativado/ausente da lista
    de ativos: ficam na pilha, mas a fila nunca as pega). As órfãs
    NÃO são removidas da pilha — só passam a ser contadas e
    listadas à parte, pra pilha_total não misturar as duas coisas.

    `wants` é a lista de QUEROs ativos (a mesma que fila_refazer
    recebe); um QUERO presente mas com active=False também conta
    como inativo aqui."""
    ativos = set()
    for w in wants or []:
        if not isinstance(w, dict):
            continue
        n = w.get("number")
        if n is not None and w.get("active") is not False:
            ativos.add(n)
    acionaveis, orfas = [], []
    for it in pilha.get("itens", []):
        n = it.get("want_number")
        (acionaveis if n in ativos else orfas).append(n)
    return {"pilha_total": len(pilha.get("itens", [])),
            "pilha_refazer": len(acionaveis),
            "pilha_acionavel": len(acionaveis),
            "pilha_orfas": len(orfas),
            "acionaveis_want_numbers": acionaveis,
            "orfas_want_numbers": orfas}


def fila_refazer(pilha, wants):
    """A fila da passada de refazer: os QUEROs ativos cujo número
    está na pilha, NA ORDEM DA PILHA (quem estacionou primeiro,
    refaz primeiro). QUERO que saiu da lista de ativos não entra."""
    por_numero = {}
    for w in wants or []:
        n = w.get("number")
        if n is not None and n not in por_numero:
            por_numero[n] = w
    return [por_numero[it["want_number"]]
            for it in pilha.get("itens", [])
            if it.get("want_number") in por_numero]


# ------------------------------------------------------- classificação

def entrega_completa(results):
    """A régua de 'leitura concluída' — a MESMA da baixa das filas
    (leve/profundos): entrega de fato, com lugares lidos, sem
    eye_error e não parcial. Uma entrega completa cujas respostas
    são TODAS 'nao_diz' é uma leitura concluída com veredito NÃO
    DIZ — completa do mesmo jeito, e NUNCA estacionável.

    Exige lugar da camada OFICIAL (defeito 2026-12-16): entrega
    so com lugares nao-oficiais desestacionava a estacao, mas a
    montagem so monta camada oficial — a ficha pendente sumia
    sem substituta e o piso de cobertura abortava toda rodada
    (807 < 812). Sem leitura oficial, a leitura nao completou:
    a estacao FICA na pilha."""
    if not isinstance(results, dict):
        return False
    if results.get("kind") != "fato":
        return False
    if results.get("eye_error") or results.get("parcial"):
        return False
    if results.get("estacionada"):
        return False
    return any(isinstance(p, dict) and p.get("layer") == "oficial"
               for p in results.get("places") or [])


def classificar(sinais):
    """Classifica o fracasso de leitura em (motivo, nota) — ou
    (None, '') quando NÃO é caso de estacionar.

    sinais (dict):
      quota_abort   — a cota do olho acabou (problema da FROTA,
                      não da estação: não estaciona; o próximo
                      turno tenta de novo, como sempre foi)
      orcamento     — o orçamento da estação estourou
      site_caido    — a página oficial do cadastro caiu/mudou
      lugares       — quantos lugares foram lidos
      fetch_falhas  — buscas de página que falharam/curtas demais
      pdf_falhas    — dessas, quantas eram PDF
      divergencias  — divergências registradas na entrega
      nav_seguida   — a leitura perseguiu links de regras/anexos
      eye_error     — texto do erro do olho (vira a nota do OUTRO)
    """
    s = sinais or {}
    if s.get("quota_abort"):
        return None, ""
    if s.get("orcamento"):
        return "TEMPO", ("orçamento de chamadas de olho estourou "
                         "sem completar a leitura")
    lugares = int(s.get("lugares") or 0)
    fetch_falhas = int(s.get("fetch_falhas") or 0)
    pdf_falhas = int(s.get("pdf_falhas") or 0)
    if s.get("site_caido"):
        return "SITE_FORA", ("a página oficial do cadastro não "
                             "respondeu (caiu ou trocou de dono)")
    if lugares == 0 and fetch_falhas > 0:
        if pdf_falhas and pdf_falhas >= fetch_falhas:
            return "PDF_ILEGIVEL", ("todas as páginas que falharam "
                                    "eram PDF")
        return "SITE_FORA", (f"{fetch_falhas} página(s) não "
                             "responderam ou vieram vazias")
    if int(s.get("divergencias") or 0) > 0:
        return "DIVERGENCIA", (f"{s['divergencias']} divergência(s) "
                               "registrada(s) na entrega")
    if lugares > 0 and s.get("nav_seguida"):
        return "ANEXO", ("a leitura perseguiu os links de regras/"
                         "anexos e mesmo assim não capturou o que "
                         "faltava")
    if lugares == 0 and pdf_falhas > 0:
        return "PDF_ILEGIVEL", "a página-chave era um PDF ilegível"
    nota = str(s.get("eye_error") or "")[:160]
    return "OUTRO", nota or "leitura não completou (sem lugares lidos)"


# ---------------------------------------------------------------- conta

# A métrica que o hunter soma como "conta_naodiz" (correção B32):
# NÃO é "concluídas em NÃO DIZ" em geral — é a entrega COMPLETA em
# que answered == 0, ou seja, 100% NÃO DIZ em TODOS os critérios.
# O nome antigo no livro (nao_diz_concluidas) enganava; o nome
# canônico agora é concluidas_todas_nao_diz. A chave antiga segue
# gravada como ALIAS com o mesmo valor, porque o livro-razão já
# publicado a usa e qualquer leitor antigo não pode quebrar.
CHAVE_NAO_DIZ_NOVA = "concluidas_todas_nao_diz"
CHAVE_NAO_DIZ_ANTIGA = "nao_diz_concluidas"
NOTA_METRICA_NAO_DIZ = (
    "concluidas_todas_nao_diz = entregas completas com answered==0 "
    "(100% NÃO DIZ em todos os critérios); nao_diz_concluidas é o "
    "nome antigo da MESMA conta, mantido por compatibilidade")


def entrega_todas_nao_diz(results):
    """True só pra entrega COMPLETA com answered == 0 — a métrica
    de concluidas_todas_nao_diz. Uma entrega mista (algum critério
    respondido, answered > 0) NÃO conta, por mais NÃO DIZ que
    tenha nos outros critérios."""
    return entrega_completa(results) and not results.get("answered")


def registrar_resumo(base, resumo, pilha=None, wants=None):
    """Acrescenta a conta de um turno ao livro-razão
    dificeis-resumo.json (a conta que o Fabricio vê: quantas
    lidas OK, quantas concluídas 100% NÃO DIZ, quantas
    estacionadas por motivo, e o tamanho da pilha). Guarda as
    últimas 200.

    Correção B32: a conta é SEMPRE gravada — inclusive o turno
    zerado/abortado. Quem chama NÃO deve condicionar a chamada às
    contas serem > 0: turno que abortou tudo por cota entra com
    zeros + "abortado": True + "motivo_aborto" (quando conhecido),
    e ganha a marca "turno_sem_entregas". Contas ausentes viram 0.

    Com pilha+wants, a entrada ganha a reconciliação B14
    (pilha_refazer × pilha_orfas, com os want_numbers órfãos)."""
    path = Path(base) / RESUMO_FILE
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(d, dict):
            d = {}
    except Exception:
        d = {}
    corridas = d.get("corridas")
    if not isinstance(corridas, list):
        corridas = []
    entrada = {"em": _agora()}
    entrada.update(resumo or {})
    # Métrica NÃO DIZ esclarecida + alias compatível (B32).
    valor_nd = entrada.get(CHAVE_NAO_DIZ_NOVA,
                           entrada.get(CHAVE_NAO_DIZ_ANTIGA, 0))
    try:
        valor_nd = int(valor_nd or 0)
    except Exception:
        valor_nd = 0
    entrada[CHAVE_NAO_DIZ_NOVA] = valor_nd
    entrada[CHAVE_NAO_DIZ_ANTIGA] = valor_nd
    entrada["nota_metrica_nao_diz"] = NOTA_METRICA_NAO_DIZ
    # Zeros explícitos: turno abortado não some do livro (B32).
    for chave in ("lidas_ok", "estacionadas"):
        try:
            entrada[chave] = int(entrada.get(chave) or 0)
        except Exception:
            entrada[chave] = 0
    motivo_aborto = (entrada.get("motivo_aborto")
                     or entrada.get("abort_reason") or "")
    if entrada.get("abortado") or motivo_aborto:
        entrada["abortado"] = True
        if motivo_aborto:
            entrada["motivo_aborto"] = str(motivo_aborto)
    if not (entrada["lidas_ok"] or valor_nd or entrada["estacionadas"]):
        entrada["turno_sem_entregas"] = True
    # Reconciliação da pilha: órfãs à parte das acionáveis (B14).
    if pilha is not None and wants is not None:
        entrada.update(reconciliacao_pilha(pilha, wants))
    corridas.append(entrada)
    d["corridas"] = corridas[-200:]
    path.write_text(json.dumps(d, ensure_ascii=False, indent=1),
                    encoding="utf-8")
    return entrada


def registrar_turno_sempre(base, resumo, pilha=None, wants=None):
    """Atalho com o contrato B32 no nome: o turno é registrado
    SEMPRE — com entregas, zerado ou abortado por cota. É o mesmo
    registrar_resumo; existe pra o chamador não recriar a condição
    "só grava se alguma conta > 0" que escondia os turnos falhos."""
    return registrar_resumo(base, resumo, pilha=pilha, wants=wants)
