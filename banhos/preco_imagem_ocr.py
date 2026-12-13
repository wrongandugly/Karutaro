#!/usr/bin/env python3
"""Preço em imagem por OCR com VOTO DUPLO — SOMBRA (fase 5).

Hoje o preço em imagem (banhos/preco_imagem.py) depende do OLHO
(modelo de visão do rodízio, cota grátis mas estocástico): duas
transcrições independentes do mesmo olho confirmando o mesmo
valor. A análise da fase 5 recomendou trocar/augmentar esse
caminho por OCR determinístico com voto duplo:

- DOIS MOTORES INDEPENDENTES transcrevem a mesma imagem:
  RapidOCR (PP-OCR ONNX, modelo japonês — o mesmo motor que o
  ocr.py da frota já usa desde 2026-11-29, dependência já
  justificada no repo) e Tesseract (jpn+eng, binário do sistema
  no Actions). Nenhum dos dois decide preço.
- O EXTRATOR DETERMINÍSTICO decide: as linhas de cada motor
  passam, separadamente, pelo MESMO extrator de texto da fatia
  (cafes._extrai_preco_pacote ou leitor._extrai_preco, injetado).
  Nenhuma lógica nova de preço nasce aqui.
- VOTO: fato só nasce se os DOIS motores extraírem o MESMO
  valor. Dígito divergente, um motor ilegível/indisponível, ou
  marca de preço sem imposto (+税/税別) em qualquer transcrição
  = NÃO DIZ + dúvida registrada. Leitura única de OCR nunca
  entra — é a mesma doutrina da confirmação do olho, com
  motores de famílias diferentes (rede neural ONNX × Tesseract
  clássico), que erram de jeitos diferentes.
- NORMALIZAÇÃO só tipográfica, nunca palpite de dígito:
  largura cheia → meia (NFKC: ６５０円 → 650円, ＋税 → +税),
  espaços que o OCR enfia entre kanji/kana e ao redor de
  dígitos/vírgula/円 são removidos. Letra parecida com dígito
  (O por 0, l por 1) NÃO é corrigida: se um motor ler "65O円",
  o extrator não casa, o voto diverge e o campo fica NÃO DIZ.
  Corrigir dígito seria chutar o preço.

SOMBRA: este módulo NÃO está ligado à produção. Nada aqui
escreve ficha; quem chama é o medidor
(banhos/medir_preco_imagem_ocr.py), que roda o voto contra o
gabarito (banhos/gabarito_preco_imagem.json) e grava o retrato
em banhos/sombra_preco_imagem_ocr.json. Promoção exige o
PORTÃO medido (portao() abaixo: oposta zero, cobertura mínima,
recusas corretas, fonte = OCR real dos dois motores) E a
palavra do Fabricio — o módulo nunca se promove sozinho.
"""

import re
import shutil
import subprocess
import unicodedata

from banhos.preco_imagem import _MARCAS_SEM_IMPOSTO, baixar_imagem, \
    candidatos_imagem, _razao_tabela

MAX_IMAGENS_OCR = 2  # candidatas lidas por ficha (cada uma, 2 motores)


class MotorIndisponivel(Exception):
    """Motor de OCR ausente neste ambiente (import/binário).
    Não é falha de leitura: é ausência declarada — o voto sem
    segundo motor é NÃO DIZ, nunca fato de motor único."""


# ------------------------------------------------------------------
# Normalização tipográfica das linhas do OCR
# ------------------------------------------------------------------

_CJK = r"぀-ヿ㐀-鿿"
_RE_ESPACO_CJK = re.compile(rf"(?<=[{_CJK}])\s+(?=[{_CJK}])")
_RE_ESPACO_DIGITO = re.compile(r"(?<=\d)\s+(?=[\d,円])|(?<=,)\s+(?=\d)"
                               r"|(?<=[{_CJK}])\s+(?=\d)"
                               r"|(?<=\d)\s+(?=[{_CJK}])".replace(
                                   "{_CJK}", _CJK))


def normalizar_linhas(linhas):
    """Linhas cruas de OCR -> linhas comparáveis ao texto da
    página. Só tipografia (ver docstring): NFKC + remoção dos
    espaços que o OCR insere entre caracteres japoneses e ao
    redor de dígitos. Nenhum dígito é inventado ou corrigido."""
    saida = []
    for linha in linhas or []:
        t = unicodedata.normalize("NFKC", str(linha)).strip()
        anterior = None
        while anterior != t:  # "パ ッ ク" precisa de mais de uma passada
            anterior = t
            t = _RE_ESPACO_CJK.sub("", t)
            t = _RE_ESPACO_DIGITO.sub("", t)
        t = re.sub(r"\s+", " ", t).strip()
        if t:
            saida.append(t)
    return saida


# ------------------------------------------------------------------
# Motores (transcrevem; nunca decidem)
# ------------------------------------------------------------------

