#!/usr/bin/env python3
"""Testes da família REVISOR — determinísticos, sem rede
(a "fonte" é um buscador falso sobre fixtures).

Cobrem as regras inegociáveis:
  1. REGRA DE OURO — o revisor nunca apaga nada e nunca
     escreve fora de revisor/: (a) o código não contém
     nenhuma primitiva de remoção; (b) funcionalmente, uma
     rodada sobre uma árvore-fixture não remove nem altera
     nenhum arquivo de outra família;
  2. a amostra segue a regra publicada — o alto risco
     (correções do arrumador) está SEMPRE dentro, o sorteio
     é determinístico pela semente e o já-revisado rotaciona
     pra fora — com a v1.1: item SEM CONFERÊNCIA não conta
     como revisado e volta ao pool da rodada seguinte (só
     concorda e duvida rotacionam pra fora), inclusive o
     legado marcado pela v1 (reconciliação pelo histórico);
  3. citação que não confere verbatim na fonte relida gera
     DÚVIDA (com os dois lados gravados);
  4. concordância NÃO gera dúvida;
  5. correção declarada aplicada mas ausente do facts.json
     gera dúvida "correcao_nao_aplicada";
  6. nao_diz com marcador literal de proibição na fonte gera
     dúvida; nao_diz sem marcador concorda; presença mole
     NÃO duvida um nao_diz;
  7. fonte que não responde vira "sem conferência" — nunca
     dúvida fabricada;
  8. as guardas de contexto do fechamento: estrada não é o
     lugar, 定休日 é operação, exceção (…を除く) é hipótese
     e "24時間利用できます" é operação.

Rodar: python3 -m revisor.teste_revisor (raiz do repo)
"""

import hashlib
import json
import sys
import tempfile
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from revisor import revisor as rv

AGORA = datetime(2026, 12, 3, 23, 30, tzinfo=rv.JST)
HOJE = "2026-12-03"


def _escreve(raiz, rel, conteudo):
    destino = Path(raiz) / rel
    destino.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(conteudo, (dict, list)):
        conteudo = json.dumps(conteudo, ensure_ascii=False)
    destino.write_text(conteudo, encoding="utf-8")


def _html(texto):
    return ("<html><body><p>" + texto + "</p></body></html>"
            ).encode("utf-8")


