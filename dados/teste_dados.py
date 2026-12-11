#!/usr/bin/env python3
"""Testes offline do braço de dados (empacotador/gerador/validador).
Rede nunca; olho nunca. Banco sintético mínimo que replica os
formatos REAIS do repo (facts.json, ondas do diretório, preços
oficiais), incluindo os casos de honestidade: veredito sem citação
é excluído e contado; NÃO DIZ entra sem citação mas com
procedência; categoria que o banco não enche gera falta declarada.
Rodar: python3 -m dados.teste_dados (da raiz do repo).
"""

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dados import empacotador, gerador, validador  # noqa: E402
from dados.nomes import nome_lixo  # noqa: E402

FALHAS = []


def ok(cond, nome):
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FALHAS.append(nome)


def banco_sintetico(raiz):
    (raiz / "diretorio").mkdir(parents=True)
    facts = [{
        "name": "温泉テストの湯", "url": "https://example.jp/onsen/",
        "read_at": "2026-12-01T10:00:00+09:00", "layer": "oficial",
        "answers": [
            {"criterion": "tattoo", "verdict": "sim",
             "quote": "タトゥーのある方も入浴できます"},
            {"criterion": "crianca", "verdict": "nao_diz",
             "quote": ""},
            {"criterion": "dog", "verdict": "sim", "quote": ""},
            {"criterion": "onsen", "verdict": "nao",
             "quote": "温泉ではありません"},
        ],
    }]
    # lugar cujo "nome" é o título da página de erro (caso real
    # de 2026-12-02: "403 Forbidden" da gltjp.com) — quarentena
    facts.append({
        "name": "403 Forbidden",
        "url": "https://www.gltjp.com/ja/directory/item/16522/",
        "read_at": "2026-12-01T10:00:00+09:00", "layer": "oficial",
        "answers": [
            {"criterion": "dog", "verdict": "nao_diz", "quote": ""},
            {"criterion": "tattoo", "verdict": "nao_diz",
             "quote": ""},
        ],
    })
    (raiz / "facts.json").write_text(
        json.dumps(facts, ensure_ascii=False), encoding="utf-8")
    onda = {"gerado_em": "2026-12-01", "stations": [{
        "name": "てすと", "muni": "テスト市",
        "source": "https://example.jp/eki/",
        "lido_em": "2026-12-01", "formato": "roteiro-4c",
        "pet": {"verdict": "sim", "quote": "ドッグランがあります"},
        "shachuhaku": "nao_diz",
        "fechamento": {"verdict": "nao", "quote": "閉館しました"},
        "banho": {"tem": True, "tipo": "onsen", "preco": None},
        "especialidade": None, "cenario": None, "hours": None,
        "quotes": {"banho": "温泉があります", "car_sleep": ""},
    },
    # B1: nao + citação de horário/ano-todo-aberto = NÃO fechou
    {
        "name": "あいてる駅", "muni": "テスト市",
        "source": "https://example.jp/eki2/",
        "lido_em": "2026-12-01", "formato": "roteiro-4c",
        "pet": None, "shachuhaku": None,
        "fechamento": {"verdict": "nao",
                       "quote": "営業時間 9:00～17:00 年中無休"},
        "banho": {"tem": None, "tipo": None, "preco": None},
        "especialidade": None, "cenario": None, "hours": None,
        "quotes": {},
    },
    # B1: sim + citação de encerramento = FECHOU
    {
        "name": "しめた駅", "muni": "テスト市",
        "source": "https://example.jp/eki3/",
        "lido_em": "2026-12-01", "formato": "roteiro-4c",
        "pet": None, "shachuhaku": None,
        "fechamento": {"verdict": "sim",
                       "quote": "2025年3月をもって閉駅しました"},
        "banho": {"tem": None, "tipo": None, "preco": None},
        "especialidade": None, "cenario": None, "hours": None,
        "quotes": {},
    }]}
    (raiz / "diretorio" / "wave-teste.json").write_text(
        json.dumps(onda, ensure_ascii=False), encoding="utf-8")
    # estação com domínio no lugar do nome — quarentena inteira
    onda_lixo = {"gerado_em": "2026-12-01", "stations": [{
        "name": "tabelog.com", "muni": "テスト市",
        "source": "https://tabelog.com/example/",
        "lido_em": "2026-12-01", "formato": "roteiro-4c",
        "pet": {"verdict": "nao_diz", "quote": ""},
        "shachuhaku": "nao_diz",
        "fechamento": {"verdict": "nao_diz", "quote": ""},
        "banho": {"tem": None, "tipo": None, "preco": None},
        "especialidade": None, "cenario": None, "hours": None,
        "quotes": {},
    }]}
    (raiz / "diretorio" / "wave-lixo.json").write_text(
        json.dumps(onda_lixo, ensure_ascii=False), encoding="utf-8")
    varejo = [{
        "mes": "2026年10月", "area": "テスト市",
        "coletado_em": "2026-11-30 10:00 JST",
        "fonte": "総務省統計局 小売物価統計調査 via e-Stat API",
        "credito": "このサービスは、政府統計総合窓口(e-Stat)のAPI機能を使用しています",
        "tabela": "0000000000",
        "precos": [{"item": "ガソリン", "preco_yen": 170.0,
                    "unidade": "1L"},
                   {"item": "たまご", "preco_yen": None,
                    "unidade": "1パック"}],
        "cidades": {"別市": {"ガソリン": 180.0}},
    }]
    (raiz / "precos-varejo.json").write_text(
        json.dumps(varejo, ensure_ascii=False), encoding="utf-8")
    vida = [{
        "coletado_em": "2026-11-29 10:00 JST",
        "arroz": {"preco_5kg": 3000, "semana": "2026-11-16/2026-11-22",
                  "fonte": "農林水産省 KSP-POS"},
        "combustivel_saitama": {"gasolina_l": 165.0,
                                "levantamento": "2026-11-24",
                                "fonte": "資源エネルギー庁"},
    }]
    (raiz / "indice-vida.json").write_text(
        json.dumps(vida, ensure_ascii=False), encoding="utf-8")


