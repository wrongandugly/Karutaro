#!/usr/bin/env python3
"""JVGT — selador: move lote aprovado da caixa privada pra prova.

O gabarito nunca entra no repo publico: o lote (fotos de trabalho +
perguntas aprovadas) chega pela caixa privada jvgt-fotos, este robo
baixa com a chave da frota, acrescenta na prova da leva no bucket
privado jvgt-provas, atualiza o inventario publico (so contagens) e
apaga os objetos da caixa. Idempotente por nome de arquivo: rodar de
novo nao duplica foto nem pergunta.
"""
import json, os, sys, urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

BASE = Path(__file__).resolve().parent
SB_URL = "https://epfntdlcewejocymrmxh.supabase.co"
SECRET = os.environ.get("SUPABASE_AGAINDEX_SECRET") or ""
JST = timezone(timedelta(hours=9))


def sb(method, caminho, dados=None, tipo="application/json", upsert=False):
    req = urllib.request.Request(SB_URL + caminho, data=dados, method=method)
    req.add_header("apikey", SECRET)
    req.add_header("Authorization", "Bearer " + SECRET)
    if dados is not None:
        req.add_header("Content-Type", tipo)
    if upsert:
        req.add_header("x-upsert", "true")
    with urllib.request.urlopen(req, timeout=120) as r:
        corpo = r.read()
        return corpo


def mesclar(prova, lote):
    """Acrescenta fotos do lote que ainda nao estao na prova.
    Devolve (prova, fotos_novas, perguntas_novas)."""
    existentes = {f["arquivo"] for f in prova.get("fotos", [])}
    novas = [f for f in lote["fotos"] if f["arquivo"] not in existentes]
    prova.setdefault("fotos", []).extend(novas)
    return prova, len(novas), sum(len(f["perguntas"]) for f in novas)


def main():
    if not SECRET:
        print("selar: SUPABASE_AGAINDEX_SECRET ausente — nada selado")
        return 1
    gatilho = json.loads((BASE / "selar.json").read_text(encoding="utf-8"))
    lote = json.loads(sb("GET", "/storage/v1/object/jvgt-fotos/"
                         + gatilho["payload"]).decode("utf-8"))
    perguntas = [p for f in lote["fotos"] for p in f["perguntas"]]
    armadilhas = sum(1 for p in perguntas if p["tipo"] == "armadilha")
    assert len(lote["fotos"]) == gatilho["esperado_fotos"], "fotos do lote"
    assert len(perguntas) == gatilho["esperado_perguntas"], "perguntas do lote"
    assert armadilhas == gatilho["esperado_armadilhas"], "armadilhas do lote"
    leva = lote["leva"]
    prova = json.loads(sb("GET", f"/storage/v1/object/jvgt-provas/{leva}/prova.json")
                       .decode("utf-8"))
    antes_f = len(prova.get("fotos", []))
    antes_p = sum(len(f["perguntas"]) for f in prova.get("fotos", []))
    prova, novas_f, novas_p = mesclar(prova, lote)
    for foto in lote["fotos"]:
        origem = gatilho["fotos"][foto["arquivo"]]
        dados = sb("GET", "/storage/v1/object/jvgt-fotos/" + origem)
        assert len(dados) > 10000, f"foto curta demais: {foto['arquivo']}"
        sb("POST", f"/storage/v1/object/jvgt-provas/{leva}/{foto['arquivo']}",
           dados=dados, tipo="image/jpeg", upsert=True)
    sb("POST", f"/storage/v1/object/jvgt-provas/{leva}/prova.json",
       dados=json.dumps(prova, ensure_ascii=False).encode("utf-8"),
       upsert=True)
    # prova relida do cofre: contagem confere antes de limpar a caixa
    relida = json.loads(sb("GET", f"/storage/v1/object/jvgt-provas/{leva}/prova.json")
                        .decode("utf-8"))
    total_f = len(relida["fotos"])
    total_p = sum(len(f["perguntas"]) for f in relida["fotos"])
    assert total_f == antes_f + novas_f and total_p == antes_p + novas_p
    inventario = json.loads((BASE / "inventario.json").read_text(encoding="utf-8"))
    if novas_f:
        inventario["fotos"] = inventario.get("fotos", 0) + novas_f
        inventario["perguntas"] = inventario.get("perguntas", 0) + novas_p
        status = inventario.setdefault("perguntas_por_status", {})
        status["ativa"] = status.get("ativa", 0) + novas_p
        cats = inventario.setdefault("por_categoria", {})
        for foto in lote["fotos"]:
            if foto["arquivo"] in {f["arquivo"] for f in relida["fotos"]}:
                cats[foto.get("categoria", "Máquina")] = \
                    cats.get(foto.get("categoria", "Máquina"), 0) + 1
        temas = inventario.setdefault("por_tema", {})
        temas["usados"] = temas.get("usados", 0) + novas_f
        inventario["atualizado_em"] = datetime.now(JST).isoformat(timespec="seconds")
        (BASE / "inventario.json").write_text(
            json.dumps(inventario, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
    for nome in [gatilho["payload"], *gatilho["fotos"].values()]:
        try:
            sb("DELETE", "/storage/v1/object/jvgt-fotos/" + nome)
        except Exception as e:
            print(f"selar: aviso, caixa nao apagou {nome}: {e}")
    evidencia = {
        "leva": leva, "lote": lote.get("lote"),
        "selado_em": datetime.now(JST).isoformat(timespec="seconds"),
        "fotos_novas": novas_f, "perguntas_novas": novas_p,
        "armadilhas_no_lote": armadilhas,
        "prova_fotos_total": total_f, "prova_perguntas_total": total_p,
    }
    (BASE / "selo-resultado.json").write_text(
        json.dumps(evidencia, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    print("selar:", json.dumps(evidencia, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