# a fonte falsa: url -> bytes de página (ou exceção)
FONTES = {
    "https://fonte.example/joubon": _html(
        "道の駅じょうぼんの里\n営業時間／9:00～19:00\n"
        "駐車場 100台"),
    "https://fonte.example/sem-citacao": _html(
        "道の駅サンプル\n営業時間 10:00～17:00\n"
        "駐車場 大型：5台 普通車：120台 身障者用：3台\n"
        "レストラン 11:00～15:00\n売店 10:00～17:00\n"
        "情報コーナー 10:00～16:00\n展望台 10:00～16:00\n"
        "体験施設 10:00～15:00\n公園 散策自由\n"
        "トイレ 24時間利用できます"),
    "https://fonte.example/proibido": _html(
        "道の駅プロイビード\n施設案内\n"
        "ペット同伴はできません\n営業時間 9:00～18:00\n"
        "駐車場 大型：8台 普通車：200台 身障者用：4台\n"
        "レストラン 11:00～15:00\n売店 9:00～18:00\n"
        "情報コーナー 9:00～17:00\n展望台 10:00～16:00\n"
        "体験施設 10:00～15:00\n公園 散策自由"),
    "https://fonte.example/neutro": _html(
        "道の駅ニュートロ\n施設案内\n駐車場 50台\n"
        "トイレ 24時間利用できます\n"
        "レストラン 11:00～15:00\n売店 9:00～18:00\n"
        "情報コーナー 9:00～17:00\n展望台 10:00～16:00\n"
        "体験施設 10:00～15:00\n公園 散策自由\n"
        "キャンプ場 受付 15:00～17:00"),
    "https://fonte.example/excecao": _html(
        "駐車場、トイレは24時間利用できます。"
        "（休止中、臨時休業を除く）"),
    "https://fonte.example/estrada": _html(
        "お知らせ\n国道292号線は冬期閉鎖となりました。\n"
        "営業時間 9:00～17:00"),
    "https://fonte.example/casca": (
        "<html><body><div id='app'></div></body></html>"
    ).encode("utf-8"),
    "https://fonte.example/outro-lugar": _html(
        "道の駅べつの場所\n営業時間 9:00～18:00\n"
        "駐車場 200台\nトイレ 24時間利用できます\n"
        "レストラン 11:00～15:00\n売店 9:00～18:00\n"
        "情報コーナー 9:00～17:00\n展望台 10:00～16:00\n"
        "体験施設 10:00～15:00\n公園 散策自由\n"
        "キャンプ場 受付 15:00～17:00"),
    "https://fonte.example/lista-portal": _html(
        "道の駅べつの場所｜関東「道の駅」公式ホームページ\n"
        "ホーム 施設詳細情報 スタンプラリー 道の駅カード\n"
        "関東道の駅 施設詳細情報\n"
        "道の駅べつの場所\n営業時間 9:00～18:00\n"
        "所在地 〒000-0000 県市町大字べつ 100番地\n"
        "電話番号 000-000-0000\n"
        "駐車場 大型：10台 普通車：200台 身障者用：5台\n"
        "トイレ 24時間利用できます\n"
        "レストラン 11:00～15:00 ラストオーダー14:30\n"
        "売店 9:00～18:00 地元の特産品を販売しています\n"
        "情報コーナー 9:00～17:00 観光案内を行っています\n"
        "展望台 10:00～16:00 天気の良い日は山々が見えます\n"
        "体験施設 10:00～15:00 予約制の体験ができます\n"
        "公園 散策自由 芝生広場があります\n"
        "キャンプ場 受付 15:00～17:00\n"
        "当駅のおすすめ 地元の米粉を使ったジェラートです\n"
        "近くの道の駅：よしおか温泉、もてぎ、たかねざわ"),
    "https://fonte.example/sekikawa": (
        "<html><body><table><tr><td>【料】大人500円、</td>"
        "<td>小人300円（4歳未満無料）</td></tr></table>"
        "</body></html>").encode("utf-8"),
}


def buscar_falso(url):
    if url == "https://fonte.example/fora":
        raise RuntimeError("HTTP 403")
    return FONTES[url], "text/html; charset=utf-8"


def _arvore(correcoes=None, facts=None, dataset=None):
    raiz = Path(tempfile.mkdtemp(prefix="revisor-teste-"))
    _escreve(raiz, "arrumador/correcoes.json", correcoes or [])
    _escreve(raiz, "facts.json", facts or [])
    _escreve(raiz, "dados/dataset-v1.jsonl",
             "\n".join(json.dumps(l, ensure_ascii=False)
                       for l in (dataset or [])))
    return raiz


def _hash_arvore(raiz):
    hashes = {}
    for p in sorted(Path(raiz).rglob("*")):
        if p.is_file() and "revisor" not in p.parts:
            hashes[str(p.relative_to(raiz))] = hashlib.sha256(
                p.read_bytes()).hexdigest()
    return hashes


CORRECAO_JOUBON = {
    "tipo": "mojibake", "lugar": "Joubon no sato",
    "url": "https://fonte.example/joubon", "criterio": "closed",
    "citacao_anterior": "�c�Ǝ��ԁ^9:00�`19:00",
    "citacao_nova": "営業時間／9:00～19:00",
    "veredito": "nao", "data_verificacao": HOJE,
    "aplicado_em": "facts.json",
}

FACTS_JOUBON = [{
    "name": "Joubon no sato", "url": "https://fonte.example/joubon",
    "answers": [{"criterion": "closed", "label": "Fechada?",
                 "verdict": "nao", "quote": "営業時間／9:00～19:00",
                 "quote_anterior": "�c�Ǝ��ԁ^9:00�`19:00",
                 "corrigido_por": "arrumador"}],
    "read_at": HOJE + "T10:00:00+09:00",
}]


