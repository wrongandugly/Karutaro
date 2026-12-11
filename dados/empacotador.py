#!/usr/bin/env python3
"""EMPACOTADOR — Peça 1 do braço de dados da Againdex (modelo Scale).

Congela o banco verificado do repositório num dataset versionado:
uma linha por fato verificado, SEMPRE com a citação verbatim quando
ela existe no banco, e com fonte + URL + data de verificação.

Fontes lidas (só leitura; nada fora de `dados/` é modificado):
  - facts.json ............ respostas por critério das leituras de
                            banhos/lugares (veredito + quote verbatim)
  - diretorio/wave-*.json . fichas das estações de estrada lidas a
                            fundo (quotes por campo; formato novo com
                            pet/shachuhaku/fechamento por veredito)
  - precos-varejo.json .... preços oficiais e-Stat (81 cidades × itens,
                            com a linha de crédito oficial verbatim)
  - indice-vida.json ...... cesta semanal (MAFF/ANRE, fontes oficiais)
  - analise/fatos/** ...... preço mínimo por pessoa das fichas de
                            hotel da sala de análise (Jalan)

Regras de honestidade (o coração do produto):
  - fato de política/fato SEM citação verbatim no banco NÃO entra —
    é contado em metricas.json como excluído, nunca maquiado;
  - NÃO DIZ entra como categoria própria: por definição não há
    citação do que a fonte não diz — a procedência é a fonte
    conferida + a data da conferência;
  - preço de estatística oficial entra com a linha de crédito
    oficial quando o arquivo a traz (e-Stat); sem ela, a procedência
    é a fonte nomeada + data (a métrica de % com citação mostra isso
    abertamente, por categoria);
  - nome de lugar que é LIXO (erro de página tipo "403 Forbidden",
    domínio, token interno, fragmento) põe o lugar inteiro em
    QUARENTENA: nada dele entra, as linhas são contadas e o nome é
    listado em metricas.json (guarda `nome_lixo`, dados/nomes.py —
    string de erro NÃO é nome de lugar, lição de 2026-12-02).
  - lugar APOSENTADO por decisão registrada (dados/exclusoes.json,
    com motivo e data — ex.: lugar pessoal retirado a pedido do
    Fabricio) também não entra: as linhas são contadas por lugar e
    listadas em metricas.json. Aposentadoria é estado reversível
    por decisão — a fonte NÃO é apagada nem editada.

Formato canônico do campo `fato` (o gerador depende dele):
    "<lugar> — <tópico>: <resposta>"
    preços: "<local> — preço de <item> em <período>: <valor>"

Zero chamada de IA/olho: código determinístico puro.
Rodar: python3 -m dados.empacotador (da raiz do repo).
"""

import json
import re
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlparse

from dados.nomes import lugar_do_fato, nome_lixo

VERSAO = "1.0"
CATEGORIAS = ("politica_local", "fato_estacao", "preco_datado", "nao_diz",
              "procedimento")

MESES_PT = {
    1: "janeiro", 2: "fevereiro", 3: "março", 4: "abril", 5: "maio",
    6: "junho", 7: "julho", 8: "agosto", 9: "setembro", 10: "outubro",
    11: "novembro", 12: "dezembro",
}

# critério do facts.json -> (tópico canônico, é política?)
TOPICOS_FACTS = {
    "tattoo": ("tatuagem", True),
    "tatuagem": ("tatuagem", True),
    "crianca": ("crianças", True),
    "criancas": ("crianças", True),
    "crianças": ("crianças", True),
    "child": ("crianças", True),
    "dog": ("cachorro no local", True),
    "dogrun": ("dog run", True),
    "car_sleep": ("dormir no carro (pernoite)", True),
    "shachuhaku": ("dormir no carro (pernoite)", True),
    "shachuu": ("dormir no carro (pernoite)", True),
    "sleep": ("dormir no carro (pernoite)", True),
    "sleeping": ("dormir no carro (pernoite)", True),
    "reserva": ("reserva", True),
    "onsen": ("onsen no local", False),
    "closed": ("fechamento", False),
    "status": ("funcionamento", False),
    "horario": ("horário", False),
    "duracao": ("duração", False),
    "best_time": ("melhor época", False),
    "access": ("acesso", False),
    "parking": ("estacionamento", False),
    "rules": ("regras", False),
    "preco": ("preço", False),
}

VEREDITO_TEXTO = {"sim": "PODE", "nao": "NÃO PODE"}

# critérios de fato (não-política): o veredito responde outra
# pergunta — "fechou?" nao = NÃO FECHOU, não "NÃO PODE".
VEREDITO_FATO = {
    "closed": {"sim": "FECHOU", "nao": "NÃO FECHOU (segue aberto)"},
    "status": {"sim": "SIM (ver citação)", "nao": "NÃO (ver citação)"},
    "onsen": {"sim": "TEM onsen", "nao": "NÃO TEM onsen"},
}


