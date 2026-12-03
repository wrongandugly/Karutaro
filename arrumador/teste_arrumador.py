#!/usr/bin/env python3
"""Testes do ARRUMADOR — as regras de ouro em prova:
  · correção só com citação nova válida (inválida não substitui);
  · nunca apaga (no fonte e no comportamento);
  · item que não resolve permanece, com o motivo;
  · conferido-sem-mudança fecha com data;
  · orçamento respeitado (a corrida para no teto e declara);
  · divergência mole não vira correção automática;
  · marcador literal corrige (fato novo em correcoes.json).
Fetcher falso injetável: nenhum teste toca a rede.
"""

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from arrumador import arrumador as A  # noqa: E402

HOJE = "2026-12-03"
URL_TESTE = "https://example.jp/station.html"
QUEBRADA = "9:00�`18:00"


def _pagina_cp932(texto_html):
    return texto_html.encode("cp932"), "text/html; charset=Shift_JIS"


PAGINA_HORARIO = _pagina_cp932(
    "<html><head><meta charset='Shift_JIS'><title>道の駅テスト</title>"
    "</head><body><h1>道の駅テスト</h1>"
    "<p>営業時間 9:00～18:00</p><p>施設案内</p></body></html>")
PAGINA_VAZIA = _pagina_cp932(
    "<html><body><p>ようこそ</p></body></html>")
PAGINA_ONSEN = _pagina_cp932(
    "<html><body><p>温泉施設があります</p>"
    "<p>営業時間 10:00～20:00</p></body></html>")
PAGINA_CRIANCA = _pagina_cp932(
    "<html><body><p>キッズコーナーと遊具があります</p></body></html>")
PAGINA_PET_NAO = _pagina_cp932(
    "<html><body><p>ペット同伴不可です</p></body></html>")


def _fetcher(mapa):
    def buscar(url):
        if url not in mapa:
            raise RuntimeError("404 fixture")
        return mapa[url]
    return buscar


def _arvore(fila, facts=None, dataset_linhas=None):
    raiz = Path(tempfile.mkdtemp(prefix="arrumador-teste-"))
    (raiz / "faxina").mkdir()
    (raiz / "arrumador").mkdir()
    (raiz / "dados").mkdir()
    (raiz / "faxina" / "fila-releitura.json").write_text(
        json.dumps(fila, ensure_ascii=False), encoding="utf-8")
    (raiz / "facts.json").write_text(
        json.dumps(facts or [], ensure_ascii=False), encoding="utf-8")
    (raiz / "dados" / "dataset-v1.jsonl").write_text(
        "\n".join(json.dumps(d, ensure_ascii=False)
                  for d in (dataset_linhas or [])), encoding="utf-8")
    return raiz


def _item(origem, lugar, referencia, motivo=""):
    return {"origem": origem, "lugar": lugar,
            "referencia": referencia, "motivo": motivo,
            "detalhe": QUEBRADA if origem == "mojibake" else referencia,
            "desde": "2026-12-03", "status": "pendente"}


def _facts_teste():
    return [{
        "name": "Estação Teste", "url": URL_TESTE,
        "answers": [{"criterion": "closed", "label": "Fechada?",
                     "verdict": "nao", "quote": QUEBRADA}],
        "read_at": "2026-12-01T00:00:00+09:00", "layer": "oficial",
        "criteria": [], "want_number": 1, "muni": "Teste",
    }]


def _dataset_teste():
    return [{"fato": "Estação Teste — fechamento: NÃO FECHOU",
             "categoria": "fato_estacao", "citacao": QUEBRADA,
             "fonte": "site oficial (example.jp)", "url": URL_TESTE,
             "data_verificacao": "2026-12-01"}]


def _fila_lida(raiz):
    return json.loads(
        (raiz / "faxina" / "fila-releitura.json").read_text(
            encoding="utf-8"))


