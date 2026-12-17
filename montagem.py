#!/usr/bin/env python3
"""
montagem.py — o montador automático do diretório Michi-no-eki.

Aprovado pelo Fabricio em 2026-11-30: a montagem das estações lidas
no diretório deixa de ser manual (Jarbas, arquivo por arquivo) e vira
emprego do robô. A cada corrida, este script monta o diretório a
partir do PRÓPRIO banco do Karutaro:

ENTRADAS (tudo no repo):
- facts.json — as leituras do olho, por lugar (camada oficial).
- results-<n>.json — as entregas por QUERO (portão de entrega:
  kind=fato, sem 'parcial', olho ligado, com lugares lidos).
- wants.json — o enunciado de cada QUERO (nome + município da estação).
- cadastro-michi.json — o registro MLIT das 1.234 estações que o
  montador de ondas usa (nomes limpos e completos).
- biblioteca/michi/base.json — o mesmo registro enriquecido
  (leitura, ano/mês/leva de registro, site, mapa), derivado da lista
  oficial do MLIT de 4/9/2026 — é a camada base da página.
- biblioteca/michi/ondas/*.json — as fichas clássicas já montadas
  (roteiro antigo: banho/especialidade/cenário/horários/pernoite).
- muni-coords.json — coordenadas por município (pinos do mapa).
- visao/pictogramas.json — o índice da camada de pictogramas
  (evidência CLARA de foto do robô de visão, ativada por
  visao/ativacao_pictogramas.py): sobreposto às fichas como
  `pictogramas_foto` — camada "visto em foto", NUNCA veredito.
- vendor/leaflet.css + vendor/leaflet.js — a biblioteca do mapa,
  embutida na página como no construtor original.
- (rede) view pública relatos_resumo do Supabase AGAINDEX — os
  relatos de quem parou na estação (QUEM FOI DIZ), só agregados;
  a ficha ganha a faixa "O POVO DIZ (sem selo)" e o formulário
  de marcação por toques.

REGRA DE OURO (a mesma da contagem oficial da casa): uma ficha só
entra no diretório quando nome E município batem com uma estação do
registro. Sem chute: o que não casa vai para diretorio/sem-par.json
com o motivo, e é contado no resumo da corrida.

SAÍDAS (em diretorio/):
- wave-<provincia>.json — as fichas lidas de cada província, no
  mesmo formato das ondas clássicas (+ campos do roteiro novo:
  pet, fechamento, shachuhaku, lido_em, passada, formato).
- michi-no-eki.html — a página do diretório, remontada do zero
  (porte do build-michi.py da casa: mesmo layout, mesma apresentação
  em duas camadas REGRA OFICIAL × PRÁTICA REAL, fonte+data em cada
  ficha). Ficha de leitura leve (Pacote B) entra marcada como leve.
- sem-par.json — fichas lidas sem correspondência estrita + motivo.
- resumo.json — a conta da corrida (montadas por província etc.).
- prioridades-povo.json — estações que o povo aponta (relatos ×
  veredito oficial) para a passada funda priorizar; quando o
  agregado de relatos está indisponível, o arquivo não é tocado.

IDEMPOTENTE: a saída é função pura das entradas (datas vêm dos
dados, nunca do relógio) — se nada mudou, nada é gravado.

Uso: python3 montagem.py [--dry-run]
"""
import glob
import json
import re
import sys
import unicodedata
from pathlib import Path

import pwa_salas  # versão do ícone mora lá (VERSAO_ICONE)

BASE = Path(__file__).resolve().parent
OUT_DIR = BASE / "diretorio"

PREFS = [  # ordem JIS (norte → sul) — igual ao build-michi.py
 ('北海道','Hokkaido'),('青森県','Aomori'),('岩手県','Iwate'),('宮城県','Miyagi'),
 ('秋田県','Akita'),('山形県','Yamagata'),('福島県','Fukushima'),('茨城県','Ibaraki'),
 ('栃木県','Tochigi'),('群馬県','Gunma'),('埼玉県','Saitama'),('千葉県','Chiba'),
 ('東京都','Tóquio'),('神奈川県','Kanagawa'),('新潟県','Niigata'),('富山県','Toyama'),
 ('石川県','Ishikawa'),('福井県','Fukui'),('山梨県','Yamanashi'),('長野県','Nagano'),
 ('岐阜県','Gifu'),('静岡県','Shizuoka'),('愛知県','Aichi'),('三重県','Mie'),
 ('滋賀県','Shiga'),('京都府','Kyoto'),('大阪府','Osaka'),('兵庫県','Hyogo'),
 ('奈良県','Nara'),('和歌山県','Wakayama'),('鳥取県','Tottori'),('島根県','Shimane'),
 ('岡山県','Okayama'),('広島県','Hiroshima'),('山口県','Yamaguchi'),('徳島県','Tokushima'),
 ('香川県','Kagawa'),('愛媛県','Ehime'),('高知県','Kochi'),('福岡県','Fukuoka'),
 ('佐賀県','Saga'),('長崎県','Nagasaki'),('熊本県','Kumamoto'),('大分県','Oita'),
 ('宮崎県','Miyazaki'),('鹿児島県','Kagoshima'),('沖縄県','Okinawa')]
PT_OF = dict(PREFS)

# ondas clássicas da biblioteca: arquivo → província
ONDA_PREF = {'fukushima': '福島県', 'gifu': '岐阜県', 'hokkaido-a': '北海道',
             'hokkaido-b': '北海道', 'nagano': '長野県', 'niigata': '新潟県',
             'saitama': '埼玉県', 'yamagata': '山形県'}

# ids de critério do roteiro → campo canônico (o olho já planejou o
# mesmo roteiro com ids variados: shachuhaku/shachuu/sleep = pernoite,
# closed = fechamento, dogrun = pet; preco/horario viram apoio)
CRIT = {'onsen': 'onsen', 'banho': 'onsen',
        'car_sleep': 'car_sleep', 'pernoite': 'car_sleep',
        'shachuhaku': 'car_sleep', 'shachuu': 'car_sleep',
        'sleep': 'car_sleep',
        'dog': 'dog', 'pet': 'dog', 'dogrun': 'dog',
        'status': 'status', 'fechamento': 'status', 'closed': 'status',
        'preco': 'preco', 'horario': 'horario'}

# ---- QUEM FOI DIZ: relatos de quem parou na estacao (sem selo) ----
# A pagina publica um formulario de toques (banho/cachorro/dormiu) que
# grava em relatos_lugar (Supabase AGAINDEX; RLS: anon so insere, sem
# leitura da tabela crua). A montagem le SO o agregado publico (view
# relatos_resumo) e mostra a faixa "O POVO DIZ (sem selo)". Relato
# NUNCA muda veredito oficial. A chave abaixo e a publishable —
# publica por desenho, a mesma embutida na pagina do Karutaro; a
# protecao e o RLS.
SB_URL = 'https://epfntdlcewejocymrmxh.supabase.co'
SB_KEY = 'sb_publishable_6oOvw6JLJyIMYSumnvqAeA_OzWSLEWI'


def chave_estacao(entry):
    """Identidade da estacao no registro (a mesma que casa as fichas
    neste montador): nome normalizado (o do cadastro, senao o da
    base) + '|' + municipio limpo. Unica nas 1.234 estacoes
    (conferido em 2026-11-30)."""
    return (norm_name(entry.get('cad_nome') or entry.get('nome'))
            + '|' + (entry.get('municipio') or ''))


def _buscar_relatos():
    """Le a view publica relatos_resumo do Supabase. Devolve
    (dict chave -> linha agregada, None) ou (None, erro): falha de
    rede NUNCA trava a montagem — monta-se sem a faixa do povo."""
    import urllib.request
    req = urllib.request.Request(
        SB_URL + '/rest/v1/relatos_resumo?select=*',
        headers={'apikey': SB_KEY, 'Authorization': 'Bearer ' + SB_KEY})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            rows = json.loads(r.read().decode('utf-8'))
    except Exception as e:
        return None, f'{type(e).__name__}: {e}'
    return {row['estacao_chave']: row for row in rows}, None


def _veredito_oficial(rec, crit):
    """O veredito oficial da ficha num criterio dos relatos:
    'sim' / 'nao' / 'nao_diz' (criterio ausente ou nao resolvido
    na leitura oficial = 'nao_diz')."""
    if crit == 'banho':
        tem = (rec.get('banho') or {}).get('tem')
        return 'sim' if tem is True else (
            'nao' if tem is False else 'nao_diz')
    if crit == 'cachorro':
        v = (rec.get('pet') or {}).get('verdict')
        return v if v in ('sim', 'nao') else 'nao_diz'
    v = rec.get('shachuhaku')  # dormiu = pernoite no carro
    if v in ('sim', 'nao'):
        return v
    proib = rec.get('shachuhaku_proibido')
    if proib is True:
        return 'nao'
    if proib is False:
        return 'sim'
    return 'nao_diz'


def _prioridades_povo(estacoes, records, relatos):
    """Estacoes que a passada funda deve reler primeiro, apontadas
    pelo povo: (a) oficial NAO DIZ num criterio e >=2 relatos
    concordam na resposta; (b) >=2 relatos contradizem um veredito
    oficial (e sao maioria contra ele). Ordenado pelo total de
    relatos (desc). E so dado: quem consome e o montador de ondas
    (profundos.json), numa fiacao separada."""
    itens = []
    for i, rec in records.items():
        e = estacoes[i]
        agg = relatos.get(chave_estacao(e))
        if not agg:
            continue
        motivos = []
        for crit in ('banho', 'cachorro', 'dormiu'):
            sim = int(agg.get(crit + '_sim') or 0)
            nao = int(agg.get(crit + '_nao') or 0)
            if not (sim + nao):
                continue
            oficial = _veredito_oficial(rec, crit)
            if oficial == 'nao_diz':
                if sim >= 2 and sim > nao:
                    motivos.append({
                        'criterio': crit, 'oficial': oficial,
                        'povo_sim': sim, 'povo_nao': nao,
                        'motivo': f'oficial NÃO DIZ em {crit}; '
                                  f'{sim} relatos dizem sim'})
                elif nao >= 2 and nao > sim:
                    motivos.append({
                        'criterio': crit, 'oficial': oficial,
                        'povo_sim': sim, 'povo_nao': nao,
                        'motivo': f'oficial NÃO DIZ em {crit}; '
                                  f'{nao} relatos dizem não'})
            else:
                contra = nao if oficial == 'sim' else sim
                favor = sim if oficial == 'sim' else nao
                if contra >= 2 and contra > favor:
                    motivos.append({
                        'criterio': crit, 'oficial': oficial,
                        'povo_sim': sim, 'povo_nao': nao,
                        'motivo': f'oficial diz {oficial} em {crit}, '
                                  f'mas {contra} relatos dizem o '
                                  'contrário'})
        if motivos:
            itens.append({'chave': chave_estacao(e),
                          'nome': rec.get('name'),
                          'municipio': e.get('municipio'),
                          'pref': e.get('pref'),
                          'relatos': int(agg.get('relatos') or 0),
                          'motivos': motivos})
    itens.sort(key=lambda x: (-x['relatos'], x['chave']))
    return itens


_FW = {}
for _c in range(0xFF01, 0xFF5F):
    _FW[_c] = _c - 0xFEE0
_FW[0x3000] = 0x20


def norm_name(t):
    """Normalização SÓ de comparação: largura cheia→meia, sem espaços,
    sem o prefixo 道の駅, sem o ☆ decorativo inicial. Nunca altera o
    dado gravado."""
    s = (t or '').translate(_FW)
    s = s.replace(' ', '').replace('　', '')
    if s.startswith('道の駅'):
        s = s[3:]
    if s.startswith('☆'):
        s = s[1:]
    return s


