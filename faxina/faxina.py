#!/usr/bin/env python3
"""
faxina.py — o FAXINEIRO da frota: robô de limpeza e manutenção.

Nasceu da ordem do Fabricio em 2026-12-03: em vez de despachar uma
limpeza por vez, a frota ganha um robô com ronda fixa e agenda
própria (a cada 2 dias — ver o workflow e o README da família).

REGRA DE OURO (inegociável, provada em teste): o faxineiro NUNCA
apaga nada. Este módulo não contém nenhuma primitiva de remoção
de arquivos. Toda ação dele é uma de três:
  1. QUARENTENA MARCADA — o item suspeito é listado em
     faxina/quarentena.json com motivo e data (o fato de origem
     NÃO é alterado; quem corrige é a releitura);
  2. FILA — pedido de releitura gravado em
     faxina/fila-releitura.json (lista publicada; as ondas não a
     consomem automaticamente nesta v1 — quem enfileira nas ondas
     é o Jarbas, a partir da lista);
  3. RELATÓRIO — faxina/RELATORIO.md, regenerado a cada ronda.
Entradas resolvidas não somem: mudam de estado para "resolvido",
com a data. Deleção é decisão humana, fora do alcance deste robô.

A RONDA (checklist fixo):
  1. TEXTO QUEBRADO — varre as citações guardadas (dataset,
     benchmark, amostra, facts.json, fichas das ondas e fatos de
     procedimentos) atrás de codificação corrompida (mojibake).
     Achado → quarentena + fila de releitura (origem "mojibake").
  2. ÓRFÃOS — lê a lista de saídas órfãs da torre de controle
     (dados/torre.json) e publica os órfãos com idade (medida
     pelo histórico do próprio faxineiro). Órfão que some da
     torre vira "resolvido" aqui.
  3. IMPACTO COM LEITOR — consome dados/relatorio-impacto.json:
     cada sinal de mudança (virada de veredito, página alterada)
     vira pedido de releitura dos lugares afetados (origem
     "impacto"). É o consumidor que tira o relatório da órbita
     de órfão.
  4. CONFERÊNCIA DE CONTAS — recalcula os totais do diretório a
     partir das fichas (diretorio/wave-*.json), por caminho
     independente do montador, e compara com diretorio/
     resumo.json. Divergência é APONTADA com os dois números —
     o faxineiro não corrige o resumo à força.
  5. PILHA VELHA — estacionados das estações (dificeis.json) e
     de procedimentos (estacionados.json): idade de cada um;
     acima de 7 dias vira item de atenção. Duplicatas novas no
     dataset (mesma chave (fato, url) do empacotador) contadas
     e listadas.

  REGISTRO DE MANTIDOS — a ronda lê dados/mantidos.json: os
  lugares mantidos por decisão registrada do Fabricio (critério
  destino, 2026-12-03) NUNCA entram em lista de candidatos a
  aposentadoria nem de órfãos de coleção — no relatório eles
  aparecem como "mantido por decisão", não como achado de
  coleção. A decisão trava a candidatura, não o achado de
  qualidade: citação quebrada em lugar mantido segue pra
  quarentena e pra fila normalmente.

Determinístico, biblioteca padrão apenas, zero rede, zero olho.
Escreve SOMENTE dentro de faxina/:
  faxina/fila-releitura.json · faxina/quarentena.json ·
  faxina/registro.json · faxina/RELATORIO.md

Uso: python3 -m faxina.faxina (na raiz do repo)
"""

import hashlib
import json
import re
import unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path

JST = timezone(timedelta(hours=9))

# Únicos caminhos que este robô escreve — todos dentro de faxina/.
SAIDAS = (
    "faxina/fila-releitura.json",
    "faxina/quarentena.json",
    "faxina/registro.json",
    "faxina/RELATORIO.md",
)

LIMITE_IDADE_DIAS = 7