def teste_mojibake_conserta_relendo():
    fila = [_item("mojibake", "Estação Teste", "facts.json"),
            _item("mojibake", "Estação Teste",
                  "dados/dataset-v1.jsonl")]
    raiz = _arvore(fila, _facts_teste(), _dataset_teste())
    A.Corrida(raiz, buscar=_fetcher({URL_TESTE: PAGINA_HORARIO}),
              hoje=HOJE).rodar()
    facts = json.loads((raiz / "facts.json").read_text(encoding="utf-8"))
    resp = facts[0]["answers"][0]
    assert resp["quote"] == "営業時間 9:00～18:00", resp["quote"]
    assert resp["quote_anterior"] == QUEBRADA       # nada some
    assert resp["corrigido_por"] == "arrumador"
    assert resp["verdict"] == "nao"
    fila2 = _fila_lida(raiz)
    assert all(e["status"] == "resolvido" for e in fila2), fila2
    assert all(e["resolvido_em"] == HOJE for e in fila2)
    corr = json.loads((raiz / "arrumador" / "correcoes.json")
                      .read_text(encoding="utf-8"))
    assert corr and corr[0]["citacao_nova"] == "営業時間 9:00～18:00"
    print("ok — mojibake: conserta relendo, preservando a anterior")


def teste_citacao_invalida_nao_substitui():
    fila = [_item("mojibake", "Estação Teste", "facts.json"),
            _item("mojibake", "Estação Teste",
                  "dados/dataset-v1.jsonl")]
    raiz = _arvore(fila, _facts_teste(), _dataset_teste())
    A.Corrida(raiz, buscar=_fetcher({URL_TESTE: PAGINA_VAZIA}),
              hoje=HOJE).rodar()
    facts = json.loads((raiz / "facts.json").read_text(encoding="utf-8"))
    assert facts[0]["answers"][0]["quote"] == QUEBRADA  # intocada
    fila2 = _fila_lida(raiz)
    assert all(e["status"] == "pendente" for e in fila2), fila2
    print("ok — sem evidência válida: nada substitui, item fica")


def teste_nunca_apaga():
    fonte = Path(A.__file__).read_text(encoding="utf-8")
    for primitiva in ("os.remove", "os.unlink", "Path.unlink",
                      "shutil.rmtree", "delete_file", "os.rmdir"):
        assert primitiva not in fonte, primitiva
    fila = [_item("mojibake", "Estação Teste", "facts.json"),
            _item("mojibake", "Estação Teste",
                  "dados/dataset-v1.jsonl")]
    raiz = _arvore(fila, _facts_teste(), _dataset_teste())
    antes = {p.relative_to(raiz) for p in raiz.rglob("*") if p.is_file()}
    A.Corrida(raiz, buscar=_fetcher({URL_TESTE: PAGINA_HORARIO}),
              hoje=HOJE).rodar()
    depois = {p.relative_to(raiz) for p in raiz.rglob("*") if p.is_file()}
    assert antes <= depois, (antes - depois)     # nenhum arquivo some
    facts = json.loads((raiz / "facts.json").read_text(encoding="utf-8"))
    assert len(facts) == 1 and len(facts[0]["answers"]) == 1
    print("ok — regra de ouro: nenhuma primitiva de remoção; "
          "nenhum arquivo some")


def teste_impacto_conferido_sem_mudanca():
    fila = [_item("impacto", "Lugar Onsen", URL_TESTE,
                  "flip (Lugar Onsen): onsen: nao_diz → sim; "
                  "status: nao_diz → nao")]
    raiz = _arvore(fila)
    A.Corrida(raiz, buscar=_fetcher({URL_TESTE: PAGINA_ONSEN}),
              hoje=HOJE).rodar()
    e = _fila_lida(raiz)[0]
    assert e["status"] == "resolvido", e
    assert e["desfecho"] == "conferido_sem_mudanca"
    assert e["resolvido_em"] == HOJE
    print("ok — impacto consistente: conferido_sem_mudanca, com data")


def teste_impacto_sem_marcador_permanece():
    fila = [_item("impacto", "Lugar Suave", URL_TESTE,
                  "flip (Lugar Suave): best_time: sim → nao_diz")]
    raiz = _arvore(fila)
    A.Corrida(raiz, buscar=_fetcher({URL_TESTE: PAGINA_ONSEN}),
              hoje=HOJE).rodar()
    e = _fila_lida(raiz)[0]
    assert e["status"] == "pendente", e
    assert "nota_arrumador" in e
    print("ok — campo sem marcador determinístico: permanece, "
          "com o motivo")