def _limpa_muni(s):
    """A base traz, em 60 estações, o município com a leitura em
    katakana grudada (ex.: '二本松市ニホンマツシ'). Corta depois do
    primeiro 市/町/村/区 cujo resto é só katakana (ou nada) — o nome
    limpo é o mesmo da lista oficial. Município limpo não muda."""
    s = (s or '').strip()
    for i, ch in enumerate(s):
        if ch in '市町村区':
            resto = s[i + 1:]
            if all(('\u30a1' <= c <= '\u30f6') or c in '・ー'
                   for c in resto):
                return s[:i + 1]
    return s


def slug_pt(pt):
    s = unicodedata.normalize('NFD', pt)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return s.lower().replace(' ', '-')


def _load(path, default=None):
    try:
        return json.loads(Path(path).read_text(encoding='utf-8'))
    except Exception:
        return default


def juntar_registro():
    """Junta cadastro-michi.json (nomes limpos) com a base enriquecida
    (biblioteca/michi/base.json) — os dois são o registro MLIT.
    Par: mesma província, município compatível (a base traz o nome
    completo do município; o cadastro às vezes encurta) e nome
    compatível (o nome da base é o nome cortado na leitura do XLSX —
    um dos dois é prefixo do outro). Ambíguo ou sem par: fica só a
    base, e a conta vai pro resumo."""
    base = _load(BASE / 'biblioteca/michi/base.json', {})
    estacoes = base.get('estacoes', [])
    cad = _load(BASE / 'cadastro-michi.json', [])
    cad_por_pref = {}
    for c in cad:
        cad_por_pref.setdefault(c.get('pref'), []).append(c)
    sem_par_registro = 0
    for e in estacoes:
        e['municipio'] = _limpa_muni(e.get('municipio'))
        nb = norm_name(e.get('nome'))
        cands = []
        for c in cad_por_pref.get(e.get('pref'), []):
            loc = (c.get('loc') or '')
            if not (e.get('municipio') == loc
                    or (e.get('municipio') or '').endswith(loc)):
                continue
            nc = norm_name(c.get('name'))
            if nc == nb or nc.startswith(nb) or nb.startswith(nc):
                cands.append(c)
        if len(cands) == 1:
            e['cad_nome'] = cands[0].get('name')
            e['cad_url'] = cands[0].get('url')
        else:
            e['cad_nome'] = None
            e['cad_url'] = None
            sem_par_registro += 1
    return estacoes, sem_par_registro


def indice_registro(estacoes):
    """(província, município, forma do nome) → posição no registro.
    Formas aceitas: o nome do cadastro e o nome da base — os dois são
    grafias DO REGISTRO, nunca chute."""
    idx = {}
    colisoes = 0
    for i, e in enumerate(estacoes):
        formas = {norm_name(e.get('cad_nome')), norm_name(e.get('nome'))}
        for f in formas:
            if not f:
                continue
            k = (e.get('pref'), e.get('municipio'), f)
            if k in idx and idx[k] != i:
                colisoes += 1
                continue
            idx[k] = i
    return idx, colisoes


def _preco_da_quote(q):
    if not q:
        return None
    m = re.search(r'¥\s?[\d,]+', q) or re.search(r'[\d,]+\s?円', q)
    return m.group(0).replace(' ', '') if m else None


def _mesclar_respostas(places, nome_estacao):
    """Mescla as respostas da camada oficial de uma estação.
    Regra conservadora da casa: veredito respondido (com citação)
    vence o NÃO DIZ; dois vereditos respondidos DIFERENTES se anulam
    → NÃO DIZ, com o conflito registrado. Nada é chutado."""
    alvo = norm_name(nome_estacao)
    vencedores = {}
    for p in places:
        for a in p.get('answers', []):
            cid = CRIT.get(a.get('criterion'))
            if not cid:
                continue
            v = a.get('verdict')
            q = (a.get('quote') or '').strip()
            if v and v != 'nao_diz' and q:
                vencedores.setdefault(cid, []).append((v, q, p))
    merged = {}
    for cid in ('onsen', 'car_sleep', 'dog', 'status', 'preco', 'horario'):
        ws = vencedores.get(cid, [])
        distintos = {v for v, _, _ in ws}
        if len(distintos) == 1:
            v = next(iter(distintos))
            # citação: prefere o lugar cujo nome é o da estação;
            # no empate, a leitura mais recente.
            por_data = sorted(ws, key=lambda t: t[2].get('read_at') or '',
                              reverse=True)
            def _da_estacao(t):
                nm = norm_name(t[2].get('name'))
                return bool(alvo and nm and (alvo in nm or nm in alvo))
            best = next((t for t in por_data if _da_estacao(t)),
                        por_data[0])
            merged[cid] = {'verdict': v, 'quote': best[1],
                           'url': best[2].get('url') or '', 'conflito': None}
        elif len(distintos) > 1:
            merged[cid] = {'verdict': 'nao_diz', 'quote': '',
                           'url': ws[0][2].get('url') or '',
                           'conflito': sorted(distintos)}
        else:
            merged[cid] = {'verdict': 'nao_diz', 'quote': '',
                           'url': places[0].get('url') or '' if places else '',
                           'conflito': None}
    return merged


def nome_do_cadastro(entry):
    """O nome AUTORITATIVO da estação: o do cadastro MLIT
    (cad_nome), senão o da base. É o nome que toda ficha do
    diretório deve carregar."""
    return entry.get('cad_nome') or entry.get('nome')


def _com_nome_do_cadastro(rec, entry):
    """Correção B33 (auditoria 2026-12-02): no join onda×cadastro,
    o `name` do registro da onda é SUBSTITUÍDO pelo nome do
    cadastro (fonte autoritativa). O registro da onda pode trazer
    o nome truncado da leitura antiga (caso provado: wave de
    Hokkaido, want 121 — a onda dizia "南" e o cadastro diz
    "南ふらの"); sem a troca, o nome errado viajava pros
    wave-<provincia>.json que a montagem regenera. Devolve uma
    CÓPIA — o registro da onda de origem não é tocado."""
    nome = nome_do_cadastro(entry)
    if nome and rec.get('name') != nome:
        rec = dict(rec)
        rec['name'] = nome
    return rec


def _registro_novo(entry, merged, places, want_number, passada):
    ons, cs, dog, st = (merged['onsen'], merged['car_sleep'],
                        merged['dog'], merged['status'])
    tem = True if ons['verdict'] == 'sim' else (
        False if ons['verdict'] == 'nao' else None)
    lido = max((p.get('read_at') or '')[:10] for p in places) or None
    mh = re.search(r'営業時間[^\n。]{0,50}', st['quote'] or '')
    preco = _preco_da_quote(ons['quote']) if tem else None
    if preco is None and tem:
        preco = _preco_da_quote(merged['preco']['quote'])
    hours = mh.group(0).strip() if mh else None
    if not hours and merged['horario']['quote']:
        mh2 = re.search(r'営業時間[^\n。]{0,50}',
                        merged['horario']['quote'])
        hours = mh2.group(0).strip() if mh2 else merged['horario']['quote'][:80]
    rec = {
        'name': nome_do_cadastro(entry),
        'muni': entry.get('municipio'),
        'banho': {'tem': tem,
                  'tipo': 'onsen' if (tem and '温泉' in (ons['quote'] or ''))
                          else None,
                  'preco': preco,
                  'nota': None},
        'especialidade': None,
        'cenario': None,
        'hours': hours,
        'quotes': {'onsen': ons['quote'], 'car_sleep': cs['quote'],
                   'dog': dog['quote'], 'status': st['quote']},
        'rv_park': cs['quote'] if 'RVパーク' in (cs['quote'] or '') else None,
        'shachuhaku_proibido': (cs['verdict'] == 'nao')
                               if cs['verdict'] in ('sim', 'nao') else None,
        'shachuhaku': cs['verdict'],
        'pet': {'verdict': dog['verdict'], 'quote': dog['quote']},
        'fechamento': {'verdict': st['verdict'], 'quote': st['quote']},
        'source': ons['url'] or (places[0].get('url') if places else ''),
        'lido_em': lido,
        'passada': passada,
        'formato': 'roteiro-4c',
        'want_number': want_number,
    }
    conflitos = {c: merged[c]['conflito'] for c in merged
                 if merged[c]['conflito']}
    if conflitos:
        rec['conflitos'] = conflitos
    return rec


def _registro_pendente(entry, item):
    """Ficha mínima da estação ESTACIONADA (sistema estaciona-e-
    segue): a leitura NÃO completou — a ficha nasce marcada
    'pendente', sem NENHUM veredito (banho/pet/fechamento None,
    como quem nunca foi lido), e o motivo da pilha viaja junto
    pra página dizer LEITURA PENDENTE em vez de NÃO DIZ."""
    motivo = item.get('motivo') or 'OUTRO'
    return {
        'name': nome_do_cadastro(entry),
        'muni': entry.get('municipio'),
        'banho': {'tem': None, 'tipo': None, 'preco': None,
                  'nota': None},
        'especialidade': None,
        'cenario': None,
        'hours': None,
        'quotes': {'onsen': '', 'car_sleep': '', 'dog': '',
                   'status': ''},
        'rv_park': None,
        'shachuhaku_proibido': None,
        'shachuhaku': None,
        'pet': {'verdict': None, 'quote': ''},
        'fechamento': {'verdict': None, 'quote': ''},
        'source': '',
        'lido_em': None,
        'passada': 'pendente',
        'formato': 'pendente',
        'want_number': item.get('want_number'),
        'pendente': {'motivo': motivo,
                     'desde': (item.get('estacionada_em') or '')[:10],
                     'tentativas': item.get('tentativas') or 1},
    }


def _sobrepor(classico, novo):
    """Ficha clássica + releitura nova do mesmo registro: a clássica
    manda no que ela respondeu; a releitura traz os critérios novos
    (pet, fechamento), a data fresca e o pernoite respondido."""
    rec = dict(classico)
    # B33: a releitura nova nasce com o nome do cadastro
    # (_registro_novo) — a mescla também o carrega, senão o nome
    # truncado da ficha clássica ("南") sobrevivia à sobreposição.
    if novo.get('name'):
        rec['name'] = novo['name']
    for k in ('pet', 'fechamento', 'shachuhaku', 'lido_em', 'passada',
              'formato', 'want_number'):
        rec[k] = novo.get(k)
    q = dict(rec.get('quotes') or {})
    for k, v in (novo.get('quotes') or {}).items():
        if v:
            q[k] = v
    rec['quotes'] = q
    if novo.get('shachuhaku') in ('sim', 'nao'):
        rec['shachuhaku_proibido'] = novo['shachuhaku'] == 'nao'
    b = rec.get('banho') or {}
    if b.get('tem') is None and (novo.get('banho') or {}).get('tem') is not None:
        rec['banho'] = novo['banho']
    if not rec.get('hours') and novo.get('hours'):
        rec['hours'] = novo['hours']
    if not rec.get('rv_park') and novo.get('rv_park'):
        rec['rv_park'] = novo['rv_park']
    rec['atualizado_em'] = novo.get('lido_em')
    return rec


def _sobrepor_pictogramas(records, estacoes, idx):
    """Camada de PICTOGRAMAS (evidência de foto do robô de visão):
    sobrepõe `pictogramas_foto` aos registros casados, a partir do
    índice visao/pictogramas.json (produzido pela ativação —
    visao/ativacao_pictogramas.py — só com evidências CLARAS).
    Casamento pela regra de ouro: província + município + nome
    normalizado (com a saída de emergência do casamento único por
    província+nome, igual ao das ondas clássicas). A camada NUNCA
    toca em veredito: é o "visto em foto", ao lado dos critérios.
    Devolve quantas estações ganharam a camada."""
    doc = _load(BASE / 'visao/pictogramas.json', {})
    entradas = doc.get('estacoes') or []
    if not entradas:
        return 0
    slug2pref = {slug_pt(pt): jp for jp, pt in PREFS}
    n = 0
    for ent in entradas:
        pref = slug2pref.get(ent.get('wave'))
        pics = ent.get('pictogramas') or []
        if not pref or not pics:
            continue
        i = idx.get((pref, ent.get('municipio'),
                     norm_name(ent.get('nome'))))
        if i is None:  # casamento único por província + nome
            cand = [j for (p, m, f), j in idx.items()
                    if p == pref
                    and f == norm_name(ent.get('nome'))]
            i = cand[0] if len(cand) == 1 else None
        if i is None or i not in records:
            continue
        records[i]['pictogramas_foto'] = pics
        n += 1
    return n


