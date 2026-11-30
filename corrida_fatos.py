#!/usr/bin/env python3
"""
corrida_fatos.py — a PISTA RAPIDA DE FATOS do Karutaro.

A irma da pista expressa de pedidos (corrida.py), mas pra FATOS:
releituras urgentes nao esperam o turno completo (hunt.yml, 40 min
de fila). Uso tipico: entrega invalidada pela conferencia (QA),
entrega vazia, correcao urgente.

A FILA — releituras.json (raiz do repo): uma lista JSON simples
de numeros de QUERO de fato, na ordem em que devem ser lidos:

    [125, 107]

Quem alimenta: o Jarbas (conferencia) — invalida a entrega velha
(apaga o results-N.json e as fichas no facts.json) e empurra os
numeros pra ca. O push neste arquivo acorda a pista (workflow
expresso-fatos.yml, concurrency karutaro-fatos-express — grupo
PROPRIO, nunca o do turno). Tambem da pra acordar na mao
(workflow_dispatch).

A REGRA DA DIVIDA (a mesma da casa inteira): a fila so guarda
DIVIDAS. Numero cuja entrega ja esta boa (results-N.json com
lugares lidos, sem eye_error, nao parcial) SAI da fila sem
releitura — tenha sido paga pelo turno completo ou por esta
pista. Pra forcar uma releitura de entrega boa, invalide antes.
Numero que a pista leu e entregou sai da fila na hora; o que
falhou (olho, cota, rede) FICA na fila pra proxima corrida.

TETO: MAX_FATOS = 6 QUEROs por corrida — a cota do olho e
compartilhada com o turno completo, e a pista e curta por
desenho. Fila maior espera a proxima corrida.

A cacada em si e o hunter.hunt_fact de sempre, com TODAS as
guardas e armadilhas valendo (contradicao, numero x citacao,
selo por endereco, parcial incremental...). A gravacao e a do
hunter._grava_entrega: fato vazio NAO se grava.
"""
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

import hunter

FILA_FILE = BASE / "releituras.json"
MAX_FATOS = 6


def _fila_load():
    """Le a fila de releituras: lista de numeros (ordem importa).
    Tolera arquivo ausente (fila vazia) e o formato {"fila": [...]}."""
    if not FILA_FILE.exists():
        return []
    try:
        d = json.loads(FILA_FILE.read_text(encoding="utf-8"))
    except Exception:
        hunter.log("pista de fatos: releituras.json ilegivel — "
                   "trato como fila vazia")
        return []
    if isinstance(d, dict):
        d = d.get("fila", [])
    out = []
    for n in d if isinstance(d, list) else []:
        try:
            n = int(n)
        except Exception:
            continue
        if n not in out:
            out.append(n)
    return out


def _fila_save(fila):
    FILA_FILE.write_text(json.dumps(fila, ensure_ascii=False),
                         encoding="utf-8")


def _entrega_boa(want):
    """A entrega atual do QUERO, se ela ja paga a divida: arquivo
    de fato com lugares lidos, sem eye_error e nao parcial (os
    mesmos criterios da guarda de frescor e da fila do turno).
    Devolve o dict da entrega ou None."""
    f = BASE / f"results-{want.get('number')}.json"
    if not f.exists():
        return None
    try:
        prev = json.loads(f.read_text(encoding="utf-8"))
    except Exception:
        return None
    if prev.get("kind") not in (None, "fato"):
        return None
    if prev.get("eye_error") or prev.get("parcial"):
        return None
    if not prev.get("places"):
        return None
    return prev