def teste_divergencia_mole_nao_corrige():
    fila = [_item("impacto", "Lugar Criança", URL_TESTE,
                  "flip (Lugar Criança): child: sim → nao_diz")]
    raiz = _arvore(fila)
    A.Corrida(raiz, buscar=_fetcher({URL_TESTE: PAGINA_CRIANCA}),
              hoje=HOJE).rodar()
    e = _fila_lida(raiz)[0]
    assert e["status"] == "pendente", e          # não vira juiz
    corr = json.loads((raiz / "arrumador" / "correcoes.json")
                      .read_text(encoding="utf-8"))
    assert corr and corr[0]["tipo"] == "divergencia", corr
    print("ok — divergência mole: registrada, item fica pra decisão")


def teste_marcador_literal_corrige():
    fila = [_item("impacto", "Lugar Pet", URL_TESTE,
                  "flip (Lugar Pet): dog: sim → nao_diz")]
    raiz = _arvore(fila)
    A.Corrida(raiz, buscar=_fetcher({URL_TESTE: PAGINA_PET_NAO}),
              hoje=HOJE).rodar()
    e = _fila_lida(raiz)[0]
    assert e["status"] == "resolvido", e
    assert e["desfecho"] == "corrigido"
    corr = json.loads((raiz / "arrumador" / "correcoes.json")
                      .read_text(encoding="utf-8"))
    assert corr[0]["tipo"] == "impacto"
    assert corr[0]["veredito_da_releitura"] == "nao"
    assert "ペット同伴不可" in corr[0]["citacao"]
    print("ok — marcador literal: fato novo em correcoes, item fecha")


def teste_orcamento_respeitado():
    fila = [_item("impacto", f"Lugar {i}", URL_TESTE,
                  "flip: onsen: nao_diz → sim") for i in range(3)]
    raiz = _arvore(fila)
    resumo = A.Corrida(raiz,
                       buscar=_fetcher({URL_TESTE: PAGINA_ONSEN}),
                       hoje=HOJE, teto_itens=1).rodar()
    assert resumo["processados"] == 1, resumo
    assert resumo["restantes"] == 2, resumo
    fila2 = _fila_lida(raiz)
    assert sum(1 for e in fila2 if e["status"] == "pendente") == 2
    print("ok — orçamento: para no teto e declara os restantes")


def teste_fechamento_contexto():
    # estrada em fechamento de inverno NÃO é a estação fechada
    pagina_estrada = ("国道292号線および国道405号線は"
                      "冬期閉鎖となりました。")
    v, _ = A.evidenciar_fechamento(pagina_estrada)
    assert v is None, v
    # dia de fechamento regular é operação, não fechamento
    v, cit = A.evidenciar_fechamento("定休日 水曜日（年始は休館）")
    assert v == "nao", (v, cit)
    # fechamento de verdade, sem horário: conta
    v, cit = A.evidenciar_fechamento(
        "当施設は2025年3月をもって閉館しました。")
    assert v == "sim", (v, cit)
    # horário + fechamento forte juntos: inconclusivo
    v, _ = A.evidenciar_fechamento(
        "営業時間 9:00～18:00\n当施設は閉館しました。")
    assert v is None, v
    # horário no formato japonês (9時～17時) + aviso condicional
    # de fechamento: o lugar está operando (caso real da
    # estreia: página da prefeitura de Nakanojo)
    v, cit = A.evidenciar_fechamento(
        "営業時間 9時～17時\n定休日 水曜日（年始は休館）\n"
        "臨時休業となる場合があります。")
    assert v == "nao", (v, cit)
    # aviso condicional sozinho não é fechamento
    v, _ = A.evidenciar_fechamento("臨時休業となる場合があります。")
    assert v is None, v
    print("ok — fechamento: contexto de estrada/定休日 não vira "
          "fechamento do lugar")


def teste_decodificacao_cp932():
    bruto = "営業時間 9:00～18:00".encode("cp932")
    assert A.decodificar_html(bruto, "text/html") == \
        "営業時間 9:00～18:00"
    print("ok — charset: Shift_JIS/CP932 decodifica limpo")


def main():
    teste_mojibake_conserta_relendo()
    teste_citacao_invalida_nao_substitui()
    teste_nunca_apaga()
    teste_impacto_conferido_sem_mudanca()
    teste_impacto_sem_marcador_permanece()
    teste_divergencia_mole_nao_corrige()
    teste_marcador_literal_corrige()
    teste_orcamento_respeitado()
    teste_fechamento_contexto()
    teste_decodificacao_cp932()
    print("ARRUMADOR: 10 testes verdes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
