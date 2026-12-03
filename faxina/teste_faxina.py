#!/usr/bin/env python3
"""Testes da família FAXINA — determinísticos, sem rede.

Cobrem as regras inegociáveis:
  1. REGRA DE OURO — o faxineiro nunca apaga nada: (a) o código
     não contém nenhuma primitiva de remoção e todas as saídas
     ficam dentro de faxina/; (b) funcionalmente, uma ronda
     sobre uma árvore-fixture não remove nem altera nenhum
     arquivo de outra família;
  2. mojibake — o quebrado é detectado; japonês e português
     legítimos NÃO são detectados (falso positivo = defeito);
  3. o impacto gera pedidos na fila (e a resolução marca estado,
     sem remover a entrada);
  4. conferência de contas — resumo certo passa; resumo
     adulterado diverge com os dois números;
  5. órfãos entram e saem da lista (saída = resolvido, nunca
     sumiço);
  6. duplicatas do dataset e pilha velha com idade;
  7. registro de mantidos — o lugar mantido por decisão não
     entra como candidato de coleção, e o que está fora do
     registro continua listável.

Rodar: python3 -m faxina.teste_faxina (raiz do repo)
"""

import json
import sys
import tempfile
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from faxina import faxina as fx

AGORA = datetime(2026, 12, 3, 21, 30, tzinfo=fx.JST)


def _escreve(raiz, rel, conteudo):
    destino = Path(raiz) / rel
    destino.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(conteudo, (dict, list)):
        conteudo = json.dumps(conteudo, ensure_ascii=False)
    destino.write_text(conteudo, encoding='utf-8')


def _arvore_base(raiz):
    """A árvore-fixture mínima da frota."""
    _escreve(raiz, 'dados/dataset-v1.jsonl',
             '{"fato": "Joubon no sato — fechamento: NÃO FECHOU", '
             '"categoria": "fato_estacao", "citacao": '
             '"�c�Ǝ��ԁ^9:00�`19:00", "fonte": "site oficial", '
             '"url": "https://exemplo.jp/joubon", '
             '"data_verificacao": "2026-12-01"}\n'
             '{"fato": "FARMUS 木島平 — especialidade: arroz", '
             '"categoria": "fato_estacao", "citacao": '
             '"イチ押しは「木島平米」です", "fonte": "site oficial", '
             '"url": "https://exemplo.jp/farmus", '
             '"data_verificacao": "2026-11-27"}\n')
    _escreve(raiz, 'dados/relatorio-impacto.json', {
        'robo': 'impacto', 'gerado_em': '2026-12-03T13:56:07+09:00',
        'impactos': [{
            'url': 'https://exemplo.jp/joubon',
            'sinais': [{'origem': 'vigia', 'em': '2026-12-02',
                        'detalhe': 'flip de veredito: onsen '
                                   'nao_diz → sim'}],
            'fatos_da_pagina': ['Joubon — onsen: TEM'],
            'fichas_que_usam': ['diretorio/wave-miyagi.json::'
                                'Joubon no sato'],
            'datasets_que_incluem': ['dados/dataset-v1.jsonl'],
        }]})
    _escreve(raiz, 'dados/torre.json', {
        'gerado_em': '2026-12-03T13:56:08+09:00',
        'saidas_orfas': [{
            'arquivo': 'dados/relatorio-impacto.json',
            'produtor': 'impacto',
            'nota': 'produzido e lido por nenhum robô'}]})
    _escreve(raiz, 'diretorio/wave-miyagi.json', {
        'gerado_em': '2026-12-02', 'wave': 'diretorio-miyagi',
        'stations': [{'name': 'Joubon no sato',
                      'quotes': {'status': '9:00～19:00'}}]})
    _escreve(raiz, 'diretorio/resumo.json', {
        'montadas': 1, 'registro': 1234,
        'por_pref': {'宮城県': 1}})
    _escreve(raiz, 'dificeis.json', {
        'atualizado_em': '2026-12-03T00:00:00+09:00',
        'itens': [{'want_number': 1, 'nome': '道の駅 antiga',
                   'motivo': 'OUTRO',
                   'primeira_vez': '2026-11-20T00:00:00+09:00',
                   'estacionada_em': '2026-11-20T00:00:00+09:00',
                   'tentativas': 3}]})
    _escreve(raiz, 'procedimentos/estacionados.json', [
        {'item': 'x', 'procedimento': 'ごみ', 'url': 'https://e.jp',
         'motivo': 'PDF', 'detalhe': 'sem data gravada'}])
    _escreve(raiz, 'facts.json', [])


