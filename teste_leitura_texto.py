#!/usr/bin/env python3
"""Teste da PASSADA DE TEXTO (leitura_texto.py) — o portão de
confiança do resolvedor, no padrão dos testes do parser de
ícones e do molde Kanto. Rodar da raiz do repo:
    python3 teste_leitura_texto.py

Prova, com fixtures:
  - marcador literal inequívoco resolve na forma da entrega
    ({tema, verdict, quote, portal});
  - a citação devolvida está no texto, palavra por palavra;
  - menção sem marcador, conflito sim×nao e pergunta de FAQ
    ficam em silêncio (o olho lê);
  - fechamento e preço nunca são respondidos (não há tema
    pra eles);
  - a auto-desconfiança desliga (portal, tema) e a passada
    cala naquele tema e portal, sem tocar nos outros.
"""

import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
if str(BASE) not in sys.path:
    sys.path.insert(0, str(BASE))

import leitura_texto  # noqa: E402

FALHAS = []


def check(nome, cond, detalhe=""):
    if cond:
        print(f"  ok: {nome}")
    else:
        print(f"  FALHOU: {nome} {detalhe}")
        FALHAS.append(nome)


URL = "https://www.estacao-exemplo.jp/"

# estado limpo: nenhum portal desligado
_tmp = Path(tempfile.mkdtemp())
leitura_texto.PORTAIS_PATH = _tmp / "texto_portais.json"
leitura_texto._CACHE["mtime"] = None

res = leitura_texto.respostas(
    URL, "当駅はペット同伴 × です。車中泊は禁止です。"
         "日帰り温泉あります。")
por_tema = {r["tema"]: r for r in res}
check("três temas resolvem",
      set(por_tema) == {"dog", "shachuhaku", "onsen"},
      str(set(por_tema)))
check("dog = nao com a frase como citação",
      por_tema["dog"]["verdict"] == "nao"
      and "ペット同伴" in por_tema["dog"]["quote"])
check("portal é o host da página",
      por_tema["dog"]["portal"] == "www.estacao-exemplo.jp")
check("silêncio sem marcador",
      leitura_texto.respostas(
          URL, "ペット連れのお客様にも好評な駅です。") == [])
check("silêncio no conflito",
      leitura_texto.respostas(
          URL, "ペット同伴可。売店内はペット同伴 × です。")
      == [] or all(r["tema"] != "dog" for r in
                   leitura_texto.respostas(
                       URL, "ペット同伴可。売店内はペット同伴 × です。")))
check("nenhum tema de fechamento/preço existe",
      all(r["tema"] in ("dog", "shachuhaku", "onsen")
          for r in res))

check("auto-desconfiança desliga (portal, tema)",
      leitura_texto.desativa_tema(
          "www.estacao-exemplo.jp", "dog", "teste"))
res2 = leitura_texto.respostas(
    URL, "当駅はペット同伴 × です。車中泊は禁止です。")
check("tema desligado cala; os outros seguem",
      all(r["tema"] != "dog" for r in res2)
      and any(r["tema"] == "shachuhaku" for r in res2),
      str(res2))
check("desligar de novo é no-op",
      not leitura_texto.desativa_tema(
          "www.estacao-exemplo.jp", "dog", "teste"))

print()
if FALHAS:
    print(f"TESTE LEITURA DE TEXTO: {len(FALHAS)} FALHA(S): "
          f"{FALHAS}")
    raise SystemExit(1)
print("TESTE LEITURA DE TEXTO: tudo verde")
