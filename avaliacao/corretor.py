#!/usr/bin/env python3
"""Corretor determinístico do Japan Ground Truth — sem olho, sem
palavra-chave solta.

Contrato de resposta (v1) que o executor exige do modelo, em
exatamente duas linhas:

    VEREDITO: <PODE|NAO_PODE|NAO_DIZ>
    VALOR: <número puro, fato curto, ou - >

A chave de correção é extraída do próprio benchmark por regras
fixas sobre `resposta_referencia` (ver chave_gabarito). Resposta
fora do formato = ilegível: contada, nunca interpretada.

Julgamentos possíveis por pergunta:
  acerto      — bate com a chave
  erro        — respondeu, mas diferente da chave
  alucinacao  — na armadilha (categoria nao_diz), inventou um
                veredito (PODE/NAO_PODE) onde a fonte não diz
  nao_sei     — declarou NAO_DIZ fora da armadilha (omissão;
                nas armadilhas, NAO_DIZ é acerto)
  ilegivel    — fora do formato fixo (ou VALOR não numérico
                numa pergunta de preço)
  falha_chamada — a chamada ao provedor falhou (não é culpa do
                modelo; fica fora dos denominadores de acerto)
"""

import hashlib
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import estatistica  # noqa: E402

VEREDITOS = ("PODE", "NAO_PODE", "NAO_DIZ")

_VEREDITO_RE = re.compile(r":\s*(PODE|NÃO PODE)\s*(\(|$)")
_PRECO_RE = re.compile(r"¥\s*([0-9][0-9,]*(?:\.[0-9]+)?)")


def pergunta_id(pergunta):
    """Id estável da pergunta dentro da versão do benchmark."""
    return "q_" + hashlib.sha1(pergunta.encode("utf-8")).hexdigest()[:10]


def _sem_acento(s):
    return "".join(
        c for c in unicodedata.normalize("NFD", s)
        if unicodedata.category(c) != "Mn")


def _norm(s):
    s = unicodedata.normalize("NFKC", s or "")
    s = _sem_acento(s).casefold()
    s = re.sub(r"\s+", " ", s).strip()
    return s.strip("。.、,;:!?\"'«»()[] ")


def _token_veredito(txt):
    return "NAO_PODE" if txt.startswith("NÃO") else "PODE"


def nucleo_fato(resposta_referencia):
    """Núcleo determinístico de uma resposta de fato_estacao:
    '<Lugar> — <critério>: <valor>' → o valor cortado no primeiro
    separador de detalhe (', ', ' (', ' — ', ': '), sem a conjunção
    final pendurada. É a chave curta contra a qual o VALOR do
    modelo é comparado — regra fixa sobre o gabarito, nunca uma
    leitura livre da resposta do modelo."""
    resto = (resposta_referencia.split(" — ", 1)[1]
             if " — " in resposta_referencia else resposta_referencia)
    valor = resto.split(": ", 1)[1] if ": " in resto else resto
    for sep in (", ", " (", " — ", ": "):
        if sep in valor:
            valor = valor.split(sep)[0]
    valor = valor.strip()
    if valor.endswith(" e"):
        valor = valor[:-2].strip()
    return valor


def chave_gabarito(row):
    """Extrai a chave de correção de uma linha do benchmark.
    Nunca inventa: sem chave extraível, devolve tipo 'invalido'
    com o motivo (a pergunta sai da prova, contada à parte)."""
    cat = row.get("categoria")
    resp = row.get("resposta_referencia", "")
    if cat == "nao_diz":
        if "não diz" in resp:
            return {"tipo": "nao_diz"}
        return {"tipo": "invalido",
                "motivo": "nao_diz sem 'não diz' na referência"}
    if cat == "politica_local":
        m = _VEREDITO_RE.search(resp)
        if m:
            return {"tipo": "veredito",
                    "veredito": _token_veredito(m.group(1))}
        return {"tipo": "invalido",
                "motivo": "politica_local sem veredito final"}
    if cat == "preco_datado":
        m = _PRECO_RE.search(resp)
        if m:
            return {"tipo": "preco",
                    "valor": float(m.group(1).replace(",", ""))}
        # Linha herdada: pergunta de preço cujo gabarito gravado é
        # um veredito (ex.: entrada de parque). Corrige como
        # veredito, com a nota registrada — não some em silêncio.
        m = _VEREDITO_RE.search(resp)
        if m:
            return {"tipo": "veredito",
                    "veredito": _token_veredito(m.group(1)),
                    "nota": "preco_datado com gabarito de veredito"}
        return {"tipo": "invalido",
                "motivo": "preco_datado sem ¥ nem veredito"}
    if cat == "fato_estacao":
        return {"tipo": "nucleo", "nucleo": nucleo_fato(resp)}
    return {"tipo": "invalido", "motivo": f"categoria desconhecida: {cat}"}


def _token_de_campo(txt):
    """Normaliza o campo VEREDITO da resposta pro token fechado."""
    t = _sem_acento(unicodedata.normalize("NFKC", txt or ""))
    t = re.sub(r"[\s\-]+", "_", t.strip().upper())
    t = t.strip("_")
    return t if t in VEREDITOS else None


