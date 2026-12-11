#!/usr/bin/env python3
"""NOMES — a guarda de nome de lugar do braço de dados.

Lição de 2026-12-02 (caso real, auditoria do Jarbas): a página
oficial respondeu erro e o robô gravou o TÍTULO do erro como nome
do lugar — o benchmark saiu com pergunta sobre "403 Forbidden"
(gltjp.com). A varredura completa achou a família inteira:
domínio no lugar do nome ("Wix.com", "tabelog.com",
"kawanoakari.com"), o token interno "nao_diz" como nome, e nome
truncado de 1 caractere ("南", da estação 南ふらの).

Regra permanente: string de erro/status HTTP NÃO é nome de lugar.
Nome que casa com padrão de erro/lixo é QUARENTENADO — excluído,
contado e listado (metricas.json / benchmark-resumo.json) — nunca
publicado em silêncio, nunca "consertado" por chute: o nome certo
não se inventa, a linha espera a releitura da fonte.

Determinístico, zero IA/olho. Usado pelo empacotador (na entrada),
pelo gerador (defesa em profundidade) e pelo validador (portão:
nome-lixo no dataset/benchmark derruba a corrida).
"""

import re

# frases que só aparecem em página de erro / página de espera —
# nunca no nome de um lugar
_FRASES_ERRO = (
    "forbidden", "not found", "access denied", "denied",
    "internal server error", "bad gateway", "service unavailable",
    "unauthorized", "request timeout", "too many requests",
    "gateway timeout", "method not allowed", "page not found",
    "just a moment", "attention required", "please wait",
    "redirecting", "checking your browser",
    "verificação de segurança", "página de verificação",
    "security check", "bot check",
    "ページが見つかりません", "見つかりませんでした",
    "アクセスできません", "エラーが発生", "アクセスしにくい",
    "ロボットではありません", "セキュリティチェック",
)

# código de status abrindo o nome ("403 Forbidden", "404 Not Found")
_RE_STATUS_TEXTO = re.compile(
    r"^(400|401|403|404|405|408|429|500|502|503|504)\b\s+\S")
_RE_STATUS_PURO = re.compile(r"^(400|401|403|404|405|408|429|"
                             r"500|502|503|504)$")
# domínio no lugar do nome ("Wix.com", "tabelog.com",
# "r-sato0.wixsite.com", "index.html")
_RE_DOMINIO = re.compile(
    r"^(www\.)?[a-z0-9]([a-z0-9-]*[a-z0-9])?"
    r"(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)*"
    r"\.(com|net|org|info|biz|site|online|jp|io|co|me|tv|"
    r"html|php|aspx|jsp)$", re.I)
# domínio em QUALQUER ponto do nome ("tabelog.com (página de
# verificação de segurança)" — a página de bot-check do Tabelog
# gravada como nome, achada na leitura de volta de 2026-12-02)
_RE_DOMINIO_NO_MEIO = re.compile(
    r"[a-z0-9][a-z0-9-]*\.(com|net|org|info|biz|site|online|"
    r"jp|io|co|me|tv|html|php)\b", re.I)

# vocabulário interno da frota / valores vazios: token não é nome
_TOKENS = {"nao_diz", "não_diz", "naodiz", "sim", "nao", "não",
           "null", "none", "undefined", "unknown", "n/a", "na",
           "-", "—", "–", "?", "…"}

# título de página/portal gravado como nome (julgamento
# 2026-12-11): nenhum lugar se chama "...検索サイト",
# "...公式サイト" ou "...ホームページ" — é o título da página
# que o leitor copiou. Idem lista de resultados e revista oficial.
_TITULO_PAGINA = ("検索サイト", "ポータルサイト", "公式サイト",
                  "ホームページ", "検索結果", "サイト一覧",
                  "公式マガジン")

# nome genérico da categoria, sem lugar nenhum dentro:
# "道の駅" sozinho é a classe, não uma estação.
_GENERICOS = {"道の駅"}


def nome_lixo(nome):
    """Devolve o motivo se o nome é lixo (erro/domínio/token/
    fragmento), ou None se o nome pode ser de um lugar."""
    n = (nome or "").strip()
    if not n:
        return "vazio"
    if len(n) <= 1:
        return "fragmento_curto"
    baixo = n.lower()
    if baixo in _TOKENS:
        return "token_interno"
    if "://" in n or baixo.startswith("www."):
        return "url_no_nome"
    if "<" in n or ">" in n:
        return "html_no_nome"
    if _RE_STATUS_PURO.match(baixo) or _RE_STATUS_TEXTO.match(baixo):
        return "erro_http"
    for frase in _FRASES_ERRO:
        if frase in baixo:
            return "erro_http"
    if " " not in n and _RE_DOMINIO.match(n):
        return "dominio_no_nome"
    if _RE_DOMINIO_NO_MEIO.search(n):
        return "dominio_no_nome"
    if n in _GENERICOS:
        return "nome_generico"
    for frase in _TITULO_PAGINA:
        if frase in n:
            return "titulo_de_pagina"
    return None


def lugar_do_fato(fato):
    """O lugar é o primeiro segmento do fato canônico
    "<lugar> — <tópico>: <resposta>"."""
    return (fato or "").split(" — ")[0].strip()