def ler_rapidocr(raw, mime=None):
    """RapidOCR v3 (modelo japonês), como o ocr.py da frota.
    Devolve linhas cruas. Import tardio: sem o pacote, levanta
    MotorIndisponivel (declarado, não disfarçado de ilegível)."""
    try:
        from rapidocr import RapidOCR
    except Exception as e:
        raise MotorIndisponivel(f"rapidocr ausente: {e}") from e
    import tempfile
    from pathlib import Path
    ext = ".png" if (mime or "").endswith("png") else ".jpg"
    with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as f:
        f.write(raw)
        caminho = f.name
    try:
        engine = RapidOCR(params={"Rec.lang_type": "japan"})
        resultado = engine(caminho)
    finally:
        Path(caminho).unlink(missing_ok=True)
    txts = getattr(resultado, "txts", None)
    if txts is not None:  # v3: objeto com .boxes/.txts/.scores
        boxes = getattr(resultado, "boxes", None)
        if boxes is None:  # boxes é array numpy: "or []" explode
            boxes = []
        itens = []
        for i, t in enumerate(txts):
            box = boxes[i] if i < len(boxes) else [[0, 0]]
            itens.append((min(p[1] for p in box), min(p[0] for p in box), t))
        itens.sort()
        return [t for _, _, t in itens]
    if isinstance(resultado, (list, tuple)) and resultado:
        itens = [(min(p[1] for p in box), min(p[0] for p in box), t)
                 for box, t, _nota in resultado]
        itens.sort()
        return [t for _, _, t in itens]
    return []


def ler_tesseract(raw, mime=None):
    """Tesseract (jpn+eng, --psm 6: bloco uniforme de texto,
    o formato de tabela). Binário do sistema; ausente =
    MotorIndisponivel declarado."""
    exe = shutil.which("tesseract")
    if not exe:
        raise MotorIndisponivel("binário tesseract ausente no PATH")
    proc = subprocess.run(
        [exe, "stdin", "stdout", "-l", "jpn+eng", "--psm", "6"],
        input=raw, capture_output=True, timeout=120)
    if proc.returncode != 0:
        raise MotorIndisponivel(
            "tesseract falhou: "
            + proc.stderr.decode("utf-8", "replace")[:200])
    texto = proc.stdout.decode("utf-8", "replace")
    return [l for l in texto.splitlines() if l.strip()]


MOTORES_PADRAO = (("rapidocr", ler_rapidocr),
                  ("tesseract", ler_tesseract))


def disponibilidade():
    """Retrato honesto do ambiente: qual motor existe aqui."""
    try:
        import rapidocr  # noqa: F401
        rapid = True
    except Exception:
        rapid = False
    return {"rapidocr": rapid,
            "tesseract": shutil.which("tesseract") is not None}


# ------------------------------------------------------------------
# O voto duplo
# ------------------------------------------------------------------

def _extrair_de_linhas(linhas, extrator, url_img):
    """Uma transcrição -> (valor_ou_None, fato_ou_None, duvidas,
    sem_imposto). O extrator determinístico é quem decide."""
    linhas = normalizar_linhas(linhas)
    if not linhas:
        return None, None, [], False
    if any(marca in linha for linha in linhas
           for marca in _MARCAS_SEM_IMPOSTO):
        return None, None, [{
            "campo": "preco_imagem_ocr",
            "motivo": "tabela em imagem com preços sem imposto "
                      "(+税/税別) — fora do padrão da ficha, "
                      "não entra",
            "fontes": [url_img]}], True
    fato, duv = extrator([(url_img, linhas)])
    for d in duv:
        d.setdefault("campo", "preco_imagem_ocr")
    if fato.get("veredito") == "NAO_DIZ":
        return None, None, duv, False
    return fato["valor"], fato, duv, False


def votar(transcricoes, extrator, url_img):
    """O coração da fase 5. transcricoes: [(nome_motor, linhas)]
    — linhas None = motor indisponível/falhou. Devolve
    (fato_ou_None, duvidas, votos) onde votos registra o valor
    que cada motor sustentou (None = não sustentou nada).

    Fato só com os dois motores concordando no mesmo valor.
    Qualquer outra combinação é NÃO DIZ com o motivo escrito."""
    votos = {}
    fatos = {}
    duvidas = []
    for nome, linhas in transcricoes:
        if linhas is None:
            votos[nome] = None
            duvidas.append({
                "campo": "preco_imagem_ocr",
                "motivo": f"motor {nome} indisponível/falhou — "
                          "sem segundo voto, leitura única de "
                          "OCR não entra",
                "fontes": [url_img]})
            continue
        valor, fato, duv, _sem_imp = _extrair_de_linhas(
            linhas, extrator, url_img)
        votos[nome] = valor
        if fato is not None:
            fatos[nome] = fato
        duvidas += duv
    valores = list(votos.values())
    if len(valores) == 2 and valores[0] is not None \
            and valores[0] == valores[1]:
        fato = dict(next(iter(fatos.values())))
        fato["leitura"] = "imagem_ocr_voto_duplo"
        fato["imagem"] = url_img
        fato["confirmado"] = True
        fato["votos_ocr"] = votos
        return fato, duvidas, votos
    if any(v is not None for v in valores):
        duvidas.append({
            "campo": "preco_imagem_ocr",
            "motivo": "motores de OCR divergem na mesma imagem "
                      "— fato não entra (dígito divergente = "
                      "NÃO DIZ)",
            "valores": valores,
            "votos": votos,
            "fontes": [url_img]})
    return None, duvidas, votos