def _host(url):
    try:
        return urlparse(url or "").netloc or (url or "")
    except Exception:
        return url or ""


def _data(ts):
    return (ts or "")[:10]


def _mes_pt(rotulo):
    """'2026年10月' -> 'outubro de 2026'."""
    m = re.match(r"(\d{4})年(\d{1,2})月", rotulo or "")
    if not m:
        return rotulo or ""
    return f"{MESES_PT[int(m.group(2))]} de {m.group(1)}"


def _linha(fato, categoria, citacao, fonte, url, data):
    return {
        "fato": fato,
        "categoria": categoria,
        "citacao": citacao or "",
        "fonte": fonte or "",
        "url": url or "",
        "data_verificacao": data or "",
    }


def _registra_quarentena(quar, nome, motivo, arquivo):
    chave = (nome, arquivo)
    if all((q["nome"], q["fonte_arquivo"]) != chave for q in quar):
        quar.append({"nome": nome, "motivo": motivo,
                     "fonte_arquivo": arquivo})


def de_facts_json(raiz, stats, quar):
    linhas = []
    caminho = raiz / "facts.json"
    if not caminho.exists():
        return linhas
    entradas = json.loads(caminho.read_text(encoding="utf-8"))
    for e in entradas:
        nome = (e.get("name") or "").strip()
        url = e.get("url") or ""
        data = _data(e.get("read_at"))
        if not nome or not url or not data:
            continue
        motivo = nome_lixo(nome)
        if motivo:
            # nome-lixo (erro de página, domínio, token): NADA
            # deste lugar entra — contado e listado, nunca maquiado
            _registra_quarentena(quar, nome, motivo, "facts.json")
            stats["quarentenados_nome_lixo"] += len(
                e.get("answers") or [])
            continue
        fonte = f"site oficial ({_host(url)})"
        for a in e.get("answers") or []:
            crit = a.get("criterion") or ""
            topico, eh_politica = TOPICOS_FACTS.get(
                crit, (crit or "critério", False))
            veredito = a.get("verdict") or ""
            quote = (a.get("quote") or "").strip()
            if veredito == "nao_diz":
                linhas.append(_linha(
                    f"{nome} — {topico}: a fonte oficial não diz",
                    "nao_diz", "", fonte, url, data))
            elif veredito in VEREDITO_TEXTO:
                if not quote:
                    stats["excluidos_sem_citacao"] += 1
                    continue
                if crit == "preco":
                    categoria = "preco_datado"
                    fato = (f"{nome} — preço de banho/entrada "
                            f"em {data}: {VEREDITO_TEXTO[veredito]} "
                            f"(ver citação)")
                elif crit in VEREDITO_FATO:
                    categoria = "fato_estacao"
                    fato = (f"{nome} — {topico}: "
                            f"{VEREDITO_FATO[crit][veredito]}")
                else:
                    categoria = ("politica_local" if eh_politica
                                 else "fato_estacao")
                    fato = (f"{nome} — {topico}: "
                            f"{VEREDITO_TEXTO[veredito]} (ver citação)")
                linhas.append(_linha(fato, categoria, quote,
                                      fonte, url, data))
    return linhas


