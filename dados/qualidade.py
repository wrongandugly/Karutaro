#!/usr/bin/env python3
"""PAINEL DE QUALIDADE — o agregador do braço de dados.

Junta num placar só as medidas de qualidade que a frota já produz
espalhadas (métricas do empacotador, resumo do benchmark, resumo
do diretório, resumo dos difíceis, livro de métricas do laço de
lições, cesta da vida, estados da análise, relatório do robô de
validade) e publica duas saídas:

  - dados/painel-qualidade.json — cada métrica como
    {rotulo, valor, fonte_arquivo, data} (+ base/nota quando a
    conta precisa vir aberta). Procedência para número, a mesma
    disciplina dos fatos: métrica cuja fonte não existe ou cujo
    valor não sai dos arquivos guardados entra como NÃO DIZ da
    métrica (valor null + motivo) — nunca estimada, nunca
    inventada.
  - dados/PAINEL.md — a mesma conta em texto curto, com a quebra
    honesta ao lado de cada manchete (ex.: o % com citação vem
    com a tabela por categoria e a nota de que fato NÃO DIZ tem
    procedência fonte+data em vez de citação).

SEM nota única de vaidade: é um conjunto pequeno de medidas
rotuladas, não um placar de marketing. Painel INTERNO — a
publicação vem depois, com a vitrine (leaderboard).

Determinístico, zero IA/olho: só lê arquivos guardados no repo.
Rodar: python3 -m dados.qualidade (da raiz do repo). Falha
(exit 1) se qualquer métrica sair sem procedência — o portão é
`validar_painel`, também chamado pelo validador.
"""

import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

JST = timezone(timedelta(hours=9))


# ---------- leitura ----------