def main():
    import hashlib as _hl
    _hh = _hl.sha256(hunter.JINA_KEY.encode()).hexdigest()[:8] \
        if hunter.JINA_KEY else "-"
    hunter.log(f"jina: chave {'presente' if hunter.JINA_KEY else 'AUSENTE'} "
               f"({len(hunter.JINA_KEY)} caracteres, impressão digital "
               f"{_hh}, começa com jina_: "
               f"{hunter.JINA_KEY.startswith('jina_')})")

    fila = _fila_load()
    if not fila:
        hunter.log("pista de fatos: fila vazia — nada a reler")
        return 0
    hunter.log(f"pista de fatos: fila de releituras = {fila}")

    wants = json.loads((BASE / "wants.json").read_text(encoding="utf-8"))
    por_numero = {w.get("number"): w for w in wants}

    # Triagem: separa divida de verdade do que ja esta pago/errado.
    alvos = []
    for n in list(fila):
        want = por_numero.get(n)
        if want is None:
            hunter.log(f"pista de fatos: QUERO Nº {n} nao existe no "
                       "wants.json — sai da fila")
            fila.remove(n)
            _fila_save(fila)
            continue
        if want.get("kind") != "fato" or not want.get("active", True):
            hunter.log(f"pista de fatos: QUERO Nº {n} nao e fato "
                       "ativo (kind=" + str(want.get("kind")) +
                       ") — sai da fila (esta pista e so de fatos)")
            fila.remove(n)
            _fila_save(fila)
            continue
        boa = _entrega_boa(want)
        if boa is not None:
            hunter.log(f"pista de fatos: QUERO Nº {n} ja tem entrega "
                       f"boa ({len(boa.get('places') or [])} lugares, "
                       f"de {boa.get('swept_at')}) — sai da fila SEM "
                       "releitura; pra forcar, invalide a entrega "
                       "antes")
            fila.remove(n)
            _fila_save(fila)
            continue
        alvos.append(want)
    if len(alvos) > MAX_FATOS:
        hunter.log(f"pista de fatos: {len(alvos)} dividas na fila; "
                   f"teto de {MAX_FATOS} por corrida — o resto "
                   "espera a proxima")
        alvos = alvos[:MAX_FATOS]
    if not alvos:
        hunter.log("pista de fatos: nenhuma divida a reler")
        return 0

    run_start = datetime.now(hunter.JST)
    melhor = None  # (swept_at, want, results) — entrega NOVA mais recente
    for want in alvos:
        n = want.get("number")
        hunter.log(f"=== PISTA RAPIDA QUERO Nº {n}: "
                   f"{want.get('what')} ===")
        try:
            results = hunter.hunt_fact(want)
        except Exception as e:
            hunter.log(f"pista de fatos QUERO Nº {n}: FALHOU "
                       f"({type(e).__name__}: {str(e)[:140]})")
            results = {
                "kind": "fato", "want_number": n,
                "want_what": want.get("what"),
                "swept_at": datetime.now(hunter.JST).isoformat(
                    timespec="seconds"),
                "eye_error": True,
                "error": f"{type(e).__name__}: {str(e)[:200]}",
                "places": [], "fits": [], "fits_total": 0}
        # Mesma regra do turno (armadilha preventiva 1, via
        # hunter._grava_entrega): entrega de fato VAZIA nao se
        # grava — ausencia = nao entregue, fica pra proxima.
        hunter._grava_entrega(want, results)
        if _entrega_boa(want) is not None:
            hunter.log(f"pista de fatos: QUERO Nº {n} ENTREGUE — "
                       "sai da fila")
            if n in fila:
                fila.remove(n)
                _fila_save(fila)
            # Pacote B: a mesma entrega boa paga tambem as filas
            # leve/profunda, se o numero estiver nelas.
            hunter._baixa_filas_apos_entrega(want, results)
            if not results.get("eye_error"):
                try:
                    sw = datetime.fromisoformat(
                        results.get("swept_at", ""))
                    if sw >= run_start - timedelta(minutes=5) and (
                            melhor is None or sw >= melhor[0]):
                        melhor = (sw, want, results)
                except Exception:
                    pass
        else:
            hunter.log(f"pista de fatos: QUERO Nº {n} ainda sem "
                       "entrega boa — FICA na fila pra proxima "
                       "corrida")

    # quadro: so gira se houve entrega nova (mesma regra da corrida)
    if melhor is not None:
        board_file = BASE / "board.json"
        try:
            board = json.loads(board_file.read_text(encoding="utf-8"))
        except Exception:
            board = {}
        board["want"] = melhor[1]
        board["results"] = melhor[2]
        board["wants"] = wants
        board_file.write_text(
            json.dumps(board, ensure_ascii=False, indent=1),
            encoding="utf-8")
        hunter.log(f"pista de fatos: quadro atualizado pro QUERO "
                   f"Nº {melhor[1].get('number')}")
    hunter.log(f"pista de fatos: fim da corrida — fila agora = {fila}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
