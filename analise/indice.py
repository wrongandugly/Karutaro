#!/usr/bin/env python3
"""Índice da sala de análise — RECONSTRUÍDO DO DISCO.

A fonte da verdade são os arquivos de página em analise/paginas/;
este passo (padrão montador/catálogo do jornal) varre o disco e
regenera analise/index.html, analise/catalogo.json e
analise/desconhecidos.json (a lista de rótulos de OTA que nenhum
escritor soube classificar — vai pro Jarbas, nunca é chutada).
Nenhum escritor escreve nestes arquivos: só este passo.
"""

import json
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
FATIASS = ["hoku", "chubu", "nishi", "hotel", "transporte"]


def main():
    catalogo = []
    for fatia in FATIASS:
        pasta = BASE / "paginas" / fatia
        if not pasta.exists():
            continue
        for arq in sorted(pasta.glob("*.html")):
            txt = arq.read_text(encoding="utf-8", errors="replace")
            m = re.search(r"<title>([^<]+)</title>", txt)
            catalogo.append({
                "fatia": fatia,
                "arquivo": f"analise/paginas/{fatia}/{arq.name}",
                "titulo": m.group(1) if m else arq.name,
            })
    (BASE / "catalogo.json").write_text(
        json.dumps(catalogo, ensure_ascii=False, indent=1), encoding="utf-8")
    # desconhecidos agregados dos fatos de todos os escritores
    desc = []
    for arq in sorted((BASE / "fatos").glob("*/*.json")):
        try:
            d = json.loads(arq.read_text(encoding="utf-8"))
        except Exception:
            continue
        for item in d.get("desconhecidos", []):
            desc.append({**item, "fatia": arq.parent.name})
    (BASE / "desconhecidos.json").write_text(
        json.dumps({"itens": desc}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    grupos = ""
    for fatia in FATIASS:
        itens = [c for c in catalogo if c["fatia"] == fatia]
        if not itens:
            continue
        lis = "".join(f'<li><a href="paginas/{fatia}/'
                      f'{Path(c["arquivo"]).name}">{c["titulo"]}</a></li>'
                      for c in itens)
        grupos += f"<h2>{fatia}（{len(itens)}）</h2><ul>{lis}</ul>"
    html = f"""<!DOCTYPE html>
<html lang="ja">
<head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>分析レイヤー — インデックス｜AGAINDEX</title>
<style>body{{font-family:system-ui,sans-serif;margin:0;background:#fafafa;color:#1a1a1a}}
header{{background:#000;color:#fff;padding:14px 16px;font-weight:800;letter-spacing:.12em}}
main{{max-width:760px;margin:0 auto;padding:16px}}a{{color:#0b57d0}}</style>
</head>
<body>
<header>AGAINDEX — 分析レイヤー</header>
<main>
<h1>分析ページ一覧（{len(catalogo)}）</h1>
<p>各ページは分析ロボットが公開ルールで作成した「分析」です。泊まった記録ではありません。</p>
{grupos}
</main>
</body>
</html>
"""
    (BASE / "index.html").write_text(html, encoding="utf-8")
    print(f"indice: {len(catalogo)} páginas; desconhecidos={len(desc)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
