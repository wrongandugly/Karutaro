#!/usr/bin/env python3
"""Parser de TABELA + hash de mudança (Karutaro, fase 2 dos
algoritmos que substituem olhos, 2026-12-13).

A fase 1 (parser_icones.py) leu pictogramas e NÃO foi promovida:
amostra 54, concordância 94,4%, 3 divergências opostas (足湯/anexo
contam como 温泉施設 no ícone, mas não são banho). Esta fase lê
ESTRUTURA antes de prosa: linhas de tabela/lista com rótulo
(<tr><th>営業時間</th><td>…</td></tr>, <dt>入浴料</dt><dd>…</dd>,
<td>定休日</td><td>…</td>) — o rótulo diz o que o valor É, sem
interpretação. E o hash de mudança faz a releitura ser só do que
mudou: linha igual = olho não relê; linha mudada = só aquele
campo volta pra fila.

RISCO CENTRAL (declarado no plano): campo errado com cara de
certo. Defesas, todas obrigatórias:

1. TRECHO-FONTE guardado: cada valor carrega a fatia verbatim do
   HTML da linha inteira (rótulo+valor). Humano/olho confere a
   prova sem reabrir a página; citação que não está no HTML
   reprova o campo (nunca publica).
2. SANIDADE de valor: horário tem que ter faixa válida
   (0–29h, início<fim ou 24時間), preço adulto de banho entre
   ¥0 e ¥10.000 e com marcador de adulto na célula, texto da
   célula com teto de tamanho. Fora da sanidade = silêncio
   (NÃO DIZ), nunca valor torto publicado.
3. PROMOÇÃO POR TEMPLATE, nunca do parser inteiro: cada
   template (host/formato) × campo tem enabled próprio em
   parser_tabela_templates.json, nascendo desligado. Só liga
   quem passar no portão (teste_parser_tabela.py --sombra):
   divergência oposta ZERO, concordância ≥98% contra o
   gabarito/olho existente, citação 100%, economia medida.
   Template reprovado fica em sombra com o motivo gravado.
4. Sem linha rotulada, silêncio: prosa NÃO é lida aqui (prosa
   continua do olho/leitor de texto). Rótulo ambíguo (duas
   linhas com o mesmo campo e valores diferentes) = silêncio
   no campo + ambiguidade registrada pro chamador.
5. NÃO DIZ preservado: ausência de linha nunca vira "não tem";
   o parser só afirma o que a célula afirma.

HASH DE MUDANÇA: o estado guarda, por URL, o hash de cada linha
estruturada (rótulo+valor normalizados) e o hash do conjunto.
decidir_releitura(html, estado) devolve quais rótulos mudaram —
só eles precisam de olho/releitura; página idêntica nas linhas
= zero releitura, mesmo que o resto do HTML (menu, banner,
data) tenha mudado. Hash é do CONTEÚDO da linha, não do HTML
cru: ruído de layout não acorda o olho.
"""

import hashlib
import html as html_mod
import json
import re
import unicodedata
from pathlib import Path
from urllib.parse import urlparse

BASE = Path(__file__).resolve().parent
CONFIG_PATH = BASE / "parser_tabela_templates.json"
_CACHE = {"mtime": None, "data": None}

# Rótulo da linha -> campo. Só rótulos inequívocos de ficha.
# 料金 sozinho é ambíguo (pode ser estacionamento/pacote): só
# entra em template de banho, onde a página é da casa de banho —
# e mesmo assim o preço exige marcador de adulto na célula.
ROTULOS = {
    "営業時間": "horario",
    "開館時間": "horario",
    "利用時間": "horario",
    "入浴時間": "horario_banho",
    "入浴料": "preco_banho",
    "入浴料金": "preco_banho",
    "定休日": "folga",
    "休館日": "folga",
    "休業日": "folga",
    "住所": "endereco",
    "所在地": "endereco",
    "電話番号": "telefone",
    "TEL": "telefone",
    "駐車場": "estacionamento",
}
ROTULOS_CONTEXTUAIS = {
    "banho": {"料金": "preco_banho"},
}

_TAG_RE = re.compile(r"<[^>]+>")
_TR_RE = re.compile(r"<tr\b[^>]*>(.*?)</tr>", re.DOTALL | re.I)
_CEL_RE = re.compile(r"<(th|td)\b[^>]*>(.*?)</\1>", re.DOTALL | re.I)
_DL_RE = re.compile(r"<dt\b[^>]*>(.*?)</dt>\s*<dd\b[^>]*>(.*?)</dd>",
                    re.DOTALL | re.I)
