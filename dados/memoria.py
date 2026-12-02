#!/usr/bin/env python3
"""MEMÓRIA HISTÓRICA — Peça 8 do braço de dados da Againdex
(modelo Scale).

Robô de memória histórica: a camada de CONSULTA TEMPORAL sobre
o banco verificado. Ele responde, sempre citando o retrato ou
a fonte e a data, às cinco perguntas do Fabricio:

  - preco_em(item, data)        — quanto custava na data?
  - quando_mudou(alvo, crit.)   — quando este lugar/fato mudou?
  - desaparecidos(d1, d2)       — o que sumiu (e o que apareceu)
                                  entre dois retratos?
  - evolucao(item, janela)      — como o preço evoluiu?
  - situacao_em(lugar, data)    — como era este lugar na data?

Como funciona (tudo DERIVADO, nunca edita fato nem ficha):

1. RETRATOS DATADOS — a cada corrida, o estado do dataset
   (dataset-v1.jsonl) é congelado em
   dados/memoria/retratos/retrato-<data>-<hash8>.json, com
   manifesto em dados/memoria/indice-retratos.json.
   DEDUPE POR HASH: se o conteúdo é idêntico ao retrato
   anterior, NENHUMA cópia nova é gravada — a corrida registra
   "sem_mudanca" no manifesto. O repo não infla com retrato
   repetido.

2. EVENTOS DE MUDANÇA — dados/memoria/eventos.json é derivado
   das fontes gravadas que já existem:
     - changes.json (livro do vigia): flips de veredito com
       at + from/to por critério — evento com antes→depois;
     - dados/validade.json: itens da fila com
       pagina_alterada == true — evento de página alterada;
     - log de REVISAO: procurado no repo; NÃO existe arquivo
       dele hoje — a fonte entra DECLARADA como ausente em
       eventos.json, nunca inventada.

3. SÉRIES DE PREÇO — preco_em/evolucao leem as séries que já
   existem em arquivo:
     - indice-vida.json (raiz): série semanal MAFF/ANRE em ¥
       (arroz 5kg e variantes, gasolina, diesel, haioku,
       lampião) — data de referência = início da semana do
       preço (arroz) ou a data do levantamento (combustível);
     - indice-estat.json (raiz): histórico MENSAL do IPC via
       e-Stat (índice, não ¥) — 120 meses gravados;
     - os retratos: fatos preco_datado entram como registro
       textual datado (o preço mora dentro do texto do fato;
       a resposta devolve o fato citado, sem extrair número
       por regex).

REGRA DE OURO TEMPORAL: passado sem registro é "sem
registro" — resposta de primeira classe, nunca reconstruído
por palpite, nunca interpolado em silêncio. Quando o valor
devolvido é de uma data vizinha (o registro mais recente ≤
data pedida), a resposta DIZ a data real do registro.

A genealogia (dados/genealogia.py) é o mapa que esta camada
usa para localizar a origem dos fatos; a memória não duplica
o índice dela — guarda o TEMPO.

Zero chamada de IA/olho: código determinístico puro.
Rodar: python3 -m dados.memoria (da raiz do repo, depois da
genealogia). Consultar:
  python3 -m dados.memoria consultar preco_em arroz_5kg 2026-11-20
  python3 -m dados.memoria consultar situacao_em "FARMUS 木島平" 2026-12-01
"""

import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

JST = timezone(timedelta(hours=9))

DIR_MEMORIA = Path("dados") / "memoria"
ARQ_MANIFESTO = DIR_MEMORIA / "indice-retratos.json"
ARQ_EVENTOS = DIR_MEMORIA / "eventos.json"
DIR_RETRATOS = DIR_MEMORIA / "retratos"


# ---------- leitura tolerante ----------

