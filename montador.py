#!/usr/bin/env python3
"""Montador de ondas do Karutaro (michi-no-eki).

Mantem a fila de cacadas de fatos (wants.json) alimentada SEM o Jarbas:
quando a fila de QUEROs de fato ainda nao entregues cai abaixo de
LIMITE_FILA, monta a proxima provincia da ORDEM geografica com todas as
estacoes dela que ainda nao foram lidas nem enfileiradas.

Cobertura (regra estrita, a mesma das contagens do Jarbas): uma estacao
do cadastro oficial (cadastro-michi.json) esta coberta se bate com
  (a) um lugar ja entregue em facts.json (municipio tirado do sufixo
      "(pref+muni)" do QUERO dono, via want_number), ou
  (b) um QUERO de fato ATIVO em wants.json que a nomeia, ou
  (c) um QUERO que ja tem entrega results-<n>.json (o nome do QUERO
      resolve a estacao, igual a (b)).
Casamento: nome normalizado (NFKC, sem "道の駅", sem espacos/pontuacao),
igual ou prefixo, E evidencia de municipio (a 所在地 do cadastro aparece
na string de municipio do registro ou vice-versa, tolerando tirar o 郡).
Nome bate mas municipio nao da pra provar -> trata como COBERTA e anota
na lista de ambiguas (duplicar uma leitura e pior que pular uma).
Municipio presente e contradizendo -> NAO coberta.

Idempotente: nunca renumera, nunca toca nos QUEROs existentes, nunca
duplica estacao coberta. Uma provincia por execucao.

Uso: python3 montador.py [--dry-run] [--base-dir DIR]
"""
import argparse
import glob
import json
import os
import re
import sys
import unicodedata
from datetime import datetime, timedelta, timezone

LIMITE_FILA = 40
ORDEM = ['茨城県', '東京都', '神奈川県', '山梨県', '静岡県', '愛知県', '三重県', '富山県', '石川県', '福井県', '滋賀県', '京都府', '大阪府', '兵庫県', '奈良県', '和歌山県', '鳥取県', '岡山県', '広島県', '山口県', '徳島県', '香川県', '愛媛県', '高知県', '福岡県', '佐賀県', '長崎県', '熊本県', '大分県', '宮崎県', '鹿児島県', '沖縄県']
ROTEIRO = 'Onda do robô — estação de estrada (道の駅). Leia a página oficial desta estação e responda SOMENTE o que estiver escrito nela, com citação literal em japonês: (1) tem banho ou onsen na estação ou em prédio anexo? quanto custa o banho? (2) a página publica alguma regra sobre dormir ou pernoitar no carro (車中泊)? (3) cachorro pode entrar? tem ドッグラン (área própria para cachorro)? (4) a estação está fechada ou em reforma? Comece pela página oficial: {url} — e siga os links até o site próprio da estação, se houver.'

_RE_PONT = re.compile(r"[\s　・･:：/／「」『』【】()（）☆★\-−—]")
_RE_PREF = re.compile(r"^(北海道|東京都|京都府|大阪府|.{2,3}県|.{2,3}府)")
_RE_WHAT = re.compile(r"^道の駅\s*(.+?)\s*\((.+)\)\s*$")


def norm_nome(s):
    s = unicodedata.normalize("NFKC", s or "")
    s = s.replace("道の駅", "")
    s = _RE_PONT.sub("", s)
    return s.lower()


def variantes_muni(s):
    """Formas comparaveis de uma string de municipio: sem prefeitura,
    sem o prefixo de condado (X郡) e sem o 郡."""
    s = unicodedata.normalize("NFKC", s or "").strip()
    s = _RE_PREF.sub("", s)
    out = {s}
    out.add(re.sub(r"^[^郡]+郡", "", s))
    out.add(s.replace("郡", ""))
    return {v for v in out if len(v) >= 2}


def muni_bate(loc_cadastro, muni_registro):
    """True = evidencia bate; False = contradiz; None = sem evidencia."""
    if not (muni_registro or "").strip():
        return None
    a = variantes_muni(loc_cadastro)
    b = variantes_muni(muni_registro)
    for x in a:
        for y in b:
            if x == y or x in y or y in x:
                return True
    return False


def _nome_bate(n_rec, n_cad):
    return bool(n_rec) and bool(n_cad) and (
        n_rec == n_cad or n_rec.startswith(n_cad) or n_cad.startswith(n_rec)
    )


def parse_what(what):
    m = _RE_WHAT.match(what or "")
    if not m:
        return None, ""
    return m.group(1), m.group(2)


def numeros_resultados(base):
    nums = set()
    for p in glob.glob(os.path.join(base, "results-*.json")):
        m = re.search(r"results-(\d+)\.json$", os.path.basename(p))
        if m:
            nums.add(int(m.group(1)))
    return nums


def numeros_facts(facts):
    nums = set()
    for p in facts:
        if not isinstance(p, dict):
            continue
        try:
            nums.add(int(p.get("want_number")))
        except (TypeError, ValueError):
            pass
    return nums


def profundidade_fila(wants, facts, res_nums):
    """QUEROs de fato ativos sem entrega (nem results-*.json nem facts)."""
    f_nums = numeros_facts(facts)
    return [
        w["number"]
        for w in wants
        if w.get("kind") == "fato"
        and w.get("active")
        and isinstance(w.get("number"), int)
        and w["number"] not in f_nums
        and w["number"] not in res_nums
    ]


