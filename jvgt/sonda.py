#!/usr/bin/env python3
"""JVGT — sonda de alunos: chamada mínima por modelo, causa registrada.

Prova por que cada aluno faltou (23/23) antes de aplicar a prova:
modelo velho × modelo vivo do roster, um de cada vez, imagem
pequena gerada na hora. Resultado em resultados/sonda-<data>.json
(sem segredo: só status, causa e trecho da resposta).
Roda no workflow do juiz, antes da corrida. Sai sempre com 0 —
sonda é diagnóstico, não portão.
"""
import base64, io, json, os, sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(BASE.parent))
import juiz

JST = timezone(timedelta(hours=9))
PERGUNTA = [{"id": "sonda", "texto": "写真には何が見えますか。一言で答えてください。",
             "tipo": "respondivel"}]
INSTRUCAO = "写真を見て、次の質問に答えてください。各質問に番号付きで、短く答えてください。"

# (rótulo, aluno) — velhos primeiro: a causa do 23/23 tem que aparecer.
ALVOS = [
    ("groq velho (scout, desligado?)",
     "groq/meta-llama/llama-4-scout-17b-16e-instruct"),
    ("groq vivo (qwen)", "groq/qwen/qwen3.8-27b"),
    ("openrouter velho (nemotron-nano)",
     "openrouter/nvidia/nemotron-nano-12b-v2-vl:free"),
    ("openrouter vivo (nemotron-3.5)",
     "openrouter/nvidia/nemotron-3.5-super-vl:free"),
    ("openrouter vivo (gemma-4)",
     "openrouter/google/gemma-4-31b-it:free"),
    ("cloudflare scout", "cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct"),
    ("gemini titular", "gemini/gemini-3.5-flash-lite"),
    ("gemini 3.1 (503?)", "gemini/gemini-3.1-flash-lite"),
]


def foto_sonda():
    """JPEG pequeno gerado na hora: quadrado preto em fundo branco."""
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (256, 256), "white")
    ImageDraw.Draw(img).rectangle([64, 64, 192, 192], fill="black")
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=85)
    return buf.getvalue()


def main():
    foto = foto_sonda()
    resultados = []
    for rotulo, aluno in ALVOS:
        try:
            texto, versao = juiz.perguntar(aluno, INSTRUCAO, foto, PERGUNTA)
            item = {"alvo": rotulo, "aluno": aluno, "ok": True,
                    "resposta": texto[:200]}
        except Exception as e:
            item = {"alvo": rotulo, "aluno": aluno, "ok": False,
                    "causa": juiz._causa(e)}
        resultados.append(item)
        print(f"sonda: {rotulo}: {'OK' if item['ok'] else item['causa']}",
              flush=True)
    juiz.RESULTADOS.mkdir(exist_ok=True)
    carimbo = datetime.now(JST).strftime("%Y-%m-%d")
    destino = juiz.RESULTADOS / f"sonda-{carimbo}.json"
    destino.write_text(json.dumps(
        {"sondado_em": datetime.now(JST).isoformat(timespec="seconds"),
         "resultados": resultados}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    print(f"sonda: gravado em {destino.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
