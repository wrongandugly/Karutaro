# -*- coding: utf-8 -*-
"""
ativacao_pictogramas.py — a camada de PICTOGRAMAS da visão.

Decisão de produto do Fabricio em 2026-12-07: aproveitar as
evidências CLARAS de foto do robô de visão como pictogramas
rotulados nas fichas do diretório — camada própria, ao lado dos
critérios, NUNCA veredito.

A regra que NÃO muda: a foto MOSTRA, não sentencia. Pictograma
não vira PODE/NÃO PODE/NÃO DIZ de critério nenhum, não alimenta
o critério `banho` (banheiro de foto é WC, não é onsen) e não
toca em nenhum campo de veredito da ficha. É a camada "visto em
foto", com a citação acessível (foto + página oficial + data).

O que faz, a cada corrida:
1. Lê visao/evidencias.json e fica só com clareza == 'clara'
   (ambígua fica fora — é fila de conferência, não camada).
2. Agrupa por estação e escolhe UMA foto por rótulo (a mais
   antiga; desempate pela URL) — a fileira mostra cada
   instalação uma vez.
3. Honra visao/pictogramas-exclusoes.json: evidência que a QA
   humana conferiu na foto e achou errada sai da camada, com
   o motivo gravado no arquivo de exclusões.
4. Grava nas fichas (diretorio/wave-<provincia>.json) o campo
   novo `pictogramas_foto`: [{rotulo, foto_url, data, fonte}],
   casando estação por província + município + nome normalizado
   (a regra de ouro da casa: sem correspondência estrita, não
   grava — conta e relata). IDEMPOTENTE: o campo é recalculado
   do zero a cada corrida; rodar de novo não duplica nada, e
   estação que perdeu a evidência clara perde o campo.
5. Escreve visao/pictogramas.json (o índice que o montador do
   diretório sobrepõe às fichas a cada remontagem — é ele que
   mantém a camada viva quando a montagem regenera as ondas) e
   visao/amostra-pictogramas.json (a amostra de conferência:
   as primeiras ativações, com os links das fotos, pra QA).

dog_run entra pela mesma regra: hoje tem 0 evidências claras,
então grava 0 — quando o olho achar um dog run claro, o
pictograma nasce sozinho na próxima corrida.

Uso: python3 -m visao.ativacao_pictogramas [--dry-run]
"""
import json
import sys
import unicodedata
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
VISAO = BASE / 'visao'
DIRETORIO = BASE / 'diretorio'

# ordem fixa da fileira de pictogramas na ficha
ORDEM = ['estacionamento', 'loja', 'restaurante',
         'area_piquenique', 'banheiro', 'dog_run']
ROTULOS = set(ORDEM)

_FW = {0xFF01 + i: chr(0x21 + i) for i in range(94)}


def norm_name(t):
    """A mesma normalização de comparação da montagem
    (montagem.norm_name): largura cheia→meia, sem espaços, sem o
    prefixo 道の駅, sem o ☆ decorativo. Só comparação — nunca
    altera o dado gravado."""
    s = (t or '').translate(_FW)
    s = s.replace(' ', '').replace('　', '')
    if s.startswith('道の駅'):
        s = s[3:]
    if s.startswith('☆'):
        s = s[1:]
    return s


def _load(path, default=None):
    try:
        return json.loads(Path(path).read_text(encoding='utf-8'))
    except Exception:
        return default


def _exclusoes():
    """{(estacao_id, rotulo, foto_url)} conferidos e reprovados
    pela QA humana — a evidência continua no evidencias.json,
    mas não entra na camada de pictogramas."""
    doc = _load(VISAO / 'pictogramas-exclusoes.json', {})
    out = set()
    for e in doc.get('exclusoes') or []:
        out.add((e.get('estacao_id'), e.get('rotulo'),
                 e.get('foto_url')))
    return out


def coletar(evidencias, exclusoes=frozenset()):
    """Das evidências, devolve (por_estacao, contagem):
    por_estacao = {(wave, nome_norm, municipio): {
        'estacao_id', 'wave', 'nome', 'municipio',
        'pictogramas': [{rotulo, foto_url, data, fonte}]}} —
    só clareza 'clara', um pictograma por rótulo (a foto mais
    antiga; desempate pela URL), na ordem fixa da fileira."""
    grupos = {}
    for ev in evidencias:
        if ev.get('clareza') != 'clara':
            continue
        rotulo = ev.get('rotulo')
        if rotulo not in ROTULOS:
            continue
        if (ev.get('estacao_id'), rotulo,
                ev.get('url_foto')) in exclusoes:
            continue
        chave = (ev.get('wave'), norm_name(ev.get('estacao')),
                 ev.get('municipio'))
        g = grupos.setdefault(chave, {
            'estacao_id': ev.get('estacao_id'),
            'wave': ev.get('wave'),
            'nome': ev.get('estacao'),
            'municipio': ev.get('municipio'),
            'por_rotulo': {}})
        atual = g['por_rotulo'].get(rotulo)
        marca = (ev.get('data') or '', ev.get('url_foto') or '')
        if atual is None or marca < atual[0]:
            g['por_rotulo'][rotulo] = (marca, {
                'rotulo': rotulo,
                'foto_url': ev.get('url_foto'),
                'data': ev.get('data'),
                'fonte': ev.get('url_pagina')})
    por_estacao = {}
    por_rotulo = {r: 0 for r in ORDEM}
    for chave, g in grupos.items():
        pics = [g['por_rotulo'][r][1] for r in ORDEM
                if r in g['por_rotulo']]
        for p in pics:
            por_rotulo[p['rotulo']] += 1
        por_estacao[chave] = {
            'estacao_id': g['estacao_id'], 'wave': g['wave'],
            'nome': g['nome'], 'municipio': g['municipio'],
            'pictogramas': pics}
    contagem = {'estacoes': len(por_estacao),
                'pictogramas': sum(por_rotulo.values()),
                'por_rotulo': por_rotulo}
    return por_estacao, contagem


