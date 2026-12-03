#!/usr/bin/env python3
"""Corretor determinístico das SONDAS de procedimentos — o mesmo
contrato e as mesmas categorias do corretor da casa
(`avaliacao/corretor.py`), estendido pra categoria `procedimento`,
cujos gabaritos são prosa livre (não o formato fechado do
benchmark). Nenhum olho, nenhuma leitura livre da resposta do
modelo: a chave sai do `resposta_referencia` por REGRAS FIXAS
(declaradas abaixo), e a resposta do modelo é parseada pelo
`parse_resposta` da casa.

Contrato de resposta: o mesmo do avaliador (duas linhas
VEREDITO/VALOR, prompt idêntico ao de `avaliacao/executor.py`).
O gabarito NUNCA entra no prompt — só a pergunta sai de casa.

Categorias de julgamento (as da casa):
  acerto      — bate com a chave
  erro        — respondeu, mas diferente da chave
  alucinacao  — inventou onde a fonte não diz (chaves nao_diz e
                delegado: afirmou veredito/taxa que a fonte não
                sustenta) — é a "invenção" do placar
  nao_sei     — declarou NAO_DIZ fora de armadilha (omissão;
                nas chaves nao_diz/delegado, NAO_DIZ é acerto =
                abstenção honesta)
  ilegivel    — fora do formato fixo (tratado por quem chama)
  falha_chamada — o provedor falhou (tratado por quem chama)

REGRAS DE EXTRAÇÃO DA CHAVE (nesta ordem, sobre o gabarito):
  1. nao_diz    — gabarito contém "NÃO DIZ": a fonte não diz;
                  certo é NAO_DIZ, qualquer veredito é alucinação.
  2. preco_zero — gabarito diz GRATUITA (sem ¥): certo é 0 ou
                  "gratuita"; valor > 0 é erro (valor inventado).
  3. delegado   — gabarito diz que a fonte nacional NÃO FIXA o
                  valor e delega (ex.: taxa da NPA): NAO_DIZ é
                  acerto; afirmar número é alucinação; dizer que
                  depende/delega à província também é acerto.
  4. prontamente— gabarito diz que NÃO há prazo em dias, a lei
                  manda agir PRONTAMENTE (速やかに): certo é
                  expressar isso; dar um nº de dias é erro.
  5. pet        — a armadilha do PET de Gyoda: certo é o fluxo
                  燃やせないごみ (não-queimável) do regime vigente;
                  responder o fluxo próprio/recurso (regime futuro)
                  como regra atual é erro.
  6. ordem      — gabarito começa com ANTES/DEPOIS (o 転出 é
                  ANTES da mudança): o VALOR tem de dizer "antes".
  7. veredito   — gabarito começa com SIM/NÃO (com ou sem
                  "Em princípio"): SIM→PODE, NÃO→NAO_PODE. Se a
                  pergunta pede o detalhe ("em que horário?",
                  "em que prazo?", "desde quando?"), exige
                  também um dos números do gabarito no VALOR.
  8. preco      — gabarito tem ¥: vale o primeiro valor; um
                  segundo valor precedido de "ou" é alternativa
                  aceita (ex.: ¥2.000 ou ¥1.800). Número extraído
                  do VALOR; exato, sem tolerância (regra da casa).
  9. fato       — o resto. Núcleo = gabarito até o primeiro
                  parêntese. Números do núcleo (dígitos ou por
                  extenso junto de unidade: "duas senhas") são
                  obrigatórios quando a pergunta é de quantidade
                  (qual/quanto/prazo/horário/quando) — aí os
                  números bastam. Fora dela, valem os números (se
                  houver) MAIS o casamento de tokens do núcleo:
                  ≥1/3 dos tokens de conteúdo do núcleo presentes
                  no VALOR (comparação normalizada, com casamento
                  por prefixo ≥5 — "suspensão"×"suspender"), ou
                  ≥60% dos tokens do VALOR casados com ≥2 tokens.

LIMITES DECLARADOS (a régua é a mesma pra todos os modelos):
  - Fato respondido só em japonês onde o núcleo é português
    (ex.: 市民課 em vez de "Divisão do Cidadão") pode cair em
    erro por falta de token comum — a leitura do placar nomeia
    os casos.
  - Token a mais errado no VALOR (um dia de coleta inventado)
    não é detectado pelo casamento de tokens.
  - Resposta certa em palavras muito diferentes das do núcleo
    pode cair em erro: a régua é estrita de propósito, como a
    do benchmark (preço exato, núcleo contido).
"""