def teste_regra_de_ouro_codigo():
    fonte = Path(rv.__file__).read_text(encoding="utf-8")
    for proibido in ("os.remove", "os.unlink", "shutil.rmtree",
                     ".unlink(", "os.rmdir", "shutil.move",
                     "os.rename"):
        assert proibido not in fonte, \
            f"primitiva de remoção no código: {proibido}"
    print("ok 1a — regra de ouro no código: nenhuma primitiva "
          "de remoção")


def teste_regra_de_ouro_funcional():
    raiz = _arvore(correcoes=[CORRECAO_JOUBON],
                   facts=FACTS_JOUBON)
    antes = _hash_arvore(raiz)
    rv.rodar(raiz, agora=AGORA, buscar=buscar_falso)
    depois = _hash_arvore(raiz)
    assert antes == depois, \
        "a rodada removeu ou alterou arquivo de outra família"
    saidas = sorted(p.name for p in (raiz / "revisor").iterdir())
    assert saidas == ["RELATORIO.md", "duvidas.json",
                      "registro.json"], saidas
    print("ok 1b — regra de ouro funcional: nada fora de "
          "revisor/ mudou; saídas só na família")


def teste_amostra_regra_publicada():
    # 1 correção (alto risco) + 30 linhas de dataset; teto 5:
    # a correção está sempre dentro e o total é o teto
    dataset = [{
        "fato": f"Lugar {i} — fechamento: NÃO FECHOU "
                f"(segue aberto)",
        "categoria": "fato_estacao",
        "citacao": "営業時間／9:00～19:00",
        "fonte": "site oficial", "url": "https://fonte.example/"
                f"lugar-{i}", "data_verificacao": HOJE,
    } for i in range(30)]
    FONTES.update({f"https://fonte.example/lugar-{i}":
                   _html("営業時間／9:00～19:00")
                   for i in range(30)})
    raiz = _arvore(correcoes=[CORRECAO_JOUBON],
                   facts=FACTS_JOUBON, dataset=dataset)
    resumo = rv.rodar(raiz, agora=AGORA, buscar=buscar_falso,
                      teto_itens=5)
    assert resumo["amostra"] == 5, resumo
    assert resumo["alto_risco"] == 1, resumo
    registro = json.loads(
        (raiz / "revisor" / "registro.json").read_text(
            encoding="utf-8"))
    rotulos = [i["rotulo"] for i in registro["rodadas"][-1]
               ["itens"]]
    assert any("Joubon" in r for r in rotulos), rotulos
    # segunda rodada no mesmo dia: o já-revisado rotaciona
    # pra fora — a amostra é outra (ou menor), sem repetir a
    # correção
    resumo2 = rv.rodar(raiz, agora=AGORA, buscar=buscar_falso,
                       teto_itens=5)
    registro2 = json.loads(
        (raiz / "revisor" / "registro.json").read_text(
            encoding="utf-8"))
    rotulos2 = [i["rotulo"] for i in registro2["rodadas"][-1]
                ["itens"]]
    assert not any("correção" in r for r in rotulos2), rotulos2
    assert resumo2["amostra"] == 5, resumo2
    print("ok 2 — amostra: alto risco sempre dentro, teto "
          "respeitado, já-revisado rotaciona pra fora")


def teste_citacao_que_nao_confere_gera_duvida():
    dataset = [{
        "fato": "道の駅サンプル — fechamento: NÃO FECHOU "
                "(segue aberto)",
        "categoria": "fato_estacao",
        "citacao": "営業時間／8:00～20:00",
        "fonte": "site oficial",
        "url": "https://fonte.example/sem-citacao",
        "data_verificacao": HOJE,
    }]
    raiz = _arvore(dataset=dataset)
    resumo = rv.rodar(raiz, agora=AGORA, buscar=buscar_falso)
    assert resumo["duvidas_novas"] == 1, resumo
    duvidas = json.loads(
        (raiz / "revisor" / "duvidas.json").read_text(
            encoding="utf-8"))["duvidas"]
    d = duvidas[0]
    assert d["tipo"] == "citacao_nao_confere", d
    assert d["estado"] == "aberta", d
    assert d["banco"]["citacao"] == "営業時間／8:00～20:00", d
    print("ok 3 — citação que não confere gera dúvida com os "
          "dois lados gravados")


