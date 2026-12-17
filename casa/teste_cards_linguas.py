#!/usr/bin/env python3
"""Suíte COLLECT IT JP/EN: fonte PT em dia, moldura nativa, dado idêntico."""
import json, os, re, subprocess, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
falhas = []
def confere(cond, msg):
    print(("ok  " if cond else "FALHA"), msg)
    if not cond: falhas.append(msg)

r = subprocess.run([sys.executable, os.path.join(RAIZ, "casa/cards_linguas.py"), "--check"],
                   capture_output=True, text=True)
confere(r.returncode == 0, "vigia: JP/EN em dia com a fonte PT")

def ler(p): return open(os.path.join(RAIZ, p), encoding="utf-8").read()
def dados(html):
    m = re.search(r'const DADOS=(\[.*?\]);\n', html, re.S)
    return json.loads(m.group(1))

pt = ler("casa/cards/index.html")
confere('href="../en/cards/"' in pt and 'href="../ja/cards/"' in pt,
        "PT: seletor aponta EN/JP da mesma sala")

marcadores = {
 "ja": ["本物のカードに", "マイコレクション", "確認済みの価格なし", "記載なし",
        "写真が端末の外に出ることはありません", "パックを開ける", "サンプルカードで試す", "バックアップを保存", "今熱いカード", "確認する価値あり", "目立つ価値なし"],
 "en": ["Real cards.", "My collection", "No verified value", "NOT STATED",
        "the photo never leaves your device", "Open a pack", "Try a sample card", "Save backup", "Hot cards right now", "Worth checking", "No relevant value"],
}
residuos = ["Adicionar minha carta", "sem valor conferido",
            "NÃO DIZ", "Catálogo", "Buscar na minha", "Salvar na minha",
            "Testar com carta de exemplo", "Abrir pack (5 cartas)",
            "Valor da coleção", "Identificar no aparelho", "Vale conferir", "Sem valor relevante", "Como funciona a verificação",
            "Estado A", "Na mesma loja", "Sem foto ainda", "SEM FOTO", "Lista compacta", "Guardar backup", "Cartas quentes agora", "Visita à coleção", "Room in Portuguese", "部屋は現在ポルトガル語です"]
base = {c["id"]: c for c in dados(pt)}
for lang, marcas in marcadores.items():
    html = ler(f"casa/{lang}/cards/index.html")
    confere(f'lang="{lang}"' in html, f"cards/{lang} lang certo")
    for m in marcas:
        confere(m in html, f"cards/{lang} marcador {m!r}")
    for res in residuos:
        confere(res not in html, f"cards/{lang} sem resíduo {res!r}")
    confere("agx-build" in html, f"cards/{lang} carimbo de versão")
    confere('href="../../cards/"' in html, f"cards/{lang} seletor volta ao PT")
    outro = "en" if lang == "ja" else "ja"
    confere(f'href="../../{outro}/cards/"' in html, f"cards/{lang} seletor aponta {outro}")
    # dado idêntico: preço, data, nome japonês, raridade, código
    dd = {c["id"]: c for c in dados(html)}
    confere(set(dd) == set(base), f"cards/{lang} mesmo catálogo ({len(dd)} cartas)")
    for cid, c in base.items():
        o = dd.get(cid, {})
        confere(all(o.get(k) == c.get(k) for k in ("preco", "data", "jp", "rar", "cod", "cond", "hist")),
                f"cards/{lang} {cid} preço/data/nome JP/raridade idênticos")
        if c.get("fonte"):
            confere("SNKRDUNK" in (o.get("fonte") or "") or "Card Rush" in (o.get("fonte") or ""),
                    f"cards/{lang} {cid} fonte preservada")
    sem = [c for c in dd.values() if c.get("preco") is None]
    confere(len(sem) == 4, f"cards/{lang} 4 cartas sem preço conferido (nunca ¥0)")

for lang in ("en", "ja"):
    casa = ler(f"casa/{lang}/index.html")
    confere('href="cards/"' in casa, f"casa {lang} porta COLLECT IT abre na língua certa")
    confere('../cards/' not in casa.split("COLLECT IT")[0][-200:],
            f"casa {lang} porta COLLECT IT não aponta pro PT")

import shutil
if shutil.which("node"):
    r = subprocess.run(["node", os.path.join(RAIZ, "casa/teste_collect_pack.mjs")],
                       capture_output=True, text=True)
    confere(r.returncode == 0, "detector de pack: 5 cartas = 5 caixas, mesa vazia = 0")
    r = subprocess.run(["node", os.path.join(RAIZ, "casa/teste_collect_backup.mjs")],
                       capture_output=True, text=True)
    confere(r.returncode == 0, "backup ida-e-volta + link de visita sem coleção local")
    r = subprocess.run(["node", os.path.join(RAIZ, "casa/teste_collect_raridade.mjs")],
                       capture_output=True, text=True)
    confere(r.returncode == 0, "triagem raridade: comum declara, rara vale conferir, secoes fora")
else:
    print("aviso: node ausente, detector de pack nao testado")

print("FALHAS:", falhas if falhas else "nenhuma")
sys.exit(1 if falhas else 0)

# backup+visita: teste_collect_backup.mjs ligado acima (2026-12-17)

// triagem por raridade ligada na suite de linguas (2026-12-17c)