def de_waves(raiz, stats, quar):
    linhas = []
    for caminho in sorted((raiz / "diretorio").glob("wave-*.json")):
        onda = json.loads(caminho.read_text(encoding="utf-8"))
        data_onda = _data(onda.get("gerado_em"))
        for st in onda.get("stations") or []:
            nome = (st.get("name") or "").strip()
            url = st.get("source") or ""
            data = _data(st.get("lido_em")) or data_onda
            if not nome or not url or not data:
                continue
            # a estação emite pra uma lista local: se o nome for
            # lixo, a estação inteira cai em quarentena (contada)
            motivo = nome_lixo(nome)
            linhas_st = []
            fonte = f"site oficial da estação ({_host(url)})"
            quotes = st.get("quotes") or {}

            def emite(topico, texto, categoria, citacao):
                if not (citacao or "").strip():
                    stats["excluidos_sem_citacao"] += 1
                    return
                linhas_st.append(_linha(
                    f"{nome} — {topico}: {texto}", categoria,
                    citacao.strip(), fonte, url, data))

            # --- formato novo: pet / shachuhaku / fechamento ---
            pet = st.get("pet")
            if isinstance(pet, dict) and pet.get("verdict"):
                v = pet["verdict"]
                if v == "nao_diz":
                    linhas_st.append(_linha(
                        f"{nome} — cachorro (pet): "
                        "a fonte oficial não diz",
                        "nao_diz", "", fonte, url, data))
                elif v in VEREDITO_TEXTO:
                    emite("cachorro (pet)", VEREDITO_TEXTO[v],
                          "politica_local", pet.get("quote"))
            sh = st.get("shachuhaku")
            if isinstance(sh, str) and sh:
                if sh == "nao_diz":
                    linhas_st.append(_linha(
                        f"{nome} — dormir no carro (pernoite): "
                        "a fonte oficial não diz",
                        "nao_diz", "", fonte, url, data))
                elif sh in VEREDITO_TEXTO:
                    emite("dormir no carro (pernoite)",
                          VEREDITO_TEXTO[sh], "politica_local",
                          quotes.get("car_sleep"))
            fec = st.get("fechamento")
            if isinstance(fec, dict) and fec.get("verdict"):
                v = fec["verdict"]
                if v == "nao_diz":
                    linhas_st.append(_linha(
                        f"{nome} — fechamento definitivo: "
                        "a fonte oficial não diz",
                        "nao_diz", "", fonte, url, data))
                elif v in VEREDITO_FATO["closed"]:
                    # B1: nas ondas, `nao` responde "fechou
                    # definitivamente? NÃO" — reusar a tabela
                    # VEREDITO_FATO (a mesma de de_facts_json),
                    # nunca um mapeamento local invertido.
                    emite("fechamento definitivo",
                          VEREDITO_FATO["closed"][v],
                          "fato_estacao", fec.get("quote"))

            # --- campos clássicos com quote verbatim ---
            banho = st.get("banho") or {}
            if banho.get("tem") is not None and quotes.get("banho"):
                detalhe = banho.get("tipo") or ""
                texto = "TEM banho" if banho["tem"] else "NÃO TEM banho"
                if detalhe:
                    texto += f" ({detalhe})"
                emite("banho no local", texto, "fato_estacao",
                      quotes.get("banho"))
            if banho.get("preco") and quotes.get("preco"):
                linhas_st.append(_linha(
                    f"{nome} — preço de banho em {data}: "
                    f"{banho['preco']}",
                    "preco_datado", quotes["preco"].strip(),
                    fonte, url, data))
            if st.get("especialidade") and quotes.get("especialidade"):
                emite("especialidade", st["especialidade"],
                      "fato_estacao", quotes.get("especialidade"))
            if st.get("cenario") and quotes.get("cenario"):
                emite("cenário", st["cenario"], "fato_estacao",
                      quotes.get("cenario"))
            if st.get("hours") and quotes.get("hours"):
                emite("horário de funcionamento", st["hours"],
                      "fato_estacao", quotes.get("hours"))

            if motivo:
                _registra_quarentena(quar, nome, motivo,
                                     caminho.name)
                stats["quarentenados_nome_lixo"] += len(linhas_st)
            else:
                linhas.extend(linhas_st)
    return linhas


def de_precos_varejo(raiz, stats, quar):
    linhas = []
    caminho = raiz / "precos-varejo.json"
    if not caminho.exists():
        return linhas
    for e in json.loads(caminho.read_text(encoding="utf-8")):
        periodo = _mes_pt(e.get("mes"))
        data = _data((e.get("coletado_em") or "").replace(" JST", ""))
        fonte = e.get("fonte") or ""
        if e.get("tabela"):
            fonte += f" (tabela {e['tabela']})"
        citacao = (e.get("credito") or "").strip()

        def preco(cidade, item, valor, unidade):
            rotulo = item + (f" ({unidade})" if unidade else "")
            linhas.append(_linha(
                f"{cidade} — preço de {rotulo} em {periodo}: "
                f"¥{valor:,.0f}",
                "preco_datado", citacao, fonte, "", data))

        area = e.get("area") or ""
        unidades = {}
        for p in e.get("precos") or []:
            unidades[p.get("item")] = p.get("unidade")
            if p.get("preco_yen") is None:
                # B42b: item sem preço na área é pulado, como
                # já acontecia no laço das cidades — formatar
                # ¥None derrubaria o empacotador inteiro.
                continue
            if area:
                preco(area, p.get("item"), p.get("preco_yen"),
                      p.get("unidade"))
        for cidade, itens in (e.get("cidades") or {}).items():
            for item, valor in itens.items():
                if valor is None:
                    continue
                preco(cidade, item, valor, unidades.get(item))
    return linhas


