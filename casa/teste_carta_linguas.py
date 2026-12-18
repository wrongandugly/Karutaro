#!/usr/bin/env python3
"""Suíte SUNDAY LETTER JP/EN: vigia, nº 2 nativa PT/EN/JP (atrasada declarando),
nº 1 nativa EN/JP no arquivo, mesmos números, sem promessa vencida, sem promessa de e-mail."""
import os, re, subprocess, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
falhas = []
def confere(cond, msg):
    print(("ok  " if cond else "FALHA"), msg)
    if not cond: falhas.append(msg)
r = subprocess.run([sys.executable, os.path.join(RAIZ, "casa/carta_linguas.py"), "--check"],
                   capture_output=True, text=True)
confere(r.returncode == 0, "vigia: JP/EN em dia com a fonte PT")
def ler(p): return open(os.path.join(RAIZ, p), encoding="utf-8").read()
pt = ler("casa/carta/index.html")
paginas = {"ja": ler("casa/ja/sunday-letter/index.html"), "en": ler("casa/en/sunday-letter/index.html")}
marcadores = {'ja': ['日曜の手紙', '手紙 第2号', 'この手紙は遅れました', 'メールを送っていません', 'この端末に保存'], 'en': ['SUNDAY LETTER', 'LETTER No. 2', 'this letter is late', 'does not send email', 'Save on this device']}
residuos = ['RECEBER TODA SEMANA', 'Guardar neste aparelho', 'PRÓXIMA CARTA', 'Abrir a carta</button>', 'esta carta atrasou', 'O mundo em três notícias','Esta é a primeira carta','Prezado leitor,','a casa cresceu esta semana','original Portuguese','ポルトガル語の原文']
for lang, html in paginas.items():
    confere(f'lang="{lang}"' in html, f"carta/{lang} lang certo")
    for m in marcadores[lang]:
        confere(m in html, f"carta/{lang} marcador {m!r}")
    for res in residuos:
        confere(res not in html, f"carta/{lang} sem resíduo {res!r}")
    confere("agx-build" in html and "2026-12-15-carta" in html, f"carta/{lang} carimbo")
    confere('href="../../carta/"' in html or 'href="../../carta/"' in html,
            f"carta/{lang} seletor volta ao PT")
confere('href="en/sunday-letter/"' in pt and 'href="ja/sunday-letter/"' in pt or
        'href="../en/sunday-letter/"' in pt and 'href="../ja/sunday-letter/"' in pt,
        "carta PT seletor EN/日本語")
# promessa vencida fora do ar: a antiga data da nº 2 não é mais "próxima"
for nome, html in [("pt", pt)] + list(paginas.items()):
    confere("13 de dezembro de 2026, às 9h (Tóquio) — escrita" not in html
            and "December 13, 2026, at 9:00 (Tokyo) — written" not in html
            and "2026年12月13日（日）9時（東京）— その日の数字で書かれます" not in html,
            f"carta/{nome} sem promessa vencida da nº 2")
    confere("carta-promessa:" in html and "proxima=2026-12-20T09:00:00+09:00" in html,
            f"carta/{nome} marcador da próxima promessa (20/12 9h JST)")
# vigia da promessa (data-limite) verde hoje
r2 = subprocess.run([sys.executable, os.path.join(RAIZ, "casa/teste_carta_promessa.py")],
                    capture_output=True, text=True)
confere(r2.returncode == 0, "vigia da promessa: nenhuma promessa vencida no ar")
# edição nº 1 nativa: mesmos números/datas, corpo na língua da página
nativos = {'en': ["6,250 facts", "3,492 are DOESN'T SAY", "December 11, 2026",
                  "Dear reader,", "¥2,740", "This is the first letter"],
           'ja': ["6,250件", "3,492件が「言っていない」", "2026年12月11日",
                  "読者のみなさまへ", "¥2,740", "これは最初の手紙です"]}
for lang, html in paginas.items():
    for c in nativos[lang]:
        confere(c in html, f"carta/{lang} nº 1 nativa {c!r}")
print("FALHAS:", falhas if falhas else "nenhuma")
sys.exit(1 if falhas else 0)
