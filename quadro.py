#!/usr/bin/env python3
"""Regras do quadro do Karutaro — limpeza sem apagar histórico.

Auditoria de 2026-12-13 (aprovada pelo Fabricio: "Limpa"): o quadro
tinha 530 pedidos, 528 ativos — 522 da fila interna de estações
(onda do robô), o QUERO Nº 2 (teste da frota de 24/11) ativo havia
19 dias, 3 produtos velhos e 27 cópias da mesma estação
(クロスウェイなかまち, defeito do montador). Nada expirava: `active`
ficava ligado para sempre e a vitrine mostrava a entrega mais
recente fosse de quem fosse — quase sempre uma estação do bastidor.

Este módulo é a régua única, por regras (sem IA), que separa:

- origem "pessoa"        — pedido de gente (site, issue, povo).
                           É o ÚNICO que entra na vitrine pública.
- origem "fila-estacoes" — a fila interna de leitura de estações
                           (onda-robo-*). Continua caçando no
                           bastidor, com nome próprio, fora da
                           vitrine.
- origem "teste-frota"   — teste interno (QUERO Nº 2 e Nº 90).
                           Arquivado com selo "teste da frota",
                           fora da caça e da vitrine, visível no
                           arquivo.

Ciclo de vida (estado):
- "ativa"     — caçando (pessoa na vitrine; estação no bastidor).
- "encerrada" — produto de pessoa que completou 14 dias sem
                reativação. Sai da caça, aparece na aba
                Encerradas com botão de reativar (reativar cria
                um pedido novo pelo formulário — o histórico do
                velho fica intacto).
- "arquivada" — teste da frota e cópias duplicadas consolidadas.
                Nunca apagada: o arquivo é visível na página.

Duplicatas da fila (mesma estação, mesmo roteiro): a cópia mais
antiga é a canônica e continua ativa; as outras são arquivadas
apontando pra ela (`consolidado_no`), e a canônica carrega o
contador (`copias_consolidadas`, `registros_total`).

`aplicar(wants)` é idempotente: rodar de novo não muda nada além
do que o relógio já mudou (expiração). O hunter chama no começo de
cada turno; a página lê as seções prontas de board.json["quadro"].
"""
import re
import unicodedata
from datetime import datetime, timedelta, timezone

JST = timezone(timedelta(hours=9))
EXPIRA_PRODUTO_DIAS = 14

# Testes internos conhecidos pelo número (histórico): o Nº 2 é o
# teste da frota de 24/11/2026 ("Onsen em Nagano", rodada 13) e o
# Nº 90 o teste do furtivo (já desativado em 29/11). Teste novo
# nasce com selo="teste da frota" e entra pela mesma regra.
TESTE_FROTA_NUMEROS = {2, 90}
SELO_TESTE = "teste da frota"
NOME_BASTIDOR = "Fila das estações — bastidor do Karutaro"


def _norm(s):
    s = unicodedata.normalize("NFKC", s or "")
    return re.sub(r"[\s　・･:：/／「」『』【】()（）\-−—]+", "",
                  s).lower()


def classificar(w):
    """Origem do pedido: pessoa | fila-estacoes | teste-frota."""
    if w.get("selo") == SELO_TESTE or \
            w.get("number") in TESTE_FROTA_NUMEROS:
        return "teste-frota"
    note = (w.get("note") or "").strip()
    if note.startswith("onda-robo"):
        return "fila-estacoes"
    # Roteiro de estação sem nota (ondas antigas): o texto manda.
    if (w.get("what") or "").startswith("道の駅") and \
            "Onda do robô" in (w.get("details") or ""):
        return "fila-estacoes"
    return "pessoa"


def _data(iso):
    try:
        d = datetime.fromisoformat(iso)
    except Exception:
        return None
    return d if d.tzinfo else d.replace(tzinfo=JST)


def expira_em(w):
    """Quando um produto de pessoa encerra (14 dias da postagem
    ou da última reativação). None pra quem não expira."""
    if classificar(w) != "pessoa" or w.get("kind") != "produto":
        return None
    base = max([d for d in (_data(w.get("posted_at")),
                             _data(w.get("reativado_em"))) if d],
               default=None)
    return base + timedelta(days=EXPIRA_PRODUTO_DIAS) if base else None


def eh_vitrine(w):
    """Só pedido de pessoa, ativo, aparece na vitrine pública."""
    return classificar(w) == "pessoa" and bool(w.get("active")) \
        and w.get("estado", "ativa") == "ativa"


