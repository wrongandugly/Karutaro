#!/usr/bin/env python3
"""Gera casa/cards/banco-arte-m4.json — reconhecimento pela arte (Collect It).

Banco de descritores BRIEF derivados dos scans do conjunto M4
(Ninja Spinner / ニンジャスピナー, 120 cartas). As imagens dos scans
(Serebii) servem SO pra gerar os descritores: nenhuma imagem e gravada
no repo nem redistribuida — o banco guarda numeros derivados (256 bits
por ponto), nome/numero/raridade/HP dos metadados TCGdex (licenca MIT,
api.tcgdex.net/v2/ja). O casamento roda no aparelho (JS na sala, mesmo
algoritmo daqui: cinza 320x448, blur caixa r2, FAST-9, BRIEF 256).

Uso: python3 casa/gerar_banco_arte_m4.py
Cache fora do repo: /tmp/m4scans (scans) e /tmp/arte/tcgdex-m4.json.
"""
import base64, datetime, json, os, time, urllib.request
# numpy/Pillow sao dependencia so de quem GERA o banco (maquina do
# dono), nao de quem importa o modulo: o vigia de codigo importa
# tudo num ambiente sem numpy e a familia casa ficava vermelha
# (2026-12-18). Import preguicoso com erro claro na hora de gerar.
try:
    import numpy as np
    from PIL import Image
except ImportError:
    np = None
    Image = None

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAIDA = os.path.join(RAIZ, "casa", "cards", "banco-arte-m4.json")
SCANS = "/tmp/m4scans"
META_CACHE = "/tmp/arte/tcgdex-m4.json"
W, H, MARGEM, TETO, LIMIAR_FAST = 320, 448, 18, 250, 18

# raridade TCGdex -> simbolo impresso na carta (triagem da sala usa o simbolo)
# simbolos impressos no Japao: Illustration rare=AR, Ultra Rare=SR,
# Special illustration rare=SAR, Mega Hyper Rare=MUR (conferido no M4)
RAR_SIMBOLO = {"Common": "C", "Uncommon": "U", "Rare": "R",
               "Double rare": "RR", "Illustration rare": "AR",
               "Ultra Rare": "SR", "Special illustration rare": "SAR",
               "Mega Hyper Rare": "MUR", "None": ""}


def _mulberry32(seed):
    a = seed & 0xFFFFFFFF
    while True:
        a = (a + 0x6D2B79F5) & 0xFFFFFFFF
        t = a
        t = ((t ^ (t >> 15)) * (t | 1)) & 0xFFFFFFFF
        t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & 0xFFFFFFFF)) & 0xFFFFFFFF
        yield (t ^ (t >> 14)) & 0xFFFFFFFF


def pares_brief():
    g = _mulberry32(0xA6A1)
    def off():
        return ((next(g) % 33) + (next(g) % 33)) // 2 - 16
    return [(off(), off(), off(), off()) for _ in range(256)]


PARES = pares_brief()
CIRC = [(0, -3), (1, -3), (2, -2), (3, -1), (3, 0), (3, 1), (2, 2), (1, 3),
        (0, 3), (-1, 3), (-2, 2), (-3, 1), (-3, 0), (-3, -1), (-2, -2), (-1, -3)]


