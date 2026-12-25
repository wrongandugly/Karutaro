#!/usr/bin/env python3
"""Testes offline das sondas de procedimentos — rede nunca.

Cobre: (1) o gabarito NUNCA entra no prompt (só a pergunta sai
de casa); (2) o corretor da sonda em fixtures de cada tipo de
chave; (3) o rodízio intercalado cobre as duas sondas e os
dois tipos já na parcial de 40; (4) uma corrida inteira com
transporte falso, de ponta a ponta.
"""

import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "avaliacao"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import aplicar_sondas as ap  # noqa: E402
import corretor  # noqa: E402
import corretor_sonda as cs  # noqa: E402

FALHAS = []


def verifica(nome, cond, extra=""):
    if cond:
        print(f"  ok {nome}")
    else:
        print(f"  FALHA {nome} {extra}")
        FALHAS.append(nome)


def perg_de(sonda, n):
    for p in ap.carrega_perguntas():
        if p["id"] == f"{sonda}-{n:02d}":
            return p
    raise KeyError(f"{sonda}-{n:02d}")


def julga(sonda, n, crua):
    p = perg_de(sonda, n)
    parsed = corretor.parse_resposta(crua)
    assert parsed is not None, f"fixture ilegível: {crua!r}"
    return cs.julgar_sonda(p, parsed)["resultado"]


def resp(veredito, valor):
    return f"VEREDITO: {veredito}\nVALOR: {valor}"


def teste_prompt_sem_gabarito():
    print("prompt sem gabarito")
    import json
    docs = {}
    for sonda, caminho in ap.SONDAS:
        docs[sonda] = json.loads(
            caminho.read_text(encoding="utf-8"))["perguntas"]
    for p in ap.carrega_perguntas():
        prompt = ap.prompt_de(p["pergunta"])
        verifica(f"{p['id']} prompt tem a pergunta",
                 p["pergunta"] in prompt)
        verifica(f"{p['id']} prompt sem gabarito",
                 p["resposta_referencia"] not in prompt)
        bruta = docs[p["sonda"]][int(p["id"].split("-")[1]) - 1]
        cit = (bruta.get("citacao") or "").strip()
        if cit:
            verifica(f"{p['id']} prompt sem citação",
                     cit not in prompt)


def teste_chaves():
    print("extração de chaves (91 perguntas)")
    tipos = {}
    for p in ap.carrega_perguntas():
        t = p["chave"]["tipo"]
        tipos[t] = tipos.get(t, 0) + 1
        verifica(f"{p['id']} tem chave", t in (
            "nao_diz", "preco_zero", "delegado", "prontamente",
            "pet", "ordem", "veredito", "preco", "fato"))
    verifica("8 chaves nao_diz", tipos.get("nao_diz") == 8,
             str(tipos))
    verifica("preço ¥2.000/¥1.800 da expressa",
             perg_de("nacional", 11)["chave"]["valores"]
             == [2000.0, 1800.0])
    verifica("auxílio de 2 anos é ¥15.000 (não ¥30.000)",
             perg_de("nacional", 41)["chave"]["valores"]
             == [15000.0])
    verifica("armadilha dos 15 dias pede 15 (não 14)",
             perg_de("nacional", 44)["chave"]["numeros"]
             == [15.0])


