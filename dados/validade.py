#!/usr/bin/env python3
"""ROBÔ DE VALIDADE — o varredor de frescor do braço de dados.

Detecta informação antiga, página alterada e evidência que
precisa ser revisitada. Varre `dados/dataset-v1.jsonl` (cada fato
já carrega `data_verificacao`, `fonte`, `url`, `categoria` —
procedência gravada pelo empacotador) e publica
`dados/validade.json`:

  - contagens por categoria e por estado (fresco / vencendo /
    vencido), % do banco dentro da validade, o fato mais antigo;
  - a FILA DE REVISITA: os fatos vencidos, ordenados (página
    alterada primeiro, depois o mais vencido, desempate pela
    janela mais curta = o que apodrece mais rápido);
  - fatos sem `data_verificacao` utilizável como classe de
    problema própria — nunca tratados como frescos em silêncio.

REGRA DE LINGUAGEM (inquebrável neste robô): "vencido" significa
PRECISA REVISITAR — nunca "errado". Fato vencido continua no
dataset, sinalizado; nada é apagado nem rebaixado por idade. A
validade mede frescor da evidência, não verdade: a página pode
não ter mudado nada desde a leitura.

JANELA DE VALIDADE POR CATEGORIA (configuração declarada —
mudar é editar esta tabela):
  - preco_datado .... 30 dias. Preço é o fato que mais apodrece:
    coleta oficial é semanal/mensal; com 30 dias sem reconferir,
    o preço já não representa a prateleira.
  - politica_local .. 180 dias. Regra de lugar (tatuagem, pet,
    pernoite) muda com temporada e gestão; 6 meses é o ciclo
    honesto de reconferência.
  - nao_diz ......... 180 dias. NÃO DIZ também vence: a fonte
    pode passar a dizer. O vigia do Karutaro já provou um NÃO
    DIZ virando PODE quando a página atualizou — silêncio de
    fonte tem prazo igual ao da política.
  - fato_estacao .... 365 dias. Fato estrutural de estação
    (especialidade, cenário, existência de instalação) muda
    devagar; 1 ano acompanha o ciclo das ondas do diretório.
  - categoria fora da tabela: janela mais conservadora
    (30 dias) + sinalizada no relatório — nunca um prazo
    folgado inventado.

"Vencendo" = último 20% da janela: ainda vale, mas a revisita
já pode entrar no planejamento.

DETECÇÃO DE PÁGINA ALTERADA: para fatos da fila cuja URL está
no cache de portais da frota (`cache-portais.json`, via
`cache_paginas`), busca a página viva com o buscador da própria
frota (`mapa_sites.buscar_html`), re-extrai a tabela com o
extrator da frota (`mapa_sites.pares_por_nome`) e compara a
assinatura (sha256 do payload canônico — a mesma fórmula do
`cache_paginas`) com a assinatura guardada. Diferente =
`pagina_alterada: true` e o item pula pra frente da fila.
Sem cache, falha de busca ou teto de buscas atingido =
`pagina_alterada: null` com o motivo gravado — nunca chute.
Teto de buscas ao vivo por corrida: CAP_BUSCAS_AO_VIVO, com
pausa de educação entre elas; a fila é processada do mais
vencido pro menos, então o teto é gasto onde mais importa.

COBERTURA HONESTA DO CACHE (2026-12-02): o `cache-portais.json`
guarda tabelas extraídas de páginas-ÍNDICE de portais (hoje:
1 entrada), NÃO o texto das páginas das estações. As URLs dos
fatos do dataset quase nunca estão nesse cache — a detecção
nasce pronta, mas hoje devolve `sem_cache` para praticamente
toda a fila. Ela acende sozinha quando o cache cobrir as
páginas-fonte (ou quando a caça passar a gravar assinatura de
página na leitura — passo futuro, fora deste robô).

A fila de revisita é uma SAÍDA: este robô não muda o
comportamento da caça. Ligar a fila às prioridades da caça é o
passo de ativação, depois do prazo das estações (2026-12-04).

Determinístico; busca de página é fetch comum (urllib), zero
olho/IA. Rodar: python3 -m dados.validade (da raiz do repo).
Roda no workflow dados.yml a cada push do braço e na agenda
semanal de segunda 09:00 JST.
"""

import hashlib
import json
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

JST = timezone(timedelta(hours=9))

# ---------- configuração declarada ----------

JANELAS_DIAS = {
    "preco_datado": 30,
    "politica_local": 180,
    "nao_diz": 180,
    "fato_estacao": 365,
    "procedimento": 365,
}
JANELA_DESCONHECIDA_DIAS = 30   # fora da tabela: a mais curta
FRACAO_VENCENDO = 0.8           # último 20% da janela