def blur(g):
    p = np.pad(g, 2, mode="edge")
    ii = np.zeros((p.shape[0] + 1, p.shape[1] + 1), dtype=np.int64)
    ii[1:, 1:] = np.cumsum(np.cumsum(p, 0), 1)
    soma = (ii[5:, 5:] - ii[:-5, 5:] - ii[5:, :-5] + ii[:-5, :-5])
    return (soma // 25).astype(np.int32)


def descritores(g):
    """g: cinza int32 (H,W). Devolve bytes: ate TETO descritores de 32B,
    pontos mais fortes primeiro. Mesmo algoritmo do JS da sala."""
    b = blur(g)
    c = b[3:-3, 3:-3]
    vals = [b[3 + dy:H - 3 + dy, 3 + dx:W - 3 + dx] for dx, dy in CIRC]

    def arco(masks):
        m = masks + masks
        acc = np.zeros_like(c, dtype=bool)
        for s in range(16):
            w = np.ones_like(c, dtype=bool)
            for k in range(9):
                w &= m[s + k]
            acc |= w
        return acc

    canto = arco([v > c + LIMIAR_FAST for v in vals]) | \
        arco([v < c - LIMIAR_FAST for v in vals])
    sc = sum(np.abs(v - c) for v in vals)
    score = np.zeros((H, W), dtype=np.int32)
    score[3:-3, 3:-3] = np.where(canto, sc, 0)
    score[:MARGEM, :] = 0; score[-MARGEM:, :] = 0
    score[:, :MARGEM] = 0; score[:, -MARGEM:] = 0
    mx = np.zeros_like(score)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            mx = np.maximum(mx, np.roll(np.roll(score, dy, 0), dx, 1))
    ys, xs = np.nonzero((score == mx) & (score > 0))
    ordem = np.argsort(-score[ys, xs])[:TETO]
    desc = np.zeros((len(ordem), 32), dtype=np.uint8)
    for n, i in enumerate(ordem):
        x, y = int(xs[i]), int(ys[i])
        for bit, (x1, y1, x2, y2) in enumerate(PARES):
            if b[y + y1, x + x1] < b[y + y2, x + x2]:
                desc[n, bit >> 3] |= 1 << (bit & 7)
    return desc.tobytes()


def baixar(url, destino=None):
    for tent in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "againdex-banco-arte/1"})
            with urllib.request.urlopen(req, timeout=25) as r:
                dados = r.read()
            if destino:
                open(destino, "wb").write(dados)
            return dados
        except Exception as e:
            if tent == 4:
                raise
            print("retry", url, e)
            time.sleep(2 * (tent + 1))


def metadados():
    if os.path.exists(META_CACHE):
        d = json.load(open(META_CACHE, encoding="utf-8"))
    else:
        d = {}
    for i in range(1, 121):
        if str(i) not in d:
            d[str(i)] = json.loads(baixar(f"https://api.tcgdex.net/v2/ja/cards/M4-{i:03d}"))
            os.makedirs(os.path.dirname(META_CACHE), exist_ok=True)
            json.dump(d, open(META_CACHE, "w", encoding="utf-8"), ensure_ascii=False)
            time.sleep(0.05)
    return d


def main():
    if np is None or Image is None:
        raise SystemExit("gerar o banco precisa de numpy e Pillow: pip install numpy pillow")
    meta = metadados()
    os.makedirs(SCANS, exist_ok=True)
    cartas = []
    for i in range(1, 121):
        scan = os.path.join(SCANS, f"{i}.jpg")
        if not (os.path.exists(scan) and os.path.getsize(scan) > 10000):
            baixar(f"https://www.serebii.net/card/ninjaspinner/{i}.jpg", scan)
            time.sleep(0.15)
        im = Image.open(scan).convert("L").resize((W, H), Image.BILINEAR)
        desc = descritores(np.asarray(im).astype(np.int32))
        m = meta[str(i)]
        rar_nome = m.get("rarity") or ""
        if rar_nome not in RAR_SIMBOLO:
            raise SystemExit(f"raridade TCGdex sem simbolo mapeado: {rar_nome!r} carta {i}")
        cartas.append({
            "n": i, "jp": m.get("name") or "",
            "rar": RAR_SIMBOLO[rar_nome], "rarNome": rar_nome,
            "hp": m.get("hp"), "desc": base64.b64encode(desc).decode(),
        })
        print(i, cartas[-1]["jp"], cartas[-1]["rar"], len(desc) // 32, "desc")
    banco = {
        "v": 1, "conjunto": "M4", "nomeConjunto": "Ninja Spinner (ニンジャスピナー)",
        "totalOficial": 83, "total": 120,
        "geradoEm": datetime.date.today().isoformat(),
        "fonteMeta": "TCGdex (MIT) api.tcgdex.net/v2/ja — nome, numero, raridade, HP",
        "nota": "Descritores BRIEF derivados; nenhuma imagem de carta neste arquivo.",
        "cartas": cartas,
    }
    with open(SAIDA, "w", encoding="utf-8") as f:
        json.dump(banco, f, ensure_ascii=False, separators=(",", ":"))
    print("gravado", SAIDA, os.path.getsize(SAIDA), "bytes")


if __name__ == "__main__":
    main()