def ler_preco_imagem_ocr(paginas_html, extrator, bloqueados=(),
                         motores=MOTORES_PADRAO, baixar_fn=None):
    """Espelho em sombra de preco_imagem.ler_preco_imagem: mesmas
    candidatas, mesma ordenação por forma, mas quem transcreve
    são os dois motores de OCR e quem confirma é o voto.
    Devolve (fato_ou_None, duvidas, leituras) — leituras conta
    imagens submetidas ao voto. NÃO ligado à produção."""
    baixar_fn = baixar_fn or baixar_imagem
    duvidas = []
    candidatas = []
    for url_pag, html_txt in paginas_html:
        for url_img in candidatos_imagem(html_txt, url_pag, bloqueados):
            if url_img not in candidatas:
                candidatas.append(url_img)
    baixadas = []
    for url_img in candidatas[:6]:
        try:
            raw, mime = baixar_fn(url_img)
        except Exception:
            continue
        baixadas.append((url_img, raw, mime))
    baixadas.sort(key=lambda t: _razao_tabela(t[1]), reverse=True)
    leituras = 0
    for url_img, raw, mime in baixadas[:MAX_IMAGENS_OCR]:
        leituras += 1
        transcricoes = []
        for nome, fn in motores:
            try:
                transcricoes.append((nome, fn(raw, mime)))
            except Exception:
                transcricoes.append((nome, None))
        fato, duv, _votos = votar(transcricoes, extrator, url_img)
        duvidas += duv
        if fato is not None:
            return fato, duvidas, leituras
    return None, duvidas, leituras


# ------------------------------------------------------------------
# Portão medido contra o gabarito (promoção nunca automática)
# ------------------------------------------------------------------

COBERTURA_MINIMA = 2 / 3   # dos casos positivos do gabarito
CASOS_MINIMOS = 5          # o gabarito inteiro, sem recorte


def avaliar(casos):
    """casos: [{loja, esperado, obtido}] (obtido None = NÃO DIZ).
    Oposta = emitiu valor errado (inclui emitir onde o esperado
    era recusa) — é o erro que a casa não tolera."""
    positivos = [c for c in casos if c["esperado"] is not None]
    acertos = sum(1 for c in positivos
                  if c["obtido"] == c["esperado"])
    recusas = sum(1 for c in casos if c["esperado"] is None
                  and c["obtido"] is None)
    opostas = sum(1 for c in casos if c["obtido"] is not None
                  and c["obtido"] != c["esperado"])
    return {
        "casos": len(casos),
        "positivos": len(positivos),
        "acertos": acertos,
        "recusas_corretas": recusas,
        "recusas_esperadas": len(casos) - len(positivos),
        "opostas": opostas,
        "nao_diz_em_positivo": len(positivos) - acertos
        - sum(1 for c in positivos if c["obtido"] is not None
              and c["obtido"] != c["esperado"]),
        "cobertura": round(acertos / len(positivos), 3)
        if positivos else None,
    }


def portao(metricas, fonte):
    """(passa, motivos). Passar no portão NÃO promove: só diz
    que a sombra mediu o bastante pra decisão subir pro
    Fabricio. Fonte que não seja OCR real dos dois motores
    (fixture, motor único, transcrição do olho) nunca passa."""
    motivos = []
    if fonte != "ocr_real_dois_motores":
        motivos.append(f"fonte '{fonte}' não é medição OCR real "
                       "dos dois motores — fixture não promove")
    if metricas["casos"] < CASOS_MINIMOS:
        motivos.append(f"casos {metricas['casos']} < {CASOS_MINIMOS}")
    if metricas["opostas"] != 0:
        motivos.append(f"opostas {metricas['opostas']} != 0")
    if metricas["recusas_corretas"] != metricas["recusas_esperadas"]:
        motivos.append("recusa esperada não foi respeitada")
    cob = metricas["cobertura"]
    if cob is None or cob < COBERTURA_MINIMA:
        motivos.append(f"cobertura {cob} < {round(COBERTURA_MINIMA, 3)}")
    return (not motivos), motivos