def teste_concordancia_nao_gera_duvida():
    raiz = _arvore(correcoes=[CORRECAO_JOUBON],
                   facts=FACTS_JOUBON)
    resumo = rv.rodar(raiz, agora=AGORA, buscar=buscar_falso)
    assert resumo["concorda"] == 1, resumo
    assert resumo["duvidas_novas"] == 0, resumo
    assert resumo["concordancia_pct"] == 100.0, resumo
    print("ok 4 — correção conferida e aplicada: concorda, "
          "nenhuma dúvida")


def teste_correcao_nao_aplicada_gera_duvida():
    facts_ruim = [{
        "name": "Joubon no sato",
        "url": "https://fonte.example/joubon",
        "answers": [{"criterion": "closed", "label": "Fechada?",
                     "verdict": "nao",
                     "quote": "営業時間 9:00～19:00"}],
        "read_at": HOJE + "T10:00:00+09:00",
    }]
    raiz = _arvore(correcoes=[CORRECAO_JOUBON], facts=facts_ruim)
    resumo = rv.rodar(raiz, agora=AGORA, buscar=buscar_falso)
    assert resumo["duvidas_novas"] == 1, resumo
    duvidas = json.loads(
        (raiz / "revisor" / "duvidas.json").read_text(
            encoding="utf-8"))["duvidas"]
    assert duvidas[0]["tipo"] == "correcao_nao_aplicada", duvidas
    print("ok 5 — correção declarada e não aplicada no "
          "facts.json gera dúvida")


def teste_nao_diz_com_e_sem_marcador():
    dataset = [
        {"fato": "道の駅プロイビード — cachorro no local: "
                 "a fonte oficial não diz",
         "categoria": "nao_diz", "citacao": "",
         "fonte": "site oficial",
         "url": "https://fonte.example/proibido",
         "data_verificacao": HOJE},
        {"fato": "道の駅ニュートロ — cachorro no local: "
                 "a fonte oficial não diz",
         "categoria": "nao_diz", "citacao": "",
         "fonte": "site oficial",
         "url": "https://fonte.example/neutro",
         "data_verificacao": HOJE},
    ]
    raiz = _arvore(dataset=dataset)
    resumo = rv.rodar(raiz, agora=AGORA, buscar=buscar_falso)
    assert resumo["duvidas_novas"] == 1, resumo
    assert resumo["concorda"] == 1, resumo
    duvidas = json.loads(
        (raiz / "revisor" / "duvidas.json").read_text(
            encoding="utf-8"))["duvidas"]
    assert duvidas[0]["tipo"] == "nao_diz_com_marcador", duvidas
    assert "ペット同伴はできません" in \
        duvidas[0]["releitura"]["citacao"], duvidas
    print("ok 6 — nao_diz com marcador literal de proibição "
          "duvida; sem marcador, concorda")


def teste_fonte_fora_vira_sem_conferencia():
    dataset = [{
        "fato": "Lugar F — fechamento: NÃO FECHOU (segue aberto)",
        "categoria": "fato_estacao",
        "citacao": "営業時間／9:00～19:00",
        "fonte": "site oficial", "url": "https://fonte.example/fora",
        "data_verificacao": HOJE,
    }]
    raiz = _arvore(dataset=dataset)
    resumo = rv.rodar(raiz, agora=AGORA, buscar=buscar_falso)
    assert resumo["sem_conferencia"] == 1, resumo
    assert resumo["duvidas_novas"] == 0, resumo
    print("ok 7 — fonte que não responde: sem conferência, "
          "nenhuma dúvida fabricada")


def teste_guardas_de_fechamento():
    # exceção condicional + operação 24h: NÃO é fechamento
    v, _ = rv.evidenciar_fechamento(
        "駐車場、トイレは24時間利用できます。"
        "（休止中、臨時休業を除く）")
    assert v == "nao", v
    # fechamento de estrada não é fechamento do lugar
    v, _ = rv.evidenciar_fechamento(
        "国道292号線は冬期閉鎖となりました。\n"
        "営業時間 9:00～17:00")
    assert v == "nao", v
    # 定休日 é operação
    v, _ = rv.evidenciar_fechamento("定休日 水曜日（年始は休館）")
    assert v == "nao", v
    # fechamento literal do lugar, sem horário: é fechamento
    v, _ = rv.evidenciar_fechamento(
        "当駅は令和7年3月をもって閉館いたしました。")
    assert v == "sim", v
    print("ok 8 — guardas de contexto: exceção é hipótese, "
          "estrada não é o lugar, 定休日 é operação, "
          "fechamento literal conta")