def teste_regra_de_ouro_codigo():
    fonte = Path(fx.__file__).read_text(encoding='utf-8')
    for proibido in ('os.remove', 'os.unlink', 'rmtree', 'shutil',
                     'delete_file', '.unlink(', 'os.rmdir',
                     'os.removedirs', 'pathlib.Path.unlink'):
        assert proibido not in fonte, \
            f'primitiva de remoção no código: {proibido}'
    for saida in fx.SAIDAS:
        assert saida.startswith('faxina/'), saida
    print('ok 1a — regra de ouro no código (sem remoção; '
          'saídas só em faxina/)')


def teste_regra_de_ouro_funcional():
    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path(tmp)
        _arvore_base(raiz)
        sentinela = raiz / 'outra-familia' / 'tesouro.txt'
        sentinela.parent.mkdir(parents=True)
        sentinela.write_text('não mexer', encoding='utf-8')
        antes = {str(p.relative_to(raiz))
                 for p in raiz.rglob('*') if p.is_file()}
        fx.rodar(raiz, agora=AGORA)
        depois = {str(p.relative_to(raiz))
                  for p in raiz.rglob('*') if p.is_file()}
        assert antes <= depois, 'arquivo sumiu na ronda!'
        assert sentinela.read_text(encoding='utf-8') == 'não mexer'
        novos = depois - antes
        assert all(n.startswith('faxina/') for n in novos), novos
    print('ok 1b — regra de ouro funcional (nada some, nada '
          'muda fora de faxina/)')


def teste_mojibake():
    quebrados = [
        '�c�Ǝ��ԁ^9:00�`19:00  �{�̖�؁A',          # o caso real
        'ãƒ†ã‚¹ãƒˆ',                                  # UTF-8 como SJIS
        'SÃ£o Paulo',                                   # UTF-8 Latin-1
        'â€œabre aspas',                                # UTF-8 CP1252
        '揚げ�',                                        # FFFD no fim
    ]
    for texto in quebrados:
        assert fx.detectar_mojibake(texto), texto
    legitimos = [
        '売店：9:00～18:30  食堂：11:00～15:00',
        'ペット同伴 ×',
        '年末年始期間は12/29～1/3の間です',
        'イチ押しは、なんといっても「木島平米」です',
        '転入をした日から14日以内',
        'não-queimável, São Paulo — açúcar, pão, ônibus',
        'ele disse “sim” e foi… sem problema',
        'É permitida a entrada de cães no local?',
        'MÃE e SÃO chegam às 9h em ponto',  # Ã + letra comum: são
        '',
    ]
    for texto in legitimos:
        assert fx.detectar_mojibake(texto) is None, texto
    print('ok 2 — mojibake detecta o quebrado e poupa o legítimo')


def teste_impacto_gera_fila_e_resolve_sem_apagar():
    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path(tmp)
        _arvore_base(raiz)
        fx.rodar(raiz, agora=AGORA)
        fila = json.loads((raiz / 'faxina' / 'fila-releitura.json')
                          .read_text(encoding='utf-8'))
        origens = {(e['origem'], e['lugar']) for e in fila}
        assert ('impacto', 'Joubon no sato') in origens, fila
        assert ('mojibake', 'Joubon no sato') in origens, fila
        n1 = len(fila)
        # segunda ronda: o impacto some do relatório
        _escreve(raiz, 'dados/relatorio-impacto.json',
                 {'robo': 'impacto', 'impactos': []})
        fx.rodar(raiz, agora=AGORA)
        fila2 = json.loads(
            (raiz / 'faxina' / 'fila-releitura.json')
            .read_text(encoding='utf-8'))
        assert len(fila2) == n1, 'entrada sumiu — era pra marcar!'
        impacto = [e for e in fila2 if e['origem'] == 'impacto'][0]
        assert impacto['status'] == 'resolvido', impacto
        assert impacto['resolvido_em'] == '2026-12-03', impacto
    print('ok 3 — impacto gera fila; resolução marca estado, '
          'nunca apaga')


def teste_contas():
    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path(tmp)
        _arvore_base(raiz)
        divergencias, conferidos = fx.conferir_contas(raiz)
        assert divergencias == [], divergencias
        assert conferidos['montadas_recalculadas'] == 1
        _escreve(raiz, 'diretorio/resumo.json', {
            'montadas': 2, 'registro': 1234,
            'por_pref': {'宮城県': 1}})
        divergencias, _ = fx.conferir_contas(raiz)
        campos = {d['campo']: d for d in divergencias}
        assert 'montadas' in campos, divergencias
        assert campos['montadas']['resumo_diz'] == 2
        assert campos['montadas']['faxina_contou'] == 1
    print('ok 4 — contas: o certo passa, o adulterado diverge '
          'com os dois números')