def main():
    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path(tmp)
        banco_sintetico(raiz)
        linhas, stats, quar = empacotador.montar(raiz)
        cats = {}
        for l in linhas:
            cats.setdefault(l["categoria"], []).append(l)
        ok(any("tatuagem" in l["fato"] and l["citacao"]
               for l in cats.get("politica_local", [])),
           "política com citação entra (tatuagem sim)")
        ok(any("cachorro (pet)" in l["fato"]
               for l in cats.get("politica_local", [])),
           "pet da onda entra como política")
        ok(len(cats.get("nao_diz", [])) == 2,
           "NÃO DIZ entra sem citação (crianças + pernoite)")
        ok(stats["excluidos_sem_citacao"] == 1,
           "veredito sem citação é excluído e contado (dog sim)")
        ok(len(cats.get("preco_datado", [])) == 4,
           "preços datados: varejo área + cidade + arroz + gasolina")
        ok(all(l["citacao"] for l in cats["preco_datado"]
               if "e-Stat" in l["fonte"]),
           "preço e-Stat carrega a linha de crédito oficial")
        ok(any("outubro de 2026" in l["fato"]
               for l in cats["preco_datado"]),
           "período do preço vira mês por extenso no fato")
        ok(all("たまご" not in l["fato"] and "None" not in l["fato"]
               for l in linhas),
           "B42b: preço de área None é pulado, sem crash e sem "
           "linha ¥None")
        # B1: o mapeamento de fechamento das ondas NÃO é invertido
        fatos_fech = {l["fato"] for l in linhas
                      if "fechamento definitivo" in l["fato"]}
        ok("あいてる駅 — fechamento definitivo: "
           "NÃO FECHOU (segue aberto)" in fatos_fech
           and "あいてる駅 — fechamento definitivo: FECHOU"
           not in fatos_fech,
           "B1: onda nao + citação de horário lê NÃO FECHOU "
           "(segue aberto), nunca FECHOU")
        ok("しめた駅 — fechamento definitivo: FECHOU"
           in fatos_fech,
           "B1: onda sim lê FECHOU")
        ok(all("403 Forbidden" not in l["fato"]
               and "tabelog.com" not in l["fato"] for l in linhas),
           "nome-lixo não entra no dataset (erro HTTP e domínio)")
        ok(stats["quarentenados_nome_lixo"] == 5,
           "quarentena contada: 2 do facts + 3 da onda-lixo")
        ok({q["nome"] for q in quar}
           == {"403 Forbidden", "tabelog.com"},
           "quarentena lista os nomes com motivo e arquivo")
        ok(nome_lixo("403 Forbidden") == "erro_http"
           and nome_lixo("404 Not Found") == "erro_http"
           and nome_lixo("Access Denied") == "erro_http"
           and nome_lixo("503") == "erro_http"
           and nome_lixo("Wix.com") == "dominio_no_nome"
           and nome_lixo("nao_diz") == "token_interno"
           and nome_lixo("南") == "fragmento_curto"
           and nome_lixo("") == "vazio",
           "nome_lixo reconhece a família do lixo")
        ok(nome_lixo("温泉テストの湯") is None
           and nome_lixo("Joubon no sato") is None
           and nome_lixo("MICHINOEKI KAMINOKUNI MONJU") is None
           and nome_lixo("Warner Bros. Entertainment Inc.") is None
           and nome_lixo("R290とちお") is None,
           "nome_lixo poupa nome de verdade (até marca/franquia)")
        ok(nome_lixo("tabelog.com (página de verificação de "
                     "segurança)") is not None,
           "nome_lixo pega domínio com sufixo (página de bot-check)")
        ok(empacotador._fonte_barrada(
               {"url": "https://onsen.nifty.com/x/"})
           and empacotador._fonte_barrada(
               {"url": "http://www.tif.ne.jp/y"})
           and not empacotador._fonte_barrada(
               {"url": "https://exemplo.jp/nifty.com"})
           and not empacotador._fonte_barrada({"url": ""}),
           "fonte barrada: nifty/tif fora, menção em caminho não")
        mets = empacotador.metricas_de(linhas, stats, quar)
        ok(mets["quarentena_nomes_lixo"]["linhas_excluidas"] == 5
           and len(mets["quarentena_nomes_lixo"]["nomes"]) == 2,
           "métricas publicam a quarentena (contagem + nomes)")
        ok(mets["total_fatos"] == len(linhas)
           and mets["nao_diz"]["total"] == 2,
           "métricas batem com as linhas")
        ok(validador.validar_dataset(linhas) == [],
           "validador aceita o dataset sintético")

        perguntas, resumo = gerador.gerar(linhas)
        ok(resumo["por_categoria"]["politica_local"]["falta"] > 0,
           "categoria que o banco não enche declara a falta")
        ok(any(q["categoria"] == "nao_diz"
               and "não diz" in q["resposta_referencia"]
               for q in perguntas),
           "pergunta NÃO DIZ tem a não-resposta como referência")
        ok(all(q["citacao"] for q in perguntas
               if q["categoria"] == "politica_local"),
           "pergunta de política sempre com citação")
        ok(validador.validar_benchmark(perguntas) == [],
           "validador aceita o benchmark sintético")
        amostra = gerador.amostra_de(perguntas)
        ok(0 < len(amostra) <= 50, "amostra respeita o teto de 50")

        # B42a: url vazia só passa em preco_datado
        q_base = {"pergunta": "Segundo a fonte oficial, qual é "
                              "a regra sobre tatuagem em Lugar?",
                  "resposta_referencia":
                      "Lugar — tatuagem: PODE (ver citação)",
                  "citacao": "タトゥー可", "fonte": "site oficial",
                  "url": "", "data_verificacao": "2026-12-01",
                  "categoria": "politica_local",
                  "dificuldade": "media"}
        ok(validador.validar_benchmark([q_base]) != [],
           "B42a: validador barra pergunta politica_local sem url")
        ok(validador.validar_benchmark(
            [dict(q_base, url="https://example.jp/")]) == [],
           "B42a: pergunta politica_local com url passa")
        q_sem_campo = dict(q_base, url="https://example.jp/")
        del q_sem_campo["url"]
        ok(validador.validar_benchmark([q_sem_campo]) != [],
           "B42a: validador barra pergunta sem o campo url")
        q_preco = {"pergunta": "Quanto custava arroz em Lugar "
                               "em outubro de 2026, segundo a "
                               "fonte oficial registrada?",
                   "resposta_referencia":
                       "Lugar — preço de arroz em outubro de "
                       "2026: ¥3.000",
                   "citacao": "", "fonte": "e-Stat (fonte nomeada)",
                   "url": "", "data_verificacao": "2026-12-01",
                   "categoria": "preco_datado",
                   "dificuldade": "media"}
        ok(validador.validar_benchmark([q_preco]) == [],
           "B42a: preco_datado com url vazia passa (fonte "
           "nomeada + data são a procedência, por desenho)")

        ruim = [dict(perguntas[0], citacao="", fonte="")]
        ok(validador.validar_benchmark(ruim) != [],
           "validador barra pergunta sem citação e sem procedência")
        ruim2 = [dict(linhas[0])]
        del ruim2[0]["fonte"]
        ok(validador.validar_dataset(ruim2) != [],
           "validador barra linha do dataset sem campo obrigatório")

        # a guarda de nome-lixo nos três pontos (lição 2026-12-02)
        linha_lixo = {"fato": "403 Forbidden — tatuagem: PODE "
                              "(ver citação)",
                      "categoria": "politica_local",
                      "citacao": "タトゥー可", "fonte": "site oficial",
                      "url": "https://example.jp/",
                      "data_verificacao": "2026-12-01"}
        ok(validador.validar_dataset([linha_lixo]) != [],
           "validador barra dataset com nome-lixo no lugar")
        perg_lixo = {"pergunta": "E em 403 Forbidden?",
                     "resposta_referencia": linha_lixo["fato"],
                     "citacao": "タトゥー可", "fonte": "site oficial",
                     "url": "https://example.jp/",
                     "data_verificacao": "2026-12-01",
                     "categoria": "politica_local",
                     "dificuldade": "media"}
        ok(validador.validar_benchmark([perg_lixo]) != [],
           "validador barra benchmark com nome-lixo no lugar")
        perguntas2, resumo2 = gerador.gerar(linhas + [linha_lixo])
        ok(all("403 Forbidden" not in q["pergunta"]
               for q in perguntas2)
           and resumo2["quarentena_nomes_lixo"]["linhas_ignoradas"]
           == 1,
           "gerador ignora linha com nome-lixo e registra no resumo")

        # julgamento 2026-12-11: título de página e genérico
        ok(nome_lixo("道の駅検索サイト (新潟県・富山県・石川県)")
           == "titulo_de_pagina"
           and nome_lixo("福島町公式サイト") == "titulo_de_pagina"
           and nome_lixo("平泉町ホームページ") == "titulo_de_pagina"
           and nome_lixo("道の駅") == "nome_generico"
           and nome_lixo("道の駅よしおか温泉") is None
           and nome_lixo("道後温泉") is None,
           "nome_lixo pega título de página/genérico, poupa lugar")

        # julgamento 2026-12-11: massa + segundo a fonte +
        # citação curta, num banco sintético próprio
        with tempfile.TemporaryDirectory() as tmp2:
            raiz2 = Path(tmp2)
            facts2 = [{
                # mesmo nome em 20 URLs de portal: massa
                "name": "道の駅てすと温泉",
                "url": f"https://portal.example.jp/map.php?id={i}",
                "read_at": "2026-12-01T10:00:00+09:00",
                "answers": [{"criterion": "dog",
                             "verdict": "nao_diz", "quote": ""}],
            } for i in range(20)]
            facts2 += [
                {"name": "うぃきの湯",
                 "url": "https://ja.wikipedia.org/wiki/x",
                 "read_at": "2026-12-01T10:00:00+09:00",
                 "answers": [
                     {"criterion": "tattoo", "verdict": "nao_diz",
                      "quote": ""},
                     {"criterion": "dog", "verdict": "nao",
                      "quote": "ペット同伴はできません"}]},
                {"name": "ばつ印の湯",
                 "url": "https://example.jp/batsu/",
                 "read_at": "2026-12-01T10:00:00+09:00",
                 "answers": [
                     {"criterion": "dog", "verdict": "nao",
                      "quote": "×"},
                     {"criterion": "closed", "verdict": "nao",
                      "quote": "年中無休"}]},
            ]
            (raiz2 / "facts.json").write_text(
                json.dumps(facts2, ensure_ascii=False),
                encoding="utf-8")
            linhas_b, stats_b, quar_b = empacotador.montar(raiz2)
            ok(stats_b["quarentena_nome_em_massa"] == 20
               and all("道の駅てすと温泉" not in l["fato"]
                       for l in linhas_b)
               and any(q["motivo"] == "nome_em_massa"
                       for q in quar_b),
               "nome em massa (20 URLs) sai em quarentena contada")
            wiki = [l for l in linhas_b if "うぃきの湯" in l["fato"]]
            ok(len(wiki) == 2 and all(
                   l["fonte"] == "segundo a fonte "
                                 "(ja.wikipedia.org)"
                   for l in wiki)
               and any(l["fato"].endswith(
                   "a fonte consultada não diz") for l in wiki)
               and stats_b["segundo_a_fonte"] == 2,
               "Wikipedia re-rotulada SEGUNDO A FONTE, fato fica")
            ok(stats_b["citacao_curta_insuficiente"] == 1
               and all(l["citacao"] != "×" for l in linhas_b)
               and any(l["citacao"] == "年中無休"
                       for l in linhas_b),
               "citação × fora; 年中無休 (par julgado) fica")
            perg_b, resumo_b = gerador.gerar(linhas_b)
            ok(all("うぃきの湯" not in q["pergunta"]
                   for q in perg_b)
               and resumo_b["segundo_a_fonte_ignoradas"] == 2,
               "gerador não pergunta SEGUNDO A FONTE como oficial")
            # NÃO DIZ com veredito em outra fonte não vira
            # pergunta de abstenção
            linhas_c = [
                {"fato": "湯 — tatuagem: PODE (ver citação)",
                 "categoria": "politica_local",
                 "citacao": "タトゥー可です",
                 "fonte": "site oficial (example.jp)",
                 "url": "https://example.jp/",
                 "data_verificacao": "2026-12-01"},
                {"fato": "湯 — tatuagem: a fonte oficial não diz",
                 "categoria": "nao_diz", "citacao": "",
                 "fonte": "site oficial (outro.example.jp)",
                 "url": "https://outro.example.jp/",
                 "data_verificacao": "2026-12-01"},
            ]
            perg_c, resumo_c = gerador.gerar(linhas_c)
            ok(resumo_c["nao_diz_com_veredito_em_outra_fonte"] == 1
               and all(q["categoria"] != "nao_diz"
                       for q in perg_c),
               "NÃO DIZ com veredito em outra fonte fora da prova")

    print()
    if FALHAS:
        print(f"{len(FALHAS)} FALHA(S): {FALHAS}")
        return 1
    print("TODOS OS TESTES DO BRAÇO DE DADOS PASSARAM")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