# (JP, PT) — mesma tabela do montador (montagem.py), copiada como
# dado para a conferência independente por província.
PREFS = [
    ('北海道', 'Hokkaido'), ('青森県', 'Aomori'), ('岩手県', 'Iwate'),
    ('宮城県', 'Miyagi'), ('秋田県', 'Akita'), ('山形県', 'Yamagata'),
    ('福島県', 'Fukushima'), ('茨城県', 'Ibaraki'), ('栃木県', 'Tochigi'),
    ('群馬県', 'Gunma'), ('埼玉県', 'Saitama'), ('千葉県', 'Chiba'),
    ('東京都', 'Tóquio'), ('神奈川県', 'Kanagawa'), ('新潟県', 'Niigata'),
    ('富山県', 'Toyama'), ('石川県', 'Ishikawa'), ('福井県', 'Fukui'),
    ('山梨県', 'Yamanashi'), ('長野県', 'Nagano'), ('岐阜県', 'Gifu'),
    ('静岡県', 'Shizuoka'), ('愛知県', 'Aichi'), ('三重県', 'Mie'),
    ('滋賀県', 'Shiga'), ('京都府', 'Kyoto'), ('大阪府', 'Osaka'),
    ('兵庫県', 'Hyogo'), ('奈良県', 'Nara'), ('和歌山県', 'Wakayama'),
    ('鳥取県', 'Tottori'), ('島根県', 'Shimane'), ('岡山県', 'Okayama'),
    ('広島県', 'Hiroshima'), ('山口県', 'Yamaguchi'),
    ('徳島県', 'Tokushima'), ('香川県', 'Kagawa'), ('愛媛県', 'Ehime'),
    ('高知県', 'Kochi'), ('福岡県', 'Fukuoka'), ('佐賀県', 'Saga'),
    ('長崎県', 'Nagasaki'), ('熊本県', 'Kumamoto'), ('大分県', 'Oita'),
    ('宮崎県', 'Miyazaki'), ('鹿児島県', 'Kagoshima'),
    ('沖縄県', 'Okinawa'),
]


def _slug_pt(pt):
    s = unicodedata.normalize('NFD', pt)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return s.lower().replace(' ', '-')


SLUG_PARA_JP = {_slug_pt(pt): jp for jp, pt in PREFS}


# ------------------------------------------------------------------
# utilidades de leitura (somente leitura — nenhuma escrita aqui)
# ------------------------------------------------------------------

