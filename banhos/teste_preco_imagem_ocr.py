#!/usr/bin/env python3
"""Suíte offline do OCR com voto duplo em SOMBRA
(banhos/preco_imagem_ocr.py) — zero rede, zero motor real:
as transcrições são fixtures do gabarito
(banhos/gabarito_preco_imagem.json, as duas transcrições
gravadas de cada caso real) e variantes com ruído típico de
OCR (espaços entre kanji, largura cheia, dígito divergente).

Prova a LÓGICA (normalização tipográfica, extrator
determinístico, voto, recusas, portão). NÃO prova os motores:
a medição OCR real contra as imagens do gabarito roda no
Actions (banhos/medir_preco_imagem_ocr.py), onde RapidOCR e
Tesseract existem — e só ela pode passar no portão.

Rodar: python3 -m banhos.teste_preco_imagem_ocr
"""

import json
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent))

from banhos import cafes, leitor, preco_imagem, \
    preco_imagem_ocr as ocr  # noqa: E402

_FALHAS = []


def _check(nome, cond, detalhe=""):
    if cond:
        print(f"  ok  {nome}")
    else:
        print(f"  FALHOU  {nome} {detalhe}")
        _FALHAS.append(nome)


def _linhas_gabarito(caso, indice):
    bruto = caso["transcricoes_brutas"][indice]
    parsed = preco_imagem.parse_resposta_olho(bruto)
    return parsed[0] if parsed else []


def _gabarito():
    return json.loads((BASE / "gabarito_preco_imagem.json")
                      .read_text(encoding="utf-8"))["casos"]


def teste_normalizacao():
    _check("normalização: largura cheia e espaços de OCR",
           ocr.normalizar_linhas(
               ["3 時 間 パ ッ ク ６５０ 円 1, 100円"])
           == ["3時間パック650円1,100円"],
           str(ocr.normalizar_linhas(
               ["3 時 間 パ ッ ク ６５０ 円 1, 100円"])))
    _check("normalização: ＋税 vira +税 (a guarda enxerga)",
           ocr.normalizar_linhas(["991円＋税"]) == ["991円+税"])
    _check("normalização: letra parecida com dígito NÃO corrige",
           ocr.normalizar_linhas(["3時間パック 65O円"])
           == ["3時間パック65O円"])


def teste_voto_com_gabarito():
    # As duas transcrições gravadas de cada caso real entram
    # como os dois "motores": o voto tem de reproduzir o
    # esperado do gabarito (650/590/590 e as duas recusas).
    resultados = []
    for caso in _gabarito():
        linhas_a = _linhas_gabarito(caso, 0)
        linhas_b = _linhas_gabarito(
            caso, min(1, len(caso["transcricoes_brutas"]) - 1))
        fato, _duv, votos = ocr.votar(
            [("rapidocr", linhas_a), ("tesseract", linhas_b)],
            cafes._extrai_preco_pacote,
            caso.get("imagem") or caso["pagina"])
        obtido = fato["valor"] if fato else None
        resultados.append({"loja": caso["loja"],
                           "esperado": caso["esperado"],
                           "obtido": obtido})
        _check(f"gabarito {caso['loja']}: voto = esperado "
               f"({caso['esperado']})",
               obtido == caso["esperado"],
               f"obtido={obtido} votos={votos}")
    metricas = ocr.avaliar(resultados)
    _check("gabarito: oposta zero nas fixtures",
           metricas["opostas"] == 0, str(metricas))
    _check("gabarito: cobertura total nas fixtures",
           metricas["cobertura"] == 1.0, str(metricas))
    passa, motivos = ocr.portao(metricas, fonte="fixtures_gabarito")
    _check("portão: fixture NÃO promove, mesmo perfeita",
           not passa and any("fixture" in m for m in motivos),
           str(motivos))
    passa, motivos = ocr.portao(metricas,
                                fonte="ocr_real_dois_motores")
    _check("portão: mesma métrica com OCR real passaria "
           "(a decisão continua do Fabricio)",
           passa, str(motivos))


