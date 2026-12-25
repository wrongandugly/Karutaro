#!/usr/bin/env python3
"""Testes do vigia de código — cada portão provado em fixture.

Monta um mini-repo falso numa pasta temporária:
  - familia boa/     — módulo que importa, suíte verde, sem achados;
  - familia ruim/    — módulo que NÃO importa (NameError de propósito),
                       suíte vermelha, open() de texto sem encoding;
  - script solto     — script de entrada (sem guarda, importado por
                       ninguém, quebraria se importado) — tem de ficar
                       FORA do portão de importação;
  - workflow válido e workflow com YAML inválido (o ": " do
    incidente de 2026-11-24).

E confere a regra de ouro: a ronda só escreve dentro de codigo/.
"""

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from codigo import vigia

FALHAS = []


def verifica(nome, condicao, detalhe=""):
    if condicao:
        print(f"ok — {nome}")
    else:
        print(f"FALHOU — {nome} {detalhe}")
        FALHAS.append(nome)


def _escreve(raiz, relativo, conteudo):
    caminho = raiz / relativo
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(conteudo, encoding="utf-8")
    return caminho


def montar_fixture(raiz):
    _escreve(raiz, "boa/__init__.py", "")
    _escreve(raiz, "boa/modulo.py",
             '"""Módulo são."""\n\n\ndef soma(a, b):\n    return a + b\n\n\n'
             'def le(p):\n    return p.read_text("utf-8")\n\n\n'
             'def grava(p, dados):\n    p.write_text(dados, "utf-8")\n')
    _escreve(raiz, "boa/teste_boa.py",
             "from boa.modulo import soma\n"
             "assert soma(2, 3) == 5\n"
             "print('suíte boa verde')\n")
    _escreve(raiz, "ruim/__init__.py", "")
    _escreve(raiz, "ruim/quebrado.py",
             '"""Módulo com o NameError do incidente: usa antes de definir."""\n'
             "RESULTADO = dobra(21)\n\n\ndef dobra(x):\n    return x * 2\n")
    _escreve(raiz, "ruim/sujo.py",
             '"""Padrão salva.py: texto sem encoding declarado."""\n'
             "def le(caminho):\n"
             "    with open(caminho) as f:\n"
             "        return f.read()\n")
    _escreve(raiz, "ruim/teste_ruim.py",
             "print('ok linha verde 1')\n"
             "print('ok linha verde 2')\n"
             "raise AssertionError('FALHOU: verificação da suíte ruim')\n")
    _escreve(raiz, "solto.py",
             '"""Script de entrada: executaria trabalho ao importar."""\n'
             "raise RuntimeError('se o vigia me importar, o teste tem de falhar')\n")
    _escreve(raiz, ".github/workflows/bom.yml",
             "name: bom\non: workflow_dispatch\njobs:\n  x:\n"
             "    runs-on: ubuntu-latest\n    steps:\n      - run: echo ok\n")
    _escreve(raiz, ".github/workflows/sem-ferramenta.yml",
             "name: sem-ferramenta\non: workflow_dispatch\njobs:\n  x:\n"
             "    runs-on: ubuntu-latest\n    steps:\n"
             "      - run: python3 -m procedimentos.teste_procedimentos\n")
    _escreve(raiz, ".github/workflows/com-ferramenta.yml",
             "name: com-ferramenta\non: workflow_dispatch\njobs:\n  x:\n"
             "    runs-on: ubuntu-latest\n    steps:\n"
             "      - run: sudo apt-get install -y poppler-utils\n"
             "      - run: python3 -m procedimentos.teste_procedimentos\n")
    _escreve(raiz, ".github/workflows/push-cru.yml",
             "name: push-cru\non: workflow_dispatch\njobs:\n  x:\n"
             "    runs-on: ubuntu-latest\n    steps:\n"
             "      - run: git push\n")
    _escreve(raiz, ".github/workflows/com-salva.yml",
             "name: com-salva\non: workflow_dispatch\njobs:\n  x:\n"
             "    runs-on: ubuntu-latest\n    steps:\n"
             "      - run: git config user.email bot@againdex\n"
             "      - run: python3 salva.py \"msg\" saida.json\n")
    _escreve(raiz, ".github/workflows/salva-sem-identidade.yml",
             "name: salva-sem-identidade\non: workflow_dispatch\njobs:\n  x:\n"
             "    runs-on: ubuntu-latest\n    steps:\n"
             "      - run: python3 salva.py \"msg\" saida.json\n")
    _escreve(raiz, ".github/workflows/com-retry.yml",
             "name: com-retry\non: workflow_dispatch\njobs:\n  x:\n"
             "    runs-on: ubuntu-latest\n    steps:\n"
             "      - run: git pull --rebase && git push\n")
    _escreve(raiz, ".github/workflows/tradutor-fora-ordem.yml",
             "name: tradutor-fora-ordem\non: workflow_dispatch\njobs:\n  x:\n"
             "    runs-on: ubuntu-latest\n    steps:\n"
             "      - run: python3 -m diretorio.traduzir_notas\n"
             "      - run: python3 montagem.py\n")
    _escreve(raiz, ".github/workflows/tradutor-na-ordem.yml",
             "name: tradutor-na-ordem\non: workflow_dispatch\njobs:\n  x:\n"
             "    runs-on: ubuntu-latest\n    steps:\n"
             "      - run: python3 montagem.py\n"
             "      - run: python3 -m diretorio.traduzir_notas\n"
             "      - run: python3 montagem.py\n")
    _escreve(raiz, ".github/workflows/quebrado.yml",
             "name: quebrado\non: workflow_dispatch\njobs:\n  x:\n"
             "    runs-on: ubuntu-latest\n    steps:\n"
             "      - run: echo página: https://exemplo.jp\n")