_FAIXA_RE = re.compile(
    r"(\d{1,2})[:：時](\d{2})?\s*[〜~～\-–—]\s*"
    r"(?:翌)?(\d{1,2})[:：時](\d{2})?")
_PRECO_RE = re.compile(r"([0-9][0-9,，]*)\s*円")

MAX_CELULA = 600
PRECO_MAX = 10000


def _texto(frag):
    t = _TAG_RE.sub(" ", frag or "")
    t = html_mod.unescape(t)
    return re.sub(r"\s+", " ",
                  unicodedata.normalize("NFKC", t)).strip()


def _rotulo_norm(t):
    return re.sub(r"[\s　:：・/／()（）【】\[\]]", "", t or "")


def extrair_linhas(html):
    """Todas as linhas rotuladas da página:
    [{rotulo, valor_texto, trecho}] — trecho é a fatia verbatim
    do HTML (a prova). Estrutura só: tr th/td, tr td/td, dt/dd.
    Prosa fora de linha rotulada não entra."""
    if not html:
        return []
    linhas = []
    for m in _TR_RE.finditer(html):
        cels = _CEL_RE.findall(m.group(1))
        if len(cels) < 2:
            continue
        rotulo = _rotulo_norm(_texto(cels[0][1]))
        if not rotulo or len(rotulo) > 20:
            continue
        valor = _texto(" ".join(c[1] for c in cels[1:]))
        if not valor:
            continue
        linhas.append({"rotulo": rotulo, "valor_texto": valor,
                       "trecho": m.group(0)})
    for m in _DL_RE.finditer(html):
        rotulo = _rotulo_norm(_texto(m.group(1)))
        if not rotulo or len(rotulo) > 20:
            continue
        valor = _texto(m.group(2))
        if not valor:
            continue
        linhas.append({"rotulo": rotulo, "valor_texto": valor,
                       "trecho": m.group(0)})
    return linhas


def faixas_horario(texto):
    """Faixas (inicio_min, fim_min) válidas do texto. Sanidade:
    hora 0–29 (madrugada japonesa 26:00 existe), minuto <60,
    fim depois do início (virada de meia-noite soma 24h)."""
    out = []
    norm = unicodedata.normalize("NFKC", texto or "")
    for m in _FAIXA_RE.finditer(norm):
        h1, m1 = int(m.group(1)), int(m.group(2) or 0)
        h2, m2 = int(m.group(3)), int(m.group(4) or 0)
        if h1 > 29 or h2 > 29 or m1 > 59 or m2 > 59:
            continue
        ini, fim = h1 * 60 + m1, h2 * 60 + m2
        if fim <= ini:
            fim += 24 * 60
        if fim - ini > 24 * 60:
            continue
        out.append((ini, fim))
    return out


def precos(texto):
    out = []
    norm = unicodedata.normalize("NFKC", texto or "")
    for m in _PRECO_RE.finditer(norm):
        try:
            out.append(int(m.group(1).replace(",", "")
                           .replace("，", "")))
        except ValueError:
            continue
    return out


def _sanidade(campo, valor_texto):
    """(ok, detalhe) — valor fora da sanidade vira silêncio."""
    if not valor_texto or len(valor_texto) > MAX_CELULA:
        return False, "celula_vazia_ou_longa"
    if campo in ("horario", "horario_banho"):
        fx = faixas_horario(valor_texto)
        if "24時間" in valor_texto:
            # 24h de uma sub-facility nao apaga as faixas da
            # celula (sombra 2026-12-13: あっさぶ/わっかない
            # viraram "oposta" por isso)
            fx = [(0, 24 * 60)] + fx
        if not fx:
            return False, "sem_faixa_valida"
        return True, {"faixas": fx}
    if campo == "preco_banho":
        ps = [p for p in precos(valor_texto) if 0 < p <= PRECO_MAX]
        norm = unicodedata.normalize("NFKC", valor_texto)
        m = re.search(r"(大人|一般|成人)[^円]{0,12}?"
                      r"([0-9][0-9,]*)\s*円", norm)
        if m:
            p = int(m.group(2).replace(",", ""))
            if 0 < p <= PRECO_MAX:
                return True, {"preco_adulto": p, "precos": ps}
            return False, "preco_adulto_fora_da_sanidade"
        if "無料" in valor_texto and not precos(valor_texto):
            return True, {"preco_adulto": 0, "precos": [0]}
        return False, "preco_sem_marcador_adulto"
    return True, {}


