#!/usr/bin/env python3
"""Testes offline da família DIAGNÓSTICO — rede nunca.

Os casos são os dois incidentes reais que a biblioteca de
padrões codifica:
- B22 episódio 1 (2026-12-03): constante 3.0 velha, banda com
  mediana 14.650 (r = 1,71) e custo certo 2.0 nas três pernas;
- B22 episódio 2 (2026-12-04): constante 2.0 velha, banda com
  mediana 14.842,5 (r = 1,68) e custo certo 3.0 nas três pernas;
- o caso 116 (P2): o check B2/116 afirma a integridade
  da fixture congelada da auditoria (648/0 + procedência);
  o results-116.json vivo da raiz NÃO é lido — o tmp do
  caso nem o tem (invariante de 2026-12-05).
E os caminhos de dúvida: perna divergente (zero alteração),
lugar fora do registro, forma desconhecida e a rodada
idempotente. As suítes de verdade são substituídas por dublês
(monkeypatch de _rodar_suite) — quem prova a suíte real verde
é a ronda do vigia.
"""

import json
import py_compile
import shutil
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from diagnostico import diagnostico as dg  # noqa: E402

FALHAS = []
CFG = dg.LUGARES_P1["Yorozuya"]


def verifica(nome, cond, extra=""):
    if cond:
        print(f"  ok {nome}")
    else:
        print(f"  FALHA {nome} {extra}")
        FALHAS.append(nome)