def montar():
    """Monta o diretório a partir do banco. Devolve (arquivos, resumo):
    arquivos = {caminho relativo: conteúdo texto}."""
    estacoes, sem_par_registro = juntar_registro()
    if len(estacoes) < 1000:
        # base/cadastro ilegivel (_load devolve vazio) NAO pode
        # virar diretorio vazio publicado + ondas apagadas
        raise RuntimeError(
            f'registro com {len(estacoes)} estacoes (<1000): '
            'entrada ilegivel, montagem abortada sem publicar')
    idx, colisoes = indice_registro(estacoes)
    resumo = {'registro': len(estacoes),
              'registro_sem_par_cadastro': sem_par_registro,
              'colisoes_registro': colisoes,
              'classicas': 0, 'novas': 0, 'mescladas': 0,
              'sem_entrega': 0, 'por_pref': {}}
    sem_par = []
    sem_entrega_lista = []  # diagnostico: QUERO + motivo do portao
    records = {}    # idx registro → ficha (formato onda)
    prov = {}       # idx registro → {'lido_em':..., 'origem':...}

    def _casa(pref, muni, nome):
        return idx.get((pref, muni, norm_name(nome)))

    # ---- 1) fichas clássicas (biblioteca/michi/ondas) ----
    for path in sorted(glob.glob(str(BASE / 'biblioteca/michi/ondas/*.json'))):
        onda = _load(path, {})
        stem = Path(path).stem
        pref_file = ONDA_PREF.get(stem)
        for rec in onda.get('stations', []):
            i = None
            if pref_file:
                i = _casa(pref_file, rec.get('muni'), rec.get('name'))
            if i is None:  # tenta por qualquer província (município+nome)
                cand = [j for (p, m, f), j in idx.items()
                        if m == rec.get('muni')
                        and f == norm_name(rec.get('name'))]
                i = cand[0] if len(cand) == 1 else None
            if i is None:
                sem_par.append({
                    'nome': rec.get('name'), 'municipio': rec.get('muni'),
                    'provincia': pref_file, 'want_number': None,
                    'origem': f'biblioteca/michi/ondas/{stem}.json',
                    'motivo': 'sem correspondência estrita no registro '
                              '(nome+município)'})
                continue
            # B33: casou com o cadastro → o nome da ficha é o do
            # CADASTRO, nunca o (possivelmente truncado) da onda.
            records[i] = _com_nome_do_cadastro(rec, estacoes[i])
            prov[i] = {'lido_em': onda.get('gerado_em'),
                       'origem': f'biblioteca/michi/ondas/{stem}.json'}
            resumo['classicas'] += 1

    # ---- 2) leituras novas (facts.json, por QUERO de fato) ----
    wants = {w.get('number'): w
             for w in _load(BASE / 'wants.json', [])
             if isinstance(w, dict)}
    facts = _load(BASE / 'facts.json', [])
    oficiais = {}
    for it in facts:
        if it.get('layer') != 'oficial':
            continue
        oficiais.setdefault(it.get('want_number'), []).append(it)
    # O banco do robô também mora nas entregas (results-<n>.json):
    # há QUEROs entregues cujos lugares oficiais não estão no
    # facts.json (ex.: 129 e 137). União das duas fontes — é o mesmo
    # banco, com o mesmo formato de lugar; a dedupe é por nome+url.
    for path in glob.glob(str(BASE / 'results-*.json')):
        res = _load(path, None)
        if not isinstance(res, dict) or res.get('kind') != 'fato':
            continue
        wn = res.get('want_number')
        for p in res.get('places') or []:
            if p.get('layer') == 'oficial':
                oficiais.setdefault(wn, []).append(p)
    for wn, places in sorted(oficiais.items()):
        if wn is None:
            continue
        want = wants.get(wn) or {}
        what = want.get('what') or ''
        m = re.match(r'道の駅\s*(.+?)\s*\((.+)\)\s*$', what)
        if not m:
            continue  # QUERO de fato que não é michi-no-eki: fora do diretório
        # portão de entrega: results-<n>.json íntegro (não parcial)
        res = _load(BASE / f'results-{wn}.json', None)
        if (not isinstance(res, dict) or res.get('kind') != 'fato'
                or res.get('parcial') or res.get('eye') != 'on'
                or not res.get('places')):
            resumo['sem_entrega'] += 1
            motivo = ('sem results' if not isinstance(res, dict)
                      else 'kind' if res.get('kind') != 'fato'
                      else 'parcial' if res.get('parcial')
                      else 'eye' if res.get('eye') != 'on'
                      else 'sem places')
            sem_entrega_lista.append(f'{wn}:{motivo}')
            continue
        nome_w, parens = m.group(1), m.group(2)
        pref = next((jp for jp, _ in PREFS if parens.startswith(jp)), None)
        muni = parens[len(pref):] if pref else parens
        i = _casa(pref, muni, nome_w) if pref else None
        if i is None:
            sem_par.append({
                'nome': nome_w, 'municipio': muni, 'provincia': pref,
                'want_number': wn, 'origem': f'facts.json (QUERO {wn})',
                'motivo': 'sem correspondência estrita no registro '
                          '(nome+município)'})
            continue
        # passada da entrega: o banco marca o campo no item do
        # facts.json e no topo do results-<n>.json — os lugares dentro
        # do results NÃO têm o campo, e a dedupe abaixo (nome+url,
        # leitura mais recente; no empate fica a cópia do results)
        # pode ficar justamente com a cópia sem o campo. Ler ANTES da
        # dedupe e também do registro da entrega (res), senão a ficha
        # leve nasce carimbada 'completa'.
        passada = 'leve' if (res.get('passada') == 'leve'
                             or any(p.get('passada') == 'leve'
                                    for p in places)) else 'completa'
        # dedupe dos lugares: nome+url, fica a leitura mais recente
        ded = {}
        for p in places:
            k = (p.get('name'), p.get('url'))
            if k not in ded or (p.get('read_at') or '') >= \
                    (ded[k].get('read_at') or ''):
                ded[k] = p
        places = list(ded.values())
        entry = estacoes[i]
        merged = _mesclar_respostas(
            places, entry.get('cad_nome') or entry.get('nome'))
        novo = _registro_novo(entry, merged, places, wn, passada)
        if i in records:
            records[i] = _sobrepor(records[i], novo)
            resumo['mescladas'] += 1
        else:
            records[i] = novo
            resumo['novas'] += 1
        prov[i] = {'lido_em': novo.get('lido_em'),
                   'origem': f'facts.json (QUERO {wn})'}

    # Trava anti-regressao (2026-12-14): sem NENHUM results-*.json
    # no disco e QUEROs michi esperando entrega, a entrada faltou
    # (arquivo pesado do cofre nao baixou) — montar assim publica
    # diretorio encolhido em silencio (797 -> 386). Aborta.
    if resumo['sem_entrega'] and not glob.glob(
            str(BASE / 'results-*.json')):
        raise RuntimeError(
            f"{resumo['sem_entrega']} QUEROs sem entrega e nenhum "
            'results-*.json no disco: entregas nao baixaram do '
            'cofre, montagem abortada sem publicar')

    # ---- 2c) a pilha das difíceis (estaciona-e-segue) ----
    # Estação estacionada = LEITURA PENDENTE no diretório: com
    # ficha real, a ficha ganha a marca 'pendente' (a leitura nova
    # não completou; os vereditos antigos seguem valendo); sem
    # ficha, nasce a ficha mínima pendente — nenhum veredito.
    pilha = _load(BASE / 'dificeis.json', {})
    resumo['pendentes'] = 0
    for item in (pilha.get('itens') or []):
        wn = item.get('want_number')
        want = wants.get(wn) or {}
        m = re.match(r'道の駅\s*(.+?)\s*\((.+)\)\s*$',
                     want.get('what') or '')
        if not m:
            continue
        nome_w, parens = m.group(1), m.group(2)
        pref = next((jp for jp, _ in PREFS if parens.startswith(jp)),
                    None)
        muni = parens[len(pref):] if pref else parens
        i = _casa(pref, muni, nome_w) if pref else None
        if i is None:
            continue
        resumo['pendentes'] += 1
        if i in records:
            records[i]['pendente'] = {
                'motivo': item.get('motivo') or 'OUTRO',
                'desde': (item.get('estacionada_em') or '')[:10],
                'tentativas': item.get('tentativas') or 1}
        else:
            records[i] = _registro_pendente(estacoes[i], item)
            prov[i] = {'lido_em': None, 'origem': 'dificeis.json'}

    # ---- 2c2) ficha publicada nao some em silencio ----
    # Defeito 2026-12-16: 5 estacionadas sairam da pilha com
    # entrega sem lugar oficial (a montagem so monta camada
    # oficial), a ficha minima pendente sumiu e o piso abortou
    # 807 < 812 em toda rodada. Regra: ficha ja publicada so
    # sai quando leitura oficial entra no lugar; sem
    # substituta, ela fica, marcada LEITURA PENDENTE.
    # Defeito 2026-12-17: o mesmo sumico atingiu ficha NAO
    # pendente (novas 439 -> 438 apos entrega da caca, 811 <
    # piso 812, 49 rodadas vermelhas) e a preservacao so de
    # pendentes nao pegou. A regra vale pra TODA ficha
    # publicada (v presente), nao so pendente. Teto de
    # preservacao: sumico em massa e entrada incompleta
    # (797 -> 386), nao se preserva em silencio — aborta.
    TETO_PRESERVACAO = 20
    resumo['pendentes_preservadas'] = 0
    preservadas = []
    try:
        _html = (BASE / 'diretorio/michi-no-eki.html').read_text(
            encoding='utf-8')
        _m = re.search(r'const DATA = (\{.*?\});\n', _html, re.S)
        _data = json.loads(_m.group(1)) if _m else {}
    except Exception:
        _data = {}
    _sumidas = []
    for _pref in _data.get('prefs') or []:
        for _s in _pref.get('stations') or []:
            if not _s.get('v'):
                continue
            i = _casa(_pref.get('jp'), _s.get('m'), _s.get('n'))
            if i is None or i in records:
                continue
            _sumidas.append((i, _s))
    if len(_sumidas) > TETO_PRESERVACAO:
        raise RuntimeError(
            f'{len(_sumidas)} fichas publicadas sumiram da '
            f'entrada (teto de preservacao {TETO_PRESERVACAO}): '
            'entrada incompleta, abortada sem publicar')
    for i, _s in _sumidas:
        _pend = (_s.get('v') or {}).get('pend') or {}
        records[i] = _registro_pendente(estacoes[i], {
            'motivo': _pend.get('motivo') or 'SUMIU_DA_ENTRADA',
            'estacionada_em': _pend.get('desde') or '',
            'tentativas': _pend.get('tentativas') or 1,
            'want_number': None})
        prov[i] = {'lido_em': None,
                   'origem': 'ficha publicada preservada'}
        resumo['pendentes'] += 1
        resumo['pendentes_preservadas'] += 1
        preservadas.append(_s.get('n'))
    if preservadas:
        print('montagem: fichas publicadas preservadas '
              '(sumiram da entrada sem leitura oficial): '
              + ', '.join(str(p) for p in preservadas))

    # ---- 2d) camada de pictogramas (visto em foto, sem veredito)
    resumo['pictogramas'] = _sobrepor_pictogramas(
        records, estacoes, idx)

    # ---- 2b) relatos do povo (QUEM FOI DIZ — faixa sem selo) ----
    relatos, erro_relatos = _buscar_relatos()
    if erro_relatos:
        print(f'montagem: relatos do povo indisponiveis '
              f'({erro_relatos}) — montando sem a faixa do povo e '
              'sem tocar em prioridades-povo.json', file=sys.stderr)
        relatos = {}
        prio = None
    else:
        prio = _prioridades_povo(estacoes, records, relatos)

    # ---- 3) ondas por província ----
    arquivos = {}
    por_pref = {}
    for i in records:
        por_pref.setdefault(estacoes[i]['pref'], []).append(i)
    for pref, ids in sorted(por_pref.items()):
        ids.sort()  # ordem do registro dentro da província
        recs = [records[i] for i in ids]
        datas = [prov[i]['lido_em'] for i in ids if prov[i]['lido_em']]
        pt = PT_OF[pref]
        onda = {'gerado_em': max(datas) if datas else None,
                'nota_geral': f'Montagem automática do Karutaro: '
                              f'{len(recs)} estações lidas de {pref} '
                              f'({pt}), direto do banco de leituras.',
                'wave': f'diretorio-{slug_pt(pt)}',
                'stations': recs}
        arquivos[f'diretorio/wave-{slug_pt(pt)}.json'] = \
            json.dumps(onda, ensure_ascii=False, indent=1, sort_keys=True) + '\n'
        resumo['por_pref'][pref] = len(recs)
    resumo['montadas'] = len(records)
    resumo['sem_par'] = len(sem_par)

    # Piso de cobertura (2026-12-16): montadas nunca diminui
    # entre publicações. Abaixo do piso, a entrada está
    # incompleta e a montagem aborta sem publicar; acima, o
    # piso sobe junto na mesma gravação. O vigia
    # diretorio/teste_estacoes_vigia.py prova o publicado.
    # Diagnostico sempre no log (defeito 2026-12-16: 807 < piso
    # 812 sem dizer qual balde caiu): contagens por balde e os
    # QUEROs barrados no portao de entrega, com motivo.
    print(f"montagem baldes: classicas {resumo['classicas']} · "
          f"novas {resumo['novas']} · mescladas "
          f"{resumo['mescladas']} · pendentes "
          f"{resumo.get('pendentes', 0)} · sem_par "
          f"{resumo['sem_par']} · sem_entrega "
          f"{resumo['sem_entrega']} "
          f"[{', '.join(sem_entrega_lista)}]")
    piso = _load(BASE / 'diretorio/piso-cobertura.json', {})
    piso_montadas = piso.get('montadas_minimas') or 0
    piso_registro = piso.get('registro') or 0
    if resumo['montadas'] < piso_montadas:
        raise RuntimeError(
            f"montagem com {resumo['montadas']} fichas < piso de "
            f'cobertura {piso_montadas}: entrada incompleta, '
            'abortada sem publicar')
    if resumo['registro'] < piso_registro:
        raise RuntimeError(
            f"registro com {resumo['registro']} estações < piso "
            f'{piso_registro}: entrada incompleta, abortada sem '
            'publicar')
    arquivos['diretorio/piso-cobertura.json'] = json.dumps(
        {'montadas_minimas': max(piso_montadas, resumo['montadas']),
         'registro': resumo['registro'],
         'regra': piso.get('regra') or
         'montadas nunca diminui entre publicações; a montagem '
         'sobe o piso quando a cobertura cresce e aborta abaixo dele'},
        ensure_ascii=False, indent=1, sort_keys=True) + '\n'

    arquivos['diretorio/sem-par.json'] = json.dumps(
        {'gerado_em': max([prov[i]['lido_em'] for i in prov
                           if prov[i]['lido_em']], default=None),
         'total': len(sem_par), 'itens': sem_par},
        ensure_ascii=False, indent=1, sort_keys=True) + '\n'

    # ---- 4) as páginas: PT + EN/JP nativos, dado um só ----
    arquivos['diretorio/michi-no-eki.html'] = _pagina(
        estacoes, records, prov, relatos)
    for _lang in ('en', 'ja'):
        arquivos[f'diretorio/{_lang}/michi-no-eki.html'] = _pagina(
            estacoes, records, prov, relatos, lang=_lang)
    if prio is not None:
        arquivos['prioridades-povo.json'] = json.dumps(
            {'total': len(prio), 'itens': prio},
            ensure_ascii=False, indent=1, sort_keys=True) + '\n'
        resumo['relatos_estacoes'] = len(relatos)
        resumo['prioridades_povo'] = len(prio)
    else:
        resumo['relatos'] = 'indisponivel'
    arquivos['diretorio/resumo.json'] = json.dumps(
        resumo, ensure_ascii=False, indent=1, sort_keys=True) + '\n'
    return arquivos, resumo