def _ler_json(caminho):
    try:
        return json.loads(Path(caminho).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None


def _ler_jsonl(caminho):
    linhas = []
    try:
        texto = Path(caminho).read_text(encoding='utf-8')
    except OSError:
        return linhas
    for linha in texto.splitlines():
        linha = linha.strip()
        if not linha:
            continue
        try:
            linhas.append(json.loads(linha))
        except ValueError:
            continue
    return linhas


def _data_de(texto):
    """'2026-12-03T...' ou '2026-12-03' → date; None se ilegível."""
    if not texto or not isinstance(texto, str):
        return None
    m = re.match(r'(\d{4})-(\d{2})-(\d{2})', texto)
    if not m:
        return None
    try:
        from datetime import date
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def _hash_curto(texto):
    return hashlib.sha256(texto.encode('utf-8')).hexdigest()[:12]


# ------------------------------------------------------------------
# item 1 — texto quebrado (mojibake)
# ------------------------------------------------------------------
# Regras de ALTA PRECISÃO (falso positivo aqui é defeito grave:
# japonês e português legítimos NÃO podem disparar):
#  - U+FFFD (caractere de substituição): o texto já perdeu bytes;
#  - 'ã' seguido de símbolo típico da leitura de UTF-8 japonês
#    como Shift_JIS (o 'ã' legítimo do português vem seguido de
#    letra; o do japonês nem existe);
#  - 'Ã' seguido de byte de continuação (UTF-8 lido como Latin-1;
#    o 'Ã' legítimo vem seguido de letra maiúscula comum);
#  - 'â€' seguido de aspas/reticências herdadas (UTF-8 lido como
#    CP1252);
#  - pares de controles C1 (U+0080–U+009F), que não aparecem em
#    texto PT/JA legítimo.

_C1 = ''.join(chr(c) for c in range(0x80, 0xA0))
_ATE_BF = ''.join(chr(c) for c in range(0x80, 0xC0))
_SIMBOLOS_SJIS = ''.join(chr(c) for c in (
    0x192, 0x201A, 0x201E, 0x2026, 0x2020, 0x2021, 0x2030,
    0x2039, 0x203A))
_SIMBOLOS_CP1252 = ''.join(chr(c) for c in (
    0x9D, 0x9C, 0x9E, 0x153, 0x17E, 0x201C, 0x201D, 0x2026))

_REGRAS_MOJIBAKE = (
    (re.compile(chr(0xFFFD)), 'caractere_de_substituicao'),
    (re.compile('ã[' + re.escape(_C1 + _SIMBOLOS_SJIS) + ']'),
     'utf8_lido_como_shift_jis'),
    (re.compile('Ã[' + re.escape(_ATE_BF + chr(0x192)) + ']'),
     'utf8_lido_como_latin1'),
    (re.compile('â€[' + re.escape(_SIMBOLOS_CP1252) + ']'),
     'utf8_lido_como_cp1252'),
    (re.compile('[' + re.escape(_C1) + ']{2,}'), 'controles_c1'),
)


def detectar_mojibake(texto):
    """Devolve o motivo da quebra, ou None se o texto parece são."""
    if not texto or not isinstance(texto, str):
        return None
    for regex, motivo in _REGRAS_MOJIBAKE:
        if regex.search(texto):
            return motivo
    return None


def _citacoes_de(obj):
    """Percorre um JSON e devolve as strings guardadas sob as
    chaves 'citacao'/'quote' e os valores de dicts 'quotes'."""
    achadas = []
    if isinstance(obj, dict):
        for chave, valor in obj.items():
            if chave in ('citacao', 'quote') and isinstance(valor, str):
                achadas.append(valor)
            elif chave == 'quotes' and isinstance(valor, dict):
                achadas.extend(
                    v for v in valor.values() if isinstance(v, str))
            else:
                achadas.extend(_citacoes_de(valor))
    elif isinstance(obj, list):
        for item in obj:
            achadas.extend(_citacoes_de(item))
    return achadas


def _lugar_de(registro, padrao='(sem lugar)'):
    if not isinstance(registro, dict):
        return padrao
    for chave in ('lugar', 'nome', 'name', 'orgao'):
        valor = registro.get(chave)
        if isinstance(valor, str) and valor.strip():
            return valor.strip()
    fato = registro.get('fato')
    if isinstance(fato, str) and fato.strip():
        return fato.split(' — ')[0].strip()[:80]
    proc = registro.get('procedimento')
    if isinstance(proc, str) and proc.strip():
        return proc.strip()
    return padrao


# (arquivo, modo de leitura) — as citações guardadas da casa.
ALVOS_CITACAO = (
    ('dados/dataset-v1.jsonl', 'jsonl'),
    ('dados/benchmark-v1.jsonl', 'jsonl'),
    ('dados/amostra-50.jsonl', 'jsonl'),
    ('facts.json', 'json'),
    ('procedimentos/fatos.json', 'json'),
)


def varrer_citacoes(raiz):
    """Item 1 da ronda: devolve (achados, arquivos_lidos,
    total_citacoes). Cada achado: {arquivo, lugar, trecho, motivo}."""
    achados, lidos, total = [], 0, 0
    alvos = list(ALVOS_CITACAO)
    ondas = sorted((raiz / 'diretorio').glob('wave-*.json'))
    alvos += [(f'diretorio/{o.name}', 'json') for o in ondas]
    for rel, modo in alvos:
        caminho = raiz / rel
        if not caminho.exists():
            continue
        lidos += 1
        if modo == 'jsonl':
            registros = _ler_jsonl(caminho)
        else:
            bruto = _ler_json(caminho)
            if isinstance(bruto, dict) and 'stations' in bruto:
                registros = bruto['stations']
            elif isinstance(bruto, list):
                registros = bruto
            elif isinstance(bruto, dict):
                registros = [bruto]
            else:
                registros = []
        for registro in registros:
            for trecho in _citacoes_de(registro):
                if not trecho.strip():
                    continue
                total += 1
                motivo = detectar_mojibake(trecho)
                if motivo:
                    achados.append({
                        'arquivo': rel,
                        'lugar': _lugar_de(registro),
                        'trecho': trecho[:160],
                        'motivo': motivo,
                    })
    return achados, lidos, total


# ------------------------------------------------------------------
# item 3 — o impacto ganha leitor
# ------------------------------------------------------------------

def pedidos_do_impacto(raiz):
    """Lê dados/relatorio-impacto.json e devolve os pedidos de
    releitura: um por lugar afetado por sinal de mudança."""
    rel = _ler_json(raiz / 'dados' / 'relatorio-impacto.json')
    if not isinstance(rel, dict):
        return [], False
    pedidos = []
    for impacto in rel.get('impactos') or []:
        url = impacto.get('url') or ''
        sinais = impacto.get('sinais') or []
        detalhe = ''
        if sinais and isinstance(sinais[0], dict):
            detalhe = sinais[0].get('detalhe') or sinais[0].get(
                'origem') or ''
        lugares = []
        for ficha in impacto.get('fichas_que_usam') or []:
            if '::' in ficha:
                lugares.append(ficha.split('::', 1)[1])
        if not lugares:
            lugares = [url] if url else []
        for lugar in lugares:
            pedidos.append({
                'lugar': lugar,
                'url': url,
                'motivo': detalhe or 'sinal_de_mudanca',
            })
    return pedidos, True


# ------------------------------------------------------------------
# item 4 — conferência de contas
# ------------------------------------------------------------------

def conferir_contas(raiz):
    """Recalcula os totais do diretório a partir das fichas e
    compara com diretorio/resumo.json. Devolve (divergencias,
    conferidos) — divergência: {campo, resumo_diz, faxina_contou}."""
    resumo = _ler_json(raiz / 'diretorio' / 'resumo.json')
    divergencias, conferidos = [], {}
    contagem, total = {}, 0
    for onda in sorted((raiz / 'diretorio').glob('wave-*.json')):
        dados = _ler_json(onda)
        if not isinstance(dados, dict):
            continue
        n = len(dados.get('stations') or [])
        total += n
        slug = onda.stem[len('wave-'):]
        jp = SLUG_PARA_JP.get(slug)
        if jp:
            contagem[jp] = contagem.get(jp, 0) + n
    conferidos = {'montadas_recalculadas': total,
                  'por_pref_recalculado': contagem}
    if not isinstance(resumo, dict):
        divergencias.append({
            'campo': 'diretorio/resumo.json',
            'resumo_diz': 'arquivo ausente ou ilegível',
            'faxina_contou': total})
        return divergencias, conferidos
    if resumo.get('montadas') != total:
        divergencias.append({
            'campo': 'montadas',
            'resumo_diz': resumo.get('montadas'),
            'faxina_contou': total})
    por_pref = resumo.get('por_pref') or {}
    for jp in sorted(set(por_pref) | set(contagem)):
        if por_pref.get(jp, 0) != contagem.get(jp, 0):
            divergencias.append({
                'campo': f'por_pref.{jp}',
                'resumo_diz': por_pref.get(jp, 0),
                'faxina_contou': contagem.get(jp, 0)})
    soma = sum(por_pref.values())
    if soma != resumo.get('montadas'):
        divergencias.append({
            'campo': 'soma(por_pref) × montadas (consistência '
                     'interna do resumo)',
            'resumo_diz': soma,
            'faxina_contou': resumo.get('montadas')})
    return divergencias, conferidos


# ------------------------------------------------------------------
# item 5 — pilha velha + duplicatas
# ------------------------------------------------------------------

def pilha_velha(raiz, hoje):
    """Devolve (atencao, totais) dos estacionados."""
    atencao, totais = [], {}
    dificeis = _ler_json(raiz / 'dificeis.json')
    itens = (dificeis or {}).get('itens') or []
    totais['dificeis_estacoes'] = len(itens)
    for item in itens:
        desde = _data_de(item.get('primeira_vez') or
                          item.get('estacionada_em'))
        if desde is None:
            continue
        idade = (hoje - desde).days
        if idade > LIMITE_IDADE_DIAS:
            atencao.append({
                'fonte': 'dificeis.json (estações)',
                'nome': item.get('nome') or '(sem nome)',
                'motivo': item.get('motivo') or '',
                'desde': str(desde),
                'idade_dias': idade})
    estac = _ler_json(raiz / 'procedimentos' / 'estacionados.json')
    lista = estac if isinstance(estac, list) else []
    totais['estacionados_procedimentos'] = len(lista)
    totais['estacionados_procedimentos_sem_data'] = sum(
        1 for e in lista
        if not any(k in e for k in ('desde', 'estacionado_em',
                                    'primeira_vez', 'data')))
    return atencao, totais


def duplicatas_dataset(raiz):
    """Mesma chave do empacotador: (fato, url). Devolve a lista
    de chaves repetidas no dataset empacotado."""
    linhas = _ler_jsonl(raiz / 'dados' / 'dataset-v1.jsonl')
    contagem = {}
    for linha in linhas:
        if not isinstance(linha, dict):
            continue
        chave = (linha.get('fato'), linha.get('url'))
        contagem[chave] = contagem.get(chave, 0) + 1
    repetidas = [
        {'fato': (fato or '')[:100], 'url': url or '', 'vezes': n}
        for (fato, url), n in sorted(contagem.items()) if n > 1]
    return repetidas, len(linhas)


# ------------------------------------------------------------------
# registro de mantidos — decisão do Fabricio (2026-12-03)
# ------------------------------------------------------------------

def lugares_mantidos(raiz):
    """Lê dados/mantidos.json e devolve {nome: entrada} dos
    lugares com decisão 'mantido'. Arquivo ausente ou ilegível
    devolve {} — a ronda declara no relatório, sem chute."""
    bruto = _ler_json(raiz / 'dados' / 'mantidos.json')
    if not isinstance(bruto, dict):
        return {}
    mantidos = {}
    for entrada in bruto.get('lugares') or []:
        if not isinstance(entrada, dict):
            continue
        nome = entrada.get('lugar')
        if isinstance(nome, str) and nome.strip() and \
                entrada.get('decisao') == 'mantido':
            mantidos[nome.strip()] = entrada
    return mantidos


def separar_candidatos(nomes, mantidos):
    """Separa os nomes de uma lista de candidatos (a
    aposentadoria, a órfão de coleção, a qualquer varredura de
    coleção) entre os listáveis e os retidos pelo registro de
    mantidos. Lugar mantido por decisão NUNCA é candidato: a
    decisão já foi tomada. Devolve (listaveis, retidos), na
    ordem de entrada, sem repetir nome."""
    listaveis, retidos = [], []
    for nome in nomes:
        if not isinstance(nome, str) or not nome.strip():
            continue
        nome = nome.strip()
        if nome in listaveis or nome in retidos:
            continue
        if nome in mantidos:
            retidos.append(nome)
        else:
            listaveis.append(nome)
    return listaveis, retidos


# ------------------------------------------------------------------
# fila e quarentena — acúmulo com estado, nunca remoção
# ------------------------------------------------------------------

def _mesclar_fila(existente, achados_mojibake, pedidos_impacto, hoje):
    """Mescla os achados da ronda na fila gravada. Entrada que não
    é mais detectada vira 'resolvido' — nunca é removida."""
    fila = [dict(e) for e in (existente or [])]
    indice = {}
    for i, e in enumerate(fila):
        indice[(e.get('origem'), e.get('lugar'),
                e.get('referencia'))] = i
    vistos = set()

    def _upsert(origem, lugar, referencia, motivo, detalhe):
        chave = (origem, lugar, referencia)
        vistos.add(chave)
        if chave in indice:
            entrada = fila[indice[chave]]
            if entrada.get('status') != 'pendente':
                entrada['status'] = 'pendente'
                entrada['reaberto_em'] = str(hoje)
            entrada['motivo'] = motivo
            entrada['detalhe'] = detalhe
        else:
            fila.append({
                'origem': origem, 'lugar': lugar,
                'referencia': referencia, 'motivo': motivo,
                'detalhe': detalhe, 'desde': str(hoje),
                'status': 'pendente'})

    for a in achados_mojibake:
        _upsert('mojibake', a['lugar'], a['arquivo'],
                'citacao_quebrada:' + a['motivo'], a['trecho'])
    for p in pedidos_impacto:
        _upsert('impacto', p['lugar'], p['url'], p['motivo'], p['url'])

    for entrada in fila:
        chave = (entrada.get('origem'), entrada.get('lugar'),
                 entrada.get('referencia'))
        if chave not in vistos and \
                entrada.get('status') == 'pendente':
            entrada['status'] = 'resolvido'
            entrada['resolvido_em'] = str(hoje)
    return fila


def _mesclar_quarentena(existente, achados, hoje):
    quarentena = [dict(e) for e in (existente or [])]
    indice = {}
    for i, e in enumerate(quarentena):
        indice[(e.get('arquivo'), e.get('trecho_hash'))] = i
    vistos = set()
    for a in achados:
        h = _hash_curto(a['arquivo'] + '|' + a['trecho'])
        chave = (a['arquivo'], h)
        vistos.add(chave)
        if chave in indice:
            entrada = quarentena[indice[chave]]
            if entrada.get('status') != 'em_quarentena':
                entrada['status'] = 'em_quarentena'
                entrada['reaberto_em'] = str(hoje)
        else:
            quarentena.append({
                'arquivo': a['arquivo'], 'lugar': a['lugar'],
                'trecho': a['trecho'], 'trecho_hash': h,
                'motivo': a['motivo'], 'desde': str(hoje),
                'status': 'em_quarentena',
                'nota': 'o fato de origem NÃO foi alterado — '
                        'quem corrige é a releitura'})
    for entrada in quarentena:
        chave = (entrada.get('arquivo'), entrada.get('trecho_hash'))
        if chave not in vistos and \
                entrada.get('status') == 'em_quarentena':
            entrada['status'] = 'resolvido'
            entrada['resolvido_em'] = str(hoje)
    return quarentena


# ------------------------------------------------------------------
# a ronda
# ------------------------------------------------------------------

def rodar(raiz, agora=None):
    """Executa a ronda inteira e grava as saídas da família.
    Devolve o resumo da ronda (dict)."""
    raiz = Path(raiz)
    agora = agora or datetime.now(JST)
    hoje = agora.date()

    registro = _ler_json(raiz / 'faxina' / 'registro.json') or {}
    rodadas = registro.get('rodadas') or []
    orfaos_vistos = registro.get('orfaos_vistos') or {}

    # 1 — texto quebrado
    achados, arquivos_lidos, total_citacoes = varrer_citacoes(raiz)

    # 2 — órfãos (torre de controle)
    torre = _ler_json(raiz / 'dados' / 'torre.json')
    orfas_atuais, torre_lida = [], False
    if isinstance(torre, dict):
        torre_lida = True
        for orfa in torre.get('saidas_orfas') or []:
            arquivo = orfa.get('arquivo')
            if not arquivo:
                continue
            if arquivo not in orfaos_vistos:
                orfaos_vistos[arquivo] = {
                    'primeira_vez': str(hoje),
                    'produtor': orfa.get('produtor') or ''}
            orfas_atuais.append({
                'arquivo': arquivo,
                'produtor': orfa.get('produtor') or '',
                'nota': orfa.get('nota') or '',
                'idade_dias': (hoje - _data_de(
                    orfaos_vistos[arquivo]['primeira_vez'])).days})
    orfas_resolvidas = []
    for arquivo, info in orfaos_vistos.items():
        if arquivo not in {o['arquivo'] for o in orfas_atuais} \
                and 'resolvido_em' not in info:
            info['resolvido_em'] = str(hoje)
            orfas_resolvidas.append(arquivo)

    # 3 — impacto com leitor
    pedidos, impacto_lido = pedidos_do_impacto(raiz)

    # 4 — conferência de contas
    divergencias, conferidos = conferir_contas(raiz)

    # 5 — pilha velha + duplicatas
    atencao, totais_pilha = pilha_velha(raiz, hoje)
    duplicadas, total_dataset = duplicatas_dataset(raiz)

    # registro de mantidos — a ronda lê e respeita a decisão:
    # lugar mantido nunca vira candidato de coleção
    mantidos = lugares_mantidos(raiz)
    encontrados = {a['lugar'] for a in achados}
    encontrados |= {p['lugar'] for p in pedidos}
    encontrados |= {i['nome'] for i in atencao}
    _, mantidos_achados = separar_candidatos(
        sorted(encontrados), mantidos)

    # fila + quarentena (acúmulo com estado)
    fila_antiga = _ler_json(raiz / 'faxina' / 'fila-releitura.json')
    fila = _mesclar_fila(fila_antiga, achados, pedidos, hoje)
    quarentena_antiga = _ler_json(raiz / 'faxina' / 'quarentena.json')
    quarentena = _mesclar_quarentena(quarentena_antiga, achados, hoje)

    resumo_ronda = {
        'em': agora.isoformat(timespec='seconds'),
        'citacoes_varridas': total_citacoes,
        'arquivos_de_citacao_lidos': arquivos_lidos,
        'citacoes_quebradas': len(achados),
        'pedidos_impacto': len(pedidos),
        'fila_pendentes': sum(1 for e in fila
                              if e.get('status') == 'pendente'),
        'orfaos_atuais': len(orfas_atuais),
        'divergencias_contas': len(divergencias),
        'estacionados_atencao': len(atencao),
        'duplicatas_dataset': len(duplicadas),
        'lugares_mantidos': len(mantidos),
    }
    rodadas.append(resumo_ronda)
    registro = {'rodadas': rodadas, 'orfaos_vistos': orfaos_vistos}

    relatorio = _renderizar(
        agora, resumo_ronda, achados, orfas_atuais, orfas_resolvidas,
        torre_lida, pedidos, impacto_lido, divergencias, conferidos,
        atencao, totais_pilha, duplicadas, total_dataset, fila,
        quarentena, rodadas, mantidos, mantidos_achados)

    saidas = {
        'faxina/fila-releitura.json': json.dumps(
            fila, ensure_ascii=False, indent=1) + '\n',
        'faxina/quarentena.json': json.dumps(
            quarentena, ensure_ascii=False, indent=1) + '\n',
        'faxina/registro.json': json.dumps(
            registro, ensure_ascii=False, indent=1) + '\n',
        'faxina/RELATORIO.md': relatorio,
    }
    for rel, conteudo in saidas.items():
        destino = raiz / rel
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(conteudo, encoding='utf-8')
    return resumo_ronda


def _renderizar(agora, resumo, achados, orfas, orfas_resolvidas,
                torre_lida, pedidos, impacto_lido, divergencias,
                conferidos, atencao, totais_pilha, duplicadas,
                total_dataset, fila, quarentena, rodadas,
                mantidos, mantidos_achados):
    L = []
    L.append('# FAXINA — relatório da ronda')
    L.append('')
    L.append(f'_Rodada de {agora:%Y-%m-%d %H:%M} JST — robô '
             'determinístico, zero olho. O faxineiro NUNCA apaga '
             'nada: quarentena marcada, fila e relatório. Deleção '
             'é decisão humana._')
    L.append('')
    L.append('## 1 · Texto quebrado (mojibake)')
    L.append('')
    L.append(f'- Citações varridas: **{resumo["citacoes_varridas"]}** '
             f'em {resumo["arquivos_de_citacao_lidos"]} arquivo(s).')
    L.append(f'- Citações quebradas achadas nesta ronda: '
             f'**{len(achados)}** — foram para a quarentena '
             '(faxina/quarentena.json) e geraram pedido de '
             'releitura. Os fatos de origem NÃO foram alterados.')
    for a in achados:
        L.append(f'  - `{a["arquivo"]}` · {a["lugar"]} · '
                 f'{a["motivo"]} · “{a["trecho"][:80]}”')
    em_q = [e for e in quarentena if e['status'] == 'em_quarentena']
    L.append(f'- Em quarentena agora: **{len(em_q)}** item(ns).')
    L.append('')
    L.append('## 2 · Órfãos (torre de controle)')
    L.append('')
    if not torre_lida:
        L.append('- dados/torre.json ausente ou ilegível nesta '
                 'ronda — item declarado, sem chute.')
    elif not orfas:
        L.append('- Nenhuma saída órfã na lista atual da torre.')
    else:
        L.append(f'- Órfãos atuais: **{len(orfas)}** (idade medida '
                 'pelo histórico do faxineiro):')
        for o in orfas:
            L.append(f'  - `{o["arquivo"]}` (produtor: '
                     f'{o["produtor"]}) — {o["idade_dias"]} dia(s) '
                     f'na lista. {o["nota"]}')
    for arquivo in orfas_resolvidas:
        L.append(f'  - `{arquivo}` saiu da lista da torre — '
                 'marcado resolvido no registro (nada apagado).')
    L.append('')
    L.append('## 3 · Impacto com leitor')
    L.append('')
    if not impacto_lido:
        L.append('- dados/relatorio-impacto.json ausente ou '
                 'ilegível nesta ronda — item declarado.')
    else:
        L.append(f'- O relatório de impacto foi consumido: '
                 f'**{len(pedidos)}** pedido(s) de releitura '
                 'gerados a partir dos sinais de mudança '
                 '(fila, origem "impacto"). O relatório deixa de '
                 'ser órfão na prática: tem um consumidor com '
                 'trabalho. (A torre pode continuar listando-o '
                 'até o mapa de fluxo dela ser atualizado — '
                 'decisão do Jarbas.)')
    L.append('')
    L.append('## 4 · Conferência de contas (diretório)')
    L.append('')
    L.append(f'- Montadas recalculadas das fichas: '
             f'**{conferidos.get("montadas_recalculadas")}**.')
    if not divergencias:
        L.append('- O resumo do montador confere com a '
                 'recalculagem independente, campo a campo.')
    else:
        L.append(f'- **Divergências: {len(divergencias)}** '
                 '(apontadas, NÃO corrigidas à força):')
        for d in divergencias:
            L.append(f'  - `{d["campo"]}`: o resumo diz '
                     f'**{d["resumo_diz"]}**, o faxineiro contou '
                     f'**{d["faxina_contou"]}**.')
    L.append('')
    L.append('## 5 · Pilha velha e duplicatas')
    L.append('')
    L.append(f'- Estacionados das estações: '
             f'{totais_pilha.get("dificeis_estacoes", 0)}; de '
             f'procedimentos: '
             f'{totais_pilha.get("estacionados_procedimentos", 0)}'
             f' (destes, '
             f'{totais_pilha.get("estacionados_procedimentos_sem_data", 0)}'
             ' sem data gravada — idade não calculável, declarado).')
    if atencao:
        L.append(f'- **Acima de {LIMITE_IDADE_DIAS} dias: '
                 f'{len(atencao)}** — atenção:')
        for item in atencao:
            L.append(f'  - {item["nome"]} ({item["fonte"]}) — '
                     f'{item["idade_dias"]} dia(s), motivo '
                     f'{item["motivo"]}, desde {item["desde"]}.')
    else:
        L.append(f'- Nenhum estacionado acima de '
                 f'{LIMITE_IDADE_DIAS} dias.')
    L.append(f'- Duplicatas no dataset (chave (fato, url) do '
             f'empacotador): **{len(duplicadas)}** chave(s) '
             f'repetida(s) em {total_dataset} linha(s).')
    for d in duplicadas[:20]:
        L.append(f'  - {d["vezes"]}× “{d["fato"]}” · {d["url"]}')
    L.append('')
    L.append('## Fila de releitura')
    L.append('')
    pendentes = [e for e in fila if e.get('status') == 'pendente']
    L.append(f'- Pendentes: **{len(pendentes)}** · resolvidos '
             f'acumulados: '
             f'{sum(1 for e in fila if e.get("status") == "resolvido")}'
             ' (lista completa em faxina/fila-releitura.json — '
             'as ondas não a consomem automaticamente; quem '
             'enfileira é o Jarbas).')
    for e in pendentes:
        L.append(f'  - [{e["origem"]}] {e["lugar"]} · '
                 f'{e["motivo"]} · desde {e["desde"]}')
    L.append('')
    L.append('## 6 · Lugares mantidos por decisão')
    L.append('')
    if not mantidos:
        L.append('- dados/mantidos.json ausente ou ilegível '
                 'nesta ronda — item declarado, sem chute.')
    else:
        L.append(f'- A ronda lê dados/mantidos.json: '
                 f'**{len(mantidos)}** lugar(es) mantido(s) por '
                 'decisão registrada. Lugar mantido NÃO entra em '
                 'lista de candidatos a aposentadoria nem de '
                 'órfãos de coleção — a decisão já foi tomada:')
        for nome in sorted(mantidos):
            entrada = mantidos[nome]
            criterio = entrada.get('criterio') or '—'
            data = entrada.get('data') or '—'
            detalhe = entrada.get('detalhe') or ''
            L.append(f'  - {nome} — **mantido por decisão** '
                     f'(critério {criterio}, {data}): {detalhe}')
        if mantidos_achados:
            L.append('- Destes, apareceram nos achados desta '
                     'ronda: ' + ' · '.join(mantidos_achados) +
                     '. O achado de qualidade continua valendo; '
                     'o que a decisão trava é a candidatura de '
                     'coleção.')
    L.append('')
    L.append('## Histórico das rondas')
    L.append('')
    L.append('| rodada | quebradas | pedidos impacto | fila '
             'pendente | órfãos | divergências |')
    L.append('|---|---|---|---|---|---|')
    for r in rodadas[-8:]:
        L.append(f'| {r["em"][:16]} | {r["citacoes_quebradas"]} '
                 f'| {r["pedidos_impacto"]} | '
                 f'{r["fila_pendentes"]} | {r["orfaos_atuais"]} '
                 f'| {r["divergencias_contas"]} |')
    L.append('')
    return '\n'.join(L)


def main():
    resumo = rodar(Path('.'))
    print('faxina: ronda completa — '
          f'{resumo["citacoes_quebradas"]} citação(ões) '
          f'quebrada(s), {resumo["pedidos_impacto"]} pedido(s) '
          f'do impacto, {resumo["fila_pendentes"]} pendente(s) '
          f'na fila, {resumo["divergencias_contas"]} '
          'divergência(s) de contas, '
          f'{resumo["lugares_mantidos"]} lugar(es) mantido(s) '
          'respeitado(s).')


if __name__ == '__main__':
    main()