def _ler_json(caminho):
    try:
        return json.loads(Path(caminho).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _ler_linhas(caminho):
    try:
        return [json.loads(l) for l in
                Path(caminho).read_text(
                    encoding="utf-8").splitlines() if l.strip()]
    except (OSError, ValueError):
        return None


def _data_de(texto):
    """Primeira data YYYY-MM-DD dentro de um texto, ou None."""
    if not texto:
        return None
    m = re.search(r"\d{4}-\d{2}-\d{2}", str(texto))
    return m.group(0) if m else None


# ---------- métricas ----------

def _metrica(rotulo, valor, fonte, data, **extra):
    m = {"rotulo": rotulo, "valor": valor,
         "fonte_arquivo": fonte, "data": data}
    m.update(extra)
    return m


def _nao_diz(rotulo, fonte, motivo):
    return {"rotulo": rotulo, "valor": None, "nao_diz": True,
            "motivo": motivo, "fonte_arquivo": fonte,
            "data": None}


def _data_changelog(raiz, versao):
    """Data da versão no CHANGELOG do dataset (o empacotador
    carimba a data da corrida a cada regeneração). B31: esta
    data é só a data de GERAÇÃO ("gerado em") — nunca a data
    das métricas do dataset, que é a maior data_verificacao
    das linhas (o frescor real da fonte)."""
    try:
        texto = (raiz / "dados" / "CHANGELOG.md").read_text(
            encoding="utf-8")
    except OSError:
        return None
    m = re.search(r"##\s*v" + re.escape(str(versao)) +
                  r"\s*—\s*(\d{4}-\d{2}-\d{2})", texto)
    return m.group(1) if m else None


def montar(raiz):
    """Monta o painel só de arquivos guardados sob `raiz`."""
    raiz = Path(raiz)
    metricas = {}

    # ----- dataset e benchmark (saídas do empacotador/gerador)
    mets = _ler_json(raiz / "dados" / "metricas.json")
    bench = _ler_json(raiz / "dados" / "benchmark-resumo.json")
    linhas = _ler_linhas(raiz / "dados" / "dataset-v1.jsonl")
    amostra = _ler_linhas(raiz / "dados" / "amostra-50.jsonl")

    max_verif = None
    if linhas:
        datas = [str(l.get("data_verificacao", "")) for l in linhas]
        max_verif = max(datas) if datas else None

    if mets is None:
        for chave, rotulo in (
                ("dataset_versao", "Versão do dataset"),
                ("dataset_total_fatos", "Fatos verificados no dataset"),
                ("citacao_cobertura", "Fatos com citação verbatim (%)"),
                ("citacao_por_categoria",
                 "Citação verbatim por categoria (%)"),
                ("nao_diz_participacao", "Participação do NÃO DIZ (%)"),
                ("quarentena_nomes_lixo",
                 "Linhas em quarentena (nome-lixo)"),
                ("excluidos_sem_citacao",
                 "Vereditos excluídos por falta de citação")):
            metricas[chave] = _nao_diz(
                rotulo, "dados/metricas.json",
                "arquivo de métricas do empacotador não encontrado "
                "no repo — sem ele a conta não sai dos arquivos")
    else:
        fonte_m = "dados/metricas.json"
        # B31: a data das métricas do dataset é o frescor da
        # fonte (maior data_verificacao das linhas), NÃO a data
        # da corrida no CHANGELOG — uma regeneração vazia não
        # pode "rejuvenescer" o painel. A data do CHANGELOG
        # aparece só como `gerado_em`, ao lado, pra defasagem
        # ficar visível (as duas datas carimbadas juntas).
        gerado_m = _data_changelog(raiz, mets.get("versao"))
        data_m = max_verif or gerado_m
        extra_m = {"gerado_em": gerado_m} if gerado_m else {}
        metricas["dataset_versao"] = _metrica(
            "Versão do dataset", mets.get("versao"), fonte_m, data_m,
            **extra_m)
        base_total = {}
        if linhas is not None:
            base_total = {
                "linhas_no_arquivo_dataset": len(linhas),
                "confere_com_metricas":
                    len(linhas) == mets.get("total_fatos")}
        metricas["dataset_total_fatos"] = _metrica(
            "Fatos verificados no dataset", mets.get("total_fatos"),
            fonte_m, data_m, base=base_total, **extra_m)
        metricas["citacao_cobertura"] = _metrica(
            "Fatos com citação verbatim (%)",
            mets.get("pct_com_citacao_verbatim"), fonte_m, data_m,
            base={"com_citacao_verbatim":
                  mets.get("com_citacao_verbatim"),
                  "total_fatos": mets.get("total_fatos")},
            nota="A conta aberta está na métrica por categoria: "
                 "fato NÃO DIZ não tem citação por definição (a "
                 "procedência é a fonte oficial conferida + a data, "
                 "gravadas em cada linha) e puxa o % geral pra "
                 "baixo sem ser defeito.", **extra_m)
        por_cat = mets.get("por_categoria", {})
        metricas["citacao_por_categoria"] = _metrica(
            "Citação verbatim por categoria (%)",
            {c: v.get("pct_com_citacao") for c, v in por_cat.items()},
            fonte_m, data_m,
            base={c: {"total": v.get("total"),
                      "com_citacao": v.get("com_citacao")}
                  for c, v in por_cat.items()},
            nota=mets.get("nota_geral"), **extra_m)
        nd = mets.get("nao_diz", {})
        metricas["nao_diz_participacao"] = _metrica(
            "Participação do NÃO DIZ (%)",
            nd.get("participacao_pct"), fonte_m, data_m,
            base={"fatos_nao_diz": nd.get("total"),
                  "total_fatos": mets.get("total_fatos")},
            nota=nd.get("nota"), **extra_m)
        quar = mets.get("quarentena_nomes_lixo", {})
        base_q = {"nomes_distintos":
                  len(quar.get("nomes", []))}
        if bench is not None:
            base_q["gerador_linhas_ignoradas"] = bench.get(
                "quarentena_nomes_lixo", {}).get(
                    "linhas_ignoradas")
        metricas["quarentena_nomes_lixo"] = _metrica(
            "Linhas em quarentena (nome-lixo)",
            quar.get("linhas_excluidas"), fonte_m, data_m,
            base=base_q,
            nota="Nome de lugar que é erro de página/domínio/token "
                 "não entra no dataset: fica em quarentena, "
                 "contado e listado nas métricas (guarda nome_lixo, "
                 "lição de 2026-12-02).", **extra_m)
        metricas["excluidos_sem_citacao"] = _metrica(
            "Vereditos excluídos por falta de citação",
            mets.get("excluidos_sem_citacao"), fonte_m, data_m,
            base={"duplicadas_removidas":
                  mets.get("duplicadas_removidas")},
            nota="Veredito sem citação verbatim guardada é "
                 "excluído do dataset e contado — nunca maquiado.",
            **extra_m)

    if bench is None:
        metricas["benchmark_perguntas"] = _nao_diz(
            "Perguntas do benchmark Japan Ground Truth",
            "dados/benchmark-resumo.json",
            "resumo do benchmark não encontrado no repo")
    else:
        gerado_b = (_data_changelog(raiz, mets.get("versao"))
                    if mets else None)
        metricas["benchmark_perguntas"] = _metrica(
            "Perguntas do benchmark Japan Ground Truth",
            bench.get("total_geradas"),
            "dados/benchmark-resumo.json",
            max_verif or gerado_b,
            **({"gerado_em": gerado_b} if gerado_b else {}),
            base={"alvo_total": bench.get("alvo_total"),
                  "falta_total": bench.get("falta_total"),
                  "por_categoria": {
                      c: {"geradas": v.get("geradas"),
                          "alvo": v.get("alvo"),
                          "falta": v.get("falta")}
                      for c, v in
                      bench.get("por_categoria", {}).items()}},
            nota="A falta é declarada, nunca preenchida com "
                 "pergunta inventada: categoria que o banco não "
                 "enche fica faltando no resumo.")

    if amostra is None:
        metricas["amostra_perguntas"] = _nao_diz(
            "Perguntas na amostra grátis", "dados/amostra-50.jsonl",
            "arquivo da amostra não encontrado no repo")
    else:
        gerado_a = (_data_changelog(raiz, mets.get("versao"))
                    if mets else None)
        metricas["amostra_perguntas"] = _metrica(
            "Perguntas na amostra grátis", len(amostra),
            "dados/amostra-50.jsonl",
            max_verif or gerado_a,
            **({"gerado_em": gerado_a} if gerado_a else {}))

    if linhas is None:
        metricas["fato_mais_recente"] = _nao_diz(
            "Fato verificado mais recente",
            "dados/dataset-v1.jsonl",
            "dataset não encontrado no repo")
    else:
        metricas["fato_mais_recente"] = _metrica(
            "Fato verificado mais recente", max_verif,
            "dados/dataset-v1.jsonl", max_verif,
            nota="Maior data_verificacao entre as linhas do "
                 "dataset — o fato mais novo que o banco sustenta.")

    # ----- cobertura de estações (diretório)
    resumo = _ler_json(raiz / "diretorio" / "resumo.json")
    if resumo is None:
        metricas["estacoes_cobertura"] = _nao_diz(
            "Estações lidas a fundo (montadas)",
            "diretorio/resumo.json",
            "resumo do diretório não encontrado no repo")
        metricas["estacoes_por_provincia"] = _nao_diz(
            "Estações por província", "diretorio/resumo.json",
            "resumo do diretório não encontrado no repo")
    else:
        lidos = []
        for onda in sorted((raiz / "diretorio").glob("wave-*.json")):
            w = _ler_json(onda)
            if w:
                lidos += [str(s.get("lido_em"))
                          for s in w.get("stations", [])
                          if isinstance(s.get("lido_em"), str)]
        data_dir = max(lidos) if lidos else None
        fonte_dir = "diretorio/resumo.json"
        if data_dir is None:
            metricas["estacoes_cobertura"] = _nao_diz(
                "Estações lidas a fundo (montadas)", fonte_dir,
                "resumo existe, mas as ondas do diretório não têm "
                "lido_em para datar a cobertura")
            metricas["estacoes_por_provincia"] = _nao_diz(
                "Estações por província", fonte_dir,
                "resumo existe, mas as ondas do diretório não têm "
                "lido_em para datar a cobertura")
        else:
            montadas = resumo.get("montadas")
            registro = resumo.get("registro")
            base_e = {"registro_total": registro}
            if isinstance(montadas, int) and registro:
                base_e["cobertura_pct"] = round(
                    100 * montadas / registro, 1)
            base_e["pendentes"] = resumo.get("pendentes")
            base_e["mescladas"] = resumo.get("mescladas")
            metricas["estacoes_cobertura"] = _metrica(
                "Estações lidas a fundo (montadas)", montadas,
                fonte_dir, data_dir, base=base_e,
                nota="Data = leitura mais recente registrada nas "
                     "ondas do diretório (lido_em).")
            metricas["estacoes_por_provincia"] = _metrica(
                "Estações por província", resumo.get("por_pref"),
                fonte_dir, data_dir)

    # ----- caça: último turno e pilha (difíceis)
    dif = _ler_json(raiz / "dificeis-resumo.json")
    corridas = (dif or {}).get("corridas") or []
    if not corridas:
        metricas["ultimo_turno_caca"] = _nao_diz(
            "Último turno de caça", "dificeis-resumo.json",
            "resumo dos difíceis sem corridas registradas")
        metricas["pilha_dificeis"] = _nao_diz(
            "Estações estacionadas na pilha (difíceis)",
            "dificeis-resumo.json",
            "resumo dos difíceis sem corridas registradas")
    else:
        ult = corridas[-1]
        data_t = _data_de(ult.get("em"))
        metricas["ultimo_turno_caca"] = _metrica(
            "Último turno de caça",
            {"lidas_ok": ult.get("lidas_ok"),
             "nao_diz_concluidas": ult.get("nao_diz_concluidas"),
             "estacionadas": ult.get("estacionadas")},
            "dificeis-resumo.json", data_t,
            base={"em": ult.get("em"),
                  "estacionadas_por_motivo":
                      ult.get("estacionadas_por_motivo"),
                  "refaz": ult.get("refaz"),
                  "turnos_registrados": len(corridas)})
        metricas["pilha_dificeis"] = _metrica(
            "Estações estacionadas na pilha (difíceis)",
            ult.get("pilha_total"), "dificeis-resumo.json",
            data_t, base={"por_motivo":
                          ult.get("pilha_por_motivo")},
            nota="Estacionada não é perdida: entra na pilha com "
                 "motivo e espera a passada de refazer (domingo).")

    # ----- laço de lições (livro de métricas)
    lic = _ler_json(raiz / "licoes" / "metricas.json")
    tot = (lic or {}).get("totais") or {}
    if lic is None or not tot:
        for chave, rotulo in (
                ("laco_leituras", "Leituras do laço de lições"),
                ("duvidas_por_100_leituras",
                 "Dúvidas escaladas por 100 leituras"),
                ("laco_invalidacoes", "Invalidações do laço"),
                ("licoes_estado", "Estado das lições")):
            metricas[chave] = _nao_diz(
                rotulo, "licoes/metricas.json",
                "livro de métricas do laço não encontrado ou sem "
                "totais — os contadores do laço começam em "
                "2026-12-01 e não são reconstruíveis de outro "
                "arquivo")
    else:
        serie = lic.get("por_corrida") or []
        data_l = (_data_de(serie[-1].get("at")) if serie
                  else _data_de(lic.get("desde")))
        fonte_l = "licoes/metricas.json"
        metricas["laco_leituras"] = _metrica(
            "Leituras do laço de lições", tot.get("reads_done"),
            fonte_l, data_l, base={"desde": lic.get("desde")},
            nota="Contadores do laço desde a instalação "
                 "(2026-12-01); o histórico anterior da frota "
                 "não entra nos totais.")
        reads = tot.get("reads_done")
        doubts = tot.get("doubts_escalated")
        if isinstance(reads, int) and reads > 0 \
                and isinstance(doubts, int):
            metricas["duvidas_por_100_leituras"] = _metrica(
                "Dúvidas escaladas por 100 leituras",
                round(100 * doubts / reads, 1), fonte_l, data_l,
                base={"doubts_escalated": doubts,
                      "reads_done": reads},
                nota="Derivada dos TOTAIS do livro, que o laço "
                     "recalcula dos arquivos-fonte: reads_done = "
                     "entregas distintas desde `desde`; "
                     "doubts_escalated = dedos distintos em "
                     "propostas.json. A série por corrida não é a "
                     "base: o primeiro ciclo teve corrida gêmea "
                     "que recontou a mesma janela de leituras "
                     "(ver 'correcoes' no arquivo-fonte).")
        else:
            metricas["duvidas_por_100_leituras"] = _nao_diz(
                "Dúvidas escaladas por 100 leituras", fonte_l,
                "totais do laço sem reads_done/doubts_escalated "
                "utilizáveis — taxa sem base não é publicada")
        metricas["laco_invalidacoes"] = _metrica(
            "Invalidações do laço", tot.get("invalidations"),
            fonte_l, data_l)
        metricas["licoes_estado"] = _metrica(
            "Estado das lições",
            {"propostas": tot.get("lessons_proposed"),
             "promovidas": tot.get("lessons_promoted"),
             "rejeitadas": tot.get("lessons_rejected"),
             "seguradas_para_jarbas":
                 tot.get("lessons_held_for_jarbas")},
            fonte_l, data_l,
            nota="Promoção de lição exige gabarito 3/3 sem "
                 "regressão + canário; promovida = 0 é o portão "
                 "funcionando, não o laço parado.")

    # ----- cesta da vida (última coleta semanal)
    vida = _ler_json(raiz / "indice-vida.json")
    if not vida:
        metricas["cesta_ultima_coleta"] = _nao_diz(
            "Última coleta da cesta da vida", "indice-vida.json",
            "arquivo da cesta não encontrado ou vazio no repo")
    else:
        ult_v = vida[-1]
        base_v = {}
        if isinstance(ult_v.get("arroz"), dict):
            base_v["semana_arroz"] = ult_v["arroz"].get("semana")
        if isinstance(ult_v.get("combustivel_saitama"), dict):
            base_v["levantamento_combustivel"] = \
                ult_v["combustivel_saitama"].get("levantamento")
        if isinstance(ult_v.get("indice"), dict):
            base_v["indice_cesta"] = ult_v["indice"].get("cesta")
        metricas["cesta_ultima_coleta"] = _metrica(
            "Última coleta da cesta da vida",
            ult_v.get("coletado_em"), "indice-vida.json",
            _data_de(ult_v.get("coletado_em")), base=base_v)

    # ----- análise (páginas pelos estados dos escritores)
    estados = sorted((raiz / "analise" / "estado").glob("*.json"))
    if not estados:
        metricas["analise_paginas"] = _nao_diz(
            "Páginas de análise publicadas", "analise/estado/",
            "nenhum arquivo de estado dos escritores encontrado")
    else:
        feitos = estac = excl = 0
        por_fatia = {}
        datas_a = []
        for arq in estados:
            e = _ler_json(arq) or {}
            f = len(e.get("feitos", {}))
            feitos += f
            estac += len(e.get("estacionados", {}))
            excl += len(e.get("excluidos", {}))
            por_fatia[arq.stem] = f
            for grupo in ("feitos", "estacionados", "excluidos"):
                for item in (e.get(grupo) or {}).values():
                    if isinstance(item, dict) and item.get("em"):
                        datas_a.append(str(item["em"]))
        metricas["analise_paginas"] = _metrica(
            "Páginas de análise publicadas", feitos,
            "analise/estado/*.json",
            max(datas_a) if datas_a else None,
            base={"estacionadas": estac, "excluidas": excl,
                  "feitos_por_fatia": por_fatia},
            nota="Contagem dos estados dos escritores (feitos); "
                 "estacionada = sem localizador OTA na v1, "
                 "espera descoberta — não é página quebrada.")
        if metricas["analise_paginas"]["data"] is None:
            metricas["analise_paginas"] = _nao_diz(
                "Páginas de análise publicadas",
                "analise/estado/*.json",
                "estados existem, mas nenhum item traz data "
                "(campo 'em') para datar a contagem")

    # ----- validade dos dados (robô de validade)
    val = _ler_json(raiz / "dados" / "validade.json")
    if val is None:
        for chave, rotulo in (
                ("validade_dentro_pct",
                 "Fatos dentro da validade (%)"),
                ("validade_vencidos",
                 "Fatos vencidos — precisam revisitar"),
                ("validade_fila_revisita", "Fila de revisita"),
                ("validade_fato_mais_antigo",
                 "Verificação mais antiga do banco")):
            metricas[chave] = _nao_diz(
                rotulo, "dados/validade.json",
                "relatório do robô de validade não encontrado no "
                "repo — a varredura de frescor ainda não rodou "
                "neste retrato do banco")
    else:
        fonte_v = "dados/validade.json"
        data_v = (_data_de(val.get("gerado_em"))
                  or val.get("referencia"))
        cont_v = val.get("contagens", {})
        por_cat_v = val.get("por_categoria", {})
        metricas["validade_dentro_pct"] = _metrica(
            "Fatos dentro da validade (%)",
            val.get("pct_dentro_da_validade"), fonte_v, data_v,
            base={"fresco": cont_v.get("fresco"),
                  "vencendo": cont_v.get("vencendo"),
                  "vencido": cont_v.get("vencido"),
                  "sem_data_verificacao":
                      cont_v.get("sem_data_verificacao"),
                  "total_fatos": val.get("total_fatos"),
                  "janelas_dias": val.get("janelas_dias")},
            nota="Frescor da evidência pela janela de cada "
                 "categoria (preço 30d · política 180d · NÃO "
                 "DIZ 180d · fato de estação 365d). O % sai dos "
                 "fatos COM data de verificação; fato sem data "
                 "é classe de problema própria, contada à parte "
                 "— nunca tratado como fresco.")
        metricas["validade_vencidos"] = _metrica(
            "Fatos vencidos — precisam revisitar",
            cont_v.get("vencido"), fonte_v, data_v,
            base={"vencidos_por_categoria": {
                c: v.get("vencido")
                for c, v in por_cat_v.items()}},
            nota="Vencido = precisa revisitar, NUNCA 'errado': "
                 "o fato continua no dataset, sinalizado; a "
                 "validade mede o frescor da evidência, não a "
                 "verdade do fato.")
        det_v = val.get("deteccao_paginas", {})
        metricas["validade_fila_revisita"] = _metrica(
            "Fila de revisita", len(val.get("fila_revisita") or []),
            fonte_v, data_v,
            base={"paginas_verificadas": det_v.get("verificadas"),
                  "paginas_alteradas": det_v.get("alteradas"),
                  "paginas_inalteradas": det_v.get("inalteradas"),
                  "sem_cache": det_v.get("sem_cache"),
                  "falha_busca": det_v.get("falha_busca"),
                  "cap_excedido": det_v.get("cap_excedido")},
            nota="A fila é a saída do robô de validade; ligá-la "
                 "às prioridades da caça é o passo de ativação "
                 "(depois do prazo das estações, 2026-12-04). "
                 "Página alterada só é detectada onde a URL está "
                 "no cache de portais — o resto é null honesto "
                 "(sem_cache), nunca chute.")
        antigo = val.get("fato_mais_antigo") or {}
        if antigo.get("data_verificacao"):
            metricas["validade_fato_mais_antigo"] = _metrica(
                "Verificação mais antiga do banco",
                antigo.get("data_verificacao"), fonte_v, data_v,
                base={"fato": antigo.get("fato"),
                      "categoria": antigo.get("categoria"),
                      "idade_dias": antigo.get("idade_dias")})
        else:
            metricas["validade_fato_mais_antigo"] = _nao_diz(
                "Verificação mais antiga do banco", fonte_v,
                "a varredura não encontrou nenhum fato com data "
                "de verificação utilizável")

    # ----- genealogia dos dados (robô de genealogia)
    gen = _ler_json(raiz / "dados" / "genealogia.json")
    if gen is None:
        for chave, rotulo in (
                ("genealogia_cobertura_cadeia",
                 "Fatos com cadeia de procedência completa (%)"),
                ("genealogia_urls_indexadas",
                 "URLs-fonte indexadas na genealogia"),
                ("genealogia_fatos_sem_ligacao",
                 "Fatos sem ligação na genealogia")):
            metricas[chave] = _nao_diz(
                rotulo, "dados/genealogia.json",
                "índice do robô de genealogia não encontrado "
                "no repo — a genealogia ainda não rodou neste "
                "retrato do banco")
    else:
        fonte_g = "dados/genealogia.json"
        data_g = _data_de(gen.get("gerado_em"))
        cob_g = gen.get("cobertura") or {}

        def _metrica_g(chave, rotulo, campo, **extra):
            valor = cob_g.get(campo)
            if valor is None:
                return _nao_diz(
                    rotulo, fonte_g,
                    "genealogia.json presente, mas sem o campo "
                    f"'cobertura.{campo}' — índice de formato "
                    "inesperado")
            return _metrica(rotulo, valor, fonte_g, data_g,
                            **extra)

        metricas["genealogia_cobertura_cadeia"] = _metrica_g(
            "genealogia_cobertura_cadeia",
            "Fatos com cadeia de procedência completa (%)",
            "cobertura_cadeia_pct",
            base={"fatos_com_cadeia":
                      cob_g.get("fatos_com_cadeia_completa"),
                  "total_fatos": cob_g.get("total_fatos"),
                  "fatos_sem_ligacao":
                      cob_g.get("fatos_sem_ligacao")},
            nota="Cadeia completa = a origem do fato foi "
                 "identificada por CAMPO GRAVADO (ficha de "
                 "origem por url + nome, ou arquivo-fonte da "
                 "estatística oficial pela linha reconstruída) "
                 "— nunca por nome parecido. É o índice reverso "
                 "do robô de genealogia (dados/genealogia.py): "
                 "dada uma página-fonte, ele lista os fatos, "
                 "as fichas e as avaliações que dependem dela.")
        metricas["genealogia_urls_indexadas"] = _metrica_g(
            "genealogia_urls_indexadas",
            "URLs-fonte indexadas na genealogia",
            "urls_indexadas",
            base={"fichas_indexadas":
                      cob_g.get("fichas_indexadas"),
                  "fichas_lidas_sem_fato_no_dataset":
                      cob_g.get(
                          "fichas_lidas_sem_fato_no_dataset"),
                  "perguntas_benchmark_ligadas": (
                      cob_g.get("perguntas_benchmark")
                      or {}).get("ligadas"),
                  "perguntas_amostra_ligadas": (
                      cob_g.get("perguntas_amostra")
                      or {}).get("ligadas")},
            nota="URLs distintas que carregam pelo menos um "
                 "fato do dataset. Pergunta liga no fato pelo "
                 "par (resposta_referencia, url) que o gerador "
                 "grava — igualdade de campo, não semelhança.")
        metricas["genealogia_fatos_sem_ligacao"] = _metrica_g(
            "genealogia_fatos_sem_ligacao",
            "Fatos sem ligação na genealogia",
            "fatos_sem_ligacao",
            base={"por_motivo":
                      cob_g.get("sem_ligacao_por_motivo")},
            nota="Sem ligação NÃO é erro escondido: é o fato "
                 "cuja origem não se prova por campo gravado "
                 "— contado e listado em genealogia.json com "
                 "o motivo, nunca ligado por chute.")

    # ----- memória histórica (robô de memória)
    mem_i = _ler_json(
        raiz / "dados" / "memoria" / "indice-retratos.json")
    mem_e = _ler_json(
        raiz / "dados" / "memoria" / "eventos.json")
    if mem_i is None and mem_e is None:
        for chave, rotulo in (
                ("memoria_retratos",
                 "Retratos datados da memória"),
                ("memoria_profundidade",
                 "Profundidade da memória (retrato mais "
                 "antigo)"),
                ("memoria_eventos",
                 "Eventos de mudança registrados")):
            metricas[chave] = _nao_diz(
                rotulo,
                "dados/memoria/indice-retratos.json + "
                "dados/memoria/eventos.json",
                "arquivos do robô de memória não encontrados "
                "no repo — a memória histórica ainda não "
                "rodou neste retrato do banco")
    else:
        fonte_i = "dados/memoria/indice-retratos.json"
        fonte_e = "dados/memoria/eventos.json"
        if mem_i is not None:
            data_i = _data_de(mem_i.get("gerado_em"))
            metricas["memoria_retratos"] = _metrica(
                "Retratos datados da memória",
                mem_i.get("total_retratos"), fonte_i, data_i,
                base={"corridas_sem_mudanca":
                          len(mem_i.get("sem_mudanca") or []),
                      "fatos_no_ultimo_retrato": (
                          (mem_i.get("retratos") or [{}])[-1]
                          .get("n_fatos"))},
                nota="Retrato = estado do dataset congelado "
                     "com data; dedupe por hash — estado "
                     "idêntico não gera cópia nova, a "
                     "corrida fica em sem_mudanca. É a base "
                     "da consulta temporal do robô de "
                     "memória (dados/memoria.py).")
            metricas["memoria_profundidade"] = _metrica(
                "Profundidade da memória (retrato mais "
                "antigo)",
                mem_i.get("profundidade"), fonte_i, data_i,
                nota="Antes desta data, 'como era' é SEM "
                     "REGISTRO — a memória nunca reconstrói "
                     "passado por palpite. (As séries de "
                     "preço têm profundidade própria, maior: "
                     "a semanal começa com a coleta e o IPC "
                     "mensal do e-Stat está gravado em "
                     "indice-estat.json.)")
        else:
            for chave, rotulo in (
                    ("memoria_retratos",
                     "Retratos datados da memória"),
                    ("memoria_profundidade",
                     "Profundidade da memória (retrato mais "
                     "antigo)")):
                metricas[chave] = _nao_diz(
                    rotulo, fonte_i,
                    "manifesto de retratos "
                    "(indice-retratos.json) não encontrado, "
                    "embora eventos.json exista — memória "
                    "parcial, declarada")
        if mem_e is not None:
            metricas["memoria_eventos"] = _metrica(
                "Eventos de mudança registrados",
                mem_e.get("total_eventos"), fonte_e,
                _data_de(mem_e.get("gerado_em")),
                base={"fontes": {
                    f.get("arquivo"): f.get("status")
                    for f in mem_e.get("fontes") or []}},
                nota="Evento só nasce de fonte gravada: "
                     "flip de veredito do vigia "
                     "(changes.json, com antes→depois) e "
                     "página detectada alterada pelo robô "
                     "de validade. Fonte ausente (hoje: o "
                     "log de REVISAO, que não existe em "
                     "arquivo) entra declarada — nunca "
                     "inventada.")
        else:
            metricas["memoria_eventos"] = _nao_diz(
                "Eventos de mudança registrados", fonte_e,
                "eventos.json não encontrado, embora o "
                "manifesto de retratos exista — memória "
                "parcial, declarada")

    # ----- AGAINDEX Knowledge Graph (robô de grafo)
    grf = _ler_json(raiz / "dados" / "grafo.json")
    if grf is None:
        for chave, rotulo in (
                ("grafo_nos",
                 "Nós no AGAINDEX Knowledge Graph"),
                ("grafo_arestas",
                 "Arestas no AGAINDEX Knowledge Graph"),
                ("grafo_fatos_pct",
                 "Fatos do dataset presentes no grafo "
                 "(%)")):
            metricas[chave] = _nao_diz(
                rotulo, "dados/grafo.json",
                "grafo não encontrado no repo — o robô de "
                "grafo ainda não rodou neste retrato do "
                "banco")
    else:
        fonte_gr = "dados/grafo.json"
        data_gr = _data_de(grf.get("gerado_em"))
        res_gr = grf.get("resumo") or {}

        def _metrica_gr(chave, rotulo, campo, **extra):
            valor = res_gr.get(campo)
            if valor is None:
                return _nao_diz(
                    rotulo, fonte_gr,
                    "grafo.json presente, mas sem o campo "
                    f"'resumo.{campo}' — grafo de formato "
                    "inesperado")
            return _metrica(rotulo, valor, fonte_gr, data_gr,
                            **extra)

        metricas["grafo_nos"] = _metrica_gr(
            "grafo_nos", "Nós no AGAINDEX Knowledge Graph",
            "total_nos",
            base={"por_tipo": res_gr.get("nos_por_tipo")},
            nota="Entidades do grafo de conhecimento "
                 "(lugar, fonte, fato, ficha, dataset, "
                 "pergunta, métrica, evento) — camada "
                 "DERIVADA sobre genealogia + memória + "
                 "dataset (dados/grafo.py): a verdade "
                 "continua nas fichas e no dataset, o "
                 "grafo é o mapa. Nó só entra com chave "
                 "gravada; identidade não resolvida vira "
                 "nó separado e conta, nunca se funde por "
                 "nome parecido.")
        metricas["grafo_arestas"] = _metrica_gr(
            "grafo_arestas",
            "Arestas no AGAINDEX Knowledge Graph",
            "total_arestas",
            base={"por_tipo": res_gr.get("arestas_por_tipo")},
            nota="Relações gravadas entre as entidades "
                 "(extraído de, usado em, incluído em, "
                 "avaliado por, medido por, mudou em, "
                 "sobre). Aresta só com registro — a regra "
                 "de ouro da genealogia, herdada sem "
                 "afrouxar: nada de ligar por semelhança "
                 "de nome, proximidade ou inferência.")
        metricas["grafo_fatos_pct"] = _metrica_gr(
            "grafo_fatos_pct",
            "Fatos do dataset presentes no grafo (%)",
            "fatos_no_grafo_pct",
            base={"fatos_no_grafo":
                      res_gr.get("fatos_no_grafo"),
                  "fatos_dataset_linhas":
                      res_gr.get("fatos_dataset_linhas"),
                  "nao_resolvidos":
                      (res_gr.get("nao_resolvidos") or {})
                      .get("total_registros")},
            nota="O % é sobre as LINHAS do dataset: "
                 "linhas duplicadas da mesma identidade "
                 "(fato, url) viram um nó só — a diferença "
                 "é duplicata contada, não fato perdido. "
                 "Fato presente no grafo não quer dizer "
                 "ligado a tudo: fato sem origem por campo "
                 "gravado entra só com a aresta do dataset "
                 "e conta em não resolvidos.")

    # ---------- AGAINDEX Control Tower ----------
    # A torre observa a OPERAÇÃO (o painel mede os dados):
    # famílias com corrida recente, saídas órfãs e a
    # pendência mais velha. A torre roda DEPOIS do painel
    # no pipeline — o painel lê a torre.json da corrida
    # anterior, como já faz com genealogia e grafo.
    tor = _ler_json(raiz / "dados" / "torre.json")
    if tor is None:
        for chave, rotulo in (
                ("torre_familias_ativas",
                 "Famílias com corrida recente "
                 "(Control Tower)"),
                ("torre_orfas",
                 "Saídas órfãs — produzido, nenhum robô "
                 "consome (Control Tower)"),
                ("torre_pendencia_mais_velha",
                 "Pendência mais velha da pilha de "
                 "difíceis (dias)")):
            metricas[chave] = _nao_diz(
                rotulo, "dados/torre.json",
                "torre não encontrada no repo — a Control "
                "Tower ainda não rodou neste retrato do "
                "banco")
    else:
        fonte_t = "dados/torre.json"
        data_t = _data_de(tor.get("gerado_em"))
        res_t = tor.get("resumo_familias") or {}
        obs_t = res_t.get("observadas")
        rec_t = res_t.get("com_corrida_recente")
        if obs_t is None or rec_t is None:
            metricas["torre_familias_ativas"] = _nao_diz(
                "Famílias com corrida recente "
                "(Control Tower)", fonte_t,
                "torre.json presente, mas sem o campo "
                "'resumo_familias' — torre de formato "
                "inesperado")
        else:
            metricas["torre_familias_ativas"] = _metrica(
                "Famílias com corrida recente "
                "(Control Tower)", rec_t, fonte_t, data_t,
                base={"observadas": obs_t,
                      "mudas": res_t.get("mudas"),
                      "em_falha": res_t.get("em_falha"),
                      "limiar_silencio_horas":
                          (tor.get("config") or {})
                          .get("limiar_silencio_horas")},
                nota="Famílias (workflows) cuja última "
                     "execução no histórico do GitHub "
                     "Actions está dentro do limiar de "
                     "silêncio declarado da torre. A torre "
                     "OBSERVA a operação — nunca controla "
                     "nem dispara; família sob demanda pode "
                     "ficar muda legitimamente, 'muda' é "
                     "sinal pra olhar, não veredito.")
        orfas_t = tor.get("saidas_orfas")
        if orfas_t is None:
            metricas["torre_orfas"] = _nao_diz(
                "Saídas órfãs — produzido, nenhum robô "
                "consome (Control Tower)", fonte_t,
                "torre.json presente, mas sem o campo "
                "'saidas_orfas' — torre de formato "
                "inesperado")
        else:
            metricas["torre_orfas"] = _metrica(
                "Saídas órfãs — produzido, nenhum robô "
                "consome (Control Tower)", len(orfas_t),
                fonte_t, data_t,
                base={"arquivos":
                          [o.get("arquivo") for o in orfas_t]},
                nota="Saídas INTERMEDIÁRIAS do braço de "
                     "dados que nenhum robô lê (mapa de "
                     "fluxo da torre, cruzado com a "
                     "genealogia). Produtos terminais "
                     "(dataset, amostra, o próprio painel) "
                     "e janelas humanas (.md) têm o "
                     "consumidor fora da frota por desenho "
                     "— não contam como órfãos.")
        pend_t = ((tor.get("pendencias") or {})
                  .get("pilha_dificeis") or {})
        if not pend_t.get("existe"):
            metricas["torre_pendencia_mais_velha"] = \
                _nao_diz(
                    "Pendência mais velha da pilha de "
                    "difíceis (dias)", fonte_t,
                    "torre.json presente, mas a varredura "
                    "da pilha de difíceis não consta — "
                    "dificeis.json fora do alcance da "
                    "torre nesta corrida")
        elif pend_t.get("mais_velha") is None:
            metricas["torre_pendencia_mais_velha"] = \
                _metrica(
                    "Pendência mais velha da pilha de "
                    "difíceis (dias)", 0, fonte_t, data_t,
                    base={"total": pend_t.get("total")},
                    nota="Pilha de difíceis vazia nesta "
                         "varredura da torre — zero é o "
                         "número medido, não estimativa.")
        else:
            mv_t = pend_t["mais_velha"]
            metricas["torre_pendencia_mais_velha"] = \
                _metrica(
                    "Pendência mais velha da pilha de "
                    "difíceis (dias)", mv_t.get("dias"),
                    fonte_t, data_t,
                    base={"nome": mv_t.get("nome"),
                          "desde": mv_t.get("desde"),
                          "total": pend_t.get("total"),
                          "acima_do_limiar":
                              pend_t.get("acima_do_limiar"),
                          "limiar_dias":
                              (tor.get("pendencias") or {})
                              .get("limiar_dias")},
                    nota="Idade da estação estacionada há "
                         "mais tempo na pilha (por "
                         "'primeira_vez' do dificeis.json, "
                         "lido pela torre). A pilha é "
                         "trabalho adiado de propósito "
                         "(refazer de domingo) — a métrica "
                         "mede o adiamento, não acusa "
                         "abandono.")

    painel = {
        "painel": "qualidade",
        "gerado_em": datetime.now(JST).isoformat(timespec="seconds"),
        "versao_dataset": (mets or {}).get("versao"),
        "nota": "Sem nota única de vaidade: conjunto de medidas "
                "rotuladas, cada uma com valor, fonte e data. "
                "Métrica sem base nos arquivos entra como NÃO "
                "DIZ da métrica. Painel interno — publicação "
                "aguarda a vitrine (leaderboard).",
        "metricas": metricas,
    }
    return painel


# ---------- portão ----------

def validar_painel(painel):
    """Erros de procedência do painel: métrica com valor precisa
    de fonte_arquivo + data; métrica NÃO DIZ precisa de fonte +
    motivo. Sem isso a corrida falha — número sem procedência
    não publica, nem no painel."""
    erros = []
    mets = (painel or {}).get("metricas")
    if not isinstance(mets, dict) or not mets:
        return ["painel: 'metricas' vazio ou ausente"]
    for chave, m in mets.items():
        if not isinstance(m, dict):
            erros.append(f"painel {chave}: métrica não é objeto")
            continue
        if not str(m.get("rotulo", "")).strip():
            erros.append(f"painel {chave}: sem rótulo")
        if not str(m.get("fonte_arquivo", "")).strip():
            erros.append(f"painel {chave}: sem fonte_arquivo "
                         "(procedência)")
        if m.get("nao_diz"):
            if not str(m.get("motivo", "")).strip():
                erros.append(f"painel {chave}: NÃO DIZ sem motivo")
        else:
            if m.get("valor") is None:
                erros.append(f"painel {chave}: valor vazio sem "
                             "ser NÃO DIZ declarado")
            if not str(m.get("data") or "").strip():
                erros.append(f"painel {chave}: valor sem data "
                             "(procedência)")
    return erros


# ---------- renderização ----------

def _fmt(valor):
    if isinstance(valor, bool):
        return "sim" if valor else "não"
    if isinstance(valor, dict):
        return "; ".join(f"{k}: {_fmt(v)}"
                         for k, v in valor.items())
    return str(valor)


def _linha_md(chave, m):
    if m.get("nao_diz"):
        return (f"- **{m['rotulo']}:** NÃO DIZ — {m['motivo']} "
                f"_(fonte: {m['fonte_arquivo']})_")
    gerado = m.get("gerado_em")
    extra_data = (f", gerado em: {gerado}"
                  if gerado and gerado != m.get("data") else "")
    s = (f"- **{m['rotulo']}:** {_fmt(m['valor'])} "
         f"_(fonte: {m['fonte_arquivo']}, data: {m['data']}"
         f"{extra_data})_")
    base = m.get("base") or {}
    if base:
        s += "\n  - conta: " + "; ".join(
            f"{k} = {_fmt(v)}" for k, v in base.items())
    if m.get("nota"):
        s += f"\n  - nota: {m['nota']}"
    return s


SECOES = (
    ("Dataset e benchmark", (
        "dataset_versao", "dataset_total_fatos",
        "citacao_cobertura", "citacao_por_categoria",
        "nao_diz_participacao", "quarentena_nomes_lixo",
        "excluidos_sem_citacao", "benchmark_perguntas",
        "amostra_perguntas", "fato_mais_recente")),
    ("Validade dos dados", (
        "validade_dentro_pct", "validade_vencidos",
        "validade_fila_revisita", "validade_fato_mais_antigo")),
    ("Genealogia dos dados", (
        "genealogia_cobertura_cadeia",
        "genealogia_urls_indexadas",
        "genealogia_fatos_sem_ligacao")),
    ("Memória histórica", (
        "memoria_retratos", "memoria_profundidade",
        "memoria_eventos")),
    ("AGAINDEX Knowledge Graph", (
        "grafo_nos", "grafo_arestas", "grafo_fatos_pct")),
    ("AGAINDEX Control Tower", (
        "torre_familias_ativas", "torre_orfas",
        "torre_pendencia_mais_velha")),
    ("Cobertura de estações", (
        "estacoes_cobertura", "estacoes_por_provincia")),
    ("Caça e pilha de difíceis", (
        "ultimo_turno_caca", "pilha_dificeis")),
    ("Laço de lições", (
        "laco_leituras", "duvidas_por_100_leituras",
        "laco_invalidacoes", "licoes_estado")),
    ("Cesta da vida", ("cesta_ultima_coleta",)),
    ("Análise", ("analise_paginas",)),
)


def renderizar_md(painel):
    mets = painel["metricas"]
    out = ["# Painel de qualidade — Againdex (braço de dados)",
           "",
           f"Gerado em {painel['gerado_em']} pelo robô do painel "
           "(dados/qualidade.py). Painel INTERNO — a publicação "
           "vem com a vitrine (leaderboard).",
           "",
           "Sem nota única de vaidade: cada número abaixo traz a "
           "conta aberta e a procedência (arquivo-fonte + data). "
           "Métrica cuja base não está nos arquivos entra como "
           "**NÃO DIZ** — nunca estimada.",
           ""]
    for titulo, chaves in SECOES:
        out.append(f"## {titulo}")
        out.append("")
        for chave in chaves:
            if chave in mets:
                out.append(_linha_md(chave, mets[chave]))
        out.append("")
    cit = mets.get("citacao_por_categoria")
    if cit and not cit.get("nao_diz"):
        out.append("### Citação verbatim por categoria — a tabela")
        out.append("")
        out.append("| categoria | fatos | com citação | % |")
        out.append("|---|---|---|---|")
        base = cit.get("base", {})
        for cat, pct in cit["valor"].items():
            b = base.get(cat, {})
            out.append(f"| {cat} | {b.get('total')} | "
                       f"{b.get('com_citacao')} | {pct} |")
        out.append("")
        out.append("Leitura honesta da tabela: politica_local e "
                   "fato_estacao estão em 100% porque o portão do "
                   "empacotador exclui veredito sem citação; "
                   "preco_datado fica abaixo de 100% onde a fonte "
                   "oficial entra com fonte nomeada + data em vez "
                   "da linha de crédito; nao_diz é 0% POR DEFINIÇÃO "
                   "— a procedência do NÃO DIZ é a fonte conferida "
                   "+ a data, não uma frase. É essa categoria que "
                   "puxa o % geral ("
                   f"{_fmt((mets.get('citacao_cobertura') or {}).get('valor'))}%) "
                   "pra baixo sem ser defeito.")
        out.append("")
    return "\n".join(out)


def main():
    base = Path(__file__).resolve().parent
    raiz = base.parent
    painel = montar(raiz)
    erros = validar_painel(painel)
    if erros:
        print(f"PAINEL: {len(erros)} erro(s) de procedência")
        for e in erros[:20]:
            print("  -", e)
        return 1
    (base / "painel-qualidade.json").write_text(
        json.dumps(painel, ensure_ascii=False, indent=1),
        encoding="utf-8")
    (base / "PAINEL.md").write_text(
        renderizar_md(painel), encoding="utf-8")
    mets = painel["metricas"]
    nd = [c for c, m in mets.items() if m.get("nao_diz")]
    print(f"PAINEL OK: {len(mets)} métricas "
          f"({len(nd)} NÃO DIZ: {nd if nd else 'nenhuma'}) — "
          "painel-qualidade.json + PAINEL.md gravados.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