def teste_portao_atravessa_layout():
    # a citação do banco não tem espaço onde a página relida
    # quebra a linha entre células — verbatim é de caracteres,
    # não de layout (caso real da estreia: 関川, MLIT)
    dataset = [{
        "fato": "関川 — preço de banho em 2026-12-03: "
                "Adulto ¥500",
        "categoria": "preco_datado",
        "citacao": "【料】大人500円、小人300円（4歳未満無料）",
        "fonte": "site oficial (www.hrr.mlit.go.jp)",
        "url": "https://fonte.example/sekikawa",
        "data_verificacao": HOJE,
    }]
    raiz = _arvore(dataset=dataset)
    resumo = rv.rodar(raiz, agora=AGORA, buscar=buscar_falso)
    assert resumo["concorda"] == 1, resumo
    assert resumo["duvidas_novas"] == 0, resumo
    print("ok 9 — portão verbatim atravessa quebra de layout "
          "entre células")


def teste_casca_vira_sem_conferencia():
    dataset = [{
        "fato": "Lugar C — fechamento: NÃO FECHOU (segue aberto)",
        "categoria": "fato_estacao",
        "citacao": "営業時間／9:00～19:00",
        "fonte": "portal", "url": "https://fonte.example/casca",
        "data_verificacao": HOJE,
    }]
    raiz = _arvore(dataset=dataset)
    resumo = rv.rodar(raiz, agora=AGORA, buscar=buscar_falso)
    assert resumo["sem_conferencia"] == 1, resumo
    assert resumo["duvidas_novas"] == 0, resumo
    print("ok 10 — página casca: sem conferência, nenhuma "
          "dúvida de citação fabricada")


def teste_pagina_de_outro_lugar_vira_sem_conferencia():
    facts = [{
        "name": "道の駅よしおか温泉",
        "url": "https://fonte.example/outro-lugar",
        "answers": [{"criterion": "closed", "label": "Fechada?",
                     "verdict": "nao",
                     "quote": "12月の休館日 9日（水）"}],
        "read_at": HOJE + "T10:00:00+09:00",
    }]
    raiz = _arvore(facts=facts)
    resumo = rv.rodar(raiz, agora=AGORA, buscar=buscar_falso)
    assert resumo["sem_conferencia"] == 1, resumo
    assert resumo["duvidas_novas"] == 0, resumo
    print("ok 11 — a página relida é de OUTRO lugar: sem "
          "conferência (a URL mudou de conteúdo), não dúvida")


def teste_nome_so_na_lista_vira_sem_conferencia():
    # o portal detalha OUTRA estação e o nome do item aparece
    # uma única vez, numa lista — a releitura não alcançou o
    # lugar (caso real da estreia: portal Kantō)
    facts = [{
        "name": "道の駅よしおか温泉",
        "url": "https://fonte.example/lista-portal",
        "answers": [{"criterion": "closed", "label": "Fechada?",
                     "verdict": "nao",
                     "quote": "12月の休館日 9日（水）"}],
        "read_at": HOJE + "T10:00:00+09:00",
    }]
    raiz = _arvore(facts=facts)
    resumo = rv.rodar(raiz, agora=AGORA, buscar=buscar_falso)
    assert resumo["sem_conferencia"] == 1, resumo
    assert resumo["duvidas_novas"] == 0, resumo
    print("ok 12 — nome só citado em lista de portal: sem "
          "conferência, não dúvida de citação")