def teste_divergencias_e_recusas():
    url = "https://loja.ex.jp/images/tabela.png"
    boa = ["料金表 (税込)", "3時間パック 650円 1,100円"]
    # Dígito divergente entre motores = NÃO DIZ.
    fato, duv, votos = ocr.votar(
        [("rapidocr", boa),
         ("tesseract", ["3時間パック 680円 1,100円"])],
        cafes._extrai_preco_pacote, url)
    _check("dígito divergente = NÃO DIZ + dúvida",
           fato is None and votos == {"rapidocr": 650,
                                      "tesseract": 680}
           and any("divergem" in d["motivo"] for d in duv),
           f"{fato} {votos}")
    # Motor indisponível: leitura única nunca entra.
    fato, duv, _v = ocr.votar(
        [("rapidocr", boa), ("tesseract", None)],
        cafes._extrai_preco_pacote, url)
    _check("segundo motor indisponível = NÃO DIZ",
           fato is None
           and any("indisponível" in d["motivo"] for d in duv))
    # +税 em UM motor só já recusa (conservador).
    fato, duv, _v = ocr.votar(
        [("rapidocr", boa),
         ("tesseract", ["3時間パック 650円+税"])],
        cafes._extrai_preco_pacote, url)
    _check("+税 num motor = recusa, sem fato",
           fato is None
           and any("sem imposto" in d["motivo"] for d in duv))
    # Ruído tipográfico de OCR nos dois motores: voto fecha.
    fato, _duv, votos = ocr.votar(
        [("rapidocr", ["3 時 間 パ ッ ク ６５０ 円 １，１００ 円"]),
         ("tesseract", boa)],
        cafes._extrai_preco_pacote, url)
    _check("ruído tipográfico não quebra o voto (650)",
           fato is not None and fato["valor"] == 650
           and fato["confirmado"] is True, str(votos))
    # Letra no lugar do dígito num motor: não casa, diverge.
    fato, _duv, _v = ocr.votar(
        [("rapidocr", boa),
         ("tesseract", ["3時間パック 65O円 1,100円"])],
        cafes._extrai_preco_pacote, url)
    _check("65O (letra O) não vira 650 por palpite",
           fato is None)
    # Extrator de onsen também vota (mesma injeção do olho).
    fato, _duv, _v = ocr.votar(
        [("rapidocr", ["料金 大人 800円"]),
         ("tesseract", ["料 金 大 人 800 円"])],
        leitor._extrai_preco, url)
    _check("voto com extrator de onsen (800)",
           fato is not None and fato["valor"] == 800,
           str(fato))


def teste_motores_ausentes_declarados():
    # Ambiente sem motor: exceção declarada, nunca fato.
    disp = ocr.disponibilidade()
    _check("disponibilidade é retrato booleano dos dois motores",
           set(disp) == {"rapidocr", "tesseract"}
           and all(isinstance(v, bool) for v in disp.values()),
           str(disp))
    if not disp["tesseract"]:
        try:
            ocr.ler_tesseract(b"nao-e-imagem")
            _check("tesseract ausente levanta MotorIndisponivel",
                   False)
        except ocr.MotorIndisponivel:
            _check("tesseract ausente levanta MotorIndisponivel",
                   True)
    if not disp["rapidocr"]:
        try:
            ocr.ler_rapidocr(b"nao-e-imagem")
            _check("rapidocr ausente levanta MotorIndisponivel",
                   False)
        except ocr.MotorIndisponivel:
            _check("rapidocr ausente levanta MotorIndisponivel",
                   True)


def teste_portao_honesto():
    ruim = ocr.avaliar([
        {"loja": "a", "esperado": 650, "obtido": 680},
        {"loja": "b", "esperado": None, "obtido": 590},
        {"loja": "c", "esperado": 590, "obtido": None},
        {"loja": "d", "esperado": 590, "obtido": 590},
        {"loja": "e", "esperado": None, "obtido": None}])
    _check("avaliar: oposta conta emissão errada e emissão "
           "onde era recusa", ruim["opostas"] == 2, str(ruim))
    passa, motivos = ocr.portao(ruim, fonte="ocr_real_dois_motores")
    _check("portão: oposta > 0 nunca passa",
           not passa and any("opostas" in m for m in motivos),
           str(motivos))


def teste_leitura_sombra_inteira():
    # ler_preco_imagem_ocr com motores injetados e download
    # injetado: o caminho inteiro, sem rede e sem motor real.
    html = ('<figure class="price-img">'
            '<img src="tabela.png"></figure>')
    base = "https://loja.ex.jp/"
    import struct
    png = (b"\x89PNG\r\n\x1a\n" + struct.pack(">I", 13) + b"IHDR"
           + struct.pack(">II", 1000, 1600)
           + b"\x08\x06\x00\x00\x00")
    motores = (("rapidocr",
                lambda raw, mime: ["3時間パック 650円 1,100円"]),
               ("tesseract",
                lambda raw, mime: ["3 時 間 パ ッ ク 650 円"]))
    fato, _duv, leituras = ocr.ler_preco_imagem_ocr(
        [(base, html)], cafes._extrai_preco_pacote,
        motores=motores,
        baixar_fn=lambda u: (png, "image/png"))
    _check("leitura sombra inteira: fato votado 650",
           fato is not None and fato["valor"] == 650
           and fato["leitura"] == "imagem_ocr_voto_duplo"
           and leituras == 1, str(fato))


def main():
    teste_normalizacao()
    teste_voto_com_gabarito()
    teste_divergencias_e_recusas()
    teste_motores_ausentes_declarados()
    teste_portao_honesto()
    teste_leitura_sombra_inteira()
    if _FALHAS:
        print(f"\n{len(_FALHAS)} FALHA(S): {_FALHAS}")
        return 1
    print("\nTODOS OS TESTES DO OCR VOTO DUPLO (SOMBRA) PASSARAM")
    return 0


if __name__ == "__main__":
    sys.exit(main())
