#!/usr/bin/env python3
"""
corrida.py — a PISTA EXPRESSA do Karutaro.

Roda SOMENTE os pedidos que vieram do banco (wants com pedido_id)
e ainda nao tem entrega. Nao revisa a fila inteira, nao rele fato
fresco, nao grita (quem grita e o turno completo). Objetivo: o
pedido do visitante virar entrega em poucos minutos, numa fila
propria (workflow express.yml, concurrency karutaro-express),
sem esperar o turno completo.

Quem chama: o workflow express.yml — despertado pelo porteiro
(workflow_dispatch) ou por push em expresso.txt.
"""
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

import intake_sb
import hunter

MAX_PEDIDOS = 3


def main():
    import hashlib as _hl
    _hh = _hl.sha256(hunter.JINA_KEY.encode()).hexdigest()[:8] if hunter.JINA_KEY else "-"
    hunter.log(f"jina: chave {'presente' if hunter.JINA_KEY else 'AUSENTE'} ({len(hunter.JINA_KEY)} caracteres, impressão digital {_hh}, começa com jina_: {hunter.JINA_KEY.startswith('jina_')})")
    # 1) pega os pedidos novos do banco (e marca entregues antigos)
    try:
        intake_sb.main()
    except SystemExit:
        pass
    except Exception as e:
        hunter.log(f"corrida: intake falhou ({type(e).__name__}: "
                   f"{str(e)[:120]}) — sigo com o wants.json local")

    wants = json.loads((BASE / "wants.json").read_text(encoding="utf-8"))
    # Limpeza do quadro (2026-12-14): mesma regua do turno completo
    # — produto expirado/teste/duplicata nao caca nem na expressa.
    try:
        import quadro
        _mudancas = quadro.aplicar(wants)
        for _m in _mudancas:
            hunter.log(f"quadro: {_m}")
        if _mudancas:
            (BASE / "wants.json").write_text(
                json.dumps(wants, ensure_ascii=False, indent=1),
                encoding="utf-8")
    except Exception as e:
        hunter.log(f"quadro: limpeza falhou ({type(e).__name__}) "
                   "— a corrida segue")
    alvos = []
    for w in wants:
        if not w.get("pedido_id") or not w.get("active", True):
            continue
        # Fora da (re)caça por decisão registrada
        # (dados/exclusoes.json): a pista expressa também pula
        # — foi uma entrega marcada requer_reclassificacao que
        # manteve o QUERO 116 sendo recaçado (caso B26).
        _excl = hunter._recaca_excluido(w.get("number"))
        if _excl:
            hunter.log(f"corrida: QUERO Nº {w.get('number')} "
                       f"PULADO — fora da (re)caça por decisão "
                       f"registrada ({_excl.get('data', '?')}): "
                       f"{_excl.get('motivo', '')}")
            continue
        res_file = BASE / f"results-{w.get('number')}.json"
        if res_file.exists():
            try:
                prev = json.loads(res_file.read_text(encoding="utf-8"))
                # B11/B26: 'ja entregue' e o predicado UNICO de
                # intake_sb.entrega_valida — arquivo com eye_error,
                # entrega vazia, 0 fits ou carimbo
                # requer_reclassificacao NAO e entrega: a pista
                # recaça (foi o carimbo que congelou o QUERO 116).
                if intake_sb.entrega_valida(prev, w.get("kind")):
                    continue  # ja entregue
            except Exception:
                pass
        alvos.append(w)
    alvos.sort(key=lambda w: w.get("number", 0))
    alvos = alvos[:MAX_PEDIDOS]
    if not alvos:
        hunter.log("corrida: nenhum pedido novo na pista")
        return 0

    run_start = datetime.now(hunter.JST)
    melhor = None  # (swept_at, want, results)
    for want in alvos:
        hunter.log(f"=== CORRIDA QUERO Nº {want.get('number')}: "
                   f"{want.get('what')} ===")
        kind = want.get("kind")
        try:
            if kind == "fato":
                results = hunter.hunt_fact(want)
            elif kind == "prazo":
                results = hunter.hunt_deadline(want)
            elif kind == "vigia":
                results = hunter.hunt_watch(want)
            else:
                results = hunter.hunt(want)
        except Exception as e:
            hunter.log(f"corrida QUERO Nº {want.get('number')}: FALHOU "
                       f"({type(e).__name__}: {str(e)[:140]})")
            results = {
                "kind": kind or "?", "want_number": want.get("number"),
                "want_what": want.get("what"),
                "swept_at": datetime.now(hunter.JST).isoformat(
                    timespec="seconds"),
                "eye_error": True,
                "error": f"{type(e).__name__}: {str(e)[:200]}",
                "places": [], "fits": [], "fits_total": 0}
        # Mesma regra do turno (armadilha preventiva 1, via
        # hunter._grava_entrega): entrega de fato VAZIA nao se
        # grava — ausencia = nao entregue, a pista tenta de novo,
        # e o parcial salvo por hunt_fact sobrevive.
        hunter._grava_entrega(want, results)
        if not results.get("eye_error"):
            try:
                sw = datetime.fromisoformat(results.get("swept_at", ""))
                if sw >= run_start - timedelta(minutes=5) and (
                        melhor is None or sw >= melhor[0]):
                    melhor = (sw, want, results)
            except Exception:
                pass

    # quadro: so gira se houve entrega nova (mesma regra do turno)
    if melhor is not None:
        board_file = BASE / "board.json"
        try:
            board = json.loads(board_file.read_text(encoding="utf-8"))
        except Exception:
            board = {}
        try:
            import quadro
            board = quadro.board_publico(melhor[1], melhor[2], wants,
                                         board.get("changes"))
        except Exception:
            board = {"want": None, "results": melhor[2]}
        board_file.write_text(
            json.dumps(board, ensure_ascii=False, indent=1),
            encoding="utf-8")
        hunter.log(f"corrida: quadro atualizado pro QUERO Nº "
                   f"{melhor[1].get('number')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
