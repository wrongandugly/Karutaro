#!/usr/bin/env python3
"""Testes do cacador — fixtures locais, sem rede (conferidor injetado)."""
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import cacador

falhas = []
def confere(nome, cond):
    print(("ok  " if cond else "FALHOU ") + nome)
    if not cond:
        falhas.append(nome)

with tempfile.TemporaryDirectory() as td:
    raiz = Path(td)
    (raiz / "casa").mkdir(); (raiz / "dados").mkdir(); (raiz / "diretorio").mkdir()
    (raiz / "banhos/fichas").mkdir(parents=True)
    for i in range(3):
        (raiz / f"banhos/fichas/f{i}.json").write_text("{}", encoding="utf-8")
    (raiz / "dados/metricas.json").write_text(json.dumps(
        {"total_fatos": 6798, "com_citacao_verbatim": 2926, "nao_diz": {"total": 3834}}), encoding="utf-8")
    (raiz / "diretorio/resumo.json").write_text(json.dumps({"montadas": 771, "registro": 1234}), encoding="utf-8")
    (raiz / "casa/alvo.html").write_text('<h1 id="topo">oi</h1>', encoding="utf-8")
    (raiz / "casa/index.html").write_text("""<html><body>
      <a href="alvo.html#topo">ok</a>
      <a href="alvo.html#sumiu">ancora morta</a>
      <a href="nao-existe.html">interno morto</a>
      <a href="/Karutaro/casa/alvo.html">pages ok</a>
      <a href="https://exemplo.test/vivo">externo ok</a>
      <a href="https://exemplo.test/morto">externo morto</a>
      <a href="https://exemplo.test/bloqueado">inconclusivo</a>
      <a href="mailto:x@y.z">ignora</a>
      <p>Temos 6.798 fatos e 771 de 1.234 estações de estrada, mas 999 banhos e 5.000 fatos velhos.</p>
      <script>var x = "12345 fatos";</script>
    </body></html>""", encoding="utf-8")
    (raiz / "jornal.html").write_text('<a href="morto.html">fora do escopo</a>', encoding="utf-8")

    falso = lambda url: (("ok", "200") if url.endswith("vivo") else
                         ("inconclusivo", "HTTP 403") if url.endswith("bloqueado")
                         else ("morto", "HTTP 404"))
    r = cacador.cacar(raiz, com_rede=True, conferir=falso)
    tipos = [a["tipo"] for a in r["achados"]]
    confere("interno morto pego", tipos.count("link_interno_morto") == 1)
    confere("ancora morta pega", tipos.count("ancora_morta") == 1)
    confere("externo morto pego", tipos.count("link_externo_morto") == 1)
    confere("403 vira inconclusivo, nao morto", len(r["inconclusivos"]) == 1)
    nums = [a for a in r["achados"] if a["tipo"] == "numero_velho"]
    confere("numero velho pego (999 banhos, 5000 fatos)", len(nums) == 2)
    confere("numero certo nao acusa (6798/771/1234)",
            not any("— 6798" in a["detalhe"] or "— 771" in a["detalhe"] or "— 1234" in a["detalhe"] for a in nums))
    confere("script fora da conta de numeros",
            not any("12345" in a["detalhe"] for a in r["achados"]))
    confere("fora do escopo nao varre", r["paginas"] == 2)
    confere("relatorio tem marca da issue", cacador.MARCA in cacador.relatorio(r))

    r2 = cacador.cacar(raiz, com_rede=False)
    confere("sem rede: externo nao acusa",
            not any(a["tipo"] == "link_externo_morto" for a in r2["achados"]))

# resolucao de caminho
confere("diretorio resolve index",
        cacador.resolver_interno(Path("/tmp"), "casa/index.html", "../empresa/")[0]
        == "empresa/index.html")
confere("externo nao e interno",
        cacador.resolver_interno(Path("/tmp"), "index.html", "https://x.test/")[0] is None)

print(f"\n{len(falhas)} falha(s)")
sys.exit(1 if falhas else 0)