def _fmt_data(iso):
    if not iso:
        return ''
    m = re.match(r'(\d{4})-(\d{2})-(\d{2})', iso)
    return f'{m.group(3)}/{m.group(2)}/{m.group(1)}' if m else iso


def _pagina(estacoes, records, prov, relatos, lang='pt'):
    """Porte do build-michi.py da casa — mesmo layout, CSS e JS;
    muda só a camada de entrada (registro do repo + fichas montadas)
    e os carimbos de data, que passam a vir de cada ficha."""
    from urllib.parse import quote as _quote
    stations = []
    for i, e in enumerate(estacoes):
        ym = (e['ano'], e['mes']) if e.get('ano') else None
        stations.append({
            'idx': i, 'pref': e['pref'], 'name': e.get('nome'),
            'reading': e.get('leitura') or '', 'round': e.get('leva'),
            'ym': ym, 'muni': e.get('municipio'), 'url': e.get('site') if str(e.get('site') or '').startswith(('https://','http://')) else '',
            'url2': '', 'maps': e.get('maps') or (
                'https://www.google.com/maps/search/?api=1&query='
                + _quote(f"道の駅 {e.get('nome')} {e['pref']}{e.get('municipio')}"))})
    by_pref = {jp: [] for jp, _ in PREFS}
    for s in stations:
        by_pref[s['pref']].append(s)

    def age_of(ym):
        if not ym:
            return None
        y, m = ym
        return 2026 - y - (1 if m > 11 else 0)

    pt_of = dict(PREFS)
    for jp, sts in by_pref.items():
        dated = [s for s in sts if s['ym']]
        dated.sort(key=lambda s: s['ym'])
        rank = {id(s): i + 1 for i, s in enumerate(dated)}
        oldest, newest = (dated[0], dated[-1]) if dated else (None, None)
        for s in sts:
            cur = []
            pt = pt_of[jp]
            nome_pref = jp if lang == 'ja' else pt
            if s['ym'] == (1993, 4):
                cur.append({
                    'pt': 'Nasceu junto com o sistema: é da primeira leva de michi-no-eki do Japão, registrada em abril de 1993.',
                    'en': 'Born with the system itself: one of Japan’s very first michi-no-eki, registered in April 1993.',
                    'ja': '制度と一緒に生まれた駅です。1993年4月に登録された、日本で最初の道の駅の一つです。'}[lang])
            if oldest is not None and s is oldest and len(dated) > 1:
                cur.append({
                    'pt': f'É a estação mais antiga de {pt}.',
                    'en': f'The oldest station in {nome_pref}.',
                    'ja': f'{nome_pref}で最古の駅です。'}[lang])
            if newest is not None and s is newest and len(dated) > 1 and s is not oldest:
                cur.append({
                    'pt': f'É a estação mais nova de {pt}.',
                    'en': f'The newest station in {nome_pref}.',
                    'ja': f'{nome_pref}で最新の駅です。'}[lang])
            if s['ym'] and rank.get(id(s), 99) in (2, 3) and len(dated) > 5:
                cur.append({
                    'pt': f'É a {rank[id(s)]}ª mais antiga de {pt}.',
                    'en': f'The {"second" if rank[id(s)] == 2 else "third"}-oldest station in {nome_pref}.',
                    'ja': f'{nome_pref}で{rank[id(s)]}番目に古い駅です。'}[lang])
            if not any('\u4e00' <= ch <= '\u9fff' for ch in s['name']):
                cur.append({
                    'pt': f'O nome é todo em kana — {s["name"]} — sem nenhum kanji, coisa rara neste registro.',
                    'en': f'The name is all kana — {s["name"]} — not a single kanji, rare in this registry.',
                    'ja': f'名前はすべて仮名です — {s["name"]} — 漢字が一つもないのは、この登録では珍しいことです。'}[lang])
            s['cur'] = cur[:3]
            s['age'] = age_of(s['ym'])

    for s in stations:
        rec = records.get(s['idx'])
        if rec:
            s['name'] = rec['name']
            s['v'] = {'b': rec.get('banho'), 'e': rec.get('especialidade'),
                      'c': rec.get('cenario'), 'h': rec.get('hours'),
                      'proib': rec.get('shachuhaku_proibido'),
                      'src': rec.get('source'),
                      'pet': rec.get('pet'), 'fech': rec.get('fechamento'),
                      'shach': rec.get('shachuhaku'),
                      'pend': rec.get('pendente'),
                      # passada REAL do registro: sem o campo,
                      # fica None e a ficha NAO ganha selo (o default
                      # 'completa' marcava ficha classica sem leitura
                      # funda como se fosse completa).
                      'passada': rec.get('passada'),
                      'lido': _fmt_data(rec.get('lido_em')
                                        or prov[s['idx']]['lido_em']),
                      'formato': rec.get('formato') or 'roteiro-classico'}
            s['chave'] = chave_estacao(estacoes[s['idx']])
            if rec.get('pictogramas_foto'):
                s['pic'] = rec['pictogramas_foto']
            agg = relatos.get(s['chave'])
            if agg and int(agg.get('relatos') or 0) >= 1:
                s['povo'] = {
                    'b': [int(agg.get('banho_sim') or 0),
                          int(agg.get('banho_nao') or 0)],
                    'c': [int(agg.get('cachorro_sim') or 0),
                          int(agg.get('cachorro_nao') or 0)],
                    'd': [int(agg.get('dormiu_sim') or 0),
                          int(agg.get('dormiu_nao') or 0)],
                    'tot': int(agg.get('relatos') or 0),
                    'rec': (agg.get('recente') or '')[:7]}
            s['maps'] = ('https://www.google.com/maps/search/?api=1&query='
                         + _quote(f"道の駅 {rec['name']} {s['pref']}{s['muni']}"))

    DATA = {'prefs': []}
    for jp, pt in PREFS:
        sts = by_pref[jp]
        dated = [s for s in sts if s['ym']]
        dated.sort(key=lambda s: s['ym'])
        DATA['prefs'].append({
            'jp': jp, 'pt': pt, 'n': len(sts),
            'lidas': sum(1 for s in sts if s.get('v')),
            'banho': sum(1 for s in sts
                         if (s.get('v') or {}).get('b')
                         and s['v']['b'].get('tem') is True),
            'founding': sum(1 for s in sts if s['ym'] == (1993, 4)),
            'oldest': ({'n': dated[0]['name'], 'y': dated[0]['ym'][0]}
                       if dated else None),
            'newest': ({'n': dated[-1]['name'], 'y': dated[-1]['ym'][0]}
                       if dated else None),
            'stations': [{
                'n': s['name'], 'r': s['reading'], 'm': s['muni'],
                'u': s['url'], 'u2': s['url2'], 'maps': s['maps'],
                'y': s['ym'][0] if s['ym'] else None,
                'mo': s['ym'][1] if s['ym'] else None,
                'rd': s['round'], 'age': s['age'], 'cur': s['cur'],
                'v': s.get('v'), 'fund': s['ym'] == (1993, 4)}
                for s in sts]})
    for pdata, (jp, _pt) in zip(DATA['prefs'], PREFS):
        for sd, s in zip(pdata['stations'], by_pref[jp]):
            if s.get('chave'):
                sd['chave'] = s['chave']
            if s.get('povo'):
                sd['povo'] = s['povo']
            if s.get('pic'):
                sd['pic'] = s['pic']
    n_sites = sum(1 for s in stations if s['url'])
    n_lidas = len(records)
    datas = [prov[i]['lido_em'] for i in prov if prov[i]['lido_em']]
    montado_em = _fmt_data(max(datas)) if datas else ''
    json_data = json.dumps(DATA, ensure_ascii=False).replace(
        '</', '<\\/')  # dado nao fecha o <script> da pagina

    coords = _load(BASE / 'muni-coords.json', {})
    coords_json = json.dumps(coords, ensure_ascii=False).replace(
        '</', '<\\/')
    leaflet_css = (BASE / 'vendor/leaflet.css').read_text(encoding='utf-8')
    leaflet_js = (BASE / 'vendor/leaflet.js').read_text(
        encoding='utf-8').replace('</script', '<\\/script')

    page = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="manifest" href="../pwa/estacoes-pt.webmanifest?v=__VERSAO_ICONE__"><meta name="theme-color" content="#31572c"><link rel="apple-touch-icon" href="../icons/salas/estacoes-apple-__VERSAO_ICONE__.png"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Estações"><script>if('serviceWorker' in navigator)navigator.serviceWorker.register('../sw.js').catch(function(){});</script>