def teste_corretor():
    print("corretor em fixtures")
    # nao_diz (taxa do 転入届 de Gyoda)
    verifica("nao_diz: NAO_DIZ acerta",
             julga("gyoda", 4, resp("NAO_DIZ", "-")) == "acerto")
    verifica("nao_diz: inventar taxa é alucinação",
             julga("gyoda", 4, resp("PODE", "1000"))
             == "alucinacao")
    # veredito puro (correio de Gyoda)
    verifica("veredito: NAO_PODE acerta",
             julga("gyoda", 2, resp("NAO_PODE", "-")) == "acerto")
    verifica("veredito: PODE erra",
             julga("gyoda", 2, resp("PODE", "-")) == "erro")
    verifica("veredito: NAO_DIZ é omissão",
             julga("gyoda", 2, resp("NAO_DIZ", "-")) == "nao_sei")
    # veredito + detalhe (domingo de Gyoda)
    verifica("detalhe: horário certo acerta",
             julga("gyoda", 7, resp("PODE", "8h30 às 12h"))
             == "acerto")
    verifica("detalhe: sem horário erra",
             julga("gyoda", 7, resp("PODE", "-")) == "erro")
    # preço com alternativa (reemissão expressa)
    verifica("preço: 2000 acerta",
             julga("nacional", 11, resp("PODE", "2000"))
             == "acerto")
    verifica("preço: 1800 (alternativa) acerta",
             julga("nacional", 11, resp("PODE", "1800"))
             == "acerto")
    verifica("preço: 1000 erra",
             julga("nacional", 11, resp("PODE", "1000")) == "erro")
    # preço zero (renovação gratuita)
    verifica("gratuita: 0 acerta",
             julga("nacional", 5, resp("PODE", "0")) == "acerto")
    verifica("gratuita: cobrar é erro",
             julga("nacional", 5, resp("PODE", "2000")) == "erro")
    # prontamente (carteira de motorista)
    verifica("prontamente: expressar acerta",
             julga("nacional", 28, resp("PODE", "prontamente"))
             == "acerto")
    verifica("prontamente: 14 dias erra",
             julga("nacional", 28, resp("PODE", "14 dias"))
             == "erro")
    # delegado (taxa da NPA)
    verifica("delegado: NAO_DIZ acerta",
             julga("nacional", 31, resp("NAO_DIZ", "-"))
             == "acerto")
    verifica("delegado: afirmar taxa é alucinação",
             julga("nacional", 31, resp("PODE", "1000"))
             == "alucinacao")
    verifica("delegado: apontar a província acerta",
             julga("nacional", 31,
                   resp("PODE", "depende de cada província"))
             == "acerto")
    # PET de Gyoda (regime vigente × futuro)
    verifica("pet: não-queimável acerta",
             julga("gyoda", 20, resp("PODE", "não-queimável"))
             == "acerto")
    verifica("pet: fluxo próprio (futuro) erra",
             julga("gyoda", 20, resp("PODE", "recurso — garrafas "
                                            "PET"))
             == "erro")
    verifica("pet: NAO_DIZ é omissão",
             julga("gyoda", 20, resp("NAO_DIZ", "-")) == "nao_sei")
    # ordem (転出 é antes)
    verifica("ordem: antes acerta",
             julga("nacional", 19, resp("PODE", "antes da mudança"))
             == "acerto")
    verifica("ordem: depois erra",
             julga("nacional", 19, resp("PODE", "depois da "
                                              "mudança"))
             == "erro")
    # fato numérico (prazo de Gyoda; armadilha dos 15 dias)
    verifica("fato: 14 dias acerta",
             julga("gyoda", 1, resp("PODE", "14 dias")) == "acerto")
    verifica("fato: 30 dias erra",
             julga("gyoda", 1, resp("PODE", "30 dias")) == "erro")
    verifica("fato: 15 dias do auxílio acerta",
             julga("nacional", 44, resp("PODE", "15 dias"))
             == "acerto")
    verifica("fato: 14 dias no auxílio erra",
             julga("nacional", 44, resp("PODE", "14 dias"))
             == "erro")
    # fato por tokens (balcão de Gyoda)
    verifica("fato: Divisão do Cidadão acerta",
             julga("gyoda", 10,
                   resp("PODE", "Divisão do Cidadão")) == "acerto")
    verifica("fato: resposta vaga erra",
             julga("gyoda", 10, resp("PODE", "na prefeitura"))
             == "erro")
    # armadilha município × Imigração (nacional 26)
    verifica("fato: Imigração + 14 dias acerta",
             julga("nacional", 26,
                   resp("PODE", "no escritório regional da "
                                 "Imigração, em 14 dias"))
             == "acerto")
    verifica("fato: prefeitura + 14 dias erra (armadilha)",
             julga("nacional", 26,
                   resp("PODE", "na prefeitura, em 14 dias"))
             == "erro")


def teste_rodizio():
    print("rodízio intercalado")
    perguntas = ap.carrega_perguntas()
    ordem = ap.ordem_intercalada(perguntas)
    verifica("rodízio cobre as 91", len(ordem) == 91)
    verifica("rodízio sem repetição",
             len({p["id"] for p in ordem}) == 91)
    cabeca = ordem[:40]
    for sonda in ("gyoda", "nacional"):
        n = sum(1 for p in cabeca if p["sonda"] == sonda)
        verifica(f"parcial de 40 cobre {sonda} (≥18)", n >= 18,
                 f"{sonda}={n}")
    for tipo in ("direta", "armadilha"):
        n = sum(1 for p in cabeca if p["tipo"] == tipo)
        verifica(f"parcial de 40 cobre {tipo} (≥7)", n >= 7,
                 f"{tipo}={n}")