def _transicao(w, estado, motivo, agora, mudancas):
    if w.get("estado") != estado or w.get("motivo_estado") != motivo:
        w["estado"] = estado
        w["motivo_estado"] = motivo
        w["estado_em"] = agora.isoformat(timespec="seconds")
        mudancas.append(
            f"QUERO Nº {w.get('number')}: {estado} — {motivo}")


def aplicar(wants, agora=None):
    """Aplica classificação + ciclo de vida + consolidação.
    Muta os dicts no lugar e devolve a lista de mudanças (texto,
    pro log). Histórico nunca é apagado: só ganha carimbo."""
    agora = agora or datetime.now(JST)
    mudancas = []

    # Auto-cura: merge que dobrou o caderno (mesmo number duas
    # vezes, um carimbado e um nao — caso real de 14/12/2026,
    # 566 -> 1.097) volta a um registro por numero, ficando o
    # mais completo (com estado/origem vence o pelado).
    vistos = {}
    unicos = []
    for w in wants:
        n = w.get("number")
        if n is None or n not in vistos:
            if n is not None:
                vistos[n] = len(unicos)
            unicos.append(w)
            continue
        atual = unicos[vistos[n]]
        riqueza = lambda x: (bool(x.get("estado")), len(x))
        if riqueza(w) > riqueza(atual):
            unicos[vistos[n]] = w
        mudancas.append(
            f"QUERO Nº {n}: registro dobrado no caderno "
            "consolidado em um só")
    if len(unicos) != len(wants):
        wants[:] = unicos

    for w in wants:
        origem = classificar(w)
        if w.get("origem") != origem:
            w["origem"] = origem
            mudancas.append(
                f"QUERO Nº {w.get('number')}: origem {origem}")

    # --- duplicatas da fila: consolida, não apaga -----------------
    grupos = {}
    for w in wants:
        if w.get("origem") != "fila-estacoes":
            continue
        chave = (w.get("kind"), _norm(w.get("what")),
                 _norm(w.get("details")))
        grupos.setdefault(chave, []).append(w)
    for grupo in grupos.values():
        if len(grupo) < 2:
            continue
        grupo.sort(key=lambda w: w.get("number") or 0)
        canon = grupo[0]
        copias = grupo[1:]
        if canon.get("copias_consolidadas") != len(copias) or \
                canon.get("registros_total") != len(grupo):
            canon["copias_consolidadas"] = len(copias)
            canon["registros_total"] = len(grupo)
            mudancas.append(
                f"QUERO Nº {canon.get('number')}: {len(copias)} "
                f"cópia(s) duplicada(s) consolidadas "
                f"({len(grupo)} registros no total)")
        for c in copias:
            if c.get("active"):
                c["active"] = False
            c["consolidado_no"] = canon.get("number")
            _transicao(c, "arquivada",
                       "cópia duplicada da mesma estação — "
                       f"consolidada no QUERO Nº "
                       f"{canon.get('number')}",
                       agora, mudancas)

    # --- ciclo de vida por origem ---------------------------------
    for w in wants:
        if w.get("consolidado_no"):
            continue  # já arquivada acima
        origem = w.get("origem")
        if origem == "teste-frota":
            if w.get("selo") != SELO_TESTE:
                w["selo"] = SELO_TESTE
            if w.get("active"):
                w["active"] = False
            _transicao(w, "arquivada",
                       "teste interno da frota — fora da caça "
                       "e da vitrine, guardado no arquivo",
                       agora, mudancas)
        elif origem == "pessoa" and w.get("kind") == "produto":
            exp = expira_em(w)
            if exp:
                iso = exp.isoformat(timespec="seconds")
                if w.get("expira_em") != iso:
                    w["expira_em"] = iso
            if exp and agora >= exp:
                if w.get("active"):
                    w["active"] = False
                _transicao(w, "encerrada",
                           f"produto expirou: {EXPIRA_PRODUTO_DIAS} "
                           "dias sem reativação (reativar cria um "
                           "pedido novo; este fica no histórico)",
                           agora, mudancas)
            elif not w.get("active") and \
                    w.get("estado") != "encerrada":
                _transicao(w, "encerrada",
                           "já estava encerrada antes da limpeza",
                           agora, mudancas)
            elif w.get("active"):
                _transicao(w, "ativa", "pedido de pessoa na vitrine",
                           agora, mudancas)
        elif w.get("active"):
            motivo = ("fila interna de estações — bastidor, "
                      "fora da vitrine" if origem == "fila-estacoes"
                      else "pedido de pessoa na vitrine")
            _transicao(w, "ativa", motivo, agora, mudancas)
        elif w.get("estado") not in ("encerrada", "arquivada"):
            _transicao(w, "encerrada",
                       "já estava encerrada antes da limpeza",
                       agora, mudancas)
    return mudancas