def foto_arvore(raiz):
    return {str(p.relative_to(raiz))
            for p in raiz.rglob("*") if p.is_file()}


def main():
    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path(tmp)
        montar_fixture(raiz)
        (raiz / "codigo").mkdir()
        antes = foto_arvore(raiz)

        placar = vigia.executar_ronda(raiz)

        # Portão YAML: 1 válido, 1 inválido — e o inválido é o do incidente.
        verifica("YAML: total contado", placar["resumo"]["yamls_total"] == 10,
                 str(placar["resumo"]))
        verifica("YAML: inválido detectado",
                 len(placar["yaml_falhas"]) == 1
                 and placar["yaml_falhas"][0]["arquivo"].endswith("quebrado.yml"),
                 str(placar["yaml_falhas"]))

        # Portão ferramenta no runner: suíte de papel sem poppler reprova,
        # com poppler passa (classe da fábrica de sondas, 2026-12-16).
        verifica("ferramenta: workflow sem poppler detectado",
                 len(placar["ferramentas_falhas"]) == 1
                 and placar["ferramentas_falhas"][0]["arquivo"].endswith(
                     "sem-ferramenta.yml"),
                 str(placar["ferramentas_falhas"]))
        verifica("ferramenta: resumo conta a falha",
                 placar["resumo"]["ferramentas_falhas"] == 1,
                 str(placar["resumo"]))

        # Portão gravação crua: push cru reprova; laço próprio de
        # rebase TAMBÉM reprova (codigo.yml 2026-12-25 perdeu o
        # placar no conflito de rebase); só salva.py passa.
        verifica("gravação: push cru, rebase na mão e salva sem identidade detectados",
                 len(placar["gravacao_falhas"]) == 3
                 and any(f["arquivo"].endswith("com-retry.yml")
                         for f in placar["gravacao_falhas"])
                 and any(f["arquivo"].endswith("push-cru.yml")
                         for f in placar["gravacao_falhas"])
                 and any(f["arquivo"].endswith("salva-sem-identidade.yml")
                         for f in placar["gravacao_falhas"]),
                 str(placar["gravacao_falhas"]))
        verifica("gravação: resumo conta as falhas",
                 placar["resumo"]["gravacao_falhas"] == 3,
                 str(placar["resumo"]))

        # Portão ordem do tradutor: traduzir antes de montar reprova;
        # montar -> traduzir -> remontar passa (classe da montagem
        # vermelha, 2026-12-16).
        verifica("ordem: tradutor fora de ordem detectado",
                 len(placar["ordem_tradutor_falhas"]) == 1
                 and placar["ordem_tradutor_falhas"][0]["arquivo"].endswith(
                     "tradutor-fora-ordem.yml"),
                 str(placar["ordem_tradutor_falhas"]))
        verifica("ordem: resumo conta a falha",
                 placar["resumo"]["ordem_tradutor_falhas"] == 1,
                 str(placar["resumo"]))

        boa = placar["familias"]["boa"]
        ruim = placar["familias"]["ruim"]
        raiz_fam = placar["familias"]["raiz"]

        # Família boa: verde de ponta a ponta.
        verifica("boa: status verde", boa["status"] == "verde", str(boa))
        verifica("boa: import ok", boa["modulos_ok"] == boa["modulos_total"] == 2)
        verifica("boa: suíte ok", len(boa["suites"]) == 1 and boa["suites"][0]["ok"])

        # Família ruim: vermelha pelos dois portões certos.
        verifica("ruim: status vermelho", ruim["status"] == "vermelho", str(ruim))
        verifica("ruim: import do quebrado falha com prova",
                 len(ruim["falhas_import"]) == 1
                 and "quebrado.py" in ruim["falhas_import"][0]["arquivo"]
                 and bool(ruim["falhas_import"][0].get("motivo")),
                 str(ruim["falhas_import"]))
        verifica("ruim: suíte vermelha com prova",
                 len(ruim["suites"]) == 1 and not ruim["suites"][0]["ok"]
                 and bool(ruim["suites"][0].get("prova")))
        verifica("ruim: a prova nomeia o erro, não as linhas verdes",
                 "FALHOU" in ruim["suites"][0].get("prova", ""),
                 ruim["suites"][0].get("prova", ""))
        verifica("ruim: achado do padrão salva.py no open() sem encoding",
                 any(a["tipo"] == "open()" for a in ruim["achados_codificacao"]),
                 str(ruim["achados_codificacao"]))

        # Script de entrada: fora do portão, listado à parte, sem derrubar a raiz.
        verifica("solto: classificado como script de entrada",
                 any("solto.py" in s for s in raiz_fam["scripts_entrada"]),
                 str(raiz_fam))
        verifica("solto: NÃO probado (raiz sem falha de import)",
                 raiz_fam["falhas_import"] == [], str(raiz_fam["falhas_import"]))

        # Relatório: nasce, cita o placar e a prova.
        relatorio = vigia.gerar_relatorio(placar)
        verifica("relatório: tem placar e famílias",
                 "Placar da frota" in relatorio and "### 🔴 ruim" in relatorio
                 and "### 🟢 boa" in relatorio)
        verifica("placar: JSON válido",
                 json.loads(json.dumps(placar))["resumo"]["familias"] == 3)

        # Regra de ouro: a ronda não escreve fora de codigo/.
        depois = foto_arvore(raiz)
        verifica("regra de ouro: nada escrito fora de codigo/",
                 depois == antes, f"diferença: {depois ^ antes}")

    if FALHAS:
        print(f"\n{len(FALHAS)} verificações falharam")
        return 1
    print("\nTODOS OS TESTES DO VIGIA PASSARAM")
    return 0


if __name__ == "__main__":
    sys.exit(main())