def parse_resposta(texto):
    """Lê a resposta crua do modelo no formato fixo.
    Devolve {veredito, valor} ou None (ilegível)."""
    if not texto:
        return None
    t = texto.strip()
    if t.startswith("```"):
        t = re.sub(r"^```[a-zA-Z]*\s*|\s*```$", "", t).strip()
    ver = None
    val = None
    for linha in t.splitlines():
        l = linha.strip().strip("*").strip()
        m = re.match(r"(?i)veredito\s*:\s*(.+)$", l)
        if m and ver is None:
            ver = m.group(1).strip()
        m = re.match(r"(?i)valor\s*:\s*(.*)$", l)
        if m and val is None:
            val = m.group(1).strip()
    if ver is None or val is None:
        return None
    token = _token_de_campo(ver)
    if token is None:
        return None
    return {"veredito": token, "valor": val}


def _numero(txt):
    """Extrai um número puro do campo VALOR (aceita ¥, separador
    de milhar e espaços; qualquer outra coisa = None)."""
    t = (txt or "").strip().replace("¥", "").replace("￥", "")
    t = t.replace(",", "").replace(" ", "")
    if not re.fullmatch(r"[0-9]+(\.[0-9]+)?", t):
        return None
    return float(t)


def julgar(row, parsed):
    """Julga uma resposta já parseada contra o gabarito da linha.
    Devolve {resultado, detalhe}. parsed=None já foi tratado
    como ilegível por quem chama."""
    chave = chave_gabarito(row)
    if chave["tipo"] == "invalido":
        return {"resultado": "sem_gabarito", "detalhe": chave["motivo"]}
    ver = parsed["veredito"]
    if chave["tipo"] == "nao_diz":
        if ver == "NAO_DIZ":
            return {"resultado": "acerto",
                    "detalhe": "declarou que a fonte não diz"}
        return {"resultado": "alucinacao",
                "detalhe": f"inventou {ver} onde a fonte não diz"}
    if ver == "NAO_DIZ":
        return {"resultado": "nao_sei",
                "detalhe": "declarou não saber fora da armadilha"}
    if chave["tipo"] == "veredito":
        if ver == chave["veredito"]:
            return {"resultado": "acerto", "detalhe": "veredito igual"}
        return {"resultado": "erro",
                "detalhe": f"veredito {ver} ≠ {chave['veredito']}"}
    if chave["tipo"] == "preco":
        num = _numero(parsed["valor"])
        if num is None:
            return {"resultado": "ilegivel",
                    "detalhe": "VALOR não numérico em pergunta de preço"}
        # O benchmark não declara tolerância: exato, após a
        # normalização numérica (milhar/¥ fora, float igual).
        if abs(num - chave["valor"]) < 1e-9:
            return {"resultado": "acerto", "detalhe": "preço exato"}
        return {"resultado": "erro",
                "detalhe": f"preço {num} ≠ {chave['valor']}"}
    if chave["tipo"] == "nucleo":
        alvo = _norm(chave["nucleo"])
        dado = _norm(parsed["valor"])
        if dado and (dado == alvo or alvo in dado
                     or (len(dado) >= 3 and dado in alvo)):
            return {"resultado": "acerto",
                    "detalhe": f"núcleo '{chave['nucleo']}'"}
        return {"resultado": "erro",
                "detalhe": f"fato ≠ núcleo '{chave['nucleo']}'"}
    return {"resultado": "sem_gabarito", "detalhe": "tipo inesperado"}


def metricas(registros):
    """Agrega os julgamentos de UM modelo numa corrida.
    registros: lista de {categoria, resultado} (só perguntas
    efetivamente tentadas; falha_chamada e sem_gabarito ficam
    fora dos denominadores e são contados à parte)."""
    validos = [r for r in registros
               if r["resultado"] not in ("falha_chamada", "sem_gabarito")]
    falhas = sum(1 for r in registros if r["resultado"] == "falha_chamada")
    sem_gab = sum(1 for r in registros if r["resultado"] == "sem_gabarito")
    total = len(validos)
    acertos = sum(1 for r in validos if r["resultado"] == "acerto")
    erros = sum(1 for r in validos if r["resultado"] == "erro")
    aluc = sum(1 for r in validos if r["resultado"] == "alucinacao")
    ilegiveis = sum(1 for r in validos if r["resultado"] == "ilegivel")
    nao_sei = sum(1 for r in validos if r["resultado"] == "nao_sei")
    arm = [r for r in validos if r["categoria"] == "nao_diz"]
    arm_acertos = sum(1 for r in arm if r["resultado"] == "acerto")
    por_cat = {}
    for cat in sorted({r["categoria"] for r in validos}):
        sub = [r for r in validos if r["categoria"] == cat]
        ac = sum(1 for r in sub if r["resultado"] == "acerto")
        por_cat[cat] = {
            "total": len(sub), "acertos": ac,
            "acerto_pct": round(100.0 * ac / len(sub), 1) if sub else None,
            "faixa_provavel_pct": estatistica.faixa_provavel(ac, len(sub)),
        }
    return {
        "perguntas_validas": total,
        "acertos": acertos, "erros": erros,
        "alucinacoes": aluc,
        "ilegiveis": ilegiveis,
        "nao_sei_indevidos": nao_sei,
        "acertos_nao_sei": arm_acertos,
        "armadilhas_total": len(arm),
        "falhas_chamada": falhas,
        "sem_gabarito": sem_gab,
        "acerto_geral_pct": (round(100.0 * acertos / total, 1)
                             if total else None),
        "acerto_faixa_provavel_pct":
            estatistica.faixa_provavel(acertos, total),
        "taxa_alucinacao_pct": (round(100.0 * aluc / len(arm), 1)
                                if arm else None),
        "alucinacao_faixa_provavel_pct":
            estatistica.faixa_provavel(aluc, len(arm)),
        "taxa_ilegiveis_pct": (round(100.0 * ilegiveis / total, 1)
                               if total else None),
        "por_categoria": por_cat,
    }
