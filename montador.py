#!/usr/bin/env python3
# Cota Supabase 402 (2026-12-24): turno degradado declarado.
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

Pacote B (2026-11-30, aprovado pelo Fabricio; workflow grava
wants.json/leve.json/profundos.json com o padrao defensivo
[ -e arquivo ] do hunt.yml — arquivo de fila que ainda nao
existe nao pode derrubar o passo de gravar): a cobertura tem
DOIS niveis — profunda (leitura completa, ou QUERO fundo ativo) e
leve (passada leve entregue, ou QUERO enfileirado em leve.json).
Quando a fila PROFUNDA cai abaixo de LIMITE_FILA, o montador
enfileira a proxima provincia da ordem com estacoes NUNCA lidas
na fila LEVE (leve.json) — os QUEROs nascem em wants.json como
sempre, e os numeros vao pra leve.json. Quando nao resta
provincia nunca lida na ordem E a fila leve esta vazia, ele faz
a SEGUNDA passada: enfileira em profundos.json os numeros das
estacoes so-leves da provincia so-leve mais antiga da ordem.
Idempotente nos dois arquivos de fila.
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
    # Limpeza do quadro (2026-12-14): cadastro com loc = a propria
    # prefeitura (ex.: クロスウェイなかまち, loc "奈良県") nao tem
    # municipio pra comparar — variantes_muni devolve vazio e o
    # vazio virava "contradiz" (False), entao a estacao nunca era
    # coberta e o montador enfileirava uma copia nova a cada
    # execucao (27 copias, QUEROs 600-627). Sem evidencia = None:
    # nome batendo trata como coberta (ambigua), como manda a
    # regra estrita do topo — duplicar leitura e pior que pular.
    if not a or not b:
        return None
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


def carregar_fila(base, nome):
    """Numeros de uma fila JSON (leve.json/profundos.json): lista
    simples; tolera arquivo ausente/ilegivel e {"fila": [...]}."""
    path = os.path.join(base, nome)
    if not os.path.exists(path):
        return []
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
    except Exception:
        return []
    if isinstance(d, dict):
        d = d.get("fila", [])
    out = []
    for n in d if isinstance(d, list) else []:
        try:
            n = int(n)
        except (TypeError, ValueError):
            continue
        if n not in out:
            out.append(n)
    return out


def profundidade_fila_profunda(wants, facts, res_nums, leve_set):
    """A profundidade que dispara o montador no Pacote B: a fila
    PROFUNDA = QUEROs de fato ativos sem entrega, FORA os que
    estao na fila leve (esses sao da passada leve, nao da funda)."""
    return [n for n in profundidade_fila(wants, facts, res_nums)
            if n not in leve_set]


def passadas_dos_resultados(base):
    """{numero: passada} lido dos results-<n>.json gravados."""
    out = {}
    for p in glob.glob(os.path.join(base, "results-*.json")):
        m = re.search(r"results-(\d+)\.json$", os.path.basename(p))
        if not m:
            continue
        try:
            with open(p, encoding="utf-8") as f:
                d = json.load(f)
            out[int(m.group(1))] = d.get("passada")
        except Exception:
            continue
    return out