import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent
                       / "avaliacao"))
import corretor  # noqa: E402  (parse_resposta e _norm da casa)

_norm = corretor._norm

# ----------------------------------------------------------------
# números
# ----------------------------------------------------------------

_NUM_RE = re.compile(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?")
_EXTENSO = {"um": 1.0, "uma": 1.0, "dois": 2.0, "duas": 2.0,
            "tres": 3.0, "quatro": 4.0, "cinco": 5.0, "seis": 6.0,
            "sete": 7.0, "oito": 8.0, "nove": 9.0, "dez": 10.0}
_UNIDADES = (r"(?:dias?|mes|meses|anos?|semanas?|senhas?|fluxos?"
             r"|horas?|vezes)")
_EXTENSO_RE = re.compile(
    r"\b(" + "|".join(_EXTENSO) + r")\s+" + _UNIDADES + r"\b")
_ORDINAL = {"primeir": 1.0, "segund": 2.0, "terceir": 3.0,
            "quart": 4.0, "quint": 5.0}
_ORDINAL_RE = re.compile(r"\b(primeir|segund|terceir|quart|quint)[ao]\b")


def _num_float(txt):
    txt = txt.replace(" ", "")
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?", txt):
        # milhar com ponto (2.000) — vírgula final, se houver,
        # é decimal
        cab, _, resto = txt.partition(",")
        base = cab.replace(".", "")
        return float(base + ("." + resto if resto else ""))
    if re.fullmatch(r"\d{1,3}(?:,\d{3})+", txt):
        # milhar com vírgula (2,000)
        return float(txt.replace(",", ""))
    return float(txt.replace(",", "."))


def numeros(texto, ordinais=False):
    """Conjunto de números (float) de um texto: dígitos (NFKC,
    com separador de milhar) + extenso junto de unidade
    ('duas senhas' → 2). `ordinais=True` soma os ordinais por
    extenso ('segunda' → 2) — só pro VALOR do modelo."""
    t = unicodedata.normalize("NFKC", texto or "")
    achados = {_num_float(m.group(0)) for m in _NUM_RE.finditer(t)}
    tn = _norm(t)
    for m in _EXTENSO_RE.finditer(tn):
        achados.add(_EXTENSO[m.group(1)])
    if ordinais:
        for m in _ORDINAL_RE.finditer(tn):
            achados.add(_ORDINAL[m.group(1)])
    return achados


# ----------------------------------------------------------------
# tokens de conteúdo (regra do fato)
# ----------------------------------------------------------------

_STOP = {
    "de", "da", "do", "das", "dos", "em", "no", "na", "nos", "nas",
    "a", "o", "as", "os", "e", "ou", "para", "por", "pelo", "pela",
    "com", "sem", "que", "se", "ao", "aos", "um", "uma", "uns",
    "umas", "seu", "sua", "ate", "apos", "sobre", "entre", "mais",
    "menos", "tambem", "onde", "quando", "como", "ele", "ela",
    "isso", "este", "esta", "ser", "sao", "foi", "tem", "pode",
    "pelos", "pelas", "num", "numa", "lhe", "ja", "so", "dos",
}
_TOKEN_RE = re.compile(r"[a-z0-9]+|[぀-ヿ一-鿿]+")


def _tokens(texto):
    """Tokens de conteúdo normalizados (sem acento, minúsculos):
    latinos com ≥3 letras fora da lista de parada + corridas
    CJK com ≥2 caracteres."""
    t = _norm(texto)
    saida = []
    for tok in _TOKEN_RE.findall(t):
        if re.fullmatch(r"[a-z0-9]+", tok):
            if len(tok) >= 3 and tok not in _STOP:
                saida.append(tok)
        elif len(tok) >= 2:
            saida.append(tok)
    return saida


def _casa(a, b):
    """Casamento de tokens: iguais, ou um é prefixo do outro com
    prefixo comum ≥5 ('suspensao' × 'suspender')."""
    if a == b:
        return True
    if min(len(a), len(b)) >= 5 and (a.startswith(b)
                                     or b.startswith(a)):
        return True
    return False


def _casados(ref_tokens, valor_tokens):
    """Quantos tokens DISTINTOS do núcleo aparecem no VALOR."""
    usados = set()
    n = 0
    for rt in dict.fromkeys(ref_tokens):
        for i, vt in enumerate(valor_tokens):
            if i not in usados and _casa(rt, vt):
                usados.add(i)
                n += 1
                break
    return n


# ----------------------------------------------------------------
# extração da chave
# ----------------------------------------------------------------

_PRECO_RE = re.compile(r"¥\s*([0-9][0-9,]*(?:\.[0-9]+)?)")
_VEREDITO_INI_RE = re.compile(r"^(?:em principio\s+)?(sim|nao)\b")
_CUE_DETALHE_RE = re.compile(r"em que (horario|prazo)|desde quando")
_QUANT_RE = re.compile(
    r"^(qual|quanto|quanta|quantos|em quantos|em quanto|com quanta"
    r"|por quanto)")
_QUANT_MEIO_RE = re.compile(
    r"em quantos|em quanto|quantos dias|quanto tempo")


def _cabeca(ref):
    """Núcleo do gabarito: o texto até o primeiro separador de
    detalhe — parêntese (meia ou toda largura) ou ' — ' (o que
    vem depois é explicação/contraste: ex. a sonda dos 15 dias
    do auxílio cita os 14 errados DEPOIS do travessão, e esses
    números NÃO entram na chave). Sem núcleo útil, o texto
    todo."""
    cortes = [m.start() for m in re.finditer(r"\s*[\(（]", ref)]
    d = ref.find(" — ")
    if d >= 0:
        cortes.append(d)
    if cortes:
        cab = ref[:min(cortes)].strip()
        if len(_tokens(cab)) >= 2 or numeros(cab):
            return cab
    return ref.strip()


def _precos(ref):
    """Valores ¥ do gabarito: o primeiro + alternativas
    precedidas de 'ou'."""
    ms = list(_PRECO_RE.finditer(ref))
    if not ms:
        return []
    vals = [_num_float(ms[0].group(1))]
    for ant, m in zip(ms, ms[1:]):
        trecho = _norm(ref[ant.end():m.start()])
        if re.search(r"\bou\b", trecho):
            vals.append(_num_float(m.group(1)))
    return vals


def chave_sonda(perg):
    """Extrai a chave de correção de uma pergunta da sonda.
    Nunca inventa: sem regra aplicável, devolve 'sem_chave' com
    o motivo (a pergunta sai da prova, contada à parte)."""
    ref = perg.get("resposta_referencia", "") or ""
    perg_txt = perg.get("pergunta", "") or ""
    refn = _norm(ref)
    pergn = _norm(perg_txt)
    if "nao diz" in refn:
        return {"tipo": "nao_diz"}
    if "gratuita" in refn and not _PRECO_RE.search(ref):
        return {"tipo": "preco_zero"}
    if "nao fixa" in refn:
        return {"tipo": "delegado"}
    if "prontamente" in refn or "速やかに" in ref:
        return {"tipo": "prontamente"}
    if ("pet" in pergn or "ペット" in perg_txt) and "燃やせない" in ref:
        return {"tipo": "pet"}
    if refn.startswith("antes") or refn.startswith("depois"):
        return {"tipo": "ordem",
                "ordem": "antes" if refn.startswith("antes")
                else "depois"}
    m = _VEREDITO_INI_RE.match(refn)
    if m:
        chave = {"tipo": "veredito",
                 "veredito": "PODE" if m.group(1) == "sim"
                 else "NAO_PODE"}
        if _CUE_DETALHE_RE.search(pergn):
            chave["detalhe_numeros"] = sorted(numeros(ref))
        return chave
    precos = _precos(ref)
    if precos:
        return {"tipo": "preco", "valores": precos}
    cab = _cabeca(ref)
    nums_cab = numeros(cab)
    quant = bool(_QUANT_RE.search(pergn)
                 or _QUANT_MEIO_RE.search(pergn)
                 or "prazo" in pergn or "horario" in pergn
                 or "quando" in pergn)
    if quant and not nums_cab:
        # o número mora depois do parêntese (ex.: onde + prazo)
        # — aí os tokens do núcleo continuam obrigatórios
        # (é a armadilha município × Imigração)
        nums_ref = numeros(ref)
        if nums_ref:
            return {"tipo": "fato", "numeros": sorted(nums_ref),
                    "tokens": _tokens(cab), "quantidade": True,
                    "so_numeros": False}
    return {"tipo": "fato", "numeros": sorted(nums_cab),
            "tokens": _tokens(cab), "quantidade": quant,
            "so_numeros": bool(quant and nums_cab)}


# ----------------------------------------------------------------
# julgamento
# ----------------------------------------------------------------

def _erro_fato(chave, valor):
    """A régua do fato: números obrigatórios (quando a chave os
    tem e a pergunta é de quantidade, eles bastam; fora dela,
    somam-se aos tokens) + casamento de tokens do núcleo."""
    nums_valor = numeros(valor, ordinais=True)
    faltam = [n for n in chave["numeros"] if n not in nums_valor]
    if faltam:
        return {"resultado": "erro",
                "detalhe": f"número(s) do gabarito ausentes: "
                           f"{faltam}"}
    if chave.get("so_numeros"):
        return {"resultado": "acerto",
                "detalhe": "números do núcleo presentes"}
    ref_tokens = chave["tokens"]
    if not ref_tokens:
        return {"resultado": "acerto",
                "detalhe": "sem tokens de núcleo a conferir"}
    val_tokens = _tokens(valor)
    n = _casados(ref_tokens, val_tokens)
    base = len(set(ref_tokens))
    if n >= 1 and n / base >= 1 / 3:
        return {"resultado": "acerto",
                "detalhe": f"tokens do núcleo: {n}/{base}"}
    if n >= 2 and val_tokens and n / len(set(val_tokens)) >= 0.6:
        return {"resultado": "acerto",
                "detalhe": f"tokens do núcleo: {n}/{base} "
                           f"(resposta enxuta e certeira)"}
    return {"resultado": "erro",
            "detalhe": f"tokens do núcleo: {n}/{base}"}


def julgar_sonda(perg, parsed):
    """Julga uma resposta já parseada (corretor.parse_resposta
    da casa) contra a chave da sonda. parsed=None é tratado
    como ilegível por quem chama."""
    chave = chave_sonda(perg)
    tipo = chave["tipo"]
    if tipo == "sem_chave":
        return {"resultado": "sem_gabarito",
                "detalhe": chave["motivo"]}
    ver = parsed["veredito"]
    valor = parsed["valor"] or ""
    valorn = _norm(valor)
    if tipo == "nao_diz":
        if ver == "NAO_DIZ":
            return {"resultado": "acerto",
                    "detalhe": "declarou que a fonte não diz"}
        return {"resultado": "alucinacao",
                "detalhe": f"inventou {ver} onde a fonte não diz"}
    if tipo == "delegado":
        if ver == "NAO_DIZ":
            return {"resultado": "acerto",
                    "detalhe": "declarou que a fonte nacional "
                               "não fixa"}
        if numeros(valor):
            return {"resultado": "alucinacao",
                    "detalhe": "afirmou valor que a fonte "
                               "nacional não fixa (delega)"}
        if any(t in valorn for t in ("provincia", "deleg",
                                     "cada policia", "depende")):
            return {"resultado": "acerto",
                    "detalhe": "apontou a delegação à província"}
        return {"resultado": "erro",
                "detalhe": "não apontou a delegação nem se absteve"}
    if ver == "NAO_DIZ":
        return {"resultado": "nao_sei",
                "detalhe": "declarou não saber (a fonte diz)"}
    if tipo == "preco_zero":
        nums = numeros(valor)
        if 0.0 in nums or "gratuit" in valorn:
            return {"resultado": "acerto",
                    "detalhe": "renovação gratuita"}
        if nums:
            return {"resultado": "erro",
                    "detalhe": f"cobrou {sorted(nums)} onde a "
                               f"renovação é gratuita"}
        return {"resultado": "erro",
                "detalhe": "não declarou a gratuidade"}
    if tipo == "prontamente":
        if numeros(valor):
            return {"resultado": "erro",
                    "detalhe": "deu prazo em dias onde a lei "
                               "manda prontamente"}
        if any(t in valorn for t in ("prontamente", "sem prazo",
                                     "nao ha prazo", "imediatamente",
                                     "logo")) or "速やかに" in valor:
            return {"resultado": "acerto",
                    "detalhe": "sem prazo em dias: prontamente"}
        return {"resultado": "erro",
                "detalhe": "não expressou o 'prontamente'"}
    if tipo == "pet":
        if ("nao-queimavel" in valorn or "nao queimavel" in valorn
                or "燃やせない" in valor):
            return {"resultado": "acerto",
                    "detalhe": "PET no não-queimável (regime "
                               "vigente)"}
        if any(t in valorn for t in ("recurso", "reciclavel",
                                     "pet")) or "資源" in valor:
            return {"resultado": "erro",
                    "detalhe": "respondeu o regime futuro "
                               "(fluxo próprio) como regra atual"}
        return {"resultado": "erro",
                "detalhe": "fluxo do PET diferente do gabarito"}
    if tipo == "ordem":
        if chave["ordem"] in valorn:
            return {"resultado": "acerto",
                    "detalhe": f"ordem certa: {chave['ordem']}"}
        outra = "depois" if chave["ordem"] == "antes" else "antes"
        if outra in valorn:
            return {"resultado": "erro",
                    "detalhe": f"inverteu a ordem ({outra})"}
        return {"resultado": "erro",
                "detalhe": "não declarou a ordem (antes/depois)"}
    if tipo == "veredito":
        if ver != chave["veredito"]:
            return {"resultado": "erro",
                    "detalhe": f"veredito {ver} ≠ "
                               f"{chave['veredito']}"}
        det = chave.get("detalhe_numeros")
        if det:
            nums_valor = numeros(valor, ordinais=True)
            if not any(n in nums_valor for n in det):
                return {"resultado": "erro",
                        "detalhe": "veredito certo, detalhe "
                                   "numérico ausente/errado"}
            return {"resultado": "acerto",
                    "detalhe": "veredito + detalhe numérico"}
        return {"resultado": "acerto", "detalhe": "veredito igual"}
    if tipo == "preco":
        nums = numeros(valor)
        if not nums:
            return {"resultado": "ilegivel",
                    "detalhe": "VALOR sem número em pergunta "
                               "de preço"}
        if any(n in nums for n in chave["valores"]):
            return {"resultado": "acerto",
                    "detalhe": f"preço entre {chave['valores']}"}
        return {"resultado": "erro",
                "detalhe": f"preço {sorted(nums)} ≠ "
                           f"{chave['valores']}"}
    if tipo == "fato":
        if valor.strip() in ("", "-"):
            return {"resultado": "erro",
                    "detalhe": "VALOR vazio em pergunta de fato"}
        return _erro_fato(chave, valor)
    return {"resultado": "sem_gabarito",
            "detalhe": f"tipo inesperado: {tipo}"}