def de_indice_vida(raiz, stats, quar):
    linhas = []
    caminho = raiz / "indice-vida.json"
    if not caminho.exists():
        return linhas
    for e in json.loads(caminho.read_text(encoding="utf-8")):
        data = _data((e.get("coletado_em") or "").replace(" JST", ""))
        arroz = e.get("arroz") or {}
        fonte_arroz = arroz.get("fonte") or ""
        semana = arroz.get("semana") or ""
        for chave, rotulo in (("preco_5kg", "arroz 5kg"),
                              ("marca_5kg", "arroz de marca 5kg"),
                              ("mistura_5kg", "arroz mistura 5kg")):
            if arroz.get(chave) is not None:
                linhas.append(_linha(
                    f"Japão (nacional) — preço de {rotulo} "
                    f"em {semana}: ¥{arroz[chave]:,.0f}",
                    "preco_datado", "", fonte_arroz, "", data))
        comb = e.get("combustivel_saitama") or {}
        fonte_comb = comb.get("fonte") or ""
        lev = comb.get("levantamento") or ""
        for chave, rotulo in (("gasolina_l", "gasolina (1L)"),
                              ("diesel_l", "diesel (1L)"),
                              ("haioku_l", "gasolina premium (1L)"),
                              ("lampiao_18l", "querosene (18L)"),
                              ("lampiao_entrega_18l",
                               "querosene entregue (18L)")):
            if comb.get(chave) is not None:
                linhas.append(_linha(
                    f"Saitama — preço de {rotulo} em {lev}: "
                    f"¥{comb[chave]:,.1f}",
                    "preco_datado", "", fonte_comb, "", data))
    return linhas


def de_hoteis(raiz, stats, quar):
    linhas = []
    base = raiz / "analise" / "fatos"
    if not base.exists():
        return linhas
    for caminho in sorted(base.glob("*/*.json")):
        d = json.loads(caminho.read_text(encoding="utf-8"))
        ota = d.get("ota") or {}
        candidatos = [((ota.get(k) or {}).get("nome") or "").strip()
                      for k in ("jalan", "rakuten")]
        nome = next((n for n in candidatos
                     if n and not nome_lixo(n)), None)
        preco = d.get("preco_min_pessoa")
        data = _data(d.get("gerado_em"))
        if not nome or not preco or not data:
            lixo = next((n for n in candidatos
                         if n and nome_lixo(n)), None)
            if nome is None and lixo and preco and data:
                # a ficha existe, mas todo nome candidato é lixo:
                # quarentena contada, ficha fora do dataset
                _registra_quarentena(
                    quar, lixo, nome_lixo(lixo),
                    f"analise/fatos/{caminho.parent.name}/"
                    f"{caminho.name}")
                stats["quarentenados_nome_lixo"] += 1
            continue
        ano, mes = int(data[:4]), int(data[5:7])
        periodo = f"{MESES_PT[mes]} de {ano}"
        url = ((d.get("banda") or {}).get("fonte_url")) or ""
        linhas.append(_linha(
            f"{nome} — preço de hospedagem (mínimo por pessoa) "
            f"em {periodo}: ¥{preco:,.0f}",
            "preco_datado", "", d.get("preco_fonte") or "Jalan",
            url, data))
    return linhas


def de_procedimentos(raiz, stats, quar):
    """Família procedimentos/ (Piloto 'Chegar e Morar', 2026-12-03):
    fatos estruturados de procedimento público lidos de página
    oficial (órgão nacional ou prefeitura), um registro por campo
    (prazo, onde, documentos, taxa...) em procedimentos/fatos.json.

    Regras da família (as mesmas do banco):
      - veredito 'nao_diz' (a fonte conferida não diz o campo)
        entra como categoria nao_diz — no nível local, é o veredito
        em camadas: o quadro nacional fica intacto e o detalhe da
        cidade é NÃO DIZ, nunca fundido nem chutado;
      - fato afirmado SEM citação verbatim é excluído e contado
        (stats['excluidos_sem_citacao']) — nunca maquiado;
      - registro sem órgão/url/data é ignorado (procedência é
        obrigatória, como em todas as fontes do empacotador).
    """
    linhas = []
    caminho = raiz / "procedimentos" / "fatos.json"
    if not caminho.exists():
        return linhas
    registros = json.loads(caminho.read_text(encoding="utf-8"))
    for r in registros:
        orgao = (r.get("orgao") or "").strip()
        proc = (r.get("procedimento") or "").strip()
        campo = (r.get("campo") or "").strip()
        url = r.get("url") or ""
        data = _data(r.get("data_verificacao"))
        if not orgao or not proc or not campo or not url or not data:
            continue
        fonte = r.get("fonte") or f"site oficial ({_host(url)})"
        rotulo = (r.get("rotulo") or "").strip()
        nome_proc = f"{proc} ({rotulo})" if rotulo else proc
        if r.get("veredito") == "nao_diz":
            linhas.append(_linha(
                f"{orgao} — {nome_proc} — {campo}: "
                "a fonte oficial não diz",
                "nao_diz", "", fonte, url, data))
            continue
        citacao = (r.get("citacao") or "").strip()
        valor = (r.get("valor") or "").strip()
        if not citacao or not valor:
            stats["excluidos_sem_citacao"] += 1
            continue
        linhas.append(_linha(
            f"{orgao} — {nome_proc} — {campo}: {valor}",
            "procedimento", citacao, fonte, url, data))
    return linhas