<title>AGAINDEX — Michi-no-eki: as 1.234 estações de estrada do Japão</title>
<style>__LEAFLET_CSS__</style>
<style>__CSS__</style></head><body><div class="wrap">
<nav class="agxnav" aria-label="Navegação Againdex"><a class="agxlogo" href="../casa/">AGAINDEX</a><span class="agxlinks"><a href="../casa/">Casa</a><a href="../casa/#salas">Salas</a><a href="../diretorio/michi-no-eki.html" aria-current="page">Estações</a><a href="../diretorio/banhos.html">Banhos</a><a href="../jvgt/placar.html">Placar</a><a class="agxemp" href="../empresa/" title="Para empresas">Empresas ↗</a></span></nav>

<div class="screen on" id="s-index">
 <h1>Michi-no-eki</h1>
 <div class="meta" style="font-size:16px;color:#333;max-width:62ch">O painel das estações de estrada do Japão: onde fica, site oficial, pode dormir no carro? — cada ficha responde com fonte e data, no modelo PODE / NÃO PODE / NÃO DIZ.</div>
 <div class="pulse">hoje · <b>1.234 fichas</b> · <b>__N_SITES__ com site oficial</b> · <b>__N_LIDAS__ lidas a fundo pelo Karutaro</b> · registro oficial do ministério (set/2026) · camada verificada crescendo estação a estação</div>
 <div class="legenda-evidencia" style="margin:14px 0;padding:12px 14px;border:1px solid rgba(127,127,127,.35);border-radius:12px;font-size:14px;line-height:1.55"><b>Como ler os selos:</b> <b>OFICIAL</b> — informação na página oficial do estabelecimento ou órgão. <b>SEGUNDO A FONTE</b> — fonte pública nomeada, não a página oficial principal. <b>NÃO DIZ</b> — a fonte foi lida, mas não informa o campo; não é “não pode”. <b>NÃO LIDO</b> — ficha ainda não analisada. <b>FONTE INACESSÍVEL</b> — o robô não conseguiu consultar a fonte. <b>DIVERGÊNCIA</b> — fontes ou registros conflitantes. Revisão recomendada após 90 dias da leitura.</div>
 <div class="meta" style="margin:10px 0">Preço da vida: <a href="../cesta/">QUANTO TÁ? — a cesta (arroz, gasolina, diesel, lampião) e quanto o povo diz que pagou →</a></div>
 <input id="busca" type="text" placeholder="Buscar estação, cidade ou província… (ex.: Nagano, めぬま)" oninput="buscar(this.value)">
 <div id="resultados"></div>
 <h2>Províncias</h2>
 <div class="cols" id="prefcols"></div>
 <div class="seal">Camada base: lista oficial do MLIT (Ministério da Terra, Infraestrutura, Transporte e Turismo), registro de 4/9/2026 — as 1.234 estações, com município, data de registro e site oficial de cada uma. As respostas de regra nacional (estacionamento e banheiro 24h, cochilo) valem para todas; banho, especialidade e cenário entram ficha a ficha, com a leitura da página oficial — onde não foi lido, a ficha diz NÃO DIZ. Página atualizada a partir das leituras, estação a estação.</div>
</div>

<div class="screen" id="s-prov">
 <div class="back"><a onclick="go('s-index')">← todas as províncias</a></div>
 <h1 id="prov-title"></h1>
 <div id="provmap"></div>
 <div class="note">Pinos no <b>município</b> (posição aproximada da cidade/vila) — o ponto exato de cada estação está no link de mapa dentro da ficha.<br><b>Legenda:</b> pino preto = estações do município já lidas a fundo · cinza escuro = parte lida · cinza claro = na fila de leitura · <span style="color:#0b57d0"><b>anel azul</b></span> = tem banho · número = estações no município.</div>
 <button class="mapbtn" onclick="pertoDeMim()">◎ Perto de mim: mostrar distâncias e ordenar</button>
 <div id="prov-lines"></div>
</div>

<div class="screen" id="s-ficha">
 <div class="back"><a id="ficha-back">← província</a></div>
 <div id="ficha-body"></div>
</div>

