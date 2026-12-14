#!/usr/bin/env python3
"""Vigia de links internos: todo href/src relativo de HTML publicado
precisa resolver pra arquivo existente. Template JS (' + var + ') não é
link. Nasceu 14/12/2026 dos links ../../casa/ quebrados em contador/
timer EN/JP e da cesta nos diretórios EN/JP."""
import os
import re
import sys
import urllib.parse

RAIZ = os.path.dirname(os.path.abspath(__file__))
falhas = []
for dp, dn, fn in os.walk(RAIZ):
    dn[:] = [d for d in dn if d not in (".git", "__pycache__")]
    for f in fn:
        if not f.endswith(".html"):
            continue
        full = os.path.join(dp, f)
        rel = os.path.relpath(full, RAIZ)
        html = open(full, encoding="utf-8", errors="ignore").read()
        for m in re.finditer(r'(?:href|src)="([^"]*)"', html):
            u = m.group(1).strip()
            if (not u or "'" in u or "+" in u or "${" in u or "{{" in u
                    or u.startswith(("#", "mailto:", "tel:", "data:",
                                     "javascript:", "blob:", "http://",
                                     "https://", "//"))):
                continue
            path = urllib.parse.unquote(urllib.parse.urlsplit(u).path)
            if not path:
                continue
            if path.startswith("/Karutaro/"):
                target = os.path.join(RAIZ, path[len("/Karutaro/"):])
            elif path.startswith("/"):
                continue
            else:
                target = os.path.normpath(os.path.join(os.path.dirname(full), path))
            if not (os.path.isfile(target)
                    or os.path.isfile(os.path.join(target, "index.html"))):
                falhas.append(f"{rel}: {u} -> {os.path.relpath(target, RAIZ)}")
if falhas:
    print("LINKS INTERNOS QUEBRADOS:")
    for x in falhas:
        print(" ", x)
    sys.exit(1)
print("links internos ok: nenhum href/src relativo quebrado")
