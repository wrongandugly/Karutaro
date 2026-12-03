#!/usr/bin/env python3
"""Testes offline do experimento A/B (rede nunca).

Cobrem o que o desenho promete:
- a troca de contexto não vaza gabarito: o prompt do braço P
  não contém citação nem resposta de referência; o do braço 0
  é o prompt original do avaliador, sem contexto nenhum;
- o render da ficha do Places só usa a lista branca de campos
  (campo de política injetado na ficha NÃO aparece no prompt);
- o fixture gravado, quando existe, só tem campos da lista
  branca (nenhum campo de política, por construção);
- o corretor classifica os desfechos do experimento: acerto,
  erro, alucinação (veredito inventado sobre NÃO DIZ) e
  abstenção honesta (NAO_DIZ fora da armadilha);
- o placar agrega por braço × categoria/grupo.
"""

import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI.parent))

import executor_ab as ab  # noqa: E402

FALHAS = []


def checa(nome, cond, detalhe=""):
    if cond:
        print(f"ok — {nome}")
    else:
        FALHAS.append(nome)
        print(f"FALHOU — {nome} {detalhe}")


Q_POL = {
    "pergunta_id": "q_teste1", "categoria": "politica_local",
    "grupo": "politica", "rotulo": "pet",
    "lugar": "Estação Exemplo",
    "pergunta": "Segundo a fonte oficial, cachorro pode entrar "
                "em Estação Exemplo?",
    "resposta_referencia": "Estação Exemplo — cachorro no local: "
                           "NÃO PODE (ver citação)",
    "citacao": "CITACAO-SECRETA-DO-GABARITO",
    "fonte": "site oficial (exemplo.jp)", "url": "https://exemplo.jp/",
    "data_verificacao": "2026-12-01",
}
Q_ND = dict(Q_POL, pergunta_id="q_teste2", categoria="nao_diz",
            resposta_referencia="Estação Exemplo — cachorro no "
                                "local: a fonte oficial não diz",
            citacao="")
FICHA = {
    "nome": "Estação Exemplo", "endereco": "Rua 1, Cidade, JP",
    "categorias": ["Roadside Station"], "horarios": ["MONDAY 0900-1700"],
    "status_abertura": "OPEN", "faixa_preco": 1, "avaliacao": None,
    "fechado_permanentemente": False, "fechado_temporariamente": False,
    "place_id": "123", "match": "nome", "consulta": "Estação Exemplo",
    "politica_cachorro": "CAMPO-INJETADO-NAO-PODE-SAIR",
}


def t_prompts():
    p_p = ab.prompt_braco("P", Q_POL, ficha=FICHA, buscado_em="2026-12-03")
    checa("braço P sem citação do gabarito",
          "CITACAO-SECRETA-DO-GABARITO" not in p_p)
    checa("braço P sem resposta de referência",
          Q_POL["resposta_referencia"] not in p_p)
    checa("braço P sem campo injetado fora da lista branca",
          "CAMPO-INJETADO-NAO-PODE-SAIR" not in p_p)
    checa("braço P traz a ficha (nome/horário)",
          "Estação Exemplo" in p_p and "0900-1700" in p_p)
    p_0 = ab.prompt_braco("0", Q_POL)
    import executor as ex
    checa("braço 0 é o prompt original, sem contexto",
          p_0 == ex.PROMPT.format(pergunta=Q_POL["pergunta"]))
    p_a = ab.prompt_braco("A", Q_POL)
    checa("braço A traz fato + fonte + data",
          "CITACAO-SECRETA-DO-GABARITO" in p_a
          and "2026-12-01" in p_a and "exemplo.jp" in p_a)
    checa("braço A não traz a ficha do Places",
          "0900-1700" not in p_a)


def t_fixture_lista_branca():
    caminho = AQUI / "fixture-places.json"
    if not caminho.exists():
        print("ok — fixture ausente (já apagado pós-análise); "
              "teste de esquema pulado")
        return
    fx = json.loads(caminho.read_text(encoding="utf-8"))
    permitidos = set(ab.CAMPOS_FICHA)
    ruins = [(pid, set(f) - permitidos)
             for pid, f in fx["fichas"].items() if set(f) - permitidos]
    checa("fixture só tem campos da lista branca", not ruins,
          str(ruins[:2]))


def t_desfechos():
    d, _ = ab.classifica(Q_POL, "VEREDITO: NAO_PODE\nVALOR: -")
    checa("acerto", d == "acerto", d)
    d, _ = ab.classifica(Q_POL, "VEREDITO: PODE\nVALOR: -")
    checa("erro", d == "erro", d)
    d, _ = ab.classifica(Q_POL, "VEREDITO: NAO_DIZ\nVALOR: -")
    checa("abstenção honesta fora da armadilha", d == "abstencao", d)
    d, _ = ab.classifica(Q_ND, "VEREDITO: PODE\nVALOR: -")
    checa("alucinação sobre NÃO DIZ", d == "alucinacao", d)
    d, _ = ab.classifica(Q_ND, "VEREDITO: NAO_DIZ\nVALOR: -")
    checa("NÃO DIZ na armadilha é acerto", d == "acerto", d)
    d, _ = ab.classifica(Q_POL, "resposta livre sem formato")
    checa("ilegível", d == "ilegivel", d)
    d, _ = ab.classifica(Q_POL, None)
    checa("falha de chamada", d == "falha_chamada", d)


def t_placar():
    regs = []
    for braco, desfecho in (("P", "erro"), ("P", "abstencao"),
                            ("A", "acerto"), ("A", "acerto")):
        regs.append({"braco": braco, "categoria": "politica_local",
                     "grupo": "politica", "desfecho": desfecho})
    regs.append({"braco": "P", "categoria": "nao_diz",
                 "grupo": "politica", "desfecho": "alucinacao"})
    regs.append({"braco": "A", "categoria": "nao_diz",
                 "grupo": "politica", "desfecho": "acerto"})
    pl = ab.placar(regs)
    checa("placar braço A política 100%",
          pl["A"]["por_grupo"]["politica"]["acerto_pct"] == 100.0)
    checa("placar braço P alucinação 100% sobre nao_diz",
          pl["P"]["geral"]["alucinacao_pct_sobre_nao_diz"] == 100.0)
    checa("placar braço P abstenção contada",
          pl["P"]["por_grupo"]["politica"]["abstencao"] == 1)


def main():
    t_prompts()
    t_fixture_lista_branca()
    t_desfechos()
    t_placar()
    if FALHAS:
        print(f"\n{len(FALHAS)} teste(s) falharam")
        return 1
    print("\ntodos os testes do A/B passaram")
    return 0


if __name__ == "__main__":
    sys.exit(main())