# VENCIMENTO FISCAL (regra nova da família procedimentos,
# 2026-12-03): categorias listadas aqui vencem TAMBÉM na virada
# do ano fiscal japonês (1º de abril), mesmo dentro da janela —
# procedimento público muda na virada do ano fiscal, então o
# prazo efetivo é min(verificação + janela, próximo 1º de abril).
VENCIMENTO_FISCAL = {
    "procedimento": (4, 1),     # (mês, dia) = 1º de abril
}
CAP_BUSCAS_AO_VIVO = 20         # teto de fetches por corrida
PAUSA_BUSCA_SEG = 1.0           # educação entre fetches


def janela_de(categoria):
    """(dias, conhecida?) — categoria fora da tabela ganha a
    janela mais conservadora e é sinalizada, nunca um prazo
    folgado inventado."""
    if categoria in JANELAS_DIAS:
        return JANELAS_DIAS[categoria], True
    return JANELA_DESCONHECIDA_DIAS, False


def classificar(idade_dias, janela_dias):
    """fresco / vencendo (último 20% da janela) / vencido."""
    if idade_dias >= janela_dias:
        return "vencido"
    if idade_dias >= FRACAO_VENCENDO * janela_dias:
        return "vencendo"
    return "fresco"


def _proximo_marco_fiscal(dv, mes, dia):
    """Primeiro (mês, dia) ESTRITAMENTE depois de dv — a virada
    do ano fiscal seguinte à verificação."""
    from datetime import date as _date
    cand = _date(dv.year, mes, dia)
    if cand <= dv:
        cand = _date(dv.year + 1, mes, dia)
    return cand


def prazo_efetivo(dv, categoria):
    """Data-limite de validade do fato verificado em dv:
    min(verificação + janela da categoria, próximo marco fiscal
    da categoria, se houver). Devolve (limite, janela_efetiva_dias).
    Categoria sem marco fiscal: limite = verificação + janela."""
    janela, _ = janela_de(categoria)
    from datetime import timedelta as _td
    limite = dv + _td(days=janela)
    if categoria in VENCIMENTO_FISCAL:
        marco = _proximo_marco_fiscal(
            dv, *VENCIMENTO_FISCAL[categoria])
        if marco < limite:
            limite = marco
    return limite, (limite - dv).days


def _parse_data(texto):
    """YYYY-MM-DD estrito -> date, ou None (sem data utilizável)."""
    if not texto or not isinstance(texto, str):
        return None
    try:
        return datetime.strptime(texto.strip(), "%Y-%m-%d").date()
    except ValueError:
        return None


# ---------- varredura de vencimento ----------

def varrer(linhas, hoje):
    """Varredura pura (sem rede): classifica cada fato pela idade
    contra a janela da categoria. Devolve contagens, o fato mais
    antigo, a classe sem-data e a fila de revisita (vencidos,
    ainda sem a detecção de página)."""
    cont = {"fresco": 0, "vencendo": 0, "vencido": 0,
            "sem_data_verificacao": 0}
    por_cat = {}
    desconhecidas = set()
    sem_data = []
    fila = []
    mais_antigo = None

    for l in linhas:
        cat = l.get("categoria") or ""
        janela, conhecida = janela_de(cat)
        if not conhecida:
            desconhecidas.add(cat)
        pc = por_cat.setdefault(cat, {
            "janela_dias": janela,
            "categoria_conhecida": conhecida,
            "fresco": 0, "vencendo": 0, "vencido": 0,
            "sem_data_verificacao": 0})
        dv = _parse_data(l.get("data_verificacao"))
        if dv is None:
            # Classe de problema própria: sem data utilizável o
            # fato NÃO é tratado como fresco nem entra na fila —
            # é listado pra correção de procedência.
            cont["sem_data_verificacao"] += 1
            pc["sem_data_verificacao"] += 1
            sem_data.append({
                "fato": l.get("fato"), "categoria": cat,
                "fonte": l.get("fonte"), "url": l.get("url"),
                "data_verificacao": l.get("data_verificacao")})
            continue
        idade = (hoje - dv).days
        # prazo efetivo: categorias com marco fiscal (procedimento)
        # vencem na virada do ano fiscal, mesmo dentro da janela
        _, janela_ef = prazo_efetivo(dv, cat)
        estado = classificar(idade, janela_ef)
        cont[estado] += 1
        pc[estado] += 1
        if mais_antigo is None or dv < mais_antigo[0]:
            mais_antigo = (dv, l, idade)
        if estado == "vencido":
            fila.append({
                "fato": l.get("fato"), "categoria": cat,
                "fonte": l.get("fonte"), "url": l.get("url"),
                "data_verificacao": l.get("data_verificacao"),
                "dias_vencido": idade - janela_ef,
                "_janela": janela_ef,
                "pagina_alterada": None,
                "pagina_motivo": None})

    com_data = cont["fresco"] + cont["vencendo"] + cont["vencido"]
    pct = (round(100 * (cont["fresco"] + cont["vencendo"]) / com_data, 1)
           if com_data else None)
    # Ordem provisória da fila: mais vencido primeiro; desempate
    # pela janela mais curta (apodrece mais rápido) e pelo fato
    # (determinismo). A detecção de página reordena no fim.
    fila.sort(key=lambda i: (-i["dias_vencido"], i["_janela"],
                             str(i["fato"])))
    return {
        "total_fatos": len(linhas),
        "contagens": cont,
        "pct_dentro_da_validade": pct,
        "por_categoria": por_cat,
        "categorias_desconhecidas": sorted(desconhecidas),
        "fato_mais_antigo": (None if mais_antigo is None else {
            "fato": mais_antigo[1].get("fato"),
            "categoria": mais_antigo[1].get("categoria"),
            "fonte": mais_antigo[1].get("fonte"),
            "url": mais_antigo[1].get("url"),
            "data_verificacao":
                mais_antigo[1].get("data_verificacao"),
            "idade_dias": mais_antigo[2]}),
        "sem_data_verificacao": sem_data,
        "fila": fila,
    }