def registros_cobertura(wants, facts):
    """Registros (nome_norm, municipio_str) de tudo que ja cobre estacao:
    lugares de facts.json (municipio via QUERO dono) + QUEROs de fato
    ativos (nome e municipio do proprio texto)."""
    por_numero = {w.get("number"): w for w in wants}
    regs = []
    for w in wants:
        if w.get("kind") == "fato" and w.get("active"):
            nome, suf = parse_what(w.get("what"))
            if nome:
                regs.append((norm_nome(nome), suf))
    for p in facts:
        if not isinstance(p, dict):
            continue
        try:
            dono = por_numero.get(int(p.get("want_number")))
        except (TypeError, ValueError):
            dono = None
        suf = ""
        if dono:
            _, suf = parse_what(dono.get("what"))
        regs.append((norm_nome(p.get("name")), suf))
    return regs


def estacoes_cobertas(cadastro, regs):
    """Devolve (cobertas:set de indices do cadastro, ambiguas:list)."""
    cobertas, ambiguas = set(), []
    for i, st in enumerate(cadastro):
        n_cad = norm_nome(st["name"])
        amb = False
        for n_rec, muni in regs:
            if not _nome_bate(n_rec, n_cad):
                continue
            bate = muni_bate(st["loc"], muni)
            if bate is True:
                cobertas.add(i)
                amb = False
                break
            if bate is None:
                amb = True  # nome bate, municipio sem prova: cobre, mas anota
        if i not in cobertas and amb:
            cobertas.add(i)
            ambiguas.append(f"{st['pref']} {st['name']} ({st['loc']})")
    return cobertas, ambiguas


def agora_jst():
    return datetime.now(timezone(timedelta(hours=9))).strftime("%Y-%m-%dT%H:%M:%S+09:00")


def montar(base, dry_run=False, limite=LIMITE_FILA):
    with open(os.path.join(base, "cadastro-michi.json"), encoding="utf-8") as f:
        cadastro = json.load(f)
    wants_path = os.path.join(base, "wants.json")
    with open(wants_path, encoding="utf-8") as f:
        wants = json.load(f)
    facts_path = os.path.join(base, "facts.json")
    facts = []
    if os.path.exists(facts_path):
        with open(facts_path, encoding="utf-8") as f:
            facts = json.load(f)

    res_nums = numeros_resultados(base)
    fila = profundidade_fila(wants, facts, res_nums)
    resumo = {"profundidade": len(fila), "provincia": None, "adicionados": 0, "ambiguas": []}
    print(f"[montador] profundidade da fila: {len(fila)} (limite {limite})")
    if len(fila) >= limite:
        print("[montador] fila cheia — nada a montar.")
        return resumo

    regs = registros_cobertura(wants, facts)
    cobertas, ambiguas = estacoes_cobertas(cadastro, regs)
    resumo["ambiguas"] = ambiguas
    if ambiguas:
        print(f"[montador] {len(ambiguas)} estacoes ambiguas (nome bate, municipio sem prova) tratadas como cobertas:")
        for a in ambiguas:
            print(f"  ambigua: {a}")

    proxima = None
    faltam = []
    for pref in ORDEM:
        faltam = [st for i, st in enumerate(cadastro) if st["pref"] == pref and i not in cobertas]
        if faltam:
            proxima = pref
            break
    if not proxima:
        print("[montador] todas as provincias da ordem estao cobertas — nada a montar.")
        return resumo

    numero = max((w.get("number") or 0 for w in wants), default=0)
    novos = []
    for st in faltam:
        numero += 1
        novos.append(
            {
                "number": numero,
                "what": f"道の駅 {st['name']} ({st['pref']}{st['loc']})",
                "ceiling": None,
                "details": ROTEIRO.replace("{url}", st["url"]),
                "deadline": None,
                "posted_at": agora_jst(),
                "active": True,
                "kind": "fato",
                "note": f"onda-robo-auto · montador · {proxima}",
            }
        )
    resumo["provincia"] = proxima
    resumo["adicionados"] = len(novos)
    print(f"[montador] provincia escolhida: {proxima} — {len(novos)} QUEROs novos ({novos[0]['number']} a {novos[-1]['number']})")
    if dry_run:
        print("[montador] dry-run: wants.json NAO foi alterado.")
        for w in novos:
            print(f"  + {w['number']}: {w['what']}")
        return resumo
    wants.extend(novos)
    with open(wants_path, "w", encoding="utf-8") as f:
        json.dump(wants, f, ensure_ascii=False, indent=1)
    print(f"[montador] wants.json gravado com {len(wants)} QUEROs no total.")
    return resumo


def main():
    ap = argparse.ArgumentParser(description="Montador de ondas do Karutaro")
    ap.add_argument("--dry-run", action="store_true", help="so mostra o que faria; nao grava")
    ap.add_argument("--base-dir", default=os.path.dirname(os.path.abspath(__file__)),
                    help="pasta com cadastro-michi.json, wants.json e facts.json")
    args = ap.parse_args()
    montar(args.base_dir, dry_run=args.dry_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())