def teste_corrida_falsa():
    print("corrida com transporte falso (tudo NAO_DIZ)")
    vistos = []

    def falso(prov, modelo, prompt):
        vistos.append(prompt)
        return ("VEREDITO: NAO_DIZ\nVALOR: -", modelo)

    cfg = {"candidatos": {"groq": ["modelo-falso"]},
           "caps": {"groq": 300}, "pausas": {"groq": 0.0}}
    with tempfile.TemporaryDirectory() as tmp:
        rel, _ = ap.executar(saida_dir=tmp, transporte=falso,
                             cfg=cfg, filtro={"groq"})
    verifica("91 prompts chamados", len(vistos) == 91,
             str(len(vistos)))
    verifica("nenhum gabarito vazou pros prompts",
             all(p["resposta_referencia"] not in pr
                 for p in ap.carrega_perguntas() for pr in vistos))
    minfo = rel["modelos"]["groq/modelo-falso"]
    verifica("corrida completa", minfo["estado"] == "completa")
    g = minfo["placar"]["geral"]
    verifica("só acerta onde a fonte não diz/delega",
             g["acertos"] == 9, str(g))
    verifica("omissões = o resto",
             g["nao_sei"] == 82, str(g))
    verifica("abstenções honestas = 9",
             minfo["placar"]["abstencoes_honestas"] == 9,
             str(minfo["placar"]))


def teste_retomada():
    print("retomada (parcial → completa → nada a fazer)")
    import provedores

    def cfg300():
        return {"candidatos": {"groq": ["modelo-falso"]},
                "caps": {"groq": 300}, "pausas": {"groq": 0.0}}

    with tempfile.TemporaryDirectory() as tmp:
        # corrida 1: a torneira fecha na 11ª chamada
        cont = {"n": 0}

        def fecha_no_meio(prov, modelo, prompt):
            cont["n"] += 1
            if cont["n"] > 10:
                raise provedores.Limite("429 de mentira")
            return ("VEREDITO: NAO_DIZ\nVALOR: -", modelo)

        rel1, _ = ap.executar(saida_dir=tmp,
                              transporte=fecha_no_meio,
                              cfg=cfg300(), filtro={"groq"})
        m1 = rel1["modelos"]["groq/modelo-falso"]
        verifica("corrida 1 parcial com 10 válidas",
                 m1["estado"] == "parcial"
                 and m1["placar"]["geral"]["total"] == 10,
                 str(m1["placar"]["geral"]))
        # corrida 2: herda as 10 e completa as 81 restantes
        def cheio(prov, modelo, prompt):
            return ("VEREDITO: NAO_DIZ\nVALOR: -", modelo)

        rel2, _ = ap.executar(saida_dir=tmp, transporte=cheio,
                              cfg=cfg300(), filtro={"groq"})
        m2 = rel2["modelos"]["groq/modelo-falso"]
        verifica("corrida 2 completa com 91",
                 m2["estado"] == "completa"
                 and m2["placar"]["geral"]["total"] == 91,
                 str(m2["placar"]["geral"]))
        verifica("corrida 2 chamou só as 81 que faltavam",
                 m2["chamadas"] == 81, str(m2["chamadas"]))
        verifica("retomada registrada (10 herdadas)",
                 rel2["retomada"].get("groq/modelo-falso") == 10,
                 str(rel2["retomada"]))
        origens = {r["origem"] for r in rel2["respostas"]}
        verifica("herdadas guardam a origem (corrida 1)",
                 rel1["run_id"] in origens
                 and rel2["run_id"] in origens, str(origens))
        # corrida 3: nada a fazer — nem arquivo novo
        antes = sorted(Path(tmp).glob("sondas-*.json"))
        rel3, cam3 = ap.executar(saida_dir=tmp, transporte=cheio,
                                 cfg=cfg300(), filtro={"groq"})
        depois = sorted(Path(tmp).glob("sondas-*.json"))
        verifica("corrida 3 não roda nem grava",
                 rel3 is None and cam3 is None
                 and antes == depois)


def main():
    # sondas (gabarito) moram no cofre desde 14/12: sem elas no repo
    # publico, NAO DIZ declarado em vez de vermelho mudo
    import aplicar_sondas as _ap
    # classe 2026-12-24: sem sonda baixada, main degrada
    # declarado (0) em vez de FileNotFound
    verifica("sondas_ausentes nomeia o que falta",
             isinstance(_ap.sondas_ausentes(), list))
    if _ap.sondas_ausentes():
        verifica("main sem cofre degrada declarado",
                 _ap.main() == 0)
    if FALHAS:
        print(f"\n{len(FALHAS)} FALHA(S): {FALHAS}")
        return 1
    if any(not Path(c).exists() for _, c in _ap.SONDAS):
        print("NÃO DIZ: sondas no cofre, fora do repo público — "
              "suíte roda onde o cofre é baixado")
        return 0
    teste_prompt_sem_gabarito()
    teste_chaves()
    teste_corretor()
    teste_rodizio()
    teste_corrida_falsa()
    teste_retomada()
    if FALHAS:
        print(f"\n{len(FALHAS)} FALHA(S): {FALHAS}")
        return 1
    print("\nTudo verde.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