# ---------- detecção de página alterada ----------

def assinatura_payload(payload):
    """sha256 do payload canônico — a MESMA fórmula que o
    cache_paginas grava, pra assinatura ser comparável."""
    return hashlib.sha256(
        json.dumps(payload, ensure_ascii=False, sort_keys=True)
        .encode("utf-8")).hexdigest()


def _extrair_payload_portal(html, url, raiz):
    """Re-extrai a tabela de portal da página viva com o extrator
    da frota (mapa_sites.pares_por_nome), no mesmo formato que o
    cache_paginas gravou: [[nome_norm, href, texto], ...]."""
    import mapa_sites
    cadastro = json.loads(
        (Path(raiz) / "cadastro-michi.json").read_text(
            encoding="utf-8"))
    host = mapa_sites._host(url)
    nomes = {mapa_sites.norm_nome(st["name"]) for st in cadastro
             if st.get("url") and mapa_sites._host(st["url"]) == host}
    return [[n, href, txt] for n, (href, txt) in
            mapa_sites.pares_por_nome(html, url, nomes).items()]


def detectar_paginas(fila, cache, buscar_html=None, extrair=None,
                     raiz=".", cap=CAP_BUSCAS_AO_VIVO,
                     pausa=PAUSA_BUSCA_SEG, dormir=time.sleep):
    """Preenche pagina_alterada/pagina_motivo nos itens da fila.

    Só busca ao vivo item cuja URL está no cache de portais —
    sem cache não há assinatura pra comparar (null + motivo,
    nunca chute). `buscar_html(url) -> html` e
    `extrair(html, url) -> payload` são injetáveis (testes);
    os padrões são os da frota (mapa_sites). Devolve o resumo
    da detecção. Ao fim, reordena a fila: página alterada
    primeiro, depois o mais vencido."""
    resumo = {"cap_buscas": cap, "verificadas": 0, "alteradas": 0,
              "inalteradas": 0, "sem_cache": 0, "falha_busca": 0,
              "cap_excedido": 0}
    if buscar_html is None:
        def buscar_html(url):  # preguiçoso: importa a frota 1 vez
            import mapa_sites
            return mapa_sites.buscar_html(url)
    if extrair is None:
        def extrair(html, url):
            return _extrair_payload_portal(html, url, raiz)
    buscas = 0
    memo = {}
    for item in fila:
        url = item.get("url") or ""
        entrada = cache.get(url)
        if entrada is None:
            item["pagina_alterada"] = None
            item["pagina_motivo"] = "sem_cache"
            resumo["sem_cache"] += 1
            continue
        if url in memo:
            item["pagina_alterada"], item["pagina_motivo"] = \
                memo[url]
            continue
        if buscas >= cap:
            item["pagina_alterada"] = None
            item["pagina_motivo"] = "cap_de_buscas"
            resumo["cap_excedido"] += 1
            continue
        if buscas > 0 and pausa:
            dormir(pausa)
        buscas += 1
        try:
            html = buscar_html(url)
            payload = extrair(html, url)
        except Exception as e:
            item["pagina_alterada"] = None
            item["pagina_motivo"] = \
                f"falha_busca: {type(e).__name__}"
            memo[url] = (None, item["pagina_motivo"])
            resumo["falha_busca"] += 1
            continue
        alterada = assinatura_payload(payload) != entrada.get("sha")
        item["pagina_alterada"] = alterada
        item["pagina_motivo"] = (
            "assinatura comparada com o cache de "
            f"{entrada.get('fetched_at')}")
        memo[url] = (alterada, item["pagina_motivo"])
        resumo["verificadas"] += 1
        resumo["alteradas" if alterada else "inalteradas"] += 1
    fila.sort(key=lambda i: (
        0 if i["pagina_alterada"] is True else 1,
        -i["dias_vencido"], i["_janela"], str(i["fato"])))
    return resumo


