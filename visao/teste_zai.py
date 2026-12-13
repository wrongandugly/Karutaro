#!/usr/bin/env python3
"""Teste do olho Z.AI com a chave do repo (dado publico)."""
import json, os, urllib.request, datetime
chave = os.environ.get("ZAI_API_KEY", "")
ev = {"quando": datetime.datetime.now(datetime.timezone.utc).isoformat(),
      "olho_usado": "zai/glm-4.5-flash", "chave_presente": bool(chave)}
if not chave:
    ev.update(ok=False, erro="ZAI_API_KEY ausente no ambiente")
else:
    payload = {"model": "glm-4.5-flash", "max_tokens": 2000,
               "messages": [{"role": "user", "content":
                 "Responda só com a palavra: FUNCIONA"}]}
    req = urllib.request.Request(
        "https://api.z.ai/api/paas/v4/chat/completions",
        data=json.dumps(payload).encode(), method="POST",
        headers={"Content-Type": "application/json",
                 "Authorization": "Bearer " + chave})
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            data = json.load(r)
        texto = data["choices"][0]["message"]["content"].strip()
        ev.update(ok=("FUNCIONA" in texto.upper()), resposta=texto[:80])
    except Exception as e:
        ev.update(ok=False, erro=f"{type(e).__name__}: {e}"[:200])
with open("visao/teste-zai.json", "w", encoding="utf-8") as f:
    json.dump(ev, f, ensure_ascii=False, indent=1)
print(json.dumps(ev, ensure_ascii=False))
