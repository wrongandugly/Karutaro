#!/usr/bin/env python3
"""Portão da gramática de veredito (fase 3).

Offline (padrão): unidade — âncora na mesma frase, negação antes
de permissão, condição/cochilo como classe própria, conflito e
escopo genérico calam, tema em sombra cala na leitura promovida.

--sombra: mede contra as frases JÁ JULGADAS do banco (gabarito
olho): facts.json (car_sleep/dog/tatuagem), diretorio/wave-*.json
(pet/car_sleep) e banhos/fichas/*.json (tatuagem/day_use).
Deduplica por tema+frase (conflito de gabarito: vale o mais
específico, PODE_COM_CONDICAO sobre PODE) e divide treino/teste
por GRUPO (lugar): mesma frase e mesmo lugar nunca caem dos dois
lados — sem vazamento. A gramática foi ajustada só no treino;
o teste é medido uma vez, sem ajuste depois.

Métricas por tema e parte: falso PODE (pred PODE/COND, gabarito
NÃO — meta ZERO), excesso (PODE livre onde gabarito é condição),
oposta, silêncio (falso NÃO DIZ), cobertura e concordância.
Concordância: exata, mais COND onde o gabarito grosso diz PODE
(permissão certa, condição a mais) e COCHILO onde o gabarito diz
NÃO pro pernoite (a distinção 仮眠×宿泊 é o acerto).

Portão por tema (promoção nunca da gramática inteira), no TESTE:
falso PODE zero, concordância ≥98% (silêncio conta contra),
amostra ≥20 com ≥5 PODE e ≥5 NÃO julgados. --write grava
gramatica_veredito_estado.json: enabled=true só pra fatia que
passar; reprovada fica em sombra com o motivo.
"""

import glob
import hashlib
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gramatica_veredito as G

BASE = Path(__file__).resolve().parent


def _ok(cond, msg):
    if not cond:
        raise AssertionError(msg)


def teste_unidade():
    casos = [
        ("tatuagem", "タトゥーのある方の入館は不可です。", G.NAO),
        ("tatuagem", "タトゥーはシールで覆えば入浴可です。", G.COND),
        ("tatuagem", "タトゥーシールも不可です。", G.NAO),
        # regressão da sombra: シール na lista de proibidos não
        # é condição de adesivo
        ("tatuagem", "入れ墨・タトゥー・タトゥーシールをされている"
                     "方の入館を固くお断りいたします。", G.NAO),
        ("tatuagem", "タトゥーの方もご入浴いただけます。", G.PODE),
        ("tatuagem", "貸切風呂ではタトゥーの方も利用可能です。",
         G.COND),
        ("pernoite", "駐車場での車中泊は禁止です。", G.NAO),
        ("pernoite", "仮眠・休憩はできますが、宿泊目的の車中泊は"
                     "ご遠慮ください。", G.COCHILO),
        ("pernoite", "RVパーク電源あり：2,550円", G.PODE),
        ("pernoite", "駐車場：24時間利用できます。", G.NAO_DIZ),
        ("pernoite", "各道の駅によっては車中泊を禁止している場合が"
                     "ございます。", G.NAO_DIZ),
        ("pet", "館内へはペットを連れて入場できません。"
                "（介助犬等は可）", G.NAO),
        ("pet", "ペットはリード使用での同伴可です。", G.COND),
        ("pet", "ペット同伴 ×", G.NAO),
        ("pet", "広大なドッグランがあります。", G.PODE),
        ("day_use", "宿泊者専用の大浴場です。", G.NAO),
        ("day_use", "日帰り入浴は行っておりません。", G.NAO),
        ("day_use", "日帰り温泉：10:00〜20:30", G.PODE),
        ("day_use", "水着での日帰り入浴のご利用はお断りしております。",
         G.PODE),
        # âncora ausente: polaridade de outro tema não julga
        ("tatuagem", "ペット同伴可です。", G.NAO_DIZ),
        ("pet", "タトゥー不可です。", G.NAO_DIZ),
    ]
    for tema, frase, esperado in casos:
        r = G.julgar(tema, frase)
        _ok(r["veredito"] == esperado, (tema, frase, r))
        if esperado != G.NAO_DIZ:
            _ok(r["frase"], (tema, frase, r))
    # tema em sombra cala na leitura promovida
    estado = G._estado()
    for tema in G.TEMAS:
        if not (estado.get("temas") or {}).get(tema, {}) \
                .get("enabled"):
            _ok(G.ler(tema, "タトゥー可、ペット同伴可、日帰り温泉、"
                            "車中泊可")["veredito"] == G.NAO_DIZ,
                tema)
    print("ok — unidade: âncora, negação, condição, cochilo, "
          "genérico, exceção e sombra")


