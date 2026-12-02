#!/usr/bin/env python3
"""Clientes dos provedores gratuitos que a frota já alcança.

Mesmos endpoints e mesmas variáveis de ambiente dos olhos
(hunter.py): GEMINI_API_KEY, GROQ_API_KEY, OPENROUTER_API_KEY,
CLOUDFLARE_API_TOKEN + CLOUDFLARE_ACCOUNT_ID. Nenhuma chave nova,
nenhum segredo em código — sem a variável, o provedor está "off"
e o executor registra o motivo.

Diferente dos olhos (que pedem JSON), aqui a resposta é TEXTO no
formato fixo do corretor (duas linhas VEREDITO/VALOR) — por isso
nada de response_format/responseMimeType de JSON.

Erros classificados pra disciplina de cota do executor:
  Limite        — HTTP 429 ou cota do plano (Cloudflare: neurons)
  Indisponivel  — modelo não existe/indisponível (404 e afins)
  ErroProvedor  — qualquer outra falha (rede, 5xx, resposta vazia)
"""

import json
import os
import re
import urllib.error
import urllib.request

UA = "karutaro-avaliacao/1.0"
TIMEOUT = 60


class Limite(Exception):
    """Rate-limit ou cota do plano gratuito: abortar o provedor."""


class Indisponivel(Exception):
    """Modelo inexistente ou indisponível neste provedor."""


class ErroProvedor(Exception):
    """Falha comum (rede, 5xx, resposta ilegível do provedor)."""


def _post(url, payload, headers):
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"), method="POST",
        headers={"Content-Type": "application/json",
                 "User-Agent": UA, **headers})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            corpo = r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        try:
            corpo = e.read().decode("utf-8", "replace")[:400]
        except Exception:
            corpo = ""
        yield_erro(e.code, corpo)
    except Exception as e:
        raise ErroProvedor(f"rede: {type(e).__name__}: {e}")
    try:
        return json.loads(corpo)
    except ValueError:
        raise ErroProvedor(f"resposta não-JSON do provedor: {corpo[:160]}")


def yield_erro(code, corpo):
    baixo = (corpo or "").lower()
    if code == 429 or "neuron" in baixo or "8006" in (corpo or ""):
        raise Limite(f"HTTP {code}: {corpo[:160]}")
    if code == 404 or ("model" in baixo and code in (400, 404, 422)):
        raise Indisponivel(f"HTTP {code}: {corpo[:160]}")
    raise ErroProvedor(f"HTTP {code}: {corpo[:160]}")


def _texto_openai(data):
    try:
        txt = (data["choices"][0]["message"]["content"] or "").strip()
    except (KeyError, IndexError, TypeError):
        raise ErroProvedor("resposta sem choices[0].message.content")
    if not txt:
        raise ErroProvedor("resposta vazia do modelo")
    return txt, data.get("model")


def _groq(modelo, prompt):
    chave = os.environ.get("GROQ_API_KEY", "")
    if not chave:
        raise Indisponivel("GROQ_API_KEY ausente")
    data = _post("https://api.groq.com/openai/v1/chat/completions",
                 {"model": modelo,
                  "messages": [{"role": "user", "content": prompt}],
                  "temperature": 0},
                 {"Authorization": "Bearer " + chave})
    return _texto_openai(data)


def _gemini(modelo, prompt):
    chave = os.environ.get("GEMINI_API_KEY", "")
    if not chave:
        raise Indisponivel("GEMINI_API_KEY ausente")
    url = ("https://generativelanguage.googleapis.com/v1beta/models/"
           + modelo + ":generateContent")
    data = _post(url,
                 {"contents": [{"parts": [{"text": prompt}]}],
                  "generationConfig": {"temperature": 0}},
                 {"x-goog-api-key": chave})
    try:
        txt = data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except (KeyError, IndexError, TypeError):
        raise ErroProvedor("resposta Gemini sem candidates[0] texto")
    if not txt:
        raise ErroProvedor("resposta vazia do modelo")
    return txt, data.get("modelVersion") or modelo


def _openrouter(modelo, prompt):
    # Trava de gratuidade da frota: a conta não tem créditos —
    # modelo sem ":free" não é enviado nem por engano.
    if not modelo.endswith(":free"):
        raise Indisponivel(f"openrouter: '{modelo}' não é :free")
    chave = os.environ.get("OPENROUTER_API_KEY", "")
    if not chave:
        raise Indisponivel("OPENROUTER_API_KEY ausente")
    data = _post("https://openrouter.ai/api/v1/chat/completions",
                 {"model": modelo,
                  "messages": [{"role": "user", "content": prompt}],
                  "temperature": 0},
                 {"Authorization": "Bearer " + chave})
    return _texto_openai(data)


def _cloudflare(modelo, prompt):
    token = "".join(os.environ.get("CLOUDFLARE_API_TOKEN", "").split())
    conta = "".join(os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").split())
    if not token or not conta:
        raise Indisponivel("CLOUDFLARE_API_TOKEN/ACCOUNT_ID ausentes")
    url = ("https://api.cloudflare.com/client/v4/accounts/" + conta
           + "/ai/v1/chat/completions")
    data = _post(url,
                 {"model": modelo,
                  "messages": [{"role": "user", "content": prompt}],
                  "temperature": 0},
                 {"Authorization": "Bearer " + token})
    return _texto_openai(data)


_CLIENTES = {
    "groq": _groq,
    "gemini": _gemini,
    "openrouter": _openrouter,
    "cloudflare": _cloudflare,
}


def texto(provedor, modelo, prompt):
    """Uma chamada de texto puro. Devolve (texto, modelo_retornado).
    Levanta Limite/Indisponivel/ErroProvedor."""
    fn = _CLIENTES.get(provedor)
    if fn is None:
        raise Indisponivel(f"provedor desconhecido: {provedor}")
    txt, retornado = fn(modelo, prompt)
    if txt.startswith("```"):
        txt = re.sub(r"^```[a-zA-Z]*\s*|\s*```$", "", txt).strip()
    return txt, (retornado or modelo)
