#!/usr/bin/env python3
"""DIAGNÓSTICO — o auto-diagnóstico dos vermelhos do vigia.

Encadeado DEPOIS de cada ronda do vigia de código (workflow_run)
+ agenda de segurança diária. Lê `codigo/resultado.json` e,
para cada família vermelha, re-roda a suíte falhada pra ter a
verdade do chão (o placar pode estar velho em relação à main):

- forma CONHECIDA (biblioteca de padrões abaixo) segue a árvore
  de decisão codificada;
- forma DESCONHECIDA vira DÚVIDA em `diagnostico/duvidas.json`,
  com a evidência dos dois lados — zero alteração, quem decide
  é o Jarbas.

REGRAS DE OURO (as da frota):
- determinístico, zero LLM, TETO_OLHO = 0;
- NUNCA apaga nada; escreve SÓ em `diagnostico/` — a ÚNICA
  exceção é o remédio P1, que edita a constante do teste-alvo
  em `analise/teste_reparos.py` (e mais nada);
- dúvida nunca vira chute: perna divergente, lugar fora do
  registro ou falha fora do padrão = dúvida registrada e
  nenhuma edição.

BIBLIOTECA DE PADRÕES (v1 — padrão novo só entra com caso
provado + regra escrita, como no laço de lições):
- P1 · teste de custo envelhecido (caso B22, provado 2×):
  a suíte `analise/teste_reparos.py` falha em
  "B22 regressao <lugar> custo X" porque a banda de preços da
  ficha mudou legitimamente (o custo é volátil por desenho:
  depende da mediana viva do ranking). Árvore: recomputar a
  nota pela rubrica e exigir a concordância das TRÊS pernas —
  motor (rubrica sobre a ficha gravada), ficha gravada
  (`scores` da ficha) e página publicada (a barra da página).
  As três num valor V ≠ constante do teste → atualizar SÓ a
  constante, com bloco de comentário datado (mediana, r,
  faixa, o que se moveu), preservando os blocos anteriores;
  suítes da analise verdes confirmam. Qualquer perna
  divergente → dúvida, zero alteração.
- P2 · teste encostado em arquivo vivo (caso results-116):
  o check B2/116 de `test_vigia_reparos.py` lia o
  `results-116.json` VIVO da raiz, reescrito a cada recaça —
  a evidência da auditoria (648 varridos / 0 fits) mora
  congelada em `fixtures/results-116-auditoria-b2.json`
  (remédio aplicado em 2026-12-04). O papel do diagnóstico
  neste padrão é DETECÇÃO: se o check voltar a falhar, a
  dúvida sobe com a integridade da fixture (648/0 + a
  procedência registrada em fixtures/PROVENIENCIA.md) e a
  recomendação — sem editar suíte de ninguém. Invariante
  de 2026-12-05: a fixture é a evidência; o vivo é livre
  (reescrito a cada recaça) e o diagnóstico NÃO o lê nesta
  checagem — ler o vivo foi o que quebrou o próprio teste
  desta família em 2026-12-05 (a evidência da dúvida
  afirmava os números do vivo de ontem, 544/26).

Uso (da raiz do repo):
    python3 -m diagnostico.diagnostico
"""

import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

JST = timezone(timedelta(hours=9))
AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent

# Registro P1: os lugares cuja regressão de custo segue a
# árvore. Lugar fora do registro = dúvida (nunca chute).
LUGARES_P1 = {
    "Yorozuya": {
        "teste": "analise/teste_reparos.py",
        "ficha": "analise/fatos/chubu/yorozuya.json",
        "pagina": "analise/paginas/chubu/yorozuya.html",
        "score": "コストパフォーマンス",
        "regiao": "chubu",
    },
}

_LIMIARES = (0.9, 1.1, 1.4, 1.7)


# ----------------------------------------------------------------
# utilidades
# ----------------------------------------------------------------