# campo da ficha de banho -> tópico canônico (política local)
TOPICOS_BANHOS = {
    "day_use": "banho sem hospedagem (day use)",
    "tatuagem": "tatuagem",
    "banho_privativo": "banho privativo",
    "chuveiro": "chuveiro",
    "sala_privativa": "sala privativa",
    "funcionamento_24h": "funcionamento 24 horas",
}
VEREDITO_BANHO = {"PODE": "PODE", "NAO_PODE": "NÃO PODE",
                  "PODE_COM_CONDICAO": "PODE COM CONDIÇÃO (ver citação)"}


def de_banhos(raiz, stats, quar):
    """Fichas de banhos/cafés (banhos/fichas/*.json): só camada
    OFICIAL com trecho verbatim vira política; NAO_DIZ vira
    nao_diz. SEGUNDO_A_FONTE fica fora do dataset (camada
    rotulada é vitrine, não gabarito)."""
    linhas = []
    pasta = raiz / "banhos" / "fichas"
    if not pasta.exists():
        return linhas
    for caminho in sorted(pasta.glob("*.json")):
        try:
            d = json.loads(caminho.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        nome = (d.get("nome") or "").strip()
        if not nome or nome_lixo(nome):
            continue
        for campo, topico in TOPICOS_BANHOS.items():
            v = (d.get("ficha") or {}).get(campo)
            if not isinstance(v, dict):
                continue
            veredito = v.get("veredito") or ""
            url = v.get("url") or ""
            data = _data(v.get("data") or d.get("gerado_em"))
            trecho = (v.get("trecho") or "").strip()
            if not url or not data:
                continue
            fonte = f"site oficial ({_host(url)})"
            if veredito == "NAO_DIZ":
                linhas.append(_linha(
                    f"{nome} — {topico}: a fonte oficial não diz",
                    "nao_diz", "", fonte, url, data))
            elif (veredito in VEREDITO_BANHO
                  and v.get("camada") == "OFICIAL"):
                if not trecho:
                    stats["excluidos_sem_citacao"] += 1
                    continue
                linhas.append(_linha(
                    f"{nome} — {topico}: {VEREDITO_BANHO[veredito]}",
                    "politica_local", trecho, fonte, url, data))
    return linhas


FONTES = (de_facts_json, de_waves, de_precos_varejo,
          de_indice_vida, de_hoteis, de_procedimentos, de_banhos)


def _carrega_exclusoes(raiz):
    """Lugares aposentados por decisão registrada
    (dados/exclusoes.json): lista de {lugar, padroes, motivo, data}.
    Arquivo ausente ou ilegível = nenhuma aposentadoria (o dataset
    nasce completo) — a aposentadoria é sempre explícita."""
    caminho = raiz / "dados" / "exclusoes.json"
    if not caminho.exists():
        return []
    try:
        bruto = json.loads(caminho.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    if not isinstance(bruto, dict):
        return []
    return [e for e in bruto.get("lugares", [])
            if isinstance(e, dict) and e.get("lugar")]


def _aposentado_de(linha, excl):
    """Devolve o registro de aposentadoria do lugar da linha, ou
    None. O casamento é no SEGMENTO DO LUGAR do fato canônico
    (nunca no texto da resposta): nome exato do lugar ou um dos
    padrões registrados contido no nome do lugar."""
    lugar = lugar_do_fato(linha["fato"])
    baixo = lugar.lower()
    for e in excl:
        if lugar == e["lugar"]:
            return e
        for p in e.get("padroes", []):
            if p and p.lower() in baixo:
                return e
    return None


# Fontes barradas no portão de termos (auditoria 2026-12-11):
# fato cuja URL é dessas fontes NÃO entra no dataset — nem no
# benchmark, amostra ou treino, que derivam dele. Registro com
# motivo+data em dados/exclusoes.json ("fontes_barradas").
HOSTS_BARRADOS = ("nifty.com", "tif.ne.jp")


def _fonte_barrada(linha):
    url = (linha.get("url") or "").lower()
    host = url.split("://", 1)[-1].split("/", 1)[0].split(":")[0]
    return any(host == h or host.endswith("." + h)
               for h in HOSTS_BARRADOS)


# --- julgamento da auditoria 2026-12-11 (dados/JULGAMENTO-
# AUDITORIA.md): três regras mecânicas novas na montagem. ---

# 1) Host conhecido de plataforma/terceiro NUNCA é "site
# oficial" da casa: enciclopédia, rede social, portal de
# review/OTA, blog de plataforma, imprensa e portal
# especializado são camada SEGUNDO A FONTE (regra da casa
# 2026-12-07). O fato fica no dataset com o rótulo honesto;
# benchmark e treino não o usam nos gabaritos "fonte
# oficial" (portão em gerador.py/treino.py). Conta oficial
# numa rede social também cai aqui: pode ser da casa, mas
# "site oficial" continua falso e a oficialidade da conta
# não foi verificada — rebaixar é o lado seguro.
# Fora desta lista de propósito (decisão de produto, não
# mecânica): portais de michi-no-eki/MLIT, associações de
# turismo e prefeituras — ver JULGAMENTO-AUDITORIA.md.
HOSTS_SEGUNDO_A_FONTE = (
    "wikipedia.org", "x.com", "twitter.com", "tabelog.com",
    "instagram.com", "facebook.com", "youtube.com", "note.com",
    "ameblo.jp", "blogspot.com", "fc2.com", "blog.jp",
    "hatenablog.com", "hatenablog.jp", "livedoor.blog",
    "blog.livedoor.jp", "wixsite.com", "jimdofree.com",
    "tiktok.com", "threads.net",
    "jalan.net", "tsplus.asahi.co.jp", "kahoku.news",
    "bus-trip.jp", "tabirai.net", "camp-go.com",
    "michikeru.com", "shachuhaku-note.com", "fxtec.info",
    "page.line.me",
)


def segundo_a_fonte(linha):
    """True se a linha é camada SEGUNDO A FONTE: rótulo já
    rebaixado ou host conhecido de plataforma/terceiro
    (defesa em profundidade pra dataset antigo)."""
    if (linha.get("fonte") or "").startswith("segundo a fonte"):
        return True
    host = _host(linha.get("url") or "").lower().split(":")[0]
    if not host:
        return False
    if "blog" in host:
        return True
    return any(host == h or host.endswith("." + h)
               for h in HOSTS_SEGUNDO_A_FONTE)


# 2) Nome colado em massa: o mesmo "lugar" com dezenas de
# URLs distintas é erro de atribuição do leitor (caso real:
# um nome gravado em 94 páginas de portal, cada uma de uma
# estação diferente via ?single_name=N). Lugar de verdade
# repete em poucas URLs (máx. legítimo observado: 8);
# procedimento/preço ficam fora da conta (órgão e cidade
# repetem legitimamente). Acima do limiar, o lugar inteiro
# sai em quarentena contada — o nome certo não se inventa,
# a linha espera releitura.
LIMIAR_URLS_NOME_EM_MASSA = 20

# 3) Citação curtíssima (<5 caracteres): só sustenta o
# veredito sozinha nos pares (citação, tópico) julgados
# suficientes; o resto é prova insuficiente (símbolo sem
# cabeçalho, título de seção, palavra vizinha) e sai
# contado, esperando releitura com trecho maior — mesmo
# destino do veredito sem citação. Token novo <5 cai fora
# até ser julgado: dúvida não vira prova.
CITACOES_CURTAS_SUFICIENTES = {
    ("年中無休", "fechamento"),
    ("年中無休", "fechamento definitivo"),
    ("年中無休", "funcionamento"),
    ("無休", "fechamento"),
    ("無休", "fechamento definitivo"),
    ("温泉施設", "onsen no local"),
    ("ペット可", "cachorro (pet)"),
    ("ペット可", "cachorro no local"),
}


def _topico_do_fato(fato):
    m = re.match(r"^.*? — (.*?):", fato or "", re.S)
    return m.group(1) if m else ""


def montar(raiz):
    """Devolve (linhas do dataset, stats de exclusão, quarentena
    de nomes-lixo: lista de {nome, motivo, fonte_arquivo})."""
    stats = Counter()
    quar = []
    linhas = []
    for fn in FONTES:
        linhas.extend(fn(raiz, stats, quar))
    # dedupe determinística por (fato, url)
    vistos = set()
    unicas = []
    for l in sorted(linhas, key=lambda x: (x["categoria"], x["fato"],
                                           x["url"])):
        chave = (l["fato"], l["url"])
        if chave in vistos:
            stats["duplicadas"] += 1
            continue
        vistos.add(chave)
        unicas.append(l)
    # aposentadoria de lugares (decisão registrada em
    # dados/exclusoes.json): nada do lugar sai no dataset — as
    # linhas são contadas por lugar e listadas em metricas.json;
    # benchmark, amostra e treino derivam do dataset e nascem
    # limpos na mesma regeneração
    # fontes barradas: expurgo na montagem (o estoque antigo
    # também sai — a regeneração não traz de volta)
    mantidas = []
    for l in unicas:
        if _fonte_barrada(l):
            stats["fontes_barradas"] += 1
        else:
            mantidas.append(l)
    unicas = mantidas
    excl = _carrega_exclusoes(raiz)
    if excl:
        mantidas = []
        for l in unicas:
            dono = _aposentado_de(l, excl)
            if dono is None:
                mantidas.append(l)
            else:
                stats["aposentados"] += 1
                stats[f"aposentado::{dono['lugar']}"] += 1
        unicas = mantidas
    # quarentena de nome colado em massa (julgamento
    # 2026-12-11): lugar com >= limiar de URLs distintas
    # nas categorias de lugar — atribuição errada em massa,
    # fora inteiro e contado, nome listado na quarentena
    urls_por_lugar = {}
    for l in unicas:
        if l["categoria"] in ("politica_local", "fato_estacao",
                              "nao_diz") and l["url"]:
            urls_por_lugar.setdefault(
                lugar_do_fato(l["fato"]), set()).add(l["url"])
    em_massa = {nome for nome, urls in urls_por_lugar.items()
                if len(urls) >= LIMIAR_URLS_NOME_EM_MASSA}
    if em_massa:
        mantidas = []
        for l in unicas:
            if lugar_do_fato(l["fato"]) in em_massa:
                stats["quarentena_nome_em_massa"] += 1
            else:
                mantidas.append(l)
        unicas = mantidas
        for nome in sorted(em_massa):
            _registra_quarentena(quar, nome, "nome_em_massa",
                                 "empacotador")
    # citação curtíssima insuficiente: fora, contada
    mantidas = []
    for l in unicas:
        cit = l["citacao"].strip()
        if (0 < len(cit) < 5 and (cit, _topico_do_fato(l["fato"]))
                not in CITACOES_CURTAS_SUFICIENTES):
            stats["citacao_curta_insuficiente"] += 1
        else:
            mantidas.append(l)
    unicas = mantidas
    # re-rotulagem SEGUNDO A FONTE: host conhecido de
    # plataforma/terceiro não é "site oficial"; o fato
    # fica, o rótulo fica honesto (e o NÃO DIZ passa a
    # dizer "a fonte consultada não diz")
    for l in unicas:
        if segundo_a_fonte(l) and l["fonte"].startswith(
                "site oficial"):
            host = _host(l["url"]).lower().split(":")[0]
            l["fonte"] = f"segundo a fonte ({host})"
            if l["fato"].endswith(": a fonte oficial não diz"):
                l["fato"] = (l["fato"][:-len("a fonte oficial "
                                              "não diz")]
                             + "a fonte consultada não diz")
            stats["segundo_a_fonte"] += 1
    return unicas, stats, quar


def metricas_de(linhas, stats, quar=()):
    total = len(linhas)
    com = sum(1 for l in linhas if l["citacao"].strip())
    por_cat = {}
    for cat in CATEGORIAS:
        sub = [l for l in linhas if l["categoria"] == cat]
        c = sum(1 for l in sub if l["citacao"].strip())
        por_cat[cat] = {
            "total": len(sub),
            "com_citacao": c,
            "pct_com_citacao": round(100.0 * c / len(sub), 1) if sub else None,
        }
    nao_diz = [l for l in linhas if l["categoria"] == "nao_diz"]
    topicos_nd = Counter()
    for l in nao_diz:
        m = re.match(r".* — (.*?):", l["fato"])
        if m:
            topicos_nd[m.group(1)] += 1
    return {
        "versao": VERSAO,
        "total_fatos": total,
        "com_citacao_verbatim": com,
        "pct_com_citacao_verbatim": round(100.0 * com / total, 1) if total else None,
        "por_categoria": por_cat,
        "nao_diz": {
            "total": len(nao_diz),
            "participacao_pct": round(100.0 * len(nao_diz) / total, 1) if total else None,
            "por_topico": dict(topicos_nd.most_common()),
            "nota": ("NÃO DIZ não tem citação por definição: a "
                     "procedência é a fonte oficial conferida + a "
                     "data da conferência, gravadas em cada linha."),
        },
        "por_fonte": dict(Counter(l["fonte"] for l in linhas).most_common()),
        "excluidos_sem_citacao": stats.get("excluidos_sem_citacao", 0),
        "fontes_barradas_linhas_excluidas": stats.get("fontes_barradas", 0),
        "duplicadas_removidas": stats.get("duplicadas", 0),
        "quarentena_nome_em_massa": {
            "linhas_excluidas": stats.get(
                "quarentena_nome_em_massa", 0),
            "limiar_urls_distintas": LIMIAR_URLS_NOME_EM_MASSA,
            "nomes": [q["nome"] for q in quar
                      if q["motivo"] == "nome_em_massa"],
            "nota": ("Mesmo nome de lugar em dezenas de URLs "
                     "distintas = atribuição errada em massa do "
                     "leitor (julgamento 2026-12-11): o lugar "
                     "sai inteiro, contado e listado, esperando "
                     "releitura — o nome certo não se inventa."),
        },
        "citacao_curta_insuficiente": {
            "linhas_excluidas": stats.get(
                "citacao_curta_insuficiente", 0),
            "nota": ("Citação com menos de 5 caracteres fora "
                     "dos pares (citação, tópico) julgados "
                     "suficientes não sustenta o veredito "
                     "sozinha: linha fora, contada, esperando "
                     "releitura com trecho maior."),
        },
        "segundo_a_fonte": {
            "linhas": stats.get("segundo_a_fonte", 0),
            "nota": ("Linhas de host conhecido de plataforma/"
                     "terceiro (Wikipedia, X, Tabelog, blogs, "
                     "imprensa, OTA...) re-rotuladas de 'site "
                     "oficial' pra camada SEGUNDO A FONTE: o "
                     "fato fica no dataset com rótulo honesto; "
                     "benchmark e treino não o usam nos "
                     "gabaritos de fonte oficial."),
        },
        "quarentena_nomes_lixo": {
            "linhas_excluidas": stats.get(
                "quarentenados_nome_lixo", 0),
            "nomes": list(quar),
            "nota": ("Nome que é erro de página (ex.: '403 "
                     "Forbidden'), domínio, token interno ou "
                     "fragmento NÃO é nome de lugar: a linha é "
                     "excluída, contada e o nome listado aqui — "
                     "nunca publicada, nunca 'corrigada' por "
                     "chute. Guarda: dados/nomes.py (nome_lixo)."),
        },
        "lugares_aposentados": {
            "total_linhas_excluidas": stats.get("aposentados", 0),
            "lugares": [
                {
                    "lugar": e["lugar"],
                    "motivo": e.get("motivo", ""),
                    "data": e.get("data", ""),
                    "linhas_excluidas": stats.get(
                        f"aposentado::{e['lugar']}", 0),
                }
                for e in _carrega_exclusoes(
                    Path(__file__).resolve().parent.parent)
            ],
            "nota": ("Lugar aposentado por decisão registrada "
                     "(dados/exclusoes.json): nada dele entra no "
                     "dataset — nem, por consequência, no benchmark, "
                     "na amostra ou nos pares de treino. É estado "
                     "com motivo e data, reversível por decisão; a "
                     "fonte não é apagada."),
        },
        "nota_geral": ("Preços de estatística oficial (e-Stat/MAFF/ANRE) "
                       "trazem a linha de crédito oficial como citação "
                       "quando o arquivo-fonte a registra; os demais "
                       "trazem fonte nomeada + data como procedência, "
                       "e isso aparece no % com citação por categoria."),
    }


def _hoje_jst():
    return datetime.now(timezone(timedelta(hours=9))).strftime("%Y-%m-%d")


def main():
    raiz = Path(__file__).resolve().parent.parent
    saida = raiz / "dados"
    linhas, stats, quar = montar(raiz)
    with open(saida / "dataset-v1.jsonl", "w", encoding="utf-8") as f:
        for l in linhas:
            f.write(json.dumps(l, ensure_ascii=False) + "\n")
    mets = metricas_de(linhas, stats, quar)
    (saida / "metricas.json").write_text(
        json.dumps(mets, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    por_cat = mets["por_categoria"]
    changelog = (
        "# Changelog — dataset Againdex (braço de dados)\n\n"
        f"## v{VERSAO} — {_hoje_jst()}\n\n"
        f"- {mets['total_fatos']} fatos verificados exportados do "
        "banco da frota (facts.json, ondas do diretório, preços "
        "oficiais e-Stat/MAFF/ANRE, fichas de hotel da análise).\n"
        f"- Com citação verbatim: {mets['com_citacao_verbatim']} "
        f"({mets['pct_com_citacao_verbatim']}%).\n"
        + "".join(
            f"- {cat}: {por_cat[cat]['total']} fatos.\n"
            for cat in CATEGORIAS)
        + f"- NÃO DIZ (a fonte oficial não diz): "
          f"{mets['nao_diz']['total']} — categoria deliberada, "
          "mede a honestidade do banco e vira a categoria-armadilha "
          "do benchmark.\n"
        f"- Excluídos por falta de citação verbatim no banco: "
        f"{mets['excluidos_sem_citacao']} (contados, nunca maquiados).\n"
        f"- Quarentena de nomes-lixo (erro de página/domínio/token "
        f"no lugar do nome do lugar): "
        f"{mets['quarentena_nomes_lixo']['linhas_excluidas']} linhas "
        f"excluídas, nomes listados em metricas.json — guarda "
        f"`nome_lixo` (dados/nomes.py), lição de 2026-12-02.\n"
        + ("".join(
            f"- Lugar aposentado por decisão registrada: "
            f"{a['lugar']} — {a['linhas_excluidas']} linha(s) fora "
            f"({a['motivo']}, {a['data']}).\n"
            for a in mets["lugares_aposentados"]["lugares"]
            if a["linhas_excluidas"]))
    )
    (saida / "CHANGELOG.md").write_text(changelog, encoding="utf-8")
    print(f"dataset-v1: {mets['total_fatos']} fatos | "
          f"com citação {mets['com_citacao_verbatim']} "
          f"({mets['pct_com_citacao_verbatim']}%) | "
          f"excluídos sem citação: {mets['excluidos_sem_citacao']}")
    for cat in CATEGORIAS:
        print(f"  {cat}: {por_cat[cat]['total']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