def teste_orfaos_entram_e_saem():
    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path(tmp)
        _arvore_base(raiz)
        fx.rodar(raiz, agora=AGORA)
        rel1 = (raiz / 'faxina' / 'RELATORIO.md').read_text(
            encoding='utf-8')
        assert 'relatorio-impacto.json' in rel1
        _escreve(raiz, 'dados/torre.json',
                 {'gerado_em': '2026-12-03', 'saidas_orfas': []})
        fx.rodar(raiz, agora=AGORA)
        rel2 = (raiz / 'faxina' / 'RELATORIO.md').read_text(
            encoding='utf-8')
        assert 'saiu da lista da torre' in rel2, rel2
        registro = json.loads((raiz / 'faxina' / 'registro.json')
                              .read_text(encoding='utf-8'))
        info = registro['orfaos_vistos'][
            'dados/relatorio-impacto.json']
        assert info['resolvido_em'] == '2026-12-03', info
    print('ok 5 — órfãos entram, saem como resolvidos, ficam '
          'no registro')


def teste_pilha_e_duplicatas():
    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path(tmp)
        _arvore_base(raiz)
        atencao, totais = fx.pilha_velha(raiz, AGORA.date())
        assert len(atencao) == 1, atencao
        assert atencao[0]['idade_dias'] == 13, atencao
        assert totais['estacionados_procedimentos_sem_data'] == 1
        _escreve(raiz, 'dados/dataset-v1.jsonl',
                 '{"fato": "X — a: 1", "url": "https://e.jp/1"}\n'
                 '{"fato": "X — a: 1", "url": "https://e.jp/1"}\n'
                 '{"fato": "Y — b: 2", "url": "https://e.jp/2"}\n')
        repetidas, total = fx.duplicatas_dataset(raiz)
        assert total == 3 and len(repetidas) == 1, repetidas
        assert repetidas[0]['vezes'] == 2
    print('ok 6 — pilha velha com idade; duplicata pela chave '
          'do empacotador')


def teste_mantidos_respeitados():
    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path(tmp)
        _arvore_base(raiz)
        _escreve(raiz, 'dados/mantidos.json', {
            'versao': 1,
            'lugares': [{
                'lugar': 'Blume Messe Akita',
                'decisao': 'mantido',
                'criterio': 'destino',
                'detalhe': 'parque-destino com onsen',
                'data': '2026-12-03',
            }, {
                'lugar': 'Lugar Ja Aposentado',
                'decisao': 'aposentado',
                'criterio': 'servico solto',
                'detalhe': 'decisão foi sair — não é mantido',
                'data': '2026-12-03',
            }]})
        mantidos = fx.lugares_mantidos(raiz)
        assert set(mantidos) == {'Blume Messe Akita'}, mantidos
        # o guardião da candidatura: quem está no registro NÃO
        # é candidato; quem está fora continua listável
        listaveis, retidos = fx.separar_candidatos(
            ['Blume Messe Akita', 'Centro Solto de Exemplo'],
            mantidos)
        assert retidos == ['Blume Messe Akita'], retidos
        assert listaveis == ['Centro Solto de Exemplo'], listaveis
        # e a ronda publica o mantido como decisão, não achado
        fx.rodar(raiz, agora=AGORA)
        rel = (raiz / 'faxina' / 'RELATORIO.md').read_text(
            encoding='utf-8')
        assert 'mantido por decisão' in rel, rel
        assert 'Blume Messe Akita' in rel, rel
        registro = json.loads((raiz / 'faxina' / 'registro.json')
                              .read_text(encoding='utf-8'))
        assert registro['rodadas'][-1]['lugares_mantidos'] == 1
    print('ok 7 — mantidos: o registro é lido, o mantido não é '
          'candidato, o de fora continua listável e o relatório '
          'mostra a decisão')


def main():
    teste_regra_de_ouro_codigo()
    teste_regra_de_ouro_funcional()
    teste_mojibake()
    teste_impacto_gera_fila_e_resolve_sem_apagar()
    teste_contas()
    teste_orfaos_entram_e_saem()
    teste_pilha_e_duplicatas()
    teste_mantidos_respeitados()
    print('TODOS OS TESTES DA FAXINA PASSARAM')


if __name__ == '__main__':
    main()