def _agora():
    return datetime.now(JST)


def _fmt_milhar(v):
    """14842.5 -> '14.842,5'; 25000 -> '25.000'; 14650 -> '14.650'."""
    if v == int(v):
        s = f"{int(v):,}"
    else:
        s = f"{v:,.1f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def _fmt_r(r):
    return f"{r:.2f}".replace(".", ",")


def _fmt_valor(v):
    """Valor de escore no formato do teste: 3.0, 2.5."""
    return f"{v:.1f}" if v == int(v) else str(v)


def _ler_json(caminho, padrao):
    try:
        return json.loads(caminho.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return padrao


def _gravar_json(caminho, dados):
    caminho.write_text(json.dumps(dados, ensure_ascii=False,
                                  indent=1) + "\n",
                       encoding="utf-8")


def _rodar_suite(raiz, alvo):
    """Roda uma suíte e devolve (ok, saída). `alvo` é o módulo
    pontilhado ('analise.teste_reparos') ou o arquivo da raiz
    ('test_vigia_reparos.py')."""
    if alvo.endswith(".py"):
        comando = [sys.executable, alvo]
    else:
        comando = [sys.executable, "-m", alvo]
    env = dict(os.environ)
    env["PYTHONPATH"] = str(raiz)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    try:
        proc = subprocess.run(
            comando, cwd=str(raiz), capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=600,
            env=env)
    except subprocess.TimeoutExpired:
        return False, "TEMPO ESGOTADO rodando a suíte"
    return proc.returncode == 0, (proc.stdout or "") + (proc.stderr or "")


def _git(raiz, *args):
    try:
        proc = subprocess.run(["git", *args], cwd=str(raiz),
                              capture_output=True, text=True,
                              encoding="utf-8", errors="replace",
                              timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if proc.returncode != 0:
        return None
    return proc.stdout


def _id_duvida(tipo, item):
    bruto = f"{tipo}|{item}".encode("utf-8")
    return hashlib.sha256(bruto).hexdigest()[:16]


# ----------------------------------------------------------------
# P1 — as três pernas e o remédio
# ----------------------------------------------------------------

def _carrega_rubrica(raiz):
    caminho = raiz / "analise" / "motor" / "rubrica.py"
    spec = importlib.util.spec_from_file_location(
        "rubrica_diagnostico", str(caminho))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def pernas_p1(raiz, cfg):
    """As três pernas do custo de um lugar do registro P1:
    motor (rubrica sobre a ficha gravada), ficha gravada
    (scores) e página publicada (largura da barra: 100% = 5.0).
    Devolve dict com os valores e a matéria do comentário."""
    rubrica = _carrega_rubrica(raiz)
    d = _ler_json(raiz / cfg["ficha"], {})
    rak = (d.get("ota") or {}).get("rakuten") or {}
    fatos = {"jalan": (d.get("ota") or {}).get("jalan"),
             "rakuten": (d.get("ota") or {}).get("rakuten"),
             "preco_min_pessoa": d.get("preco_min_pessoa"),
             "higaeri": rak.get("higaeri"), "cultural": True}
    vals = {s["nome"]: s for s in
            rubrica.pontuar_hospedagem(d["ficha"], fatos,
                                       d["banda"])}
    motor = vals[cfg["score"]]
    ficha = next((s for s in d.get("scores", [])
                  if s.get("nome") == cfg["score"]), {})
    html = (raiz / cfg["pagina"]).read_text(encoding="utf-8")
    pagina = None
    idx = html.find(cfg["score"])
    if idx >= 0:
        m = re.search(r"width:([\d.]+)%", html[idx:idx + 600])
        if m:
            pagina = round(float(m.group(1)) / 20.0, 2)
    return {"motor": motor.get("valor"),
            "regra_motor": motor.get("regra", ""),
            "ficha": ficha.get("valor"),
            "regra_ficha": ficha.get("regra", ""),
            "pagina": pagina,
            "banda": d.get("banda") or {},
            "preco_min": d.get("preco_min_pessoa")}


def _banda_anterior(raiz, cfg):
    """A banda como estava ANTES do último commit que tocou a
    ficha (via git): é o 'o que se moveu' do comentário. Sem
    histórico local, devolve None e o comentário sai sem a
    comparação (declarado nele)."""
    saida = _git(raiz, "log", "-1", "--format=%h|%ad",
                 "--date=format:%Y-%m-%d %H:%M", "--", cfg["ficha"])
    if not saida:
        return None
    curto, _, data = saida.strip().partition("|")
    historico = _git(raiz, "log", "-1", "--format=%H", "--",
                     cfg["ficha"])
    if not curto or not historico:
        return None
    pai = _git(raiz, "show",
               f"{historico.strip()}^:{cfg['ficha']}")
    if not pai:
        return None
    try:
        d = json.loads(pai)
    except ValueError:
        return None
    return {"commit": curto, "data": data.strip(),
            "banda": d.get("banda") or {},
            "preco_min": d.get("preco_min_pessoa")}


def _bloco_comentario(cfg, pernas, anterior, valor, data, vez):
    """O bloco datado que acompanha a constante nova — mediana,
    r, faixa e o que se moveu, no molde dos blocos manuais do
    B22 (que ficam preservados acima dele)."""
    banda = pernas["banda"]
    mediana = banda.get("mediana")
    preco = pernas["preco_min"]
    r = preco / mediana if preco and mediana else None
    m = re.search(r"補正：(.+?)。", pernas["regra_ficha"] or "")
    ajustes = m.group(1) if m else "sem ajustes"
    cab = (f"    # ATUALIZADO {data} (diagnóstico do vigia de "
           f"código, {vez}ª vez —\n"
           f"    # robô diagnostico, padrão P1): ")
    linhas = []
    if anterior and anterior["banda"].get("mediana"):
        med_old = anterior["banda"]["mediana"]
        precos_old = Counter(anterior["banda"].get("precos") or [])
        precos_new = Counter(banda.get("precos") or [])
        sairam = sorted((precos_old - precos_new).elements())
        entraram = sorted((precos_new - precos_old).elements())
        r_old = (anterior["preco_min"] / med_old
                 if anterior["preco_min"] and med_old else None)
        base_old = _base_de(r_old)
        base_new = _base_de(r)
        limiar = next((t for t in _LIMIARES
                       if r_old is not None and r is not None
                       and (r_old - t) * (r - t) <= 0
                       and r_old != r), None)
        diff = ""
        if sairam and entraram:
            diff = (f"O preço de {_fmt_milhar(sairam[0])} saiu do "
                    f"top-10 do ranking Jalan da área e entrou um "
                    f"de {_fmt_milhar(entraram[0])}; ")
            if len(sairam) > 1 or len(entraram) > 1:
                diff = (f"Os preços do top-10 mudaram (saíram "
                        f"{[_fmt_milhar(v) for v in sairam]}, "
                        f"entraram {[_fmt_milhar(v) for v in entraram]}); ")
        faixa = (f"recruzou a faixa de {_fmt_r(limiar)} "
                 f"(base {_fmt_valor(base_old)} -> "
                 f"{_fmt_valor(base_new)})"
                 if limiar is not None and base_old != base_new
                 else f"ficou na faixa da base "
                      f"{_fmt_valor(base_new)}")
        linhas = [
            cab + "a banda mudou legitimamente de novo na",
            f"    # re-corrida do analista {cfg['regiao']} de "
            f"{anterior['data']} (commit {anterior['commit']}). "
            f"{diff}a",
            f"    # mediana foi de {_fmt_milhar(med_old)} para "
            f"{_fmt_milhar(mediana)} e a razão r = "
            f"{_fmt_milhar(preco)}/{_fmt_milhar(mediana)} = "
            f"{_fmt_r(r)} {faixa};",
            f"    # com os ajustes {ajustes}, o custo correto é "
            f"{_fmt_valor(valor)} — motor, ficha gravada e página",
            f"    # publicada concordam em {_fmt_valor(valor)} "
            f"(recomputado pelo robô diagnostico em {data}).",
            "    # Mesma lição: custo volátil por desenho; a "
            "expectativa acompanha",
            "    # a banda gravada na ficha.",
        ]
    else:
        base_new = _base_de(r)
        linhas = [
            cab + "a banda gravada na ficha mudou",
            f"    # legitimamente (mediana {_fmt_milhar(mediana)}; "
            f"r = {_fmt_milhar(preco)}/{_fmt_milhar(mediana)} = "
            f"{_fmt_r(r)} -> base {_fmt_valor(base_new)}); com os",
            f"    # ajustes {ajustes}, o custo correto é "
            f"{_fmt_valor(valor)} — motor, ficha gravada e página",
            f"    # publicada concordam em {_fmt_valor(valor)} "
            f"(recomputado pelo robô diagnostico em {data}; a",
            "    # composição anterior da banda não estava no "
            "histórico local).",
            "    # Mesma lição: custo volátil por desenho; a "
            "expectativa acompanha",
            "    # a banda gravada na ficha.",
        ]
    return linhas


def _base_de(r):
    if r is None:
        return None
    for limiar, base in ((0.9, 5.0), (1.1, 4.0), (1.4, 3.0),
                         (1.7, 2.0)):
        if r <= limiar:
            return base
    return 1.0


def aplicar_remedio_p1(raiz, lugar, cfg, valor, data):
    """Edita SÓ a constante do check de custo do lugar em
    analise/teste_reparos.py (+ a linha-resumo e o bloco de
    comentário datado) e confirma com as suítes da analise.
    Devolve (True, detalhe) ou (False, motivo) — no fracasso o
    arquivo volta ao texto original, byte a byte."""
    caminho = raiz / cfg["teste"]
    original = caminho.read_text(encoding="utf-8")
    linhas = original.split("\n")
    padrao_check = f"regressao {lugar} custo"
    idx = next((i for i, ln in enumerate(linhas)
                if padrao_check in ln and "check(" in ln), None)
    if idx is None:
        return False, "check de custo não encontrado no teste"
    m = re.search(r"custo ([\d.]+)", linhas[idx])
    if not m:
        return False, "constante não encontrada na linha do check"
    velha_txt = m.group(1)
    nova_txt = _fmt_valor(valor)
    if velha_txt == nova_txt:
        return False, "constante já está no valor das três pernas"
    linhas[idx] = linhas[idx].replace(f"custo {velha_txt}",
                                      f"custo {nova_txt}", 1)
    ok_comp = False
    for j in range(idx + 1, min(idx + 4, len(linhas))):
        if f'== {velha_txt})' in linhas[j]:
            linhas[j] = linhas[j].replace(f"== {velha_txt})",
                                          f"== {nova_txt})", 1)
            ok_comp = True
            break
    if not ok_comp:
        return False, "comparação do check não encontrada"
    resumo_idx = None
    for i, ln in enumerate(linhas):
        if f"# regressão {lugar} (ficha real gravada):" in ln:
            linhas[i] = ln.replace(f"custo{velha_txt}",
                                   f"custo{nova_txt}", 1)
            resumo_idx = i
            break
    vez = original.count("(diagnóstico do vigia de código") + 1
    pernas = pernas_p1(raiz, cfg)
    anterior = _banda_anterior(raiz, cfg)
    bloco = _bloco_comentario(cfg, pernas, anterior, valor,
                              data, vez)
    inicio = resumo_idx if resumo_idx is not None else 0
    alvo = next((i for i in range(inicio, len(linhas))
                 if re.match(r"\s*base = Path\(__file__\)",
                             linhas[i])), None)
    if alvo is None:
        return False, "ponto de inserção do comentário não achado"
    linhas[alvo:alvo] = bloco
    caminho.write_text("\n".join(linhas), encoding="utf-8")
    ok_r, _ = _rodar_suite(raiz, "analise.teste_reparos")
    ok_m, _ = _rodar_suite(raiz, "analise.teste_motor")
    if not (ok_r and ok_m):
        caminho.write_text(original, encoding="utf-8")
        return False, ("suítes da analise não fecharam verdes "
                       "com a constante nova — edição revertida")
    return True, (f"constante {velha_txt} -> {nova_txt} em "
                  f"{cfg['teste']} (bloco de comentário "
                  f"{vez}ª vez); suítes da analise verdes")


# ----------------------------------------------------------------
# tratamento dos vermelhos
# ----------------------------------------------------------------

def _duvida(tipo, item, evidencia, recomendacao, data):
    return {"id": _id_duvida(tipo, item), "aberta_em": data,
            "rodada": data, "estado": "aberta", "tipo": tipo,
            "item": item, "evidencia": evidencia,
            "recomendacao": recomendacao}


def _trata_p1(raiz, suite, data, remedios, duvidas, notas):
    ok, saida = _rodar_suite(raiz, "analise.teste_reparos")
    if ok:
        notas.append("analise/teste_reparos.py: o vermelho do "
                     "placar já está resolvido na main (re-roda "
                     "verde) — nada a fazer")
        return
    falhas = sorted(set(re.findall(r"FALHOU: (.+)", saida)))
    for falha in falhas:
        m = re.match(r"B22 regressao (.+?) custo ([\d.]+)$",
                     falha.strip())
        if not m:
            duvidas.append(_duvida(
                "forma_desconhecida",
                f"analise/teste_reparos.py — {falha}",
                {"falha": falha},
                "falha na suíte do padrão P1 fora do formato de "
                "custo conhecido; o Jarbas decide", data))
            continue
        lugar = m.group(1)
        cfg = LUGARES_P1.get(lugar)
        if cfg is None:
            duvidas.append(_duvida(
                "p1_lugar_nao_registrado",
                f"custo de {lugar} (analise/teste_reparos.py)",
                {"falha": falha},
                "registrar o lugar na biblioteca P1 do "
                "diagnostico (ficha + página) ou corrigir à mão",
                data))
            continue
        pernas = pernas_p1(raiz, cfg)
        tres = (pernas["motor"], pernas["ficha"], pernas["pagina"])
        if None in tres or len(set(tres)) != 1:
            duvidas.append(_duvida(
                "p1_perna_divergente",
                f"custo de {lugar} (analise/teste_reparos.py)",
                {"motor": pernas["motor"],
                 "ficha_gravada": pernas["ficha"],
                 "pagina_publicada": pernas["pagina"],
                 "regra_ficha": pernas["regra_ficha"]},
                "as três pernas não concordam — NÃO é o teste "
                "envelhecido do B22; o Jarbas julga qual perna "
                "está errada", data))
            continue
        valor = tres[0]
        aplicado, detalhe = aplicar_remedio_p1(
            raiz, lugar, cfg, valor, data)
        if aplicado:
            remedios.append({"padrao": "P1", "item": falha,
                             "detalhe": detalhe})
        else:
            duvidas.append(_duvida(
                "p1_remedio_recusado",
                f"custo de {lugar} (analise/teste_reparos.py)",
                {"motivo": detalhe, "valor_pernas": valor},
                "o remédio automático foi recusado; o Jarbas "
                "decide", data))


def _trata_raiz(raiz, suite, data, remedios, duvidas, notas):
    ok, saida = _rodar_suite(raiz, "test_vigia_reparos.py")
    if ok:
        notas.append("test_vigia_reparos.py: o vermelho do "
                     "placar já está resolvido na main (re-roda "
                     "verde) — nada a fazer")
        return
    for nome in sorted(set(re.findall(r"^FAIL (.+)$", saida,
                                      flags=re.M))):
        if nome.startswith("B2/116"):
            # Invariante P2 (2026-12-05): a evidência é a
            # FIXTURE — integridade (648/0) + procedência. O
            # results-116.json VIVO da raiz NÃO é lido aqui:
            # ele é reescrito a cada recaça e número dele não
            # prova nada sobre o caso B2.
            fixture = _ler_json(
                raiz / "fixtures" / "results-116-auditoria-b2.json",
                {})
            integra = (fixture.get("swept") == 648
                       and fixture.get("fits_total") == 0
                       and fixture.get("want_number") == 116)
            duvidas.append(_duvida(
                "p2_arquivo_vivo",
                "test_vigia_reparos.py — check B2/116",
                {"falha": nome,
                 "fixture_auditoria": {
                     "swept": fixture.get("swept"),
                     "fits_total": fixture.get("fits_total"),
                     "swept_at": fixture.get("swept_at"),
                     "want_number": fixture.get("want_number")},
                 "fixture_integra": integra,
                 "procedencia": "fixtures/PROVENIENCIA.md "
                                "(blob aeea13e: results-116.json "
                                "de 2026-11-30)"},
                "a evidência da auditoria B2 é a fixture "
                "congelada (648 varridos / 0 fits, procedência "
                "em fixtures/PROVENIENCIA.md); o vivo da raiz é "
                "livre e não entra nesta checagem — com a "
                "fixture íntegra, a regressão está no check ou "
                "no classificador; sem integridade, a fixture "
                "foi tocada. O diagnostico não edita suíte "
                "alheia", data))
        else:
            duvidas.append(_duvida(
                "forma_desconhecida",
                f"test_vigia_reparos.py — {nome}",
                {"falha": nome},
                "check fora da biblioteca de padrões; o Jarbas "
                "decide", data))


def rodada(raiz=RAIZ, agora=None):
    """Uma ronda do diagnóstico. Devolve o resumo da ronda;
    com a ronda do vigia já registrada e sem novidade, não
    escreve nada (rodada idempotente)."""
    agora = agora or _agora()
    data = agora.strftime("%Y-%m-%d")
    res = _ler_json(raiz / "codigo" / "resultado.json", None)
    registro = _ler_json(AQUI / "registro.json", {"rodadas": []})
    if res is None:
        return {"estado": "sem_resultado_vigia"}
    chave = f"{res.get('commit')}|{res.get('gerado_em')}"
    if any(r.get("chave_vigia") == chave
           for r in registro.get("rodadas", [])):
        return {"estado": "ja_registrada", "chave_vigia": chave}
    remedios, duvidas_novas, notas = [], [], []
    vermelhas = []
    for familia, dados in sorted(
            (res.get("familias") or {}).items()):
        if dados.get("status") != "vermelho":
            continue
        vermelhas.append(familia)
        for imp in dados.get("falhas_import") or []:
            duvidas_novas.append(_duvida(
                "forma_desconhecida",
                f"{familia}: import de {imp}",
                {"familia": familia, "import": imp},
                "falha de import fora da biblioteca de "
                "padrões; o Jarbas decide", data))
        for suite in dados.get("suites") or []:
            if suite.get("ok"):
                continue
            arquivo = suite.get("arquivo", "")
            if arquivo == "analise/teste_reparos.py":
                _trata_p1(raiz, suite, data, remedios,
                          duvidas_novas, notas)
            elif arquivo == "test_vigia_reparos.py":
                _trata_raiz(raiz, suite, data, remedios,
                            duvidas_novas, notas)
            else:
                duvidas_novas.append(_duvida(
                    "forma_desconhecida",
                    f"{familia}: {arquivo}",
                    {"familia": familia, "suite": arquivo,
                     "prova": suite.get("prova")},
                    "suíte vermelha fora da biblioteca de "
                    "padrões; o Jarbas decide", data))
    # grava: dúvidas (sem duplicar as já abertas), registro e
    # relatório — só dentro de diagnostico/
    arquivo_duvidas = _ler_json(AQUI / "duvidas.json",
                                {"duvidas": []})
    abertas = {d["id"] for d in arquivo_duvidas.get("duvidas", [])
               if d.get("estado") == "aberta"}
    for d in duvidas_novas:
        if d["id"] not in abertas:
            arquivo_duvidas.setdefault("duvidas", []).append(d)
    _gravar_json(AQUI / "duvidas.json", arquivo_duvidas)
    resumo = {"chave_vigia": chave,
              "vigia_gerado_em": res.get("gerado_em"),
              "vigia_commit": res.get("commit"),
              "inicio": agora.isoformat(timespec="seconds"),
              "familias_vermelhas": vermelhas,
              "remedios": remedios,
              "duvidas_novas": [d["id"] for d in duvidas_novas],
              "notas": notas, "olho_chamadas": 0}
    registro.setdefault("rodadas", []).append(resumo)
    _gravar_json(AQUI / "registro.json", registro)
    _gravar_relatorio(resumo, duvidas_novas, data)
    return {"estado": "registrada", **resumo}


def _gravar_relatorio(resumo, duvidas_novas, data):
    linhas = [
        "# DIAGNÓSTICO — relatório da rodada",
        "",
        f"Rodada de **{data}** sobre a ronda do vigia gerada em "
        f"{resumo['vigia_gerado_em']} (commit "
        f"`{resumo['vigia_commit']}`). O diagnóstico é o robô que "
        "lê os vermelhos do vigia: forma conhecida segue a árvore "
        "codificada; forma desconhecida vira dúvida com evidência "
        "— **ele só edita a constante do teste no remédio P1**; "
        "quem julga as dúvidas é o Jarbas.",
        "",
        "## A rodada",
        "",
        f"- Famílias vermelhas na ronda do vigia: "
        f"**{len(resumo['familias_vermelhas'])}**"
        + (f" ({', '.join(resumo['familias_vermelhas'])})"
           if resumo['familias_vermelhas'] else ""),
        f"- Remédios aplicados: **{len(resumo['remedios'])}**",
        f"- Dúvidas novas: **{len(resumo['duvidas_novas'])}**",
        "- Chamadas de olho: 0 (teto 0)",
        "",
    ]
    if resumo["remedios"]:
        linhas.append("## Remédios (só P1)")
        linhas.append("")
        for r in resumo["remedios"]:
            linhas.append(f"- ✅ {r['item']} — {r['detalhe']}")
        linhas.append("")
    if duvidas_novas:
        linhas.append("## Dúvidas novas (sobem pro Jarbas)")
        linhas.append("")
        for d in duvidas_novas:
            linhas.append(f"- ❓ `{d['id']}` [{d['tipo']}] "
                          f"{d['item']} — {d['recomendacao']}")
        linhas.append("")
    if resumo["notas"]:
        linhas.append("## Notas")
        linhas.append("")
        for n in resumo["notas"]:
            linhas.append(f"- {n}")
        linhas.append("")
    if not (resumo["remedios"] or duvidas_novas or resumo["notas"]):
        linhas.append("Nada a fazer nesta ronda: nenhum vermelho "
                      "novo pra tratar.")
        linhas.append("")
    (AQUI / "RELATORIO.md").write_text("\n".join(linhas),
                                       encoding="utf-8")


def main():
    resultado = rodada()
    print(f"diagnostico: {resultado['estado']}")
    if resultado["estado"] == "registrada":
        print(f"  remédios: {len(resultado['remedios'])} · "
              f"dúvidas novas: {len(resultado['duvidas_novas'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