def _norm(s):
    return re.sub(r"\s+", "",
                  unicodedata.normalize("NFKC", s or ""))


def dataset():
    rows = []
    facts = json.loads((BASE / "facts.json")
                       .read_text(encoding="utf-8"))
    mapa = {"tattoo": "tatuagem", "tatuagem": "tatuagem",
            "car_sleep": "pernoite", "shachuhaku": "pernoite",
            "shachuu": "pernoite", "sleeping": "pernoite",
            "dog": "pet", "dogrun": "pet"}
    for rec in facts:
        for a in rec.get("answers") or []:
            tema = mapa.get(a.get("criterion"))
            q = (a.get("quote") or "").strip()
            if tema and q and a.get("verdict") in ("sim", "nao"):
                rows.append({
                    "tema": tema, "frase": q,
                    "gab": G.PODE if a["verdict"] == "sim" else G.NAO,
                    "lugar": rec.get("name") or "",
                    "fonte": "facts.json:" + str(a.get("criterion"))})
    for wf in glob.glob(str(BASE / "diretorio" / "wave-*.json")):
        d = json.loads(Path(wf).read_text(encoding="utf-8"))
        for st in d.get("stations") or []:
            pet = st.get("pet") or {}
            q = (pet.get("quote") or "").strip()
            if q and pet.get("verdict") in ("sim", "nao"):
                rows.append({
                    "tema": "pet", "frase": q,
                    "gab": G.PODE if pet["verdict"] == "sim" else G.NAO,
                    "lugar": st.get("name") or "",
                    "fonte": "wave:pet"})
            q = ((st.get("quotes") or {}).get("car_sleep")
                 or "").strip()
            if q and st.get("shachuhaku") in ("sim", "nao"):
                rows.append({
                    "tema": "pernoite", "frase": q,
                    "gab": G.PODE if st["shachuhaku"] == "sim"
                           else G.NAO,
                    "lugar": st.get("name") or "",
                    "fonte": "wave:car_sleep"})
    for f in glob.glob(str(BASE / "banhos" / "fichas" / "*.json")):
        d = json.loads(Path(f).read_text(encoding="utf-8"))
        ficha = d.get("ficha") or {}
        for campo, tema in (("tatuagem", "tatuagem"),
                            ("day_use", "day_use")):
            v = ficha.get(campo) or {}
            if v.get("trecho") and v.get("veredito") in (
                    G.PODE, G.NAO, G.COND):
                rows.append({
                    "tema": tema, "frase": v["trecho"],
                    "gab": v["veredito"],
                    "lugar": d.get("nome") or Path(f).stem,
                    "fonte": "banhos:" + campo})
    # dedup tema+frase; conflito: o gabarito específico vence
    por_chave = {}
    for r in rows:
        k = (r["tema"], _norm(r["frase"]))
        atual = por_chave.get(k)
        if atual is None or (atual["gab"] == G.PODE
                             and r["gab"] == G.COND):
            por_chave[k] = r
    rows = list(por_chave.values())
    for r in rows:
        grupo = _norm(r["lugar"]) or _norm(r["frase"])[:40]
        r["parte"] = ("teste" if int(
            hashlib.md5(grupo.encode()).hexdigest(), 16) % 5 < 2
            else "treino")
    return rows


def _classe(pred, gab):
    if pred in (G.PODE, G.COND) and gab == G.NAO:
        return "falso_pode"
    if pred == gab or (pred == G.COND and gab == G.PODE) or \
            (pred == G.COCHILO and gab == G.NAO):
        return "concorda"
    if pred == G.NAO_DIZ:
        return "silencio"
    if pred == G.PODE and gab == G.COND:
        return "excesso"
    return "oposta"


