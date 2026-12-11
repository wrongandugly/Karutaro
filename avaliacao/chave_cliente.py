#!/usr/bin/env python3
"""Chave do cliente da corrida — leitura e apagamento pelo juiz.

A página empresa/chave.html deposita a chave na tabela
`corrida_chaves` (anon só INSERE; sem select/update/delete).
Aqui, com a SUPABASE_AGAINDEX_SECRET da frota, o juiz:
  1. busca a chave pelo sha256 do token da corrida,
  2. usa em memória (variável de ambiente do provedor),
  3. APAGA a linha ao fim — sempre, mesmo se a corrida falhar.
O token em si nunca é gravado; a chave nunca é impressa.
"""
import json
import os
import urllib.request

SB_URL = "https://epfntdlcewejocymrmxh.supabase.co"
SECRET = os.environ.get("SUPABASE_AGAINDEX_SECRET", "")


def _req(method, path):
    req = urllib.request.Request(SB_URL + path, method=method)
    req.add_header("apikey", SECRET)
    req.add_header("Authorization", "Bearer " + SECRET)
    with urllib.request.urlopen(req, timeout=60) as r:
        corpo = r.read()
        return r.status, json.loads(corpo) if corpo else None


def buscar(token_hash):
    """Devolve (provedor, modelo, chave) ou None. Não imprime a chave."""
    if not SECRET:
        raise SystemExit("SUPABASE_AGAINDEX_SECRET ausente")
    st, linhas = _req(
        "GET", "/rest/v1/corrida_chaves?corrida_token_hash=eq."
        + token_hash + "&select=provedor,modelo,chave&order=criado_em.desc")
    if st != 200 or not linhas:
        return None
    linha = linhas[0]
    return linha["provedor"], linha["modelo"], linha["chave"]


def apagar(token_hash):
    """Apaga todas as chaves da corrida. Devolve o HTTP status."""
    st, _ = _req("DELETE", "/rest/v1/corrida_chaves"
                 "?corrida_token_hash=eq." + token_hash)
    return st