# Exposição D (2026-12-14, ordem do Fabricio): a camada PÚBLICA
# do quadro não mostra teto de preço nem detalhe pessoal (data de
# visita, rotina). O caderno (wants.json) guarda o que o caçador
# precisa pra caçar; a vitrine mostra só o pedido.
_RE_PESSOAL = re.compile(
    r"[^.]*\b(vou visitar|visito|viagem|semana de \d|"
    r"dia \d{1,2} de \w+|\d{1,2}/\d{1,2})\b[^.]*\.?\s*",
    re.IGNORECASE)


def _detalhe_publico(texto):
    limpo = _RE_PESSOAL.sub("", texto or "").strip()
    return limpo


def _item(w):
    return {
        "number": w.get("number"),
        "what": w.get("what"),
        "kind": w.get("kind"),
        "origem": w.get("origem") or classificar(w),
        "estado": w.get("estado"),
        "selo": w.get("selo"),
        "motivo_estado": w.get("motivo_estado"),
        "posted_at": w.get("posted_at"),
        "expira_em": w.get("expira_em"),
        "ceiling": None,
        "details": _detalhe_publico(w.get("details")),
        "copias_consolidadas": w.get("copias_consolidadas"),
        "registros_total": w.get("registros_total"),
        "consolidado_no": w.get("consolidado_no"),
    }


def secoes(wants, agora=None):
    """As seções do quadro pra página (board.json["quadro"]):
    vitrine (só pessoa ativa), encerradas (com reativar), arquivo
    visível (teste da frota + duplicatas consolidadas com
    contador) e o bastidor da fila de estações (nome próprio,
    contagens — a lista de 500+ estações não é vitrine)."""
    agora = agora or datetime.now(JST)
    vitrine, encerradas, arquivo = [], [], []
    bastidor = {"nome": NOME_BASTIDOR, "total": 0, "ativas": 0,
                "arquivadas": 0, "copias_consolidadas": 0}
    consolidadas = {}
    for w in wants:
        origem = w.get("origem") or classificar(w)
        if w.get("consolidado_no"):
            consolidadas.setdefault(
                w["consolidado_no"], []).append(w.get("number"))
            bastidor["total"] += 1
            bastidor["arquivadas"] += 1
            bastidor["copias_consolidadas"] += 1
            continue
        if origem == "fila-estacoes":
            bastidor["total"] += 1
            if w.get("active"):
                bastidor["ativas"] += 1
            else:
                bastidor["arquivadas"] += 1
            continue
        if origem == "teste-frota":
            arquivo.append(_item(w))
        elif w.get("estado") == "encerrada" or not w.get("active"):
            encerradas.append(_item(w))
        else:
            vitrine.append(_item(w))
    # duplicatas consolidadas entram no arquivo como UM item com
    # contador (a canônica segue no bastidor; o arquivo mostra o
    # defeito e os números das cópias, sem esconder nada)
    por_numero = {w.get("number"): w for w in wants}
    for numero, copias in sorted(consolidadas.items()):
        canon = por_numero.get(numero) or {}
        item = _item(canon)
        item["estado"] = "arquivada"
        item["selo"] = "duplicatas consolidadas"
        item["motivo_estado"] = (
            f"{len(copias)} cópias da mesma estação nasceram por "
            f"defeito do montador e foram consolidadas neste "
            f"registro (o que segue caçando no bastidor)")
        item["copias_numeros"] = sorted(copias)
        arquivo.append(item)
    ordem = lambda i: i.get("number") or 0
    return {
        "gerado_em": agora.isoformat(timespec="seconds"),
        "vitrine": sorted(vitrine, key=ordem),
        "encerradas": sorted(encerradas, key=ordem),
        "arquivo": sorted(arquivo, key=ordem),
        "bastidor": bastidor,
        "contagens": {
            "total": len(wants),
            "vitrine": len(vitrine),
            "encerradas": len(encerradas),
            "arquivo": len(arquivo),
            "bastidor_ativas": bastidor["ativas"],
        },
    }


def board_publico(want, results, wants, changes=None):
    """board.json público: só vitrine. O caderno inteiro (wants,
    com teto de preço) NÃO vai pro arquivo baixável — correção
    2026-12-14: a tela já escondia o teto, o JSON não."""
    want_pub = None
    if want:
        want_pub = _item(want)
    return {"want": want_pub, "results": results,
            "changes": changes or [], "quadro": secoes(wants)}
