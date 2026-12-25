#!/usr/bin/env python3
"""LICENCAS DE TOQUIO — a varredura de termos das fontes da
onda de Tóquio (família procedimentos, 2026-12-03).

O mesmo padrão da varredura da família (licencas.py): lê a
página de termos e a edição em dado aberto de cada fonte
registrada em fontes-toquio.json (camada metropolitana + os
23 bairros) e grava o veredito NO REGISTRO, com citação
verbatim + URL + data. Veredito só do que foi lido e citado:

  - licenca_aberta_explicita — a página nomeia uma licença
    aberta (PDL/termos padrão do governo/CC);
  - termos_lidos — termos lidos e citados, sem licença
    aberta explícita e sem proibição expressa;
  - termos_restringem — os termos proíbem expressamente a
    reprodução;
  - nao_diz_licenca — nenhuma página de termos encontrada
    ou legível, ou a página lida não declara: o silêncio
    NÃO vira inferência.

A máquina de varredura é a da família (licencas.varrer_fonte)
— esta peça só a aplica ao registro de Tóquio e gera o
relatório licencas-toquio.md.

Rodar: python3 -m procedimentos.licencas_toquio (da raiz).
"""

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import coleta
from . import licencas

JST = timezone(timedelta(hours=9))


def varrer(fontes, buscar_fn=coleta.buscar, hoje=None):
    """Varre as fontes do registro de Tóquio (metropolitana
    + bairros) e devolve (fontes_atualizadas, fichas)."""
    hoje = hoje or datetime.now(JST).strftime("%Y-%m-%d")
    cache = {}
    fichas = []
    for chave in ("fontes_metropolitana", "fontes_bairros"):
        for entrada in fontes.get(chave) or []:
            res = licencas.varrer_fonte(
                entrada, buscar_fn, hoje, cache)
            entrada.update(res)
            fichas.append((entrada.get("orgao", ""), entrada))
    fontes["licencas_conferido_em"] = hoje
    return fontes, fichas


def rodar(base, buscar_fn=coleta.buscar, hoje=None):
    """Executa a varredura sobre fontes-toquio.json e grava
    o registro (campos aditivos) + licencas-toquio.md.
    Devolve as fichas."""
    hoje = hoje or datetime.now(JST).strftime("%Y-%m-%d")
    caminho = base / "fontes-toquio.json"
    fontes = json.loads(caminho.read_text(encoding="utf-8"))
    fontes, fichas = varrer(fontes, buscar_fn=buscar_fn,
                            hoje=hoje)
    caminho.write_text(
        json.dumps(fontes, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    relatorio = licencas.gerar_relatorio(fontes, fichas, hoje)
    relatorio = relatorio.replace(
        "# Licenças e termos das fontes — família procedimentos",
        "# Licenças e termos das fontes de Tóquio — "
        "família procedimentos", 1)
    (base / "licencas-toquio.md").write_text(
        relatorio, encoding="utf-8")
    return fichas


def main(argv=None):
    base = Path(__file__).resolve().parent
    # Cofre degradado (402/cota): arquivo do cofre nao baixado
    # degrada DECLARADO, nunca FileNotFound (classe 2026-12-25).
    if not (base / "fontes-toquio.json").exists():
        print("DEGRADADO DECLARADO: cofre nao baixado "
              "(fontes-toquio.json) — turno nao roda, nada sobrescrito")
        return 0
    fichas = rodar(base)
    for orgao, e in fichas:
        print(f"licencas-toquio [{orgao}]: "
              f"{e.get('veredito_licenca')}")
    nd = sum(1 for _, e in fichas
             if e.get("veredito_licenca") == "nao_diz_licenca")
    print(f"licencas-toquio: {len(fichas)} fontes varridas | "
          f"{nd} NÃO DIZ de licença")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