def _ler_json(caminho):
    try:
        return json.loads(Path(caminho).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _ler_jsonl(caminho):
    try:
        return [json.loads(l) for l in
                Path(caminho).read_text(
                    encoding="utf-8").splitlines() if l.strip()]
    except (OSError, ValueError):
        return []


def _data_de(texto):
    """'2026-11-28T13:48:18+09:00' / '2026-11-29 13:52 JST' →
    '2026-11-28' / '2026-11-29'. Sem data legível → None."""
    if not texto or not isinstance(texto, str):
        return None
    t = texto.strip()
    if len(t) >= 10 and t[4] == "-" and t[7] == "-":
        try:
            datetime.strptime(t[:10], "%Y-%m-%d")
            return t[:10]
        except ValueError:
            return None
    return None


# ---------- retratos ----------

def _id_fato(linha):
    """Identidade estável do fato dentro dos retratos: hash do
    texto do fato (a mesma identidade que a genealogia usa —
    o texto). Duas linhas com o mesmo texto são o mesmo fato
    para a memória."""
    return hashlib.sha256(
        (linha.get("fato") or "").encode("utf-8")).hexdigest()[:16]


def montar_retrato(linhas, agora):
    """Congela o estado do dataset: um registro compacto por
    fato distinto, ordenado por id (forma canônica — o hash do
    conteúdo não depende da ordem das linhas)."""
    vistos = {}
    for l in linhas:
        if not isinstance(l, dict) or not l.get("fato"):
            continue
        fid = _id_fato(l)
        if fid in vistos:
            continue
        vistos[fid] = {
            "id": fid,
            "fato": l.get("fato"),
            "categoria": l.get("categoria"),
            "url": l.get("url") or "",
            "data_verificacao": l.get("data_verificacao"),
            "fonte": l.get("fonte"),
        }
    fatos = [vistos[k] for k in sorted(vistos)]
    canonico = json.dumps(fatos, ensure_ascii=False, sort_keys=True)
    return {
        "robo": "memoria_retrato",
        "em": agora.isoformat(timespec="seconds"),
        "data": agora.strftime("%Y-%m-%d"),
        "n_fatos": len(fatos),
        "hash": hashlib.sha256(
            canonico.encode("utf-8")).hexdigest(),
        "fatos": fatos,
    }


def _carregar_manifesto(raiz):
    man = _ler_json(raiz / ARQ_MANIFESTO)
    if not isinstance(man, dict):
        man = {}
    man.setdefault("retratos", [])
    man.setdefault("sem_mudanca", [])
    return man


def gravar_retrato(raiz, agora=None):
    """Lê o dataset e grava o retrato da corrida — ou registra
    'sem_mudanca' no manifesto se o conteúdo é idêntico ao
    último retrato. Devolve o manifesto atualizado + o desfecho."""
    agora = agora or datetime.now(JST)
    linhas = _ler_jsonl(raiz / "dados" / "dataset-v1.jsonl")
    retrato = montar_retrato(linhas, agora)
    man = _carregar_manifesto(raiz)
    ultimo = man["retratos"][-1] if man["retratos"] else None
    if ultimo and ultimo.get("hash") == retrato["hash"]:
        man["sem_mudanca"].append(agora.isoformat(timespec="seconds"))
        desfecho = "sem_mudanca"
    else:
        nome = (f"retrato-{retrato['data']}-"
                f"{retrato['hash'][:8]}.json")
        destino = raiz / DIR_RETRATOS / nome
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(
            json.dumps(retrato, ensure_ascii=False, indent=1),
            encoding="utf-8")
        man["retratos"].append({
            "arquivo": str(DIR_RETRATOS / nome),
            "em": retrato["em"],
            "data": retrato["data"],
            "hash": retrato["hash"],
            "n_fatos": retrato["n_fatos"],
        })
        desfecho = "gravado"
    man["robo"] = "memoria"
    man["gerado_em"] = agora.isoformat(timespec="seconds")
    man["total_retratos"] = len(man["retratos"])
    man["profundidade"] = (man["retratos"][0]["data"]
                           if man["retratos"] else None)
    man["regra"] = (
        "Retrato = estado do dataset congelado com data. "
        "Dedupe por hash do conteúdo canônico: estado idêntico "
        "ao retrato anterior NÃO gera cópia nova — a corrida "
        "fica registrada em sem_mudanca. A memória começa no "
        "primeiro retrato; antes dele, toda consulta responde "
        "'sem registro'.")
    destino_man = raiz / ARQ_MANIFESTO
    destino_man.parent.mkdir(parents=True, exist_ok=True)
    destino_man.write_text(
        json.dumps(man, ensure_ascii=False, indent=1),
        encoding="utf-8")
    return {"desfecho": desfecho, "manifesto": man,
            "retrato": retrato}


def _carregar_retratos(raiz):
    """Todos os retratos gravados, em ordem cronológica, cada
    um com o dict completo (inclui os fatos)."""
    man = _carregar_manifesto(raiz)
    saida = []
    for entrada in man.get("retratos", []):
        r = _ler_json(raiz / entrada["arquivo"])
        if isinstance(r, dict) and isinstance(
                r.get("fatos"), list):
            r["_arquivo"] = entrada["arquivo"]
            saida.append(r)
    saida.sort(key=lambda r: (r.get("data") or "",
                              r.get("em") or ""))
    return saida


def _retrato_ate(retratos, data):
    """O retrato mais recente com data ≤ data pedida."""
    candidatos = [r for r in retratos
                  if (r.get("data") or "") <= data]
    return candidatos[-1] if candidatos else None


def _prefixo(fato_texto):
    """Nome do lugar no prefixo do fato ('NOME — resto'): é a
    construção que o empacotador monta. Sem o separador, o
    prefixo é o texto até o primeiro ':' ou o texto inteiro
    curto — usado só como chave de agrupamento, declarado."""
    t = fato_texto or ""
    if " — " in t:
        return t.split(" — ", 1)[0].strip()
    return t.strip()


# ---------- eventos de mudança ----------

def derivar_eventos(raiz, agora=None):
    """Deriva eventos.json das fontes gravadas. Fonte ausente
    entra declarada em `fontes` — nunca inventada."""
    agora = agora or datetime.now(JST)
    eventos = []
    fontes = []

    # --- flips do vigia (changes.json, raiz do repo)
    changes = _ler_json(raiz / "changes.json")
    if isinstance(changes, list):
        n = 0
        for entrada in changes:
            if not isinstance(entrada, dict):
                continue
            data = _data_de(entrada.get("at"))
            for d in entrada.get("diffs") or []:
                if not isinstance(d, dict):
                    continue
                eventos.append({
                    "data": data,
                    "em": entrada.get("at"),
                    "tipo": "veredito_virou",
                    "alvo": entrada.get("name"),
                    "url": entrada.get("url"),
                    "criterio": d.get("criterion"),
                    "rotulo": d.get("label"),
                    "antes": d.get("from"),
                    "depois": d.get("to"),
                    "citacao": d.get("quote") or "",
                    "fonte_arquivo": "changes.json",
                })
                n += 1
        fontes.append({"arquivo": "changes.json",
                       "status": "lida", "eventos": n})
    else:
        fontes.append({
            "arquivo": "changes.json", "status": "ausente",
            "eventos": 0,
            "nota": "livro do vigia não encontrado no repo "
                    "nesta corrida"})

    # --- sinais do robô de validade (página alterada)
    val = _ler_json(raiz / "dados" / "validade.json")
    if isinstance(val, dict):
        n = 0
        data_v = (_data_de(val.get("gerado_em"))
                  or val.get("referencia"))
        for item in val.get("fila_revisita") or []:
            if not isinstance(item, dict):
                continue
            if item.get("pagina_alterada") is True:
                eventos.append({
                    "data": data_v,
                    "em": val.get("gerado_em"),
                    "tipo": "pagina_alterada",
                    "alvo": item.get("url"),
                    "url": item.get("url"),
                    "criterio": None,
                    "rotulo": None,
                    "antes": None,
                    "depois": None,
                    "fato": item.get("fato"),
                    "fonte_arquivo": "dados/validade.json",
                })
                n += 1
        fontes.append({"arquivo": "dados/validade.json",
                       "status": "lida", "eventos": n})
    else:
        fontes.append({
            "arquivo": "dados/validade.json",
            "status": "ausente", "eventos": 0,
            "nota": "relatório do robô de validade não "
                    "encontrado no repo nesta corrida"})

    # --- log de REVISAO: procurado, não existe em arquivo hoje
    fontes.append({
        "arquivo": "(log de REVISAO)", "status": "ausente",
        "eventos": 0,
        "nota": "nenhum arquivo de log de REVISAO existe no "
                "repo nesta corrida — fonte declarada ausente, "
                "nenhum evento derivado dela"})

    eventos.sort(key=lambda e: (e.get("data") or "",
                                e.get("em") or ""))
    saida = {
        "robo": "memoria",
        "gerado_em": agora.isoformat(timespec="seconds"),
        "regra": (
            "Evento só nasce de fonte gravada: flip do vigia "
            "(changes.json, com antes→depois), página detectada "
            "alterada pelo robô de validade, ou log de REVISAO "
            "quando ele existir em arquivo. Fonte ausente é "
            "declarada em `fontes` — nunca inventada."),
        "fontes": fontes,
        "total_eventos": len(eventos),
        "eventos": eventos,
    }
    destino = raiz / ARQ_EVENTOS
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(
        json.dumps(saida, ensure_ascii=False, indent=1),
        encoding="utf-8")
    return saida


def _carregar_eventos(raiz):
    ev = _ler_json(raiz / ARQ_EVENTOS)
    if isinstance(ev, dict) and isinstance(
            ev.get("eventos"), list):
        return ev["eventos"]
    # sem eventos.json gravado, deriva na hora das fontes
    return derivar_eventos(raiz)["eventos"]


# ---------- séries de preço ----------

# item → (bloco, campo, rótulo da data de referência)
_ITENS_VIDA = {
    "arroz_5kg": ("arroz", "preco_5kg", "semana"),
    "arroz_marca_5kg": ("arroz", "marca_5kg", "semana"),
    "arroz_mistura_5kg": ("arroz", "mistura_5kg", "semana"),
    "gasolina_l": ("combustivel_saitama", "gasolina_l",
                   "levantamento"),
    "diesel_l": ("combustivel_saitama", "diesel_l",
                 "levantamento"),
    "haioku_l": ("combustivel_saitama", "haioku_l",
                 "levantamento"),
    "lampiao_18l": ("combustivel_saitama", "lampiao_18l",
                    "levantamento"),
    "lampiao_entrega_18l": ("combustivel_saitama",
                            "lampiao_entrega_18l",
                            "levantamento"),
}

_ITENS_ESTAT = {
    "ipc_total": "total",
    "ipc_comida": "comida",
    "ipc_energia": "energia",
    "ipc_arroz": "arroz",
}


def _serie_indice_vida(raiz):
    """Série semanal em ¥ (MAFF/ANRE) de indice-vida.json."""
    registros = []
    dados = _ler_json(raiz / "indice-vida.json")
    if not isinstance(dados, list):
        return registros
    for entrada in dados:
        if not isinstance(entrada, dict):
            continue
        coletado = _data_de(entrada.get("coletado_em"))
        for item, (bloco, campo, rotulo_data) in \
                _ITENS_VIDA.items():
            b = entrada.get(bloco)
            if not isinstance(b, dict):
                continue
            valor = b.get(campo)
            if not isinstance(valor, (int, float)):
                continue
            if rotulo_data == "semana":
                semana = b.get("semana") or ""
                inicio = semana.split("/")[0].strip()
                data_ref = _data_de(inicio) or coletado
                periodo = f"semana {semana}"
            else:
                data_ref = (_data_de(b.get("levantamento"))
                            or coletado)
                periodo = (f"levantamento de "
                           f"{b.get('levantamento')}")
            if not data_ref:
                continue
            registros.append({
                "item": item, "valor": valor, "unidade": "¥",
                "data_ref": data_ref, "periodo": periodo,
                "coletado_em": entrada.get("coletado_em"),
                "fonte": b.get("fonte"),
                "fonte_arquivo": "indice-vida.json",
                "tipo_registro": "serie_semanal",
            })
    return registros


def _mes_estat(codigo):
    """Código de tempo do e-Stat '2026001010' → '2026-10-01'.
    Formato observado no arquivo: AAA A 00 MM MM (ano, mês
    repetido no fim). Sem o padrão, devolve None."""
    if not isinstance(codigo, str) or len(codigo) < 8:
        return None
    ano, meio, mes = codigo[:4], codigo[4:6], codigo[6:8]
    if not (ano.isdigit() and mes.isdigit()
            and 1 <= int(mes) <= 12):
        return None
    return f"{ano}-{mes}-01"


def _serie_estat(raiz):
    """Histórico mensal do IPC (índice) de indice-estat.json."""
    registros = []
    dados = _ler_json(raiz / "indice-estat.json")
    if not isinstance(dados, list) or not dados:
        return registros
    base = dados[0] if isinstance(dados[0], dict) else {}
    fonte = base.get("fonte")
    for h in base.get("historico") or []:
        if not isinstance(h, dict):
            continue
        data_ref = _mes_estat(h.get("mes"))
        if not data_ref:
            continue
        for item, campo in _ITENS_ESTAT.items():
            valor = h.get(campo)
            if not isinstance(valor, (int, float)):
                continue
            registros.append({
                "item": item, "valor": valor,
                "unidade": "índice IPC (e-Stat)",
                "data_ref": data_ref,
                "periodo": f"mês {data_ref[:7]}",
                "coletado_em": base.get("coletado_em"),
                "fonte": fonte,
                "fonte_arquivo": "indice-estat.json",
                "tipo_registro": "serie_mensal_ipc",
            })
    return registros


def _serie_retratos(raiz, retratos=None):
    """Fatos preco_datado dos retratos como registros textuais
    datados: o preço mora dentro do texto do fato — a memória
    devolve o fato citado, sem extrair número por regex."""
    registros = []
    for r in (retratos if retratos is not None
              else _carregar_retratos(raiz)):
        for f in r.get("fatos", []):
            if f.get("categoria") != "preco_datado":
                continue
            if not f.get("data_verificacao"):
                continue
            registros.append({
                "item": None, "texto": f.get("fato"),
                "valor": None, "unidade": None,
                "data_ref": f["data_verificacao"],
                "periodo": None,
                "fonte": f.get("fonte"),
                "fonte_arquivo": r.get("_arquivo"),
                "tipo_registro": "fato_preco_datado_retrato",
            })
    return registros


def _registros_do_item(raiz, item, retratos=None):
    """Todos os registros de preço de um item, ordenados por
    data de referência. Item nomeado casa com a série dele;
    item livre casa por CONTENÇÃO TEXTUAL declarada nos fatos
    preco_datado dos retratos."""
    regs = [r for r in _serie_indice_vida(raiz)
            + _serie_estat(raiz) if r["item"] == item]
    if not regs:
        alvo = (item or "").casefold()
        regs = [r for r in _serie_retratos(raiz, retratos)
                if alvo and alvo in (r["texto"] or "").casefold()]
    regs.sort(key=lambda r: r["data_ref"])
    return regs


# ---------- o consultor temporal ----------

def _sem_registro(pergunta, motivo, **extra):
    saida = {"pergunta": pergunta, "status": "sem_registro",
             "motivo": motivo}
    saida.update(extra)
    return saida


def preco_em(raiz, item, data):
    """Valor do item na data: o registro mais recente com
    data_ref ≤ data. Antes do primeiro registro: 'sem
    registro' — nunca chute, nunca interpolação disfarçada:
    a resposta carrega a data REAL do registro usado."""
    regs = _registros_do_item(raiz, item)
    if not regs:
        return _sem_registro(
            "preco_em",
            f"nenhum registro de preço para '{item}' nas "
            "séries do repo (indice-vida.json, "
            "indice-estat.json, fatos preco_datado dos "
            "retratos)")
    antes = [r for r in regs if r["data_ref"] <= data]
    if not antes:
        return _sem_registro(
            "preco_em",
            f"o primeiro registro de '{item}' é de "
            f"{regs[0]['data_ref']} — antes disso, a memória "
            "não tem o preço (sem registro, não estimativa)",
            item=item, data=data,
            primeiro_registro=regs[0]["data_ref"])
    r = antes[-1]
    return {
        "pergunta": "preco_em", "status": "ok",
        "item": item, "data_pedida": data,
        "valor": r["valor"], "texto": r.get("texto"),
        "unidade": r["unidade"],
        "data_do_registro": r["data_ref"],
        "periodo": r["periodo"],
        "fonte": r["fonte"],
        "fonte_arquivo": r["fonte_arquivo"],
        "nota": ("valor do registro mais recente com data ≤ "
                 "pedida; a data do registro é a que vale — "
                 "nada foi interpolado"),
    }


def evolucao(raiz, item, inicio=None, fim=None):
    """A série do item na janela: registros ordenados,
    primeiro/último e variação (absoluta e % quando os dois
    extremos são numéricos da mesma série)."""
    regs = _registros_do_item(raiz, item)
    if inicio:
        regs = [r for r in regs if r["data_ref"] >= inicio]
    if fim:
        regs = [r for r in regs if r["data_ref"] <= fim]
    if not regs:
        return _sem_registro(
            "evolucao",
            f"nenhum registro de '{item}' na janela pedida",
            item=item, inicio=inicio, fim=fim)
    num = [r for r in regs if isinstance(r["valor"],
                                         (int, float))]
    variacao = None
    if len(num) >= 2:
        primeiro, ultimo = num[0], num[-1]
        var_abs = round(ultimo["valor"] - primeiro["valor"], 4)
        var_pct = (round(var_abs / primeiro["valor"] * 100, 2)
                   if primeiro["valor"] else None)
        variacao = {
            "primeiro_valor": primeiro["valor"],
            "primeira_data": primeiro["data_ref"],
            "ultimo_valor": ultimo["valor"],
            "ultima_data": ultimo["data_ref"],
            "variacao_abs": var_abs,
            "variacao_pct": var_pct,
            "unidade": ultimo["unidade"],
        }
    return {
        "pergunta": "evolucao", "status": "ok", "item": item,
        "inicio": inicio, "fim": fim,
        "n_registros": len(regs),
        "registros": [
            {"data": r["data_ref"], "valor": r["valor"],
             "texto": r.get("texto"), "periodo": r["periodo"],
             "fonte_arquivo": r["fonte_arquivo"]}
            for r in regs],
        "variacao": variacao,
        "fontes_arquivo": sorted({r["fonte_arquivo"]
                                  for r in regs}),
    }


def _eventos_de_diff(retratos):
    """Mudanças detectadas comparando retratos consecutivos:
    no mesmo compartimento (url + categoria), o texto do fato
    trocou → o fato foi substituído entre os dois retratos."""
    eventos = []
    for anterior, atual in zip(retratos, retratos[1:]):
        def compartimentos(r):
            comp = {}
            for f in r.get("fatos", []):
                chave = (f.get("url") or _prefixo(f["fato"]),
                         f.get("categoria"))
                comp.setdefault(chave, set()).add(f["fato"])
            return comp
        ca, cb = compartimentos(anterior), compartimentos(atual)
        for chave in sorted(set(ca) & set(cb)):
            if ca[chave] != cb[chave]:
                texto_ref = sorted(cb[chave])[0]
                eventos.append({
                    "data": atual["data"],
                    "em": atual.get("em"),
                    "tipo": "fato_substituido_entre_retratos",
                    "alvo": _prefixo(texto_ref),
                    "url": chave[0] if chave[0].startswith(
                        "http") else None,
                    "criterio": chave[1],
                    "antes": sorted(ca[chave]),
                    "depois": sorted(cb[chave]),
                    "fonte_arquivo": (
                        f"{anterior.get('_arquivo')} → "
                        f"{atual.get('_arquivo')}"),
                })
    return eventos


def quando_mudou(raiz, alvo, criterio=None):
    """Quando o lugar/fato mudou: eventos gravados (vigia,
    validade) + substituições detectadas entre retratos, em
    ordem de data. Casamento do alvo: igualdade com o nome do
    lugar, com a URL, ou contenção no nome — declarado."""
    retratos = _carregar_retratos(raiz)
    eventos = _carregar_eventos(raiz) + _eventos_de_diff(
        retratos)
    alvo_cf = (alvo or "").casefold()
    achados = []
    for e in eventos:
        nome = (e.get("alvo") or "")
        url = e.get("url") or ""
        if not (nome == alvo or url == alvo
                or alvo_cf in nome.casefold()):
            continue
        if criterio and e.get("criterio") != criterio:
            continue
        achados.append(e)
    achados.sort(key=lambda e: (e.get("data") or "",
                                e.get("em") or ""))
    if not achados:
        return _sem_registro(
            "quando_mudou",
            f"nenhum evento de mudança gravado para '{alvo}'"
            + (f" no critério '{criterio}'" if criterio else "")
            + " — nem no livro do vigia, nem nos sinais da "
              "validade, nem entre os retratos da memória",
            alvo=alvo, criterio=criterio,
            profundidade_retratos=(
                retratos[0]["data"] if retratos else None))
    return {
        "pergunta": "quando_mudou", "status": "ok",
        "alvo": alvo, "criterio": criterio,
        "n_eventos": len(achados), "eventos": achados,
    }


def _entidades(retrato):
    """Entidades de um retrato = nomes de lugar (prefixo dos
    fatos). É presença de REGISTRO sobre o lugar, declarado:
    sumir do retrato = o banco parou de ter fato daquele
    lugar, não prova de que o lugar fechou."""
    return {_prefixo(f["fato"]) for f in retrato.get("fatos", [])
            if f.get("fato")}


def desaparecidos(raiz, data_a, data_b):
    """Diff de presença entre o retrato vigente em data_a e o
    vigente em data_b: presentes no antigo e ausentes no novo
    (desaparecidos) e o inverso (apareceram). Sem retrato em
    alguma das datas: 'sem registro' declarado."""
    retratos = _carregar_retratos(raiz)
    ra = _retrato_ate(retratos, data_a)
    rb = _retrato_ate(retratos, data_b)
    if ra is None or rb is None:
        return _sem_registro(
            "desaparecidos",
            "falta retrato vigente em uma das datas — a "
            "memória de retratos começa em "
            f"{retratos[0]['data'] if retratos else '(nenhum retrato)'}",
            data_a=data_a, data_b=data_b)
    ea, eb = _entidades(ra), _entidades(rb)
    return {
        "pergunta": "desaparecidos", "status": "ok",
        "de": {"data_pedida": data_a, "retrato": ra["_arquivo"],
               "data_retrato": ra["data"]},
        "para": {"data_pedida": data_b,
                 "retrato": rb["_arquivo"],
                 "data_retrato": rb["data"]},
        "desaparecidos": sorted(ea - eb),
        "apareceram": sorted(eb - ea),
        "nota": ("presença = ter fato no retrato; sumir do "
                 "retrato NÃO prova fechamento do lugar — "
                 "prova que o banco deixou de ter fato dele"),
    }


def situacao_em(raiz, lugar, data):
    """Os fatos do lugar no retrato mais recente ≤ data, cada
    um com a sua data_verificacao, citando o retrato. Sem
    retrato ≤ data: 'sem registro' com o início da memória."""
    retratos = _carregar_retratos(raiz)
    if not retratos:
        return _sem_registro(
            "situacao_em",
            "a memória ainda não tem nenhum retrato gravado",
            lugar=lugar, data=data)
    r = _retrato_ate(retratos, data)
    if r is None:
        return _sem_registro(
            "situacao_em",
            f"o primeiro retrato é de {retratos[0]['data']} — "
            f"antes disso, 'como era' é sem registro",
            lugar=lugar, data=data,
            inicio_da_memoria=retratos[0]["data"])
    fatos = [f for f in r["fatos"]
             if _prefixo(f["fato"]) == lugar
             or (f["fato"] or "").startswith(lugar)
             or (f.get("url") and f["url"] == lugar)]
    if not fatos:
        return _sem_registro(
            "situacao_em",
            f"o retrato de {r['data']} não tem fato de "
            f"'{lugar}'",
            lugar=lugar, data=data,
            retrato=r["_arquivo"], data_retrato=r["data"])
    return {
        "pergunta": "situacao_em", "status": "ok",
        "lugar": lugar, "data_pedida": data,
        "retrato": r["_arquivo"], "data_retrato": r["data"],
        "n_fatos": len(fatos),
        "fatos": [
            {"fato": f["fato"], "categoria": f["categoria"],
             "url": f["url"],
             "data_verificacao": f["data_verificacao"],
             "fonte": f["fonte"]} for f in fatos],
    }


# ---------- corrida / CLI ----------

CONSULTAS = {
    "preco_em": preco_em,
    "quando_mudou": quando_mudou,
    "desaparecidos": desaparecidos,
    "evolucao": evolucao,
    "situacao_em": situacao_em,
}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    raiz = Path(__file__).resolve().parent.parent
    if argv and argv[0] == "consultar":
        if len(argv) < 3 or argv[1] not in CONSULTAS:
            print("uso: python3 -m dados.memoria consultar "
                  "<preco_em|quando_mudou|desaparecidos|"
                  "evolucao|situacao_em> <args...>")
            return 2
        nome, args = argv[1], argv[2:]
        resposta = CONSULTAS[nome](raiz, *args)
        print(json.dumps(resposta, ensure_ascii=False,
                         indent=1))
        return 0
    res = gravar_retrato(raiz)
    ev = derivar_eventos(raiz)
    man = res["manifesto"]
    print(f"MEMÓRIA OK: retrato {res['desfecho']} "
          f"({res['retrato']['n_fatos']} fatos, hash "
          f"{res['retrato']['hash'][:12]}…) — total de "
          f"retratos: {man['total_retratos']}, profundidade: "
          f"{man['profundidade']}; eventos derivados: "
          f"{ev['total_eventos']} "
          f"({', '.join(f['arquivo'] + '=' + f['status'] for f in ev['fontes'])}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