def teste_sem_conferencia_volta_ao_pool():
    # v1.1 (decisão do Jarbas, 2026-12-03): sem conferência é
    # adiamento, não revisão — o item permanece elegível e
    # volta na rodada seguinte; o conferido sai do pool
    dataset = [
        {"fato": "Lugar F — fechamento: NÃO FECHOU "
                 "(segue aberto)",
         "categoria": "fato_estacao",
         "citacao": "営業時間／9:00～19:00",
         "fonte": "site oficial",
         "url": "https://fonte.example/fora",
         "data_verificacao": HOJE},
        {"fato": "道の駅ニュートロ — cachorro no local: "
                 "a fonte oficial não diz",
         "categoria": "nao_diz", "citacao": "",
         "fonte": "site oficial",
         "url": "https://fonte.example/neutro",
         "data_verificacao": HOJE},
    ]
    raiz = _arvore(dataset=dataset)
    chaves = {i["rotulo"]: i["chave"]
              for i in rv.coletar_producao(raiz, HOJE)}
    rot_fora = next(r for r in chaves if "Lugar F" in r)
    rot_neutro = next(r for r in chaves if "ニュートロ" in r)
    # rodada 1: um sem_conferencia (fonte fora) + um concorda
    resumo1 = rv.rodar(raiz, agora=AGORA, buscar=buscar_falso)
    assert resumo1["sem_conferencia"] == 1, resumo1
    assert resumo1["concorda"] == 1, resumo1
    registro1 = json.loads(
        (raiz / "revisor" / "registro.json").read_text(
            encoding="utf-8"))
    # só o conferido entrou no mapa de revisados
    assert chaves[rot_neutro] in registro1["revisados"], \
        registro1["revisados"]
    assert chaves[rot_fora] not in registro1["revisados"], \
        registro1["revisados"]
    # rodada 2: o sem-conferência VOLTA à amostra; o
    # conferido, não
    resumo2 = rv.rodar(raiz, agora=AGORA, buscar=buscar_falso)
    assert resumo2["amostra"] == 1, resumo2
    assert resumo2["sem_conferencia"] == 1, resumo2
    registro2 = json.loads(
        (raiz / "revisor" / "registro.json").read_text(
            encoding="utf-8"))
    rotulos2 = [i["rotulo"] for i in
                registro2["rodadas"][-1]["itens"]]
    assert rotulos2 == [rot_fora], rotulos2
    # legado da v1: registro semeado com o item marcado como
    # revisado e o histórico dizendo sem_conferencia — a
    # reconciliação o devolve ao pool
    raiz2 = _arvore(dataset=[dataset[0]])
    _escreve(raiz2, "revisor/registro.json", {
        "rodadas": [{"inicio": HOJE + "T10:00:00+09:00",
                     "amostra": 1, "concorda": 0,
                     "duvidas_novas": 0, "sem_conferencia": 1,
                     "concordancia_pct": None,
                     "itens": [{"rotulo": rot_fora,
                                "resultado": "sem_conferencia",
                                "nota": "fixture do legado v1"}]}],
        "revisados": {chaves[rot_fora]: HOJE},
    })
    resumo3 = rv.rodar(raiz2, agora=AGORA, buscar=buscar_falso)
    assert resumo3["amostra"] == 1, resumo3
    assert resumo3["sem_conferencia"] == 1, resumo3
    print("ok 13 — v1.1: sem conferência permanece elegível "
          "e volta ao pool (inclusive o legado da v1); "
          "conferido rotaciona pra fora")


def main():
    teste_regra_de_ouro_codigo()
    teste_regra_de_ouro_funcional()
    teste_amostra_regra_publicada()
    teste_citacao_que_nao_confere_gera_duvida()
    teste_concordancia_nao_gera_duvida()
    teste_correcao_nao_aplicada_gera_duvida()
    teste_nao_diz_com_e_sem_marcador()
    teste_fonte_fora_vira_sem_conferencia()
    teste_guardas_de_fechamento()
    teste_portao_atravessa_layout()
    teste_casca_vira_sem_conferencia()
    teste_pagina_de_outro_lugar_vira_sem_conferencia()
    teste_nome_so_na_lista_vira_sem_conferencia()
    teste_sem_conferencia_volta_ao_pool()
    print("TODOS OS TESTES DO REVISOR PASSARAM")


if __name__ == "__main__":
    main()
