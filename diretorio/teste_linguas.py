# -*- coding: utf-8 -*-
"""Suíte da moldura nativa EN/JP do diretório + vigia de versão.

- selos nativos presentes, selo PT ausente da moldura;
- dado protegido não é corrompido pela moldura;
- links relativos do nível diretorio/<lang>/;
- VIGIA: hash da moldura PT registrado == atual, senão EN/JP
  estão VELHAS e a suíte fica vermelha (nunca tradução
  automática; revisar diretorio/linguas.py e --registrar).

Rodar: python3 -m diretorio.teste_linguas
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from diretorio import linguas  # noqa: E402

FALHAS = []


def ok(cond, nome):
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FALHAS.append(nome)


PT = """<html lang="pt-BR"><body>
<nav class="agxnav"><span class="agxlinks"><a href="../casa/">Casa</a>
<a href="../diretorio/banhos.html">Banhos</a></span></nav>
<p>PODE / NÃO PODE / NÃO DIZ · Tem banho?</p>
<script>const DATA = {"nota": "banho e NÃO DIZ no dado"};
const COORDS = {};</script></body></html>"""

en = linguas.transformar(PT, "en", "banhos.html")
ok("CAN / CAN’T / NOT STATED" in en, "EN: selos CAN/CAN’T/NOT STATED")
ok("Is there a bath?" in en, "EN: pergunta nativa")
ok('"banho e NÃO DIZ no dado"' in en, "EN: dado protegido intacto")
ok('href="../../casa/en/"' in en, "EN: casa na língua certa")
ok('href="banhos.html"' in en, "EN: diretório irmão na mesma língua")
ok('lang="en"' in en and "PT</a>" in en, "EN: lang + seletor")

ja = linguas.transformar(PT, "ja", "banhos.html")
ok("できる / できない / 記載なし" in ja, "JP: selos できる/できない/記載なし")
ok("お風呂はありますか？" in ja, "JP: pergunta nativa")
ok('href="../../casa/ja/"' in ja, "JP: casa na língua certa")

atual, registrado, velha = linguas.estado()
ok(not velha,
   "VIGIA: moldura PT em dia com EN/JP "
   f"(registrado={str(registrado)[:12]} atual={atual[:12]}) — "
   "se falhar, EN/JP estão velhas: revisar linguas.py e "
   "rodar python3 -m diretorio.linguas --registrar")

print("FALHAS:", FALHAS if FALHAS else "nenhuma")
sys.exit(1 if FALHAS else 0)