def _dump(doc):
    return json.dumps(doc, ensure_ascii=False, indent=1,
                      sort_keys=True) + '\n'


def ativar(base=BASE, dry=False):
    """Roda a ativação. Devolve o resumo da corrida. Com dry=True
    calcula tudo e não grava arquivo nenhum."""
    visao = base / 'visao'
    diretorio = base / 'diretorio'
    doc = _load(visao / 'evidencias.json', {})
    evidencias = doc.get('evidencias') or []
    exclusoes = set()
    exc_doc = _load(visao / 'pictogramas-exclusoes.json', {})
    for e in exc_doc.get('exclusoes') or []:
        exclusoes.add((e.get('estacao_id'), e.get('rotulo'),
                       e.get('foto_url')))
    por_estacao, contagem = coletar(evidencias, exclusoes)

    # ---- grava nas fichas (wave-*.json), casando sem chute ----
    gravadas = 0
    sem_par = []
    arquivos = {}
    for path in sorted(diretorio.glob('wave-*.json')):
        slug = path.name[len('wave-'):-len('.json')]
        onda = _load(path, {})
        mudou = False
        for st in onda.get('stations') or []:
            chave = (slug, norm_name(st.get('name')),
                     st.get('muni'))
            g = por_estacao.get(chave)
            novo = g['pictogramas'] if g else None
            if novo:
                gravadas += 1
            if novo is None:
                if 'pictogramas_foto' in st:
                    del st['pictogramas_foto']
                    mudou = True
            elif st.get('pictogramas_foto') != novo:
                st['pictogramas_foto'] = novo
                mudou = True
        if mudou:
            arquivos[path] = _dump(onda)
    # estações com evidência clara que NÃO casaram com ficha
    # nenhuma (a regra de ouro: conta e relata, nunca força)
    chaves_ficha = set()
    for path in sorted(diretorio.glob('wave-*.json')):
        slug = path.name[len('wave-'):-len('.json')]
        for st in _load(path, {}).get('stations') or []:
            chaves_ficha.add((slug, norm_name(st.get('name')),
                              st.get('muni')))
    for chave, g in por_estacao.items():
        if chave not in chaves_ficha:
            sem_par.append(g['estacao_id'])

    # ---- o índice pro montador + a amostra de conferência ----
    estacoes_idx = [por_estacao[k] for k in sorted(
        por_estacao, key=lambda c: por_estacao[c]['estacao_id'])]
    indice = {
        'camada': 'pictogramas_foto',
        'regra': 'Evidência CLARA de foto do robô de visão '
                 '(visao/evidencias.json). A foto MOSTRA, não '
                 'sentencia: pictograma nunca é veredito de '
                 'critério. Uma foto por rótulo e estação.',
        'total_estacoes': contagem['estacoes'],
        'total_pictogramas': contagem['pictogramas'],
        'por_rotulo': contagem['por_rotulo'],
        'estacoes': estacoes_idx}
    amostra = {
        'descricao': 'Amostra de conferência da camada de '
                     'pictogramas: as primeiras ativações, com '
                     'o link da foto de cada pictograma, pra '
                     'QA humana conferir foto × rótulo.',
        'total_estacoes': contagem['estacoes'],
        'itens': [{'estacao_id': g['estacao_id'],
                   'nome': g['nome'],
                   'municipio': g['municipio'],
                   'pictogramas': g['pictogramas']}
                  for g in estacoes_idx[:12]]}

    resumo = dict(contagem)
    resumo['fichas_gravadas'] = gravadas
    resumo['sem_par'] = sorted(sem_par)
    resumo['excluidas_qa'] = len(exclusoes)
    if dry:
        return resumo, {}

    saidas = dict(arquivos)
    saidas[visao / 'pictogramas.json'] = _dump(indice)
    saidas[visao / 'amostra-pictogramas.json'] = _dump(amostra)
    for path, texto in saidas.items():
        novo = texto.encode('utf-8')
        if path.exists() and path.read_bytes() == novo:
            continue
        path.write_bytes(novo)
    resumo['arquivos_gravados'] = len(saidas)
    return resumo, saidas


def main():
    dry = '--dry-run' in sys.argv
    resumo, _ = ativar(dry=dry)
    print(f"ativacao-pictogramas: {resumo['estacoes']} estações · "
          f"{resumo['pictogramas']} pictogramas "
          f"{json.dumps(resumo['por_rotulo'], ensure_ascii=False)}")
    print(f"fichas gravadas: {resumo['fichas_gravadas']} · "
          f"sem par: {len(resumo['sem_par'])} · "
          f"excluídas pela QA: {resumo['excluidas_qa']}")
    if resumo['sem_par']:
        print('sem par:', ', '.join(resumo['sem_par']))
    if dry:
        print('dry-run: nada gravado')
    return 0


if __name__ == '__main__':
    sys.exit(main())