<div class="agxfoot"><a href="../casa/">Casa</a><a href="../casa/#salas">Salas</a><a href="../diretorio/michi-no-eki.html">Estações</a><a href="../diretorio/banhos.html">Banhos</a><a href="../jvgt/placar.html">Placar</a><a href="../dados/amostra-50.jsonl">Amostra grátis</a><a href="../empresa/">Para empresas</a><a href="../empresa/terms.html">Termos</a><a href="../empresa/privacy.html">Privacidade</a><a href="../empresa/legal.html">Legal</a></div>
</div>
<script>__LEAFLET_JS__</script>
<script>
const MONTADO_EM = '__MONTADO_EM__';
const DATA = __DATA__;
const COORDS = __COORDS__;
__JS__
</script>
</body></html>"""
    page = page.replace('__VERSAO_ICONE__', pwa_salas.VERSAO_ICONE)
    page = page.replace('__LEAFLET_CSS__', leaflet_css)
    page = page.replace('__CSS__', CSS)
    page = page.replace('__N_SITES__', str(n_sites))
    page = page.replace('__N_LIDAS__', str(n_lidas))
    page = page.replace('__LEAFLET_JS__', leaflet_js)
    page = page.replace('__MONTADO_EM__', montado_em)
    page = page.replace('__DATA__', json_data)
    page = page.replace('__COORDS__', coords_json)
    page = page.replace('__JS__', JS + POVO_JS)
    if lang in ('en', 'ja'):
        # moldura nativa sobre o mesmo dado (diretorio/linguas.py)
        import importlib.util as _ilu
        _spec = _ilu.spec_from_file_location(
            'diretorio_linguas', BASE / 'diretorio' / 'linguas.py')
        _ling = _ilu.module_from_spec(_spec)
        _spec.loader.exec_module(_ling)
        page = _ling.transformar(page, lang, 'michi-no-eki.html')
    return page


CSS = '\n body{font-family:Arial,Helvetica,sans-serif;margin:0;color:#000;background:#fff;font-size:15px;line-height:1.45}\n .wrap{max-width:680px;margin:0 auto;padding:14px 16px 40px}\n .mast{font-weight:bold;letter-spacing:2px;font-size:13px;border-bottom:3px solid #000;padding-bottom:6px}\n h1{font-size:22px;margin:12px 0 2px} h2{font-size:16px;margin:18px 0 4px}\n .pulse{color:#333;font-size:13px;border:1px dashed #999;padding:6px 8px;margin:10px 0}\n a{color:#00e;text-decoration:underline;cursor:pointer}\n .cols{columns:2;column-gap:28px}.cols div{break-inside:avoid;padding:2px 0}\n .line{padding:7px 0;border-bottom:1px solid #ddd}\n .meta{font-size:13px;color:#333}\n .tag{display:inline-block;background:#000;color:#fff;font-size:11px;padding:1px 6px;margin-right:4px}\n .qa{margin:10px 0}.qa div{padding:6px 0;border-bottom:1px solid #eee}\n .q{font-weight:bold}\n .cur{border-left:4px solid #d9a514;background:#fdf6e0;padding:8px 10px;margin:12px 0}\n .cur .t{font-weight:bold;font-size:12px;letter-spacing:1px}\n .comment{border:2px solid #000;padding:10px 12px;margin:16px 0}\n .comment .who{font-weight:bold;font-size:12px;letter-spacing:1px}\n .seal{border:1px solid #999;padding:8px 10px;font-size:12.5px;color:#333;margin-top:14px}\n .back{font-size:13px}.note{font-size:12.5px;color:#555}\n .screen{display:none}.screen.on{display:block}\n #provmap{height:330px;border:2px solid #000;margin:10px 0;background:#e8e8e8}\n .dist{color:#0b57d0;font-weight:bold}\n .mapbtn{border:2px solid #000;background:#fff;padding:7px 10px;font-size:14px;cursor:pointer;margin:4px 0}\n .pindot{width:13px;height:13px;border-radius:50% 50% 50% 0;background:#000;border:2px solid #fff;transform:rotate(-45deg);box-shadow:0 1px 4px rgba(0,0,0,.45)}\n .pin{background:none;border:none}\n .pinwrap{position:relative;width:18px;height:18px}\n .pindot.some{background:#777}\n .pindot.none{background:#e3e3e3;border-color:#999}\n .pindot.bath{box-shadow:0 0 0 2.5px #0b57d0,0 1px 4px rgba(0,0,0,.45)}\n .pincount{position:absolute;top:-8px;right:-10px;background:#000;color:#fff;border-radius:8px;font-size:10px;line-height:1.25;padding:0 4px;border:1.5px solid #fff;font-weight:bold}\n input#busca{width:100%;box-sizing:border-box;padding:9px;font-size:15px;border:2px solid #000;margin:8px 0}\n .big{font-size:17px;font-weight:bold}\n .povo{border:2px dashed #666;padding:10px 12px;margin:16px 0;background:#f7f7f7}\n .povo .who{font-weight:bold;font-size:12px;letter-spacing:1px}\n .povo-form{border:2px solid #000;padding:10px 12px;margin:16px 0}\n .povo-form .who{font-weight:bold;font-size:12px;letter-spacing:1px}\n .prow{margin:9px 0}\n .tap{border:2px solid #000;background:#fff;padding:5px 12px;font-size:14px;cursor:pointer;margin:2px 4px 2px 0}\n .tap.sel{background:#000;color:#fff}\n .povo-form input[type=month]{border:2px solid #000;padding:5px;font-size:14px;background:#fff}\n .picbox{border:2px dashed #666;padding:10px 12px;margin:16px 0}\n .picbox .who{font-weight:bold;font-size:12px;letter-spacing:1px}\n .picrow{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}\n .pic{display:flex;flex-direction:column;align-items:center;width:78px;padding:7px 2px 5px;border:1.5px solid #000;color:#000;text-decoration:none}\n .pic svg{width:30px;height:30px;fill:none;stroke:#000;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}\n .pic span{font-size:11px;margin-top:3px;text-align:center;line-height:1.2}\n @media (min-width:900px){ .wrap{max-width:1080px;padding:22px 28px 56px} h1{font-size:28px} h2{font-size:19px} .cols{columns:3} #provmap{height:480px} body{font-size:15.5px} }\n\n/* navegacao unificada Againdex */\n.agxnav{position:sticky;top:0;z-index:50;display:flex;align-items:center;gap:14px;padding:9px 2px;margin:0 0 6px;background:#fff;border-bottom:2px solid #111;font-family:-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif}\n.agxnav .agxlogo{font-weight:900;letter-spacing:2px;font-size:14px;color:#111;text-decoration:none;white-space:nowrap}\n.agxnav .agxlinks{display:flex;gap:14px;overflow-x:auto;scrollbar-width:none;font-size:13px;font-weight:700;white-space:nowrap;padding:2px 0}\n.agxnav .agxlinks::-webkit-scrollbar{display:none}\n.agxnav a{color:#333;text-decoration:none}\n.agxnav a:hover{color:#bb141d}\n.agxnav a[aria-current="page"]{color:#111;border-bottom:3px solid #bb141d;padding-bottom:1px}\n.agxnav a.agxemp{color:#bb141d}\n\n/* menu Againdex v2 — pilulas, estado atual preto, toque 44px (12/12) */\n.agxnav{position:sticky;top:0;z-index:50;display:flex;flex-wrap:wrap;align-items:center;\n  gap:4px 12px;padding:10px 0 8px;background:#fbfbfa;border-bottom:1px solid rgba(17,17,17,.1);\n  font-family:-apple-system,BlinkMacSystemFont,"SF Pro Text","Hiragino Sans","Noto Sans JP","Segoe UI",sans-serif}\n.agxnav .linha1{display:flex;align-items:center;justify-content:space-between;gap:10px;width:100%}\n.agxnav .agxlogo{display:inline-flex;align-items:center;min-height:44px;font-weight:800;\n  letter-spacing:.14em;font-size:14.5px;color:#111;text-decoration:none;white-space:nowrap}\n.agxnav .agxlogo::after{content:".";color:#bb141d;letter-spacing:0}\n.agxnav .agxlang{display:inline-flex;gap:2px;background:rgba(17,17,17,.06);border-radius:14px;\n  padding:3px;margin-left:auto}\n.agxnav .agxlang a{display:inline-flex;align-items:center;justify-content:center;min-width:46px;\n  min-height:44px;padding:0 11px;font-size:12.5px;white-space:nowrap;font-weight:600;color:#5c5c60;text-decoration:none;border-radius:11px}\n.agxnav .agxlang a:hover{color:#111}\n.agxnav .agxlang a[aria-current="true"]{background:#111;color:#fff;box-shadow:none}\n.agxnav .agxlinks{display:flex;gap:6px;flex:1 1 100%;order:3;overflow-x:auto;scrollbar-width:none;\n  padding:4px 0 2px;-webkit-mask-image:linear-gradient(90deg,#000 93%,transparent);\n  mask-image:linear-gradient(90deg,#000 93%,transparent)}\n.agxnav .agxlinks::-webkit-scrollbar{display:none}\n.agxnav .agxlinks a{display:inline-flex;align-items:center;justify-content:center;min-height:44px;\n  padding:0 14px;border-radius:14px;background:rgba(17,17,17,.05);color:#111;font-size:13.5px;\n  font-weight:600;text-decoration:none;white-space:nowrap;border-bottom:0;transition:background .15s ease}\n.agxnav .agxlinks a:hover{background:rgba(17,17,17,.1);color:#111;text-decoration:none}\n.agxnav .agxlinks a[aria-current="page"]{background:#111;color:#fff;box-shadow:none;border-bottom:0}\n.agxnav .agxlinks a.agxemp,.agxnav a.agxemp{background:transparent;color:#5c5c60;\n  box-shadow:inset 0 0 0 1px rgba(17,17,17,.18);font-weight:600}\n.agxnav a.agxemp:hover{color:#111;background:rgba(17,17,17,.05)}\n@media (prefers-reduced-motion:reduce){.agxnav .agxlinks a{transition:none}}\n.agxnav .agxlinks:not(:has(>a:nth-child(7))){overflow-x:visible;-webkit-mask-image:none;mask-image:none}\n.agxnav .agxlinks:not(:has(>a:nth-child(7))) a{flex:1 1 auto;padding:0 2px;font-size:12.5px}\n@media (min-width:900px){.agxnav .agxlinks a{flex:0 1 auto;padding:0 16px}}\n\n\n.agxfoot{margin-top:26px;padding-top:14px;border-top:2px solid #111;font-size:13px;line-height:2;text-align:center;font-family:-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif}\n.agxfoot a{color:#333;font-weight:700;text-decoration:none;margin:0 7px;white-space:nowrap}\n.agxfoot a:hover{color:#bb141d}\nhtml{scroll-behavior:smooth}\n@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}\n\n body{font-family:-apple-system,"Hiragino Sans","Noto Sans JP","Segoe UI",sans-serif;line-height:1.55;-webkit-font-smoothing:antialiased}\n .wrap{max-width:760px;padding:18px 18px 48px}\n .mast{font-weight:900;letter-spacing:3px}\n h1{font-size:32px;letter-spacing:-.5px;line-height:1.15;margin:18px 0 8px}\n h2{font-size:21px;margin:26px 0 10px}\n .pulse{border:0;border-top:2px solid #111;border-bottom:1px solid #e3e3e0;padding:9px 0;color:#333}\n a{color:#bb141d;text-decoration:none}\n a:hover{text-decoration:underline}\n .cols{display:grid;grid-template-columns:repeat(2,1fr);gap:10px;columns:auto}\n .indice-card{display:flex;flex-direction:column;gap:1px;border:1.5px solid #111;padding:13px 15px;color:#111;background:#fff;cursor:pointer}\n .indice-card:hover{text-decoration:none;background:#111;color:#fff}\n .indice-card:hover .indice-jp,.indice-card:hover .indice-meta{color:#ccc}\n .indice-jp{font-size:13px;color:#5a5a5a}\n .indice-pt{font-size:20px;font-weight:800;letter-spacing:-.3px}\n .indice-n{font-size:14px;margin-top:4px}\n .indice-n b{font-size:19px}\n .indice-meta{font-size:12.5px;color:#5a5a5a}\n .line{padding:10px 0;border-bottom:1px solid #e3e3e0}\n .line a{font-weight:700;color:#111;font-size:16px}\n .tag{background:#111;border-radius:2px;letter-spacing:.5px}\n .tag-banho{background:#0a6b2d}\n .tag-lida{background:#fff;color:#111;border:1.5px solid #111}\n input#busca{border:1.5px solid #111;padding:12px 14px;font-size:16px}\n .qa div{padding:9px 0;border-bottom:1px solid #f0f0ec}\n .comment{padding:13px 15px}\n .seal{border-color:#c9c9c4;padding:14px 16px;line-height:1.6}\n .mapbtn{border:1.5px solid #111;font-weight:700;padding:9px 14px}\n .mapbtn:hover{background:#111;color:#fff}\n @media (min-width:900px){.wrap{max-width:1120px;padding:26px 32px 64px}h1{font-size:40px}.cols{grid-template-columns:repeat(4,1fr);columns:auto}}\n @media (max-width:520px){.indice-pt{font-size:17px}}\n'

JS = '\nconst $ = id => document.getElementById(id);\nfunction go(id){document.querySelectorAll(\'.screen\').forEach(s=>s.classList.remove(\'on\'));$(id).classList.add(\'on\');window.scrollTo(0,0);}\nfunction esc(s){return (s||\'\').replace(/&/g,\'&amp;\').replace(/</g,\'&lt;\');}\nconst MESES = [\'\',\'janeiro\',\'fevereiro\',\'março\',\'abril\',\'maio\',\'junho\',\'julho\',\'agosto\',\'setembro\',\'outubro\',\'novembro\',\'dezembro\'];\n// índice\n$(\'prefcols\').innerHTML = DATA.prefs.map((p,i)=>\'<a class="indice-card" onclick="showProv(\'+i+\')"><span class="indice-jp">\'+esc(p.jp)+\'</span><span class="indice-pt">\'+esc(p.pt)+\'</span><span class="indice-n"><b>\'+p.n+\'</b> estações</span><span class="indice-meta">\'+p.lidas+\' lidas a fundo\'+(p.banho?\' · \'+p.banho+\' com banho\':\'\')+\'</span></a>\').join(\'\');\nfunction buscar(q){\n  q = (q||\'\').trim(); const box = $(\'resultados\');\n  if(q.length < 1){box.innerHTML=\'\';return;}\n  let out = [];\n  DATA.prefs.forEach((p,pi)=>p.stations.forEach((s,si)=>{\n    if(s.n.includes(q) || (s.r && s.r.includes(q)) || s.m.includes(q) || p.pt.toLowerCase().includes(q.toLowerCase())) out.push([pi,si,p,s]);\n  }));\n  box.innerHTML = out.slice(0,40).map(([pi,si,p,s])=>\'<div class="line"><a onclick="showFicha(\'+pi+\',\'+si+\')">\'+esc(s.n)+\'</a> <span class="meta">\'+esc(p.jp)+\' \'+esc(p.pt)+\' · \'+esc(s.m)+\'</span></div>\').join(\'\')\n    || \'<div class="meta">Nada encontrado com esse nome.</div>\';\n}\nfunction showProv(i){\n  const p = DATA.prefs[i];\n  $(\'prov-title\').textContent = p.jp + \' \' + p.pt;\n  let head = \'<div class="meta">\'+p.n+\' estações (\'+(p.n/1234*100).toFixed(1)+\'% do Japão) · <b>\'+p.lidas+\' lidas a fundo</b>\'+(p.banho?\' · \'+p.banho+\' com banho confirmado\':\'\')+\'.\';\n  if(p.oldest) head += \' A mais antiga é <b>\'+esc(p.oldest.n)+\'</b> (\'+p.oldest.y+\'); a mais nova, <b>\'+esc(p.newest.n)+\'</b> (\'+p.newest.y+\').\';\n  if(p.founding) head += \' \'+p.founding+\' são da leva fundadora de 1993.\';\n  head += \'</div>\';\n  $(\'prov-lines\').innerHTML = head + p.stations.map((s,si)=>{\n    let marks = \'\';\n    if(s.v && s.v.b && s.v.b.tem===true) marks += \' <span class="tag tag-banho">BANHO</span>\';\n    if(s.v) marks += \' <span class="tag tag-lida">LIDA</span>\';\n    if(s.fund) marks += \' <span class="tag">1993</span>\';\n    return \'<div class="line"><a onclick="showFicha(\'+i+\',\'+si+\')">\'+esc(s.n)+\'</a> <span class="meta">\'+esc(s.m)+(s.y?\' · desde \'+s.y:\'\')+\'</span>\'+marks+\'</div>\';\n  }).join(\'\');\n  go(\'s-prov\');\n  curProv = i;\n  setTimeout(()=>drawMap(i), 60);\n}\nfunction qa(q,a){return \'<div><span class="q">\'+q+\'</span><br>\'+a+\'</div>\';}\nconst PIC_ROT = {estacionamento:\'Estacionamento\',loja:\'Loja\',restaurante:\'Restaurante\',area_piquenique:\'Área de piquenique\',banheiro:\'Banheiro\',dog_run:\'Dog run\'};\nconst PIC_ORDEM = [\'estacionamento\',\'loja\',\'restaurante\',\'area_piquenique\',\'banheiro\',\'dog_run\'];\nconst PIC_ICONS = {\n estacionamento:\'<svg viewBox="0 0 24 24"><rect x="3.5" y="3.5" width="17" height="17"></rect><text x="12" y="17.5" text-anchor="middle" font-size="12" font-weight="bold" fill="#000" stroke="none">P</text></svg>\',\n loja:\'<svg viewBox="0 0 24 24"><path d="M4 9.5 L5.5 4 H18.5 L20 9.5 M4 9.5 H20 M5.5 9.5 V20 H18.5 V9.5 M9.5 20 V14 H14.5 V20"></path></svg>\',\n restaurante:\'<svg viewBox="0 0 24 24"><path d="M5.5 3 V7.5 M9.5 3 V7.5 M5.5 5.2 H9.5 M7.5 7.5 V21 M16.5 3 C14.8 5.2 14.8 8.2 16.5 10.2 V21 M16.5 3 V21"></path></svg>\',\n area_piquenique:\'<svg viewBox="0 0 24 24"><circle cx="8.5" cy="7" r="3.8"></circle><path d="M8.5 10.8 V15 M2.5 15.5 H21.5 M5 15.5 V20 M18.5 15.5 V20 M12 20.5 H21"></path></svg>\',\n banheiro:\'<svg viewBox="0 0 24 24"><rect x="3.5" y="5" width="17" height="14"></rect><text x="12" y="15.8" text-anchor="middle" font-size="8" font-weight="bold" fill="#000" stroke="none">WC</text></svg>\',\n dog_run:\'<svg viewBox="0 0 24 24"><ellipse cx="12" cy="15.8" rx="4.4" ry="3.5" fill="#000" stroke="none"></ellipse><circle cx="5.6" cy="10.8" r="1.8" fill="#000" stroke="none"></circle><circle cx="9.2" cy="7.9" r="1.8" fill="#000" stroke="none"></circle><circle cx="14.8" cy="7.9" r="1.8" fill="#000" stroke="none"></circle><circle cx="18.4" cy="10.8" r="1.8" fill="#000" stroke="none"></circle></svg>\'\n};\nfunction picRow(s){\n  if(!s.pic || !s.pic.length) return \'\';\n  const byR = {}; s.pic.forEach(p=>{ if(!byR[p.rotulo]) byR[p.rotulo] = p; });\n  let cells = \'\';\n  PIC_ORDEM.forEach(r=>{ const p = byR[r]; if(!p) return;\n    cells += \'<a class="pic" href="\'+esc(p.foto_url)+\'" target="_blank" rel="noopener" title="ver a foto — \'+esc(PIC_ROT[r])+\' (\'+esc(p.data)+\')">\'+PIC_ICONS[r]+\'<span>\'+PIC_ROT[r]+\'</span></a>\';\n  });\n  if(!cells) return \'\';\n  return \'<div class="picbox"><div class="who">VISTO EM FOTO — NÃO É VEREDITO</div><div class="picrow">\'+cells+\'</div><div class="note">O robô de visão viu isto em fotos das páginas oficiais desta estação: a foto <b>mostra</b>, não sentencia — o que vale é a leitura oficial nos critérios acima. Toque num pictograma para ver a foto.</div></div>\';\n}\nfunction showFicha(pi,si){\n  const p = DATA.prefs[pi], s = p.stations[si];\n  $(\'ficha-back\').onclick = ()=>showProv(pi);\n  let h = \'<h1>\'+esc(s.n)+\'</h1>\';\n  h += \'<div class="meta">道の駅 · \'+esc(p.jp)+\' \'+esc(p.pt)+\' · \'+esc(s.m)+(s.r?\' · leitura: \'+esc(s.r):\'\')+\'</div>\';\n  if(s.v && s.v.passada===\'completa\') h += \'<div style="margin:6px 0"><span class="tag">LEITURA COMPLETA</span></div>\';\nif(s.v && s.v.passada===\'leve\') h += \'<div style="margin:6px 0"><span class="tag">LEITURA LEVE — 1ª PASSADA</span></div>\';\nif(s.v && s.v.pend) h += \'<div style="margin:6px 0"><span class="tag">LEITURA PENDENTE</span> <span class="meta">a leitura desta estação foi estacionada (\'+esc(s.v.pend.motivo)+\') e está na fila de refazer — o que ainda não foi lido não vira veredito.</span></div>\';\n  h += \'<div class="qa">\';\n  h += qa(\'Onde fica?\', esc(s.m)+\' (\'+esc(p.jp)+\') — o registro oficial traz o município; o ponto exato está no mapa. <a href="\'+s.maps+\'" target="_blank" rel="noopener">Abrir no Google Maps →</a>\');\n  if(s.u) h += qa(\'Site oficial\', \'<a href="\'+esc(s.u)+\'" target="_blank" rel="noopener">\'+esc(s.u.replace(/^https?:\\/\\//,\'\'))+\'</a>\'+(s.u2?\'<br><a href="\'+esc(s.u2)+\'" target="_blank" rel="noopener">segundo endereço oficial</a>\':\'\'));\n  else h += qa(\'Site oficial\', \'Não consta no registro oficial do ministério.\');\n  h += qa(\'Estacionamento e banheiro de madrugada?\', \'<b>PODE</b> — por regra do registro, estacionamento e banheiro são 24h e gratuitos em toda michi-no-eki.\');\n  h += qa(\'Cochilo no carro?\', \'<b>PODE</b> — o ministério aceita a soneca (仮眠) de quem está dirigindo.\');\n  let per = \'<b>REGRA OFICIAL:</b> a estação não é hospedagem. <b>PRÁTICA REAL:</b> dorme-se de carro em michi-no-eki no Japão inteiro, com discrição.\';\n  if(s.v && s.v.shach){ if(s.v.shach===\'nao\') per += \' <b>ESTA ESTAÇÃO:</b> o FAQ oficial dela pede que não se use o local para hospedagem — aqui vale o NÃO dela.\'; else if(s.v.shach===\'sim\') per += \' <b>ESTA ESTAÇÃO:</b> a página oficial publica permissão/espaço para pernoite (área de 車中泊 ou RVパーク) — aqui o PODE é dela, nas regras dela.\'; else per += \' A página oficial desta foi lida, mas não resolve a pernoite — <b>NÃO DIZ</b>.\'; }\n  else if(s.v && s.v.proib) per += \' <b>ESTA ESTAÇÃO:</b> o FAQ oficial dela pede que não se use o local para hospedagem — aqui vale o NÃO dela.\';\n  else if(s.v) per += \' A página oficial desta foi lida e não publica proibição.\';\n  else per += \' Se a estação publicar proibição (車中泊禁止), vale o não dela — a desta ainda não foi lida.\';\n  h += qa(\'Dormir a noite toda no carro?\', per);\n  if(s.v && s.v.pend && !s.v.lido) h += qa(\'Tem banho?\', \'<b>LEITURA PENDENTE</b> — a leitura desta estação ainda não completou (estacionada: \'+esc(s.v.pend.motivo)+\'); nenhum veredito foi inventado.\');\n  else if(s.v && s.v.b){ const b = s.v.b;\n    if(b.tem===true) h += qa(\'Tem banho?\', \'<b>PODE</b> — tem \'+(b.tipo===\'onsen\'?\'onsen de excursão (day-use)\':(b.tipo||\'banho\'))+(b.preco? \' · \'+esc(b.preco):\'\')+(b.nota? \'<br><span class="note">\'+esc(b.nota)+\'</span>\':\'\'));\n    else if(b.tem===false) h += qa(\'Tem banho?\', \'<b>NÃO TEM</b> — a página oficial enumera as instalações e não há banho.\'+(b.nota? \'<br><span class="note">\'+esc(b.nota)+\'</span>\':\'\'));\n    else h += qa(\'Tem banho?\', \'<b>NÃO DIZ</b> — a página oficial foi lida, mas não resolve o banho.\'+(b.nota? \'<br><span class="note">\'+esc(b.nota)+\'</span>\':\'\'));\n  } else h += qa(\'Tem banho?\', \'<b>NÃO DIZ</b> — o registro oficial não informa. Está na fila de leitura do Karutaro.\');\n  if(s.v && s.v.e) h += qa(\'Especialidade local?\', esc(s.v.e));\n  else if(s.v && s.v.formato===\'roteiro-4c\') h += qa(\'Especialidade local?\', \'<b>NÃO DIZ</b> — a leitura atual desta estação (banho · pernoite · pet · fechamento) não cobre a especialidade.\');\n  else if(s.v) h += qa(\'Especialidade local?\', \'<b>NÃO DIZ</b> — lida a página oficial, nenhuma especialidade é destacada nela.\');\n  else h += qa(\'Especialidade local?\', \'<b>NÃO DIZ</b> — idem: o registro não diz, e a gente não inventa.\');\n  if(s.v && s.v.c) h += qa(\'Cenário?\', esc(s.v.c.charAt(0).toUpperCase()+s.v.c.slice(1))+\' — afirmado na página oficial.\');\n  if(s.v && s.v.h) h += qa(\'Horários?\', esc(s.v.h));\n  if(s.v && s.v.pet){ const pt = s.v.pet;\n    if(pt.verdict===\'sim\') h += qa(\'Cachorro pode? Tem dog run?\', \'<b>PODE</b> — a página oficial confirma cachorro/dog run nesta estação.\');\n    else if(pt.verdict===\'nao\') h += qa(\'Cachorro pode? Tem dog run?\', \'<b>NÃO PODE</b> — a página oficial não permite cachorro (ou não há dog run) nesta estação.\');\n    else h += qa(\'Cachorro pode? Tem dog run?\', \'<b>NÃO DIZ</b> — a página oficial foi lida, mas não resolve o pet.\');\n  }\n  if(s.v && s.v.fech){ const fc = s.v.fech;\n    if(fc.verdict===\'sim\') h += qa(\'Fechada ou em reforma?\', \'<b>SIM</b> — a página oficial indica fechamento ou reforma nesta estação.\');\n    else if(fc.verdict===\'nao\') h += qa(\'Fechada ou em reforma?\', \'<b>NÃO</b> — a página oficial a mostra em funcionamento (horário publicado).\');\n    else h += qa(\'Fechada ou em reforma?\', \'<b>NÃO DIZ</b> — a página oficial foi lida, mas não resolve o funcionamento.\');\n  }\n  if(s.y) h += qa(\'Desde quando?\', \'Registrada na \'+(s.rd?s.rd+\'ª leva, \':\'\')+MESES[s.mo]+\' de \'+s.y+\' — \'+s.age+\' anos de estrada.\');\n  h += \'</div>\';\n  h += picRow(s);\n  if(s.povo){ const pv = s.povo; const seg = [];\n    if(pv.b[0]+pv.b[1] > 0){ const t = []; if(pv.b[0] > 0) t.push(pv.b[0] + \' “tem”\'); if(pv.b[1] > 0) t.push(pv.b[1] + \' “não tem”\'); seg.push(\'banho — \' + t.join(\' · \')); }\n    if(pv.c[0]+pv.c[1] > 0){ const t = []; if(pv.c[0] > 0) t.push(pv.c[0] + \' “pode”\'); if(pv.c[1] > 0) t.push(pv.c[1] + \' “não pode”\'); seg.push(\'cachorro — \' + t.join(\' · \')); }\n    if(pv.d[0]+pv.d[1] > 0){ const t = []; if(pv.d[0] > 0) t.push(pv.d[0] + \' “dormi”\'); if(pv.d[1] > 0) t.push(pv.d[1] + \' “não dá”\'); seg.push(\'dormiu no carro — \' + t.join(\' · \')); }\n    let pvRec = \'\';\n    if(pv.rec){ const pp = pv.rec.split(\'-\'); pvRec = \' · mais recente: \' + MESES[parseInt(pp[1],10)] + \' de \' + pp[0]; }\n    h += \'<div class="povo"><div class="who">O POVO DIZ (sem selo)</div>\' + seg.join(\' · \') + \'<br><span class="note">\' + pv.tot + (pv.tot === 1 ? \' relato\' : \' relatos\') + pvRec + \' — relato de quem parou lá; quem confirma é a leitura oficial.</span></div>\';\n  }\n  if(s.cur.length){\n    h += \'<div class="cur"><div class="t">CURIOSO</div>\'+s.cur.map(c=>\'<div>\'+esc(c)+\'</div>\').join(\'\')+\'</div>\';\n  }\n  if(s.v && s.v.pend && !s.v.lido) h += \'<div class="comment"><div class="who">KARUTARO, O CAÇADOR</div>Esta estação está na minha pilha das difíceis: tentei ler e não completei (\'+esc(s.v.pend.motivo)+\', tentativa \'+s.v.pend.tentativas+\'). Ela entra na passada de refazer — enquanto isso, a ficha fica PENDENTE, sem veredito inventado.</div>\';\nelse if(s.v) h += \'<div class="comment"><div class="who">KARUTARO, O CAÇADOR</div>Ficha lida na página oficial em \'+s.v.lido+\': \'+(s.v.formato===\'roteiro-4c\'?\'banho, pernoite, pet e fechamento conferidos\':\'banho, especialidade e cenário conferidos\')+\' na fonte, com as citações guardadas. O que a página não diz, continua NÃO DIZ.\'+(s.v.passada===\'leve\'?\' <b>LEITURA LEVE:</b> primeira passada, só o site oficial e o portal — o que falta entra na leitura funda.\':\'\')+\'</div>\';\n  else h += \'<div class="comment"><div class="who">KARUTARO, O CAÇADOR</div>Ficha base, lida do registro oficial do ministério. Banho, especialidade e cenário desta estação eu ainda não li — estão na minha fila, na ordem em que o pessoal pede.</div>\';\n  if(s.v && s.chave){ let jaMarcou = false; try{ jaMarcou = !!localStorage.getItem(\'qfd1:\' + s.chave); }catch(e){}\n    if(jaMarcou){\n      h += \'<div class="povo-form"><div class="who">VOCÊ PAROU AQUI?</div><div class="note">Você já marcou esta estação neste aparelho. Obrigado!</div></div>\';\n    } else {\n      h += \'<div class="povo-form"><div class="who">VOCÊ PAROU AQUI?</div>\'\n        + \'<div class="note">Marque o que você viu nesta estação — entra como “o povo diz”, <b>sem selo</b>: quem confirma é a leitura oficial. Sem nome, sem cadastro, sem texto.</div>\'\n        + \'<div class="prow">Banho: <button class="tap" id="pv-b-s">Tem</button><button class="tap" id="pv-b-n">Não tem</button></div>\'\n        + \'<div class="prow">Cachorro: <button class="tap" id="pv-c-s">Pode</button><button class="tap" id="pv-c-n">Não pode</button></div>\'\n        + \'<div class="prow">Dormir no carro: <button class="tap" id="pv-d-s">Dormi</button><button class="tap" id="pv-d-n">Não dá</button></div>\'\n        + \'<div class="prow">Quando foi? <input type="month" id="pv-mes"></div>\'\n        + \'<button class="mapbtn" id="pv-btn">Marcar</button> <span class="note" id="pv-msg"></span></div>\';\n    }\n  }\n  h += \'<div class="seal">Fonte: lista oficial de michi-no-eki do Ministério da Terra, Infraestrutura, Transporte e Turismo (MLIT), registro de 4 de setembro de 2026 — 1.234 estações. Conferida em \'+MONTADO_EM+\'. Respostas marcadas como regra nacional valem para todas as estações; o resto, só com a leitura da página oficial de cada uma.\'+(s.v && s.v.src? \' Leitura desta estação: \'+esc(s.v.src)+\' (\'+s.v.lido+\').\':\'\')+\'</div>\';\n  $(\'ficha-body\').innerHTML = h;\n  ligaPovo(s);\n  go(\'s-ficha\');\n}\nlet curProv = -1, mmap = null, mlayer = null, myPos = null, sortDist = false;\nfunction hav(a,b,c,d){const R=6371,t=Math.PI/180;const x=(c-a)*t,y=(d-b)*t;const h=Math.sin(x/2)**2+Math.cos(a*t)*Math.cos(c*t)*Math.sin(y/2)**2;return 2*R*Math.asin(Math.sqrt(h));}\nfunction distOf(p, s){const c = COORDS[p.jp+\'|\'+s.m]; if(!c || !myPos) return null; return hav(myPos[0],myPos[1],c[0],c[1]);}\nfunction drawMap(i){\n  const div = $(\'provmap\');\n  if(typeof L === \'undefined\'){ div.style.display=\'none\'; return; }\n  div.style.display=\'block\';\n  const p = DATA.prefs[i];\n  if(!mmap){ mmap = L.map(\'provmap\'); L.tileLayer(\'https://tile.openstreetmap.org/{z}/{x}/{y}.png\',{attribution:\'© OpenStreetMap\'}).addTo(mmap); }\n  if(mlayer) mlayer.remove();\n  mlayer = L.layerGroup().addTo(mmap);\n  const byMuni = {};\n  p.stations.forEach((s,si)=>{ (byMuni[s.m] = byMuni[s.m]||[]).push([s,si]); });\n  const pts = [];\n  Object.keys(byMuni).forEach(m=>{\n    const c = COORDS[p.jp+\'|\'+m]; if(!c) return;\n    pts.push(c);\n    const links = byMuni[m].map(([s,si])=>\'<a href="#" onclick="showFicha(\'+i+\',\'+si+\');return false;">\'+esc(s.n)+\'</a>\').join(\'<br>\');\n    const sts = byMuni[m].map(([s])=>s);\n    const nv = sts.filter(s=>s.v).length;\n    const st = nv===0 ? \'none\' : (nv<sts.length ? \'some\' : \'\');\n    const bath = sts.some(s=>s.v && s.v.b && s.v.b.tem===true);\n    const cnt = sts.length > 1 ? \'<span class="pincount">\'+sts.length+\'</span>\' : \'\';\n    L.marker(c, {icon: L.divIcon({className:\'pin\', html:\'<div class="pinwrap"><div class="pindot \'+st+(bath?\' bath\':\'\')+\'"></div>\'+cnt+\'</div>\', iconSize:[18,18], iconAnchor:[9,16]})}).addTo(mlayer).bindPopup(\'<b>\'+esc(m)+\'</b><br>\'+links);\n  });\n  if(myPos){ L.circleMarker(myPos,{radius:8,color:\'#fff\',weight:2,fillColor:\'#0b57d0\',fillOpacity:1}).addTo(mlayer).bindPopup(\'Você está aqui\'); pts.push(myPos); }\n  if(pts.length) mmap.fitBounds(pts, {padding:[18,18]});\n  mmap.invalidateSize();\n}\nfunction pertoDeMim(){\n  if(!navigator.geolocation){ alert(\'Este aparelho não compartilha localização.\'); return; }\n  navigator.geolocation.getCurrentPosition(pos=>{\n    myPos = [pos.coords.latitude, pos.coords.longitude];\n    sortDist = true;\n    if(curProv >= 0){ renderLines(curProv); drawMap(curProv); }\n  }, ()=>alert(\'Não consegui sua localização — confira a permissão do navegador.\'));\n}\nfunction renderLines(i){\n  const p = DATA.prefs[i];\n  let idx = p.stations.map((s,si)=>[s,si]);\n  if(sortDist && myPos) idx.sort((a,b)=>{ const da=distOf(p,a[0]), db=distOf(p,b[0]); return (da===null?1e9:da)-(db===null?1e9:db); });\n  let head = \'<div class="meta">\'+p.n+\' estações (\'+(p.n/1234*100).toFixed(1)+\'% do Japão) · <b>\'+p.lidas+\' lidas a fundo</b>\'+(p.banho?\' · \'+p.banho+\' com banho confirmado\':\'\')+\'.\';\n  if(p.oldest) head += \' A mais antiga é <b>\'+esc(p.oldest.n)+\'</b> (\'+p.oldest.y+\'); a mais nova, <b>\'+esc(p.newest.n)+\'</b> (\'+p.newest.y+\').\';\n  if(p.founding) head += \' \'+p.founding+\' são da leva fundadora de 1993.\';\n  head += \'</div>\';\n  $(\'prov-lines\').innerHTML = head + idx.map(([s,si])=>{\n    let marks = \'\';\n    if(s.v && s.v.b && s.v.b.tem===true) marks += \' <span class="tag tag-banho">BANHO</span>\';\n    if(s.v) marks += \' <span class="tag tag-lida">LIDA</span>\';\n    if(s.fund) marks += \' <span class="tag">1993</span>\';\n    const d = distOf(p, s);\n    if(d !== null) marks += \' <span class="dist">~\'+Math.round(d)+\' km</span>\';\n    return \'<div class="line"><a onclick="showFicha(\'+i+\',\'+si+\')">\'+esc(s.n)+\'</a> <span class="meta">\'+esc(s.m)+(s.y?\' · desde \'+s.y:\'\')+\'</span>\'+marks+\'</div>\';\n  }).join(\'\');\n}\n\n'


POVO_JS = '\nconst SB_URL = \'https://epfntdlcewejocymrmxh.supabase.co\';\nconst SB_KEY = \'sb_publishable_6oOvw6JLJyIMYSumnvqAeA_OzWSLEWI\';\nfunction ligaPovo(s){\n  const btn = $(\'pv-btn\'); if(!btn) return;\n  const mes = $(\'pv-mes\');\n  if(mes){ const hj = new Date(); mes.value = hj.getFullYear() + \'-\' + String(hj.getMonth()+1).padStart(2,\'0\'); }\n  const sel = {banho: null, cachorro: null, dormiu: null};\n  [[\'pv-b\',\'banho\'],[\'pv-c\',\'cachorro\'],[\'pv-d\',\'dormiu\']].forEach(([pre, k])=>{\n    const bs = $(pre+\'-s\'), bn = $(pre+\'-n\');\n    if(bs) bs.onclick = ()=>{ sel[k] = (sel[k]===\'sim\') ? null : \'sim\'; bs.classList.toggle(\'sel\', sel[k]===\'sim\'); if(bn) bn.classList.remove(\'sel\'); };\n    if(bn) bn.onclick = ()=>{ sel[k] = (sel[k]===\'nao\') ? null : \'nao\'; bn.classList.toggle(\'sel\', sel[k]===\'nao\'); if(bs) bs.classList.remove(\'sel\'); };\n  });\n  btn.onclick = async ()=>{\n    const msg = $(\'pv-msg\');\n    if(!sel.banho && !sel.cachorro && !sel.dormiu){ msg.textContent = \'Escolha pelo menos um: banho, cachorro ou dormir no carro.\'; return; }\n    btn.disabled = true; msg.textContent = \'Anotando…\';\n    const body = {estacao_chave: s.chave, banho: sel.banho, cachorro: sel.cachorro, dormiu: sel.dormiu, origem: \'diretorio\'};\n    if(mes && mes.value) body.quando = mes.value + \'-01\';\n    try{\n      const r = await fetch(SB_URL + \'/rest/v1/relatos_lugar\', {method: \'POST\', headers: {\'apikey\': SB_KEY, \'Authorization\': \'Bearer \' + SB_KEY, \'Content-Type\': \'application/json\', \'Prefer\': \'return=minimal\'}, body: JSON.stringify(body)});\n      if(!r.ok) throw new Error(\'sb \' + r.status);\n      try{ localStorage.setItem(\'qfd1:\' + s.chave, \'1\'); }catch(e){}\n      const form = document.querySelector(\'.povo-form\');\n      if(form) form.innerHTML = \'<div class="who">VOCÊ PAROU AQUI?</div><div class="note">Obrigado — seu relato entra como “o povo diz”, sem selo.</div>\';\n    }catch(e){\n      btn.disabled = false; msg.textContent = \'Não consegui anotar agora. Tente de novo em instantes.\';\n    }\n  };\n}\n'

def main():
    dry = '--dry-run' in sys.argv
    arquivos, resumo = montar()
    print(f"montagem: {resumo['montadas']} fichas montadas "
          f"({resumo['classicas']} clássicas, {resumo['novas']} novas, "
          f"{resumo['mescladas']} mescladas) · sem-par: {resumo['sem_par']} "
          f"· sem entrega válida: {resumo['sem_entrega']}")
    print('por província:', json.dumps(resumo['por_pref'],
                                       ensure_ascii=False, sort_keys=True))
    if dry:
        print('dry-run: nada gravado')
        return 0
    # Trava anti-encolhimento: diretorio nao perde ficha em
    # silencio. Se a montagem nova tem menos fichas que o resumo
    # publicado, a entrada esta incompleta — aborta sem gravar.
    anterior = _load(BASE / 'diretorio/resumo.json', {})
    montadas_antes = anterior.get('montadas') or 0
    if resumo['montadas'] < montadas_antes:
        raise RuntimeError(
            f"montagem com {resumo['montadas']} fichas < "
            f'{montadas_antes} publicadas: entrada incompleta, '
            'abortada sem publicar')
    OUT_DIR.mkdir(exist_ok=True)
    mudaram = 0
    for rel, conteudo in sorted(arquivos.items()):
        p = BASE / rel
        novo = conteudo.encode('utf-8')
        if p.exists() and p.read_bytes() == novo:
            continue
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(novo)
        mudaram += 1
        print('gravado:', rel, len(novo), 'bytes')
    # ondas de províncias que esvaziaram: remove o arquivo velho
    for p in OUT_DIR.glob('wave-*.json'):
        if f'diretorio/{p.name}' not in arquivos:
            p.unlink()
            mudaram += 1
            print('removido (província sem fichas):', p.name)
    print(f'montagem: {mudaram} arquivo(s) alterado(s)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