def _arvore(tmp, constante=None, mediana=None, custo_ficha=None,
            largura_pagina=None):
    """Monta a mini-árvore analise/ em tmp com a ficha, a página
    e o teste reais (cópias), com os ajustes do episódio."""
    (tmp / "analise" / "motor").mkdir(parents=True)
    (tmp / "analise" / "fatos" / "chubu").mkdir(parents=True)
    (tmp / "analise" / "paginas" / "chubu").mkdir(parents=True)
    for vazio in ("analise/__init__.py", "analise/motor/__init__.py"):
        (tmp / vazio).write_text("", encoding="utf-8")
    shutil.copy(RAIZ / "analise" / "motor" / "rubrica.py",
                tmp / "analise" / "motor" / "rubrica.py")
    ficha = json.loads((RAIZ / CFG["ficha"]).read_text(
        encoding="utf-8"))
    if mediana is not None:
        ficha["banda"]["mediana"] = mediana
    if custo_ficha is not None:
        for s in ficha["scores"]:
            if s["nome"] == CFG["score"]:
                s["valor"] = custo_ficha
    (tmp / CFG["ficha"]).write_text(
        json.dumps(ficha, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    html = (RAIZ / CFG["pagina"]).read_text(encoding="utf-8")
    if largura_pagina is not None:
        i = html.find(CFG["score"])
        j = html.find("width:", i)
        k = html.find("%", j)
        html = (html[:j] + f"width:{largura_pagina}"
                + html[k:])
    (tmp / CFG["pagina"]).write_text(html, encoding="utf-8")
    texto = (RAIZ / CFG["teste"]).read_text(encoding="utf-8")
    if constante is not None:
        atual = "3.0"
        linhas = texto.split("\n")
        for i, ln in enumerate(linhas):
            if "regressao Yorozuya custo" in ln:
                linhas[i] = ln.replace(f"custo {atual}",
                                       f"custo {constante}")
                linhas[i + 1] = linhas[i + 1].replace(
                    f"== {atual})", f"== {constante})")
            if "# regressão Yorozuya (ficha real gravada):" in ln:
                linhas[i] = ln.replace(f"custo{atual}",
                                       f"custo{constante}")
        texto = "\n".join(linhas)
    (tmp / CFG["teste"]).write_text(texto, encoding="utf-8")
    return tmp


def _sem_suite_real():
    """Dublê: toda suíte 'roda verde' (o remédio confirma)."""
    return lambda raiz, alvo: (True, "")


def teste_p1_episodio2():
    print("P1 episódio 2 (2026-12-04): 2.0 velha -> 3.0")
    with tempfile.TemporaryDirectory() as td:
        tmp = _arvore(Path(td), constante="2.0")
        pernas = dg.pernas_p1(tmp, CFG)
        verifica("pernas concordam em 3.0",
                 (pernas["motor"], pernas["ficha"],
                  pernas["pagina"]) == (3.0, 3.0, 3.0),
                 str(pernas))
        dg._rodar_suite = _sem_suite_real()
        ok, detalhe = dg.aplicar_remedio_p1(
            tmp, "Yorozuya", CFG, 3.0, "2026-12-04")
        verifica("remédio aplicado", ok, detalhe)
        texto = (tmp / CFG["teste"]).read_text(encoding="utf-8")
        verifica("constante virou 3.0",
                 'check("B22 regressao Yorozuya custo 3.0"' in texto
                 and 'vals["コストパフォーマンス"] == 3.0' in texto)
        verifica("resumo atualizado", "custo3.0" in texto)
        verifica("bloco datado com mediana e r",
                 "# ATUALIZADO 2026-12-04" in texto
                 and "robô diagnostico, padrão P1" in texto
                 and "14.842,5" in texto and "1,68" in texto)
        verifica("blocos anteriores preservados",
                 texto.count("(diagnóstico do vigia de código") >= 3)
        py_compile.compile(str(tmp / CFG["teste"]), doraise=True)
        verifica("teste editado compila", True)


def teste_p1_episodio1():
    print("P1 episódio 1 (2026-12-03): 3.0 velha -> 2.0")
    with tempfile.TemporaryDirectory() as td:
        tmp = _arvore(Path(td), mediana=14650, custo_ficha=2.0,
                      largura_pagina=40)
        pernas = dg.pernas_p1(tmp, CFG)
        verifica("pernas concordam em 2.0",
                 (pernas["motor"], pernas["ficha"],
                  pernas["pagina"]) == (2.0, 2.0, 2.0),
                 str(pernas))
        dg._rodar_suite = _sem_suite_real()
        ok, detalhe = dg.aplicar_remedio_p1(
            tmp, "Yorozuya", CFG, 2.0, "2026-12-03")
        verifica("remédio aplicado", ok, detalhe)
        texto = (tmp / CFG["teste"]).read_text(encoding="utf-8")
        verifica("constante virou 2.0",
                 'check("B22 regressao Yorozuya custo 2.0"' in texto
                 and 'vals["コストパフォーマンス"] == 2.0' in texto)
        verifica("bloco datado com mediana e r do episódio",
                 "# ATUALIZADO 2026-12-03" in texto
                 and "14.650" in texto and "1,71" in texto)


def teste_p1_perna_divergente():
    print("P1 perna divergente: dúvida e zero alteração")
    with tempfile.TemporaryDirectory() as td:
        tmp = _arvore(Path(td), constante="2.0", custo_ficha=2.5)
        antes = (tmp / CFG["teste"]).read_bytes()
        dg._rodar_suite = lambda raiz, alvo: (
            False, "AssertionError: FALHOU: B22 regressao "
                   "Yorozuya custo 2.0")
        remedios, duvidas, notas = [], [], []
        dg._trata_p1(tmp, {}, "2026-12-04", remedios, duvidas,
                     notas)
        verifica("nenhum remédio", remedios == [])
        verifica("uma dúvida de perna divergente",
                 len(duvidas) == 1
                 and duvidas[0]["tipo"] == "p1_perna_divergente",
                 str(duvidas))
        verifica("evidência traz as três pernas",
                 duvidas and duvidas[0]["evidencia"]["motor"] == 3.0
                 and duvidas[0]["evidencia"]["ficha_gravada"] == 2.5)
        verifica("arquivo intacto, byte a byte",
                 (tmp / CFG["teste"]).read_bytes() == antes)


def teste_p1_idempotente():
    print("P1 idempotente: suíte verde na re-roda, nada a fazer")
    with tempfile.TemporaryDirectory() as td:
        tmp = _arvore(Path(td))
        antes = (tmp / CFG["teste"]).read_bytes()
        dg._rodar_suite = _sem_suite_real()
        remedios, duvidas, notas = [], [], []
        dg._trata_p1(tmp, {}, "2026-12-04", remedios, duvidas,
                     notas)
        verifica("sem remédio e sem dúvida",
                 remedios == [] and duvidas == [])
        verifica("nota de já-resolvido registrada",
                 any("já está resolvido" in n for n in notas))
        verifica("arquivo intacto",
                 (tmp / CFG["teste"]).read_bytes() == antes)


def teste_p2_deteccao():
    print("P2: check B2/116 vira dúvida com a fixture íntegra; "
          "o vivo NÃO é lido")
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        # De propósito SEM results-116.json no tmp: se o motor
        # voltasse a ler o vivo, a checagem quebrava aqui —
        # é a prova do desacoplamento (invariante 2026-12-05).
        (tmp / "fixtures").mkdir()
        shutil.copy(
            RAIZ / "fixtures" / "results-116-auditoria-b2.json",
            tmp / "fixtures" / "results-116-auditoria-b2.json")
        shutil.copy(RAIZ / "fixtures" / "PROVENIENCIA.md",
                    tmp / "fixtures" / "PROVENIENCIA.md")
        dg._rodar_suite = lambda raiz, alvo: (
            False, "FAIL B2/116: fixture da auditoria confirma "
                   "648 varridos / 0 fits\n1 FALHA(S)")
        remedios, duvidas, notas = [], [], []
        dg._trata_raiz(tmp, {}, "2026-12-05", remedios, duvidas,
                       notas)
        verifica("nenhum remédio (P2 nunca edita)",
                 remedios == [])
        verifica("uma dúvida P2",
                 len(duvidas) == 1
                 and duvidas[0]["tipo"] == "p2_arquivo_vivo",
                 str(duvidas))
        ev = duvidas[0]["evidencia"] if duvidas else {}
        verifica("evidência: fixture 648/0 íntegra, sem o vivo",
                 ev.get("fixture_auditoria", {})
                 .get("swept") == 648
                 and ev.get("fixture_auditoria", {})
                 .get("fits_total") == 0
                 and ev.get("fixture_integra") is True
                 and "vivo_results_116" not in ev, str(ev))


def teste_forma_desconhecida_e_idempotencia():
    print("rodada: forma desconhecida vira dúvida; repetir a "
          "mesma ronda não escreve nada")
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        (tmp / "codigo").mkdir()
        resultado = {
            "gerado_em": "2026-12-04 12:00 JST",
            "commit": "abc1234",
            "familias": {
                "xyz": {"status": "vermelho", "falhas_import": [],
                        "suites": [{"arquivo": "xyz/teste_xyz.py",
                                    "ok": False,
                                    "prova": "FALHOU: coisa nova"}]},
                "analise": {"status": "verde",
                            "falhas_import": [], "suites": []},
            },
        }
        (tmp / "codigo" / "resultado.json").write_text(
            json.dumps(resultado, ensure_ascii=False),
            encoding="utf-8")
        familia = tmp / "familia"
        familia.mkdir()
        dg.AQUI = familia
        (familia / "registro.json").write_text(
            '{"rodadas": []}\n', encoding="utf-8")
        (familia / "duvidas.json").write_text(
            '{"duvidas": []}\n', encoding="utf-8")
        r1 = dg.rodada(raiz=tmp)
        verifica("ronda registrada", r1["estado"] == "registrada")
        duv = json.loads((familia / "duvidas.json").read_text(
            encoding="utf-8"))["duvidas"]
        verifica("uma dúvida de forma desconhecida",
                 len(duv) == 1
                 and duv[0]["tipo"] == "forma_desconhecida",
                 str(duv))
        r2 = dg.rodada(raiz=tmp)
        verifica("segunda vez: já registrada, sem escrita nova",
                 r2["estado"] == "ja_registrada")
        duv2 = json.loads((familia / "duvidas.json").read_text(
            encoding="utf-8"))["duvidas"]
        verifica("dúvidas não duplicam", len(duv2) == 1)


def main():
    teste_p1_episodio2()
    teste_p1_episodio1()
    teste_p1_perna_divergente()
    teste_p1_idempotente()
    teste_p2_deteccao()
    teste_forma_desconhecida_e_idempotencia()
    if FALHAS:
        print(f"\n{len(FALHAS)} FALHA(S): {FALHAS}")
        return 1
    print("\nTudo verde.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