def campos_da_pagina(url, html, contexto=None):
    """Campos estruturados da página, sem portão:
    {campo: {valor_texto, trecho, rotulo, detalhe}}.
    Campo duplicado com valores diferentes = fora, com a
    ambiguidade em '_ambiguos'."""
    rotulos = dict(ROTULOS)
    rotulos.update(ROTULOS_CONTEXTUAIS.get(contexto or "", {}))
    achados, ambiguos = {}, []
    for linha in extrair_linhas(html):
        campo = rotulos.get(linha["rotulo"])
        if not campo:
            continue
        if campo in achados:
            if achados[campo]["valor_texto"] != linha["valor_texto"]:
                ambiguos.append(campo)
            continue
        ok, detalhe = _sanidade(campo, linha["valor_texto"])
        if not ok:
            ambiguos.append(campo + ":" + str(detalhe))
            continue
        if linha["trecho"] not in html:
            ambiguos.append(campo + ":trecho_fora_do_html")
            continue
        achados[campo] = {"valor_texto": linha["valor_texto"],
                          "trecho": linha["trecho"],
                          "rotulo": linha["rotulo"],
                          "detalhe": detalhe}
    for campo in ambiguos:
        achados.pop(campo.split(":")[0], None)
    if ambiguos:
        achados["_ambiguos"] = ambiguos
    return achados


def _hash_linha(linha):
    base = linha["rotulo"] + "\x00" + linha["valor_texto"]
    return hashlib.sha256(base.encode("utf-8")).hexdigest()[:16]


def estado_da_pagina(html):
    """Estado guardável: hash por rótulo + hash geral. Só linhas
    estruturadas entram — menu/banner/data fora da tabela não
    acordam o olho."""
    por_rotulo = {}
    for linha in extrair_linhas(html):
        por_rotulo.setdefault(linha["rotulo"], _hash_linha(linha))
    geral = hashlib.sha256(
        json.dumps(por_rotulo, ensure_ascii=False, sort_keys=True)
        .encode("utf-8")).hexdigest()[:16]
    return {"hash_geral": geral, "linhas": por_rotulo}


def decidir_releitura(html, estado_anterior):
    """Compara a página de hoje com o estado guardado. Devolve
    {mudou, rotulos_mudados, rotulos_novos, rotulos_sumidos,
    estado} — o chamador só relê os campos dos rótulos
    mudados/novos; o resto fica com a data anterior."""
    estado = estado_da_pagina(html)
    if not estado_anterior:
        return {"mudou": True, "rotulos_mudados": [],
                "rotulos_novos": sorted(estado["linhas"]),
                "rotulos_sumidos": [], "estado": estado}
    antes = estado_anterior.get("linhas") or {}
    agora = estado["linhas"]
    mudados = sorted(r for r in agora
                     if r in antes and antes[r] != agora[r])
    novos = sorted(r for r in agora if r not in antes)
    sumidos = sorted(r for r in antes if r not in agora)
    return {"mudou": bool(mudados or novos or sumidos),
            "rotulos_mudados": mudados,
            "rotulos_novos": novos,
            "rotulos_sumidos": sumidos,
            "estado": estado}


def _config():
    try:
        mtime = CONFIG_PATH.stat().st_mtime
        if _CACHE["mtime"] != mtime:
            _CACHE["data"] = json.loads(
                CONFIG_PATH.read_text(encoding="utf-8"))
            _CACHE["mtime"] = mtime
        return _CACHE["data"] or {}
    except Exception:
        return {}


def template_de(url, contexto=None):
    """Nome do template da URL, ou None. Estação é por host;
    banho é o formato da ficha oficial (contexto='banho')."""
    host = urlparse(url or "").netloc.lower()
    for nome, cfg in (_config().get("templates") or {}).items():
        if cfg.get("host") and cfg["host"] == host:
            return nome
        if contexto and cfg.get("contexto") == contexto:
            return nome
    return None


def campo_habilitado(template, campo):
    cfg = (_config().get("templates") or {}).get(template or "") or {}
    return bool((cfg.get("campos") or {}).get(campo, {})
                .get("enabled"))


def ler(url, html, contexto=None, ignorar_portao=False):
    """Leitura promovida: só campos habilitados do template.
    Fora de template/campo habilitado, silêncio — o olho lê,
    como sempre. ignorar_portao=True é só da sombra."""
    campos = campos_da_pagina(url, html, contexto=contexto)
    if ignorar_portao:
        return campos
    template = template_de(url, contexto=contexto)
    if not template:
        return {}
    return {c: v for c, v in campos.items()
            if not c.startswith("_")
            and campo_habilitado(template, c)}
