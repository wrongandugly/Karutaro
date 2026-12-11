# -*- coding: utf-8 -*-
"""Testes offline da montagem do diretorio — correcao B33
(auditoria 2026-12-02): no join onda×cadastro, o `name` do
registro da onda e SUBSTITUIDO pelo nome do cadastro MLIT
(fonte autoritativa). Caso provado: wave-hokkaido, want 121 —
a onda trazia "南" (truncado) e o cadastro diz "南ふらの".
Rede nunca; olho nunca."""
import importlib.util, sys
from pathlib import Path

_RAIZ = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "montagem", str(_RAIZ / "montagem.py"))
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)

FALHAS = []
def ok(cond, nome):
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FALHAS.append(nome)

# A estacao do caso real, em versao sintetica: a base traz o nome
# cortado ("南"), o cadastro traz o nome completo ("南ふらの").
ENTRY = {"pref": "北海道", "nome": "南", "cad_nome": "南ふらの",
         "municipio": "空知郡南富良野町"}
REC_ONDA = {"name": "南", "muni": "空知郡南富良野町",
            "want_number": 121, "banho": {"tem": False}}

# ---------- o join casa pelo nome truncado + municipio ----------
estacoes = [ENTRY]
idx, _col = M.indice_registro(estacoes)
i = idx.get(("北海道", "空知郡南富良野町",
             M.norm_name(REC_ONDA.get("name"))))
ok(i == 0, "B33: o join casa a onda truncada com o cadastro "
           "(nome normalizado + municipio)")

# ---------- e o nome que sai e o do CADASTRO ----------
joined = M._com_nome_do_cadastro(REC_ONDA, estacoes[i])
ok(joined["name"] == "南ふらの",
   "B33: registro unido carrega o nome do cadastro (南ふらの)")
ok(REC_ONDA["name"] == "南",
   "B33: o registro da onda de origem nao e tocado (copia)")

# ---------- a mescla classico+novo nao ressuscita o truncado ----
merged_vazio = {c: {"verdict": "nao_diz", "quote": "", "url": "",
                    "conflito": None}
                for c in ("onsen", "car_sleep", "dog", "status",
                          "preco", "horario")}
novo = M._registro_novo(ENTRY, merged_vazio,
                        [{"name": "南ふらの", "url": "http://x",
                          "read_at": "2026-11-30"}], 121, "completa")
ok(novo["name"] == "南ふらの",
   "B33: registro novo ja nasce com o nome do cadastro")
sobre = M._sobrepor(dict(REC_ONDA), novo)
ok(sobre["name"] == "南ふらの",
   "B33: _sobrepor (classica+releitura) carrega o nome do cadastro")

# ---------- camada de pictogramas (visto em foto, 2026-12-07) --
import json as _json
import tempfile as _tempfile

PIC = [{"rotulo": "loja", "foto_url": "https://foto/loja.jpg",
        "data": "2026-12-02", "fonte": "https://oficial.example/"}]
with _tempfile.TemporaryDirectory() as _tmp:
    _base_real = M.BASE
    try:
        from pathlib import Path as _P
        (_P(_tmp) / "visao").mkdir()
        (_P(_tmp) / "visao" / "pictogramas.json").write_text(
            _json.dumps({"estacoes": [
                {"estacao_id": "akita:かづの", "wave": "akita",
                 "nome": "かづの", "municipio": "鹿角市",
                 "pictogramas": PIC}]}, ensure_ascii=False),
            encoding="utf-8")
        M.BASE = _P(_tmp)
        _entry = {"pref": "秋田県", "nome": "かづの",
                  "cad_nome": "かづの", "municipio": "鹿角市"}
        _idx, _ = M.indice_registro([_entry])
        _recs = {0: {"name": "かづの",
                     "pet": {"verdict": "nao_diz", "quote": ""}}}
        _n = M._sobrepor_pictogramas(_recs, [_entry], _idx)
        ok(_n == 1 and _recs[0].get("pictogramas_foto") == PIC,
           "pictogramas: o índice da visão é sobreposto à ficha "
           "casada (província+município+nome)")
        ok(_recs[0]["pet"]["verdict"] == "nao_diz",
           "pictogramas: a camada NÃO toca em veredito nenhum")
    finally:
        M.BASE = _base_real

# ---------- a página renderiza a fileira de pictogramas --------
_entry_pg = {"pref": "秋田県", "nome": "かづの", "municipio": "鹿角市",
             "ano": 2000, "mes": 5, "leitura": "かづの", "leva": 2,
             "site": "", "maps": ""}
_rec_pg = {"name": "かづの", "pictogramas_foto": PIC,
           "pet": {"verdict": "nao_diz", "quote": ""}}
_pagina = M._pagina([_entry_pg], {0: _rec_pg},
                    {0: {"lido_em": "2026-12-02"}}, {})
ok('"pic": [{"rotulo": "loja"' in _pagina
   and "https://foto/loja.jpg" in _pagina,
   "pictogramas: a ficha da página carrega a camada com a foto")
ok("VISTO EM FOTO — NÃO É VEREDITO" in _pagina
   and "picRow" in _pagina and "picbox" in _pagina,
   "pictogramas: a página traz a fileira rotulada (visto em "
   "foto, não é veredito)")

# ---------- indice de provincias com contagens ----------
_pagina_idx = M._pagina([_entry_pg], {0: _rec_pg},
                        {0: {"lido_em": "2026-12-02"}}, {})
ok('"lidas": 1' in _pagina_idx and '"banho": 0' in _pagina_idx,
   "indice: DATA traz lidas/banho por provincia (contagem do montador)")
ok("indice-card" in _pagina_idx and "lidas a fundo" in _pagina_idx,
   "indice: cartao de provincia mostra total e lidas")
ok("backdrop-filter" not in _pagina_idx,
   "visual: sem blur decorativo na barra")
ok("banco de leituras" not in _pagina_idx,
   "publico: sem jargao interno na pagina")

print()
if FALHAS:
    print(f"FALHOU: {len(FALHAS)} teste(s): {FALHAS}")
    sys.exit(1)
print("TODOS OS TESTES DA MONTAGEM (B33) PASSARAM")
