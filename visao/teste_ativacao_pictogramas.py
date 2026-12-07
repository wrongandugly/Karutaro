# -*- coding: utf-8 -*-
"""Testes offline da ativação de pictogramas (camada "visto em
foto"). Rede nunca, olho nunca: evidências e fichas sintéticas
num repo falso temporário. A regra sob teste: só evidência CLARA
entra, uma foto por rótulo, exclusão da QA manda, pictograma é
camada — nunca veredito — e rodar de novo não duplica nada."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from visao import ativacao_pictogramas as A

FALHAS = []


def ok(cond, nome):
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FALHAS.append(nome)


def ev(estacao_id, nome, muni, rotulo, clareza, foto, data,
       wave='teste'):
    return {'estacao_id': estacao_id, 'estacao': nome,
            'municipio': muni, 'wave': wave, 'rotulo': rotulo,
            'clareza': clareza, 'url_foto': foto,
            'url_pagina': 'https://oficial.example/' + nome,
            'data': data}


EVIDENCIAS = [
    # loja clara DUAS vezes: vale a foto mais antiga
    ev('teste:ある', 'ある', '某市', 'loja', 'clara',
       'https://foto/loja-nova.jpg', '2026-12-05'),
    ev('teste:ある', 'ある', '某市', 'loja', 'clara',
       'https://foto/loja-velha.jpg', '2026-12-01'),
    # estacionamento claro + restaurante AMBÍGUO (fica fora)
    ev('teste:ある', 'ある', '某市', 'estacionamento', 'clara',
       'https://foto/est.jpg', '2026-12-02'),
    ev('teste:ある', 'ある', '某市', 'restaurante', 'ambigua',
       'https://foto/rest.jpg', '2026-12-02'),
    # banheiro claro mas EXCLUÍDO pela QA (a foto era outra coisa)
    ev('teste:ある', 'ある', '某市', 'banheiro', 'clara',
       'https://foto/wc-errada.jpg', '2026-12-02'),
    # dog run claro: entra pela mesma regra
    ev('teste:べつ', 'べつ', '某町', 'dog_run', 'clara',
       'https://foto/dog.jpg', '2026-12-03'),
    # estação sem ficha nenhuma: sem-par, nunca força
    ev('teste:なし', 'なし', '某村', 'loja', 'clara',
       'https://foto/sem-ficha.jpg', '2026-12-03'),
]

EXCLUSOES = {'exclusoes': [
    {'estacao_id': 'teste:ある', 'rotulo': 'banheiro',
     'foto_url': 'https://foto/wc-errada.jpg',
     'motivo': 'QA: a foto mostra o prédio, não o WC'}]}

ONDA = {'gerado_em': '2026-12-06', 'wave': 'diretorio-teste',
        'stations': [
            {'name': 'ある', 'muni': '某市',
             'pet': {'verdict': 'nao_diz', 'quote': ''}},
            {'name': 'べつ', 'muni': '某町',
             'pet': {'verdict': 'nao_diz', 'quote': ''}},
            # ficha velha com pictograma órfão: a corrida limpa
            {'name': 'きえた', 'muni': '某市',
             'pictogramas_foto': [{'rotulo': 'loja',
                                   'foto_url': 'https://foto/x.jpg',
                                   'data': '2026-01-01',
                                   'fonte': 'https://oficial.example/'}]},
        ]}


def repo_falso(tmp):
    base = Path(tmp)
    (base / 'visao').mkdir(parents=True)
    (base / 'diretorio').mkdir(parents=True)
    (base / 'visao' / 'evidencias.json').write_text(
        json.dumps({'evidencias': EVIDENCIAS}, ensure_ascii=False),
        encoding='utf-8')
    (base / 'visao' / 'pictogramas-exclusoes.json').write_text(
        json.dumps(EXCLUSOES, ensure_ascii=False), encoding='utf-8')
    (base / 'diretorio' / 'wave-teste.json').write_text(
        json.dumps(ONDA, ensure_ascii=False), encoding='utf-8')
    return base


def main():
    with tempfile.TemporaryDirectory() as tmp:
        base = repo_falso(tmp)
        resumo, _ = A.ativar(base=base)
        onda = json.loads((base / 'diretorio' / 'wave-teste.json')
                          .read_text(encoding='utf-8'))
        st = {s['name']: s for s in onda['stations']}

        pics = st['ある'].get('pictogramas_foto') or []
        rotulos = [p['rotulo'] for p in pics]
        ok(rotulos == ['estacionamento', 'loja'],
           'só claras, na ordem fixa, um por rótulo '
           f'(veio {rotulos})')
        loja = next(p for p in pics if p['rotulo'] == 'loja')
        ok(loja['foto_url'] == 'https://foto/loja-velha.jpg',
           'duas fotos do mesmo rótulo: fica a mais antiga')
        ok(loja['fonte'] == 'https://oficial.example/ある'
           and loja['data'] == '2026-12-01',
           'pictograma carrega a citação (foto, página, data)')
        ok('banheiro' not in rotulos,
           'evidência excluída pela QA fica fora da camada')
        ok('restaurante' not in rotulos,
           'evidência ambígua fica fora da camada')
        dog = st['べつ'].get('pictogramas_foto') or []
        ok([p['rotulo'] for p in dog] == ['dog_run'],
           'dog_run claro entra pela mesma regra')
        ok('pictogramas_foto' not in st['きえた'],
           'ficha sem evidência clara perde o campo órfão')
        ok(st['ある']['pet']['verdict'] == 'nao_diz',
           'pictograma NÃO toca em veredito (pet segue NÃO DIZ)')
        ok(resumo['sem_par'] == ['teste:なし'],
           'estação sem ficha é contada como sem-par, sem forçar')
        ok(resumo['por_rotulo']['dog_run'] == 1
           and resumo['por_rotulo']['banheiro'] == 0,
           'contagem por rótulo confere com as regras')

        indice = json.loads((base / 'visao' / 'pictogramas.json')
                            .read_text(encoding='utf-8'))
        ok(indice['total_estacoes'] == 3
           and indice['total_pictogramas'] == 4,
           'índice pro montador: 3 estações, 4 pictogramas '
           '(a sem-ficha entra no índice, fora da ficha)')

        # idempotência: segunda corrida não muda um byte da onda
        antes = (base / 'diretorio' / 'wave-teste.json').read_bytes()
        A.ativar(base=base)
        depois = (base / 'diretorio' / 'wave-teste.json').read_bytes()
        ok(antes == depois, 'idempotente: rodar de novo não muda '
                            'nem duplica nada')

        # dry-run não grava
        with tempfile.TemporaryDirectory() as tmp2:
            base2 = repo_falso(tmp2)
            r2, saidas2 = A.ativar(base=base2, dry=True)
            ok(saidas2 == {} and not (base2 / 'visao'
                                      / 'pictogramas.json').exists(),
               'dry-run calcula e não grava nada')

    print()
    if FALHAS:
        print(f"FALHOU: {len(FALHAS)} teste(s): {FALHAS}")
        return 1
    print("TODOS OS TESTES DA ATIVAÇÃO DE PICTOGRAMAS PASSARAM")
    return 0


if __name__ == '__main__':
    sys.exit(main())