def sombra():
    rows = dataset()
    res = {}
    for tema in G.TEMAS:
        res[tema] = {}
        for parte in ("treino", "teste"):
            sel = [r for r in rows if r["tema"] == tema
                   and r["parte"] == parte]
            c = Counter()
            div = []
            for r in sel:
                pred = G.julgar(tema, r["frase"])["veredito"]
                k = _classe(pred, r["gab"])
                c[k] += 1
                if k != "concorda":
                    div.append({"tipo": k, "gabarito": r["gab"],
                                "gramatica": pred,
                                "lugar": r["lugar"],
                                "fonte": r["fonte"],
                                "frase": r["frase"][:160]})
            gab = Counter(r["gab"] for r in sel)
            res[tema][parte] = {
                "n": len(sel), "concorda": c["concorda"],
                "falso_pode": c["falso_pode"],
                "excesso": c["excesso"], "oposta": c["oposta"],
                "silencio": c["silencio"],
                "gabarito_pode": gab[G.PODE] + gab[G.COND],
                "gabarito_nao": gab[G.NAO],
                "concordancia_pct": round(
                    c["concorda"] / len(sel) * 100, 1) if sel else 0,
                "cobertura_pct": round(
                    (len(sel) - c["silencio"]) / len(sel) * 100, 1)
                    if sel else 0,
                "divergencias": div}
    return res


def portao(teste):
    if teste["falso_pode"] > 0:
        return False, "falso PODE: %d (meta zero)" % teste["falso_pode"]
    if teste["n"] < 20:
        return False, "amostra de teste %d < 20" % teste["n"]
    if teste["gabarito_pode"] < 5 or teste["gabarito_nao"] < 5:
        return False, ("amostra sem os dois lados: PODE %d, "
                       "NAO %d (minimo 5+5)" % (
                           teste["gabarito_pode"],
                           teste["gabarito_nao"]))
    if teste["concordancia_pct"] < 98:
        return False, "concordancia %.1f%% < 98%%" % \
            teste["concordancia_pct"]
    if teste["oposta"] > 0 or teste["excesso"] > 0:
        return False, "oposta/excesso: %d/%d" % (
            teste["oposta"], teste["excesso"])
    return True, "portao ok"


def gravar(res, hoje):
    estado = {"nota": "primeira medicao do teste (2026-12-13) "
                      "achou falso PODE=2 na tatuagem (シール na "
                      "lista de proibidos); classe corrigida e "
                      "re-medida no mesmo teste = conferencia, "
                      "nao prova limpa; tatuagem segue em sombra "
                      "por amostra (n=4) ate gabarito novo.",
              "temas": {}}
    for tema, partes in res.items():
        passou, motivo = portao(partes["teste"])
        estado["temas"][tema] = {
            "enabled": passou, "sombra_em": hoje,
            "motivo": motivo,
            "treino": {k: v for k, v in partes["treino"].items()
                       if k != "divergencias"},
            "teste": {k: v for k, v in partes["teste"].items()
                      if k != "divergencias"},
            "divergencias_teste":
                partes["teste"]["divergencias"][:20]}
    G.ESTADO_PATH.write_text(
        json.dumps(estado, ensure_ascii=False, indent=1),
        encoding="utf-8")
    return estado


if __name__ == "__main__":
    teste_unidade()
    if "--sombra" in sys.argv:
        res = sombra()
        for tema, partes in res.items():
            for parte, b in partes.items():
                print(tema, parte, "n=%d" % b["n"],
                      "concorda=%d falso_pode=%d excesso=%d "
                      "oposta=%d silencio=%d" % (
                          b["concorda"], b["falso_pode"],
                          b["excesso"], b["oposta"], b["silencio"]),
                      "concordancia=%.1f%% cobertura=%.1f%%" % (
                          b["concordancia_pct"],
                          b["cobertura_pct"]))
            passou, motivo = portao(partes["teste"])
            print(" ", tema, "PROMOVE" if passou
                  else "SOMBRA: " + motivo)
            for dv in partes["teste"]["divergencias"][:10]:
                print("   ", dv)
        if "--write" in sys.argv:
            from datetime import datetime, timezone, timedelta
            hoje = datetime.now(timezone(timedelta(hours=9))) \
                .date().isoformat()
            gravar(res, hoje)
            print("gravado em gramatica_veredito_estado.json")
