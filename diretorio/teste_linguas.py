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
<script>const DATA = {"nota": "banho e NÃO DIZ no dado", "c": "montanha", "tipo": "chuveiro"};
const COORDS = {};</script></body></html>"""

en = linguas.transformar(PT, "en", "banhos.html")
ok("CAN / CAN’T / NOT STATED" in en, "EN: selos CAN/CAN’T/NOT STATED")
ok("Is there a bath?" in en, "EN: pergunta nativa")
ok('"banho e NOT STATED no dado"' in en
   and "NÃO DIZ" not in en,
   "EN: selo dentro do dado nativo, nota PT rotulada intacta")
ok('"c": "Mountain"' in en and '"tipo": "a shower"' in en,
   "EN: cenário e tipo de banho do dado nativos")
ok('href="../../casa/en/"' in en, "EN: casa na língua certa")
ok('href="banhos.html"' in en, "EN: diretório irmão na mesma língua")
ok('lang="en"' in en and "PT</a>" in en, "EN: lang + seletor")

ja = linguas.transformar(PT, "ja", "banhos.html")
ok("できる / できない / 記載なし" in ja, "JP: selos できる/できない/記載なし")
ok("お風呂はありますか？" in ja, "JP: pergunta nativa")
ok('href="../../casa/ja/"' in ja, "JP: casa na língua certa")
ok('"banho e 記載なし no dado"' in ja and "NÃO DIZ" not in ja,
   "JP: selo dentro do dado nativo, nota PT rotulada intacta")
ok('"c": "山"' in ja and '"tipo": "シャワー"' in ja,
   "JP: cenário e tipo de banho do dado nativos")

# legenda das estações (variante montagem.py, sem AGREGADOR):
# string inteira por língua, nunca substring — resíduo PT é falha
_LEG = ('<div class="legenda-evidencia" style="margin:14px 0;padding:12px 14px;'
        'border:1px solid rgba(127,127,127,.35);border-radius:12px;'
        'font-size:14px;line-height:1.55"><b>Como ler os selos:</b> '
        '<b>OFICIAL</b> — informação na página oficial do estabelecimento '
        'ou órgão. <b>SEGUNDO A FONTE</b> — fonte pública nomeada, não a '
        'página oficial principal. <b>NÃO DIZ</b> — a fonte foi lida, mas '
        'não informa o campo; não é “não pode”. <b>NÃO LIDO</b> — ficha '
        'ainda não analisada. <b>FONTE INACESSÍVEL</b> — o robô não '
        'conseguiu consultar a fonte. <b>DIVERGÊNCIA</b> — fontes ou '
        'registros conflitantes. Revisão recomendada após 90 dias da '
        'leitura.</div>')
_en_leg = linguas.transformar(_LEG, "en", "michi-no-eki.html")
ok("How to read the seals" in _en_leg, "EN: legenda das estações inteira")
ok("Como ler" not in _en_leg and "informação" not in _en_leg
   and "NÃO DIZ" not in _en_leg, "EN: legenda sem resíduo PT")
_ja_leg = linguas.transformar(_LEG, "ja", "michi-no-eki.html")
ok("印の読み方" in _ja_leg and "Como ler" not in _ja_leg,
   "JP: legenda das estações inteira, sem resíduo PT")

atual, registrado, velha = linguas.estado()
ok(not velha,
   "VIGIA: moldura PT em dia com EN/JP "
   f"(registrado={str(registrado)[:12]} atual={atual[:12]}) — "
   "se falhar, EN/JP estão velhas: revisar linguas.py e "
   "rodar python3 -m diretorio.linguas --registrar")

print("FALHAS:", FALHAS if FALHAS else "nenhuma")
sys.exit(1 if FALHAS else 0)
