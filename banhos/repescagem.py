#!/usr/bin/env python3
"""Repescagem das casas ESTACIONADAS da fatia de banhos —
a segunda passada (algoritmo aprovado pelo Fabricio,
2026-12-09).

O problema: casa que estoura o orçamento de 12 chamadas ou
bate numa falha de busca vai pra `estacionados` no estado —
e nunca mais é tentada pela corrida normal (só na mão, com
--id). Falha transitória (site fora do ar, 429, muralha que
caiu) virava sentença permanente.

O desenho (o padrão da repescagem das estações, domingo
20:00):
- SÓ as estacionadas, das duas categorias (onsen e cafés —
  cada uma no seu estado/fila, como os leitores);
- ORÇAMENTO MAIOR: 24 chamadas por casa (o dobro) — a caça
  de subpáginas usa o MESMO mapa de links internos dos
  leitores (料金/案内/FAQ/よくある…), mas com o dobro de
  fôlego: a casa que estacionou por orçamento no meio da
  lista de internas agora chega nas páginas do fim da fila
  (FAQ e 料金 moram lá), e a que estacionou por falha
  transitória ganha a segunda chance;
- SUCESSO = ficha gravada, id sai de `estacionados` e entra
  em `feitos` (mesmo formato da corrida normal);
- FALHA = continua estacionada, com o motivo ATUALIZADO, o
  motivo original preservado e o contador `tentativas`
  somado;
- TETO: MAX_TENTATIVAS (2) repescagens por casa. Esgotou,
  só sai na mão (--id, que ignora o teto — a válvula manual
  do Jarbas, como nos leitores);
- NUNCA toca em casa fora de `estacionados`: pendente comum
  é da corrida normal, feito é feito.

Agenda: domingo 20:00 JST (workflow banhos-repescagem.yml),
a mesma hora calma da repescagem das estações, no MESMO
grupo de concorrência do workflow principal — os dois nunca
escrevem no estado ao mesmo tempo.
"""

import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent          # banhos/
RAIZ = BASE.parent                              # raiz do repo
sys.path.insert(0, str(RAIZ))

from analise.motor.processa import HOJE         # noqa: E402
from analise.escritores.escritor import _gravar_json, _ler_json  # noqa: E402
from banhos import cafes, leitor                # noqa: E402
from banhos.leitor import Orcamento             # noqa: E402

ORCAMENTO_REPESCAGEM = 24   # o dobro do teto normal (12)
MAX_TENTATIVAS = 2          # depois disto, só na mão (--id)
LOTE_REPESCAGEM = 4         # casas por categoria por corrida


def _tentativas(entrada):
    return int((entrada or {}).get("tentativas", 0))


def repescagem_categoria(casas, estado, duvidas_arq, ler,
                         gravar_ficha, teto=ORCAMENTO_REPESCAGEM,
                         lote=LOTE_REPESCAGEM, forcar_id=None):
    """O núcleo (testável sem rede): revisita as estacionadas
    de UMA categoria. `ler` é leitor.ler_casa ou cafes.ler_loja
    (assinatura (casa, orc=...)); `gravar_ficha` persiste a
    ficha resgatada. Devolve o nº de casas resgatadas."""
    estado.setdefault("feitos", {})
    estado.setdefault("estacionados", {})
    por_id = {c["id"]: c for c in casas}
    if forcar_id:
        candidatas = ([forcar_id] if forcar_id in por_id
                      and forcar_id in estado["estacionados"]
                      else [])
    else:
        candidatas = [
            cid for cid, ent in estado["estacionados"].items()
            if cid in por_id and _tentativas(ent) < MAX_TENTATIVAS]
    resgatadas = 0
    for cid in candidatas[:lote]:
        casa = por_id[cid]
        entrada = estado["estacionados"][cid]
        try:
            ficha = ler(casa, orc=Orcamento(teto))
        except Exception as e:  # segue estacionada, nunca chuta
            nova = {
                "motivo": f"{type(e).__name__}: {e}",
                "em": HOJE,
                "tentativas": _tentativas(entrada) + 1,
            }
            if entrada.get("motivo"):
                nova["motivo_original"] = entrada.get(
                    "motivo_original") or entrada["motivo"]
            estado["estacionados"][cid] = nova
            print(f"[repescagem] SEGUE ESTACIONADA {cid} "
                  f"(tentativa {nova['tentativas']}"
                  f"/{MAX_TENTATIVAS}): {e}")
            continue
        gravar_ficha(ficha)
        estado["feitos"][cid] = {
            "em": HOJE,
            "campos": {k: v["veredito"]
                       for k, v in ficha["ficha"].items()},
            "chamadas": ficha["chamadas"],
            "repescagem": True}
        duvidas_arq += ficha["duvidas"]
        del estado["estacionados"][cid]
        resgatadas += 1
        print(f"[repescagem] RESGATADA {cid}: "
              f"{estado['feitos'][cid]['campos']}")
    return resgatadas


def _rodar_categoria(nome, fila_path, estado_path, duvidas_path,
                     ler, forcar_id=None):
    fila = _ler_json(fila_path, {"lugares": []})
    estado = _ler_json(estado_path, {"feitos": {}, "estacionados": {}})
    duvidas_arq = _ler_json(duvidas_path, [])
    fichas_dir = BASE / "fichas"

    def gravar_ficha(ficha):
        fichas_dir.mkdir(parents=True, exist_ok=True)
        _gravar_json(fichas_dir / f"{ficha['id']}.json", ficha)

    n = repescagem_categoria(
        fila.get("lugares", []), estado, duvidas_arq, ler,
        gravar_ficha, forcar_id=forcar_id)
    estado["ultima_repescagem"] = {
        "em": HOJE, "resgatadas": n,
        "estacionadas": len(estado.get("estacionados", {}))}
    _gravar_json(duvidas_path, duvidas_arq)
    _gravar_json(estado_path, estado)
    print(f"[repescagem] {nome}: {n} resgatada(s)")
    return n


def main():
    forcar_id = None
    if "--id" in sys.argv:
        forcar_id = sys.argv[sys.argv.index("--id") + 1]
    total = 0
    total += _rodar_categoria(
        "onsen", leitor.FILA, leitor.ESTADO, leitor.DUVIDAS,
        leitor.ler_casa, forcar_id=forcar_id)
    total += _rodar_categoria(
        "cafes", cafes.FILA, cafes.ESTADO, cafes.DUVIDAS,
        cafes.ler_loja, forcar_id=forcar_id)
    print(f"[repescagem] corrida fechada: {total} resgatada(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