def registros_cobertura_niveis(wants, facts, passadas_res, leve_set):
    """Pacote B: os registros de cobertura separados por nivel.
    (regs_profundas, regs_leves), cada um no formato de
    registros_cobertura: (nome_norm, municipio_str).
      - QUERO ativo na fila leve -> nivel leve; fora dela -> fundo.
      - Lugar de facts.json: o carimbo 'passada' do proprio item
        manda; sem carimbo (biblioteca antiga) -> fundo.
      - results-<n>.json: o carimbo 'passada' da entrega manda,
        resolvendo a estacao pelo QUERO dono (mesmo inativo)."""
    por_numero = {w.get("number"): w for w in wants}
    # Nivel da ENTREGA de cada QUERO (fundo vence leve): um QUERO
    # ativo so cobre fundo se a entrega dele e funda ou se ele
    # esta na fila funda sem entrega; QUERO com entrega LEVE
    # cobre leve, mesmo fora de leve.json (a fila ja pagou).
    nivel_entrega = {}
    for p in facts:
        if not isinstance(p, dict):
            continue
        try:
            n = int(p.get("want_number"))
        except (TypeError, ValueError):
            continue
        if p.get("passada") == "leve":
            nivel_entrega.setdefault(n, "leve")
        else:
            nivel_entrega[n] = "profunda"
    for numero, passada in passadas_res.items():
        if passada == "leve":
            nivel_entrega.setdefault(numero, "leve")
        else:
            nivel_entrega[numero] = "profunda"
    prof, leve = [], []
    for w in wants:
        if w.get("kind") == "fato" and w.get("active"):
            nome, suf = parse_what(w.get("what"))
            if nome:
                eh_leve = w.get("number") in leve_set \
                    or nivel_entrega.get(w.get("number")) == "leve"
                (leve if eh_leve else prof).append(
                    (norm_nome(nome), suf))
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
        reg = (norm_nome(p.get("name")), suf)
        (leve if p.get("passada") == "leve" else prof).append(reg)
    for numero, passada in passadas_res.items():
        dono = por_numero.get(numero)
        if not dono:
            continue
        nome, suf = parse_what(dono.get("what"))
        if nome:
            (leve if passada == "leve" else prof).append(
                (norm_nome(nome), suf))
    return prof, leve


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

    leve = carregar_fila(base, "leve.json")
    profundos = carregar_fila(base, "profundos.json")
    leve_set, prof_set = set(leve), set(profundos)
    res_nums = numeros_resultados(base)
    fila = profundidade_fila_profunda(wants, facts, res_nums, leve_set)
    resumo = {"profundidade": len(fila), "provincia": None,
              "adicionados": 0, "ambiguas": [], "modo": None,
              "cobertas_profundas": 0, "cobertas_leves": 0,
              "nunca_lidas": 0}
    print(f"[montador] profundidade da fila PROFUNDA: {len(fila)} "
          f"(limite {limite}; fila leve pendente: {len(leve)})")
    # Província zerada não espera a fila profunda (2026-12-23):
    # o portão de profundidade segurava a próxima província
    # nunca lida enquanto a profunda (releitura/segunda passada)
    # estivesse cheia — estações paradas em 835 com Tokushima
    # zerada. A passada leve é barata e vai PRIMEIRO na caça;
    # com a leve vazia, a onda nova entra mesmo com a profunda
    # cheia. O portão só segura onda nova se já há leve pendente,
    # e a segunda passada continua esperando a vez dela.

    passadas_res = passadas_dos_resultados(base)
    regs_prof, regs_leve = registros_cobertura_niveis(
        wants, facts, passadas_res, leve_set)
    cobertas_prof, ambiguas = estacoes_cobertas(cadastro, regs_prof)
    cobertas_leve, _amb_l = estacoes_cobertas(cadastro, regs_leve)
    cobertas_leve -= cobertas_prof
    resumo["ambiguas"] = ambiguas
    resumo["cobertas_profundas"] = len(cobertas_prof)
    resumo["cobertas_leves"] = len(cobertas_leve)
    resumo["nunca_lidas"] = len(cadastro) - len(cobertas_prof) \
        - len(cobertas_leve)
    print(f"[montador] cobertura: {len(cobertas_prof)} profundas + "
          f"{len(cobertas_leve)} so-leves de {len(cadastro)} "
          f"({resumo['nunca_lidas']} nunca lidas)")
    if ambiguas:
        print(f"[montador] {len(ambiguas)} estacoes ambiguas (nome bate, municipio sem prova) tratadas como cobertas:")
        for a in ambiguas:
            print(f"  ambigua: {a}")

    # ---- Primeira passada: proxima provincia com estacoes
    # NUNCA lidas -> QUEROs novos + numeros na fila LEVE.
    proxima = None
    faltam = []
    for pref in ORDEM:
        faltam = [st for i, st in enumerate(cadastro)
                  if st["pref"] == pref and i not in cobertas_prof
                  and i not in cobertas_leve]
        if faltam:
            proxima = pref
            break
    if proxima and leve and len(fila) >= limite:
        print(f"[montador] {proxima} nunca lida espera: ja ha "
              f"{len(leve)} na fila leve e a profunda esta cheia "
              f"({len(fila)} >= {limite}).")
        return resumo
    if proxima:
        numero = max((w.get("number") or 0 for w in wants), default=0)
        # Dedup na entrada (limpeza do quadro, 2026-12-14): mesmo
        # que a cobertura falhe de novo, um QUERO com o mesmo texto
        # ja no caderno (ativo ou nao) barra a copia nova. A
        # cobertura decide o que falta ler; esta guarda decide o
        # que nunca nasce duplicado.
        ja_no_caderno = {norm_nome(w.get("what")) for w in wants}
        novos = []
        for st in faltam:
            what = f"道の駅 {st['name']} ({st['pref']}{st['loc']})"
            if norm_nome(what) in ja_no_caderno:
                print(f"[montador] dedup: {what} ja esta no "
                      "caderno — copia nao nasce")
                continue
            ja_no_caderno.add(norm_nome(what))
            numero += 1
            novos.append(
                {
                    "number": numero,
                    "what": what,
                    "ceiling": None,
                    "details": ROTEIRO.replace("{url}", st["url"]),
                    "deadline": None,
                    "posted_at": agora_jst(),
                    "active": True,
                    "kind": "fato",
                    "origem": "fila-estacoes",
                    "estado": "ativa",
                    "note": f"onda-robo-auto · montador · {proxima} · passada leve (Pacote B)",
                }
            )
        resumo["provincia"] = proxima
        resumo["adicionados"] = len(novos)
        resumo["modo"] = "leve"
        if not novos:
            print(f"[montador] {proxima}: tudo que faltava ja "
                  "estava no caderno (dedup) — nada a montar.")
            return resumo
        print(f"[montador] provincia escolhida (passada LEVE): "
              f"{proxima} — {len(novos)} QUEROs novos "
              f"({novos[0]['number']} a {novos[-1]['number']})")
        if dry_run:
            print("[montador] dry-run: wants.json e leve.json NAO "
                  "foram alterados.")
            for w in novos:
                print(f"  + {w['number']}: {w['what']}")
            return resumo
        wants.extend(novos)
        with open(wants_path, "w", encoding="utf-8") as f:
            json.dump(wants, f, ensure_ascii=False, indent=1)
        leve.extend(w["number"] for w in novos)
        with open(os.path.join(base, "leve.json"), "w",
                  encoding="utf-8") as f:
            json.dump(leve, f, ensure_ascii=False)
        print(f"[montador] wants.json gravado com {len(wants)} "
              f"QUEROs; leve.json com {len(leve)} numeros.")
        return resumo

    # ---- Segunda passada: nao resta provincia nunca lida na
    # ordem. So com a fila leve VAZIA: enfileira em profundos.json
    # os numeros das estacoes so-leves da provincia so-leve mais
    # antiga da ordem (uma por execucao, idempotente).
    print("[montador] nenhuma provincia nunca lida resta na ordem.")
    if len(fila) >= limite:
        print("[montador] fila profunda cheia — segunda passada "
              "espera a profunda baixar.")
        return resumo
    if leve:
        print(f"[montador] fila leve ainda tem {len(leve)} "
              "pendente(s) — segunda passada espera ela esvaziar.")
        return resumo
    por_numero = {w.get("number"): w for w in wants}
    for pref in ORDEM:
        idxs = [i for i, st in enumerate(cadastro)
                if st["pref"] == pref and i in cobertas_leve]
        if not idxs:
            continue
        numeros = []
        for i in idxs:
            st = cadastro[i]
            n_cad = norm_nome(st["name"])
            for p in facts:
                if not isinstance(p, dict) \
                        or p.get("passada") != "leve":
                    continue
                try:
                    dono_num = int(p.get("want_number"))
                except (TypeError, ValueError):
                    continue
                if dono_num in prof_set or dono_num in numeros:
                    continue
                dono = por_numero.get(dono_num)
                _, suf = parse_what(dono.get("what")) if dono \
                    else (None, "")
                if _nome_bate(norm_nome(p.get("name")), n_cad) \
                        and muni_bate(st["loc"], suf) is True:
                    numeros.append(dono_num)
        if not numeros:
            continue
        resumo["provincia"] = pref
        resumo["adicionados"] = len(numeros)
        resumo["modo"] = "profunda"
        print(f"[montador] segunda passada: {pref} — "
              f"{len(numeros)} numeros pra fila profunda: {numeros}")
        if dry_run:
            print("[montador] dry-run: profundos.json NAO foi "
                  "alterado.")
            return resumo
        profundos.extend(numeros)
        with open(os.path.join(base, "profundos.json"), "w",
                  encoding="utf-8") as f:
            json.dump(profundos, f, ensure_ascii=False)
        print(f"[montador] profundos.json gravado com "
              f"{len(profundos)} numeros.")
        return resumo
    print("[montador] nada a montar: sem provincia nunca lida e "
          "sem provincia so-leve pendente de segunda passada.")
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