# ---------- montagem ----------

def montar(raiz, hoje=None, buscar_html=None, extrair=None):
    """Monta o relatório de validade do banco sob `raiz`."""
    raiz = Path(raiz)
    hoje = hoje or datetime.now(JST).date()
    linhas = [json.loads(l) for l in
              (raiz / "dados" / "dataset-v1.jsonl").read_text(
                  encoding="utf-8").splitlines() if l.strip()]
    v = varrer(linhas, hoje)

    import cache_paginas
    cache = cache_paginas.carregar(str(raiz))
    det = detectar_paginas(v["fila"], cache,
                           buscar_html=buscar_html, extrair=extrair,
                           raiz=raiz)
    det["entradas_no_cache_portais"] = len(cache)
    det["nota"] = (
        "Detecção só roda em fato da fila com URL no cache de "
        "portais (cache-portais.json guarda tabelas de páginas-"
        "índice de portais, não as páginas das estações) — sem "
        "cache, pagina_alterada é null com motivo, nunca chute.")

    fila = [{k: item[k] for k in (
        "fato", "categoria", "fonte", "url", "data_verificacao",
        "dias_vencido", "pagina_alterada", "pagina_motivo")}
        for item in v["fila"]]

    return {
        "robo": "validade",
        "gerado_em": datetime.now(JST).isoformat(timespec="seconds"),
        "referencia": hoje.isoformat(),
        "regra": "vencido = precisa revisitar, NUNCA 'errado': "
                 "fato vencido continua no dataset, sinalizado; "
                 "a validade mede o frescor da evidência, não a "
                 "verdade do fato.",
        "janelas_dias": dict(JANELAS_DIAS),
        "janela_categoria_desconhecida_dias":
            JANELA_DESCONHECIDA_DIAS,
        "total_fatos": v["total_fatos"],
        "contagens": v["contagens"],
        "pct_dentro_da_validade": v["pct_dentro_da_validade"],
        "por_categoria": v["por_categoria"],
        "categorias_desconhecidas": v["categorias_desconhecidas"],
        "fato_mais_antigo": v["fato_mais_antigo"],
        "sem_data_verificacao": v["sem_data_verificacao"],
        "deteccao_paginas": det,
        "fila_revisita": fila,
        "ativacao": "A fila de revisita é uma SAÍDA deste robô: "
                    "ligar a fila às prioridades da caça é o "
                    "passo de ativação, depois do prazo das "
                    "estações (2026-12-04). Nada aqui muda o "
                    "comportamento da caça.",
    }


def main():
    base = Path(__file__).resolve().parent
    raiz = base.parent
    try:
        rel = montar(raiz)
    except (OSError, ValueError) as e:
        print(f"VALIDADE: dataset ilegível: {e}")
        return 1
    (base / "validade.json").write_text(
        json.dumps(rel, ensure_ascii=False, indent=1),
        encoding="utf-8")
    c = rel["contagens"]
    d = rel["deteccao_paginas"]
    print(f"VALIDADE OK (referência {rel['referencia']}): "
          f"{rel['total_fatos']} fatos — fresco {c['fresco']} · "
          f"vencendo {c['vencendo']} · vencido {c['vencido']} · "
          f"sem data {c['sem_data_verificacao']} · "
          f"dentro da validade {rel['pct_dentro_da_validade']}% · "
          f"fila de revisita {len(rel['fila_revisita'])} "
          f"(páginas verificadas {d['verificadas']}, "
          f"alteradas {d['alteradas']}, sem cache "
          f"{d['sem_cache']}) — validade.json gravado. "
          "Vencido = precisa revisitar, não 'errado'.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
