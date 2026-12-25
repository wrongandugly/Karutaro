#!/usr/bin/env python3
"""Vigia de código — portão central e ronda de saúde do código da frota.

Ordem do Fabricio (2026-12-03): construir o ajudante de código do
Jarbas. 100% determinístico (zero LLM, zero olho). O vigia:

  1. valida o YAML de TODOS os workflows com parser de verdade
     (yaml.safe_load) — incidente 2026-11-24: um ": " dentro de um
     escalar comum invalidou o workflow do vigia de caças e TODAS
     as corridas falharam com ZERO jobs, em silêncio;
  2. faz IMPORT-TEST de todos os módulos Python das famílias
     (importar de verdade, não só compilar — incidente 2026-11-24:
     função definida depois da lista que a referencia é NameError
     em tempo de execução, invisível ao compilador);
  3. roda as SUÍTES de teste de cada família e publica o placar
     por família — hoje cada família só roda a própria suíte no
     próprio workflow, e suíte sem workflow ficava sem portão;
  4. vigia o padrão do incidente salva.py (UnicodeDecodeError ao
     ler .pyc binário como texto): leitura/escrita de TEXTO sem
     codificação declarada — open()/io.open() em modo texto sem
     encoding=, Path.read_text()/write_text() sem encoding=;
  5. vigia a classe "ferramenta faltando no runner": workflow que
     roda suíte da família procedimentos/papel (exige pdftotext)
     sem instalar poppler-utils antes — a fábrica de sondas
     nasceu sem a linha e falhou 6/6 desde 2026-12-04 sem nunca
     fabricar (mesma classe do Pillow nos ícones, 2026-12-16:
     teste passa na máquina de quem escreveu, reprova no runner
     limpo onde ninguém instalou);
  6. vigia a classe "gravação crua": workflow que grava com
     `git push` cru, sem o padrão da frota (salva.py: busca o
     main novo, reaplica e tenta de novo) e sem laço de nova
     tentativa próprio (pull --rebase / git fetch) — a Faxina
     gravava assim e morreu em corrida em 2026-12-16 03:10 JST,
     atropelada por três robôs que publicaram durante a ronda
     (mesma classe do robô de visão e do caçador);
  7. vigia a classe "tradutor lê página velha": workflow que roda
     diretorio.traduzir_notas (ele lê a página PT publicada) sem
     montar o diretório antes E remontar depois — a montagem
     vermelha de 2026-12-16 (2x no vigia das estações): tradutor
     antes da montagem lia a página antiga, já traduzida, e o
     texto novo da caça entrava em português em EN/JP.

Regras de ouro:
  - o vigia NUNCA conserta código alheio (v1): aponta o vermelho
    com a prova (trecho da saída); conserto é trabalho despachado;
  - o vigia NUNCA apaga nada e só escreve dentro de codigo/
    (RELATORIO.md + resultado.json);
  - corrida verde do workflow = "o vigia rodou"; a saúde da frota
    está no PLACAR (RELATORIO.md), não na cor da corrida;
  - scripts de entrada (sem guarda __main__, importados por
    ninguém, executam trabalho ao importar — ex.: intake.py,
    mercari-probe/probe.py) ficam FORA do portão de importação,
    listados à parte: importar um deles seria EXECUTAR o trabalho
    dele, não testar um módulo.
"""

import ast
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

JST = timezone(timedelta(hours=9))
IMPORT_TIMEOUT = 30     # segundos por módulo no import-test
SUITE_TIMEOUT = 300     # segundos por suíte de família
TRECHO_MAX = 400        # caracteres do trecho-prova de cada falha

RAIZ = Path(__file__).resolve().parents[1]
PASTAS_IGNORADAS = {"__pycache__"}


# ---------------------------------------------------------------- utilidades

def _trecho(texto, maximo=TRECHO_MAX):
    """Últimas linhas não vazias de uma saída — a prova legível da falha."""
    linhas = [ln.rstrip() for ln in (texto or "").splitlines() if ln.strip()]
    trecho = " | ".join(linhas[-3:])
    return trecho[-maximo:] if len(trecho) > maximo else trecho


_SINAIS_DE_ERRO = ("Traceback", "Error", "FALHOU", "FALHA", "AssertionError")


def _prova(texto, maximo=TRECHO_MAX):
    """A prova de uma falha: as linhas de erro da saída, onde estiverem.

    stdout de subprocesso é bufferizado e o traceback (stderr) pode
    sair ANTES das linhas 'ok' finais — pegar só o fim da saída
    esconderia o erro atrás de linhas verdes (visto na estreia,
    com analise/teste_reparos.py). Quem procura a prova procura o
    erro: últimas linhas com sinal de erro; sem nenhuma, o fim.
    """
    linhas = [ln.rstrip() for ln in (texto or "").splitlines() if ln.strip()]
    erros = [ln for ln in linhas
             if any(sinal in ln for sinal in _SINAIS_DE_ERRO)]
    escolhidas = erros[-3:] if erros else linhas[-3:]
    trecho = " | ".join(escolhidas)
    return trecho[-maximo:] if len(trecho) > maximo else trecho


def _rodar(comando, cwd, timeout, env_extra=None):
    """Roda um subprocesso com teto de tempo; devolve (ok, duracao, saida)."""
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"   # lição salva.py: sem .pyc na árvore
    env["PYTHONIOENCODING"] = "utf-8"
    if env_extra:
        env.update(env_extra)
    inicio = time.time()
    try:
        proc = subprocess.run(
            comando, cwd=str(cwd), env=env, timeout=timeout,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
            errors="replace")
        return proc.returncode == 0, round(time.time() - inicio, 2), proc.stdout or ""
    except subprocess.TimeoutExpired as exc:
        saida = exc.stdout.decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        return False, round(time.time() - inicio, 2), saida + f"\n[TEMPO ESGOTADO: {timeout}s]"


# ---------------------------------------------------------------- descoberta

def _eh_suíte(caminho):
    nome = caminho.name
    return nome.startswith("teste_") or nome.startswith("test_")


def descobrir_familias(raiz):
    """Família = pasta de topo com código Python; arquivos soltos = 'raiz'.

    Devolve {familia: {"modulos": [Path], "suites": [Path]}} ordenado.
    """
    familias = {}
    for caminho in sorted(raiz.rglob("*.py")):
        relativo = caminho.relative_to(raiz)
        if any(parte in PASTAS_IGNORADAS or parte.startswith(".")
               for parte in relativo.parts):
            continue
        familia = relativo.parts[0] if len(relativo.parts) > 1 else "raiz"
        entrada = familias.setdefault(familia, {"modulos": [], "suites": []})
        entrada["suites" if _eh_suíte(caminho) else "modulos"].append(caminho)
    return familias


def nome_pontilhado(raiz, caminho):
    """Nome importável do módulo a partir da raiz, ou None.

    Sobe a cadeia de pastas enquanto houver __init__.py; se a cadeia
    cobre todas as pastas até a raiz, o módulo importa pelo nome
    pontilhado (o jeito que as próprias famílias usam: python3 -m
    familia.teste_x). Arquivo na raiz importa pelo nome puro.
    """
    relativo = caminho.relative_to(raiz)
    pastas = relativo.parts[:-1]
    modulo = relativo.stem
    if not pastas:
        return modulo
    cadeia = 0
    for i in range(len(pastas)):
        if (raiz.joinpath(*pastas[: i + 1]) / "__init__.py").exists():
            cadeia += 1
        else:
            break
    if cadeia == len(pastas):
        if modulo == "__init__":
            return ".".join(pastas)
        return ".".join(list(pastas) + [modulo])
    return None


def _nomes_importados(raiz, arquivos):
    """Nomes (base e pontilhados) que algum arquivo do repo importa."""
    nomes = set()
    for caminho in arquivos:
        try:
            arvore = ast.parse(caminho.read_text(encoding="utf-8", errors="replace"))
        except (SyntaxError, OSError):
            continue
        for no in ast.walk(arvore):
            if isinstance(no, ast.Import):
                for apelido in no.names:
                    nomes.add(apelido.name)
                    nomes.add(apelido.name.split(".")[0])
            elif isinstance(no, ast.ImportFrom):
                if no.module:
                    nomes.add(no.module)
                    nomes.add(no.module.split(".")[0])
                for apelido in no.names:
                    nomes.add(apelido.name)
    return nomes


def scripts_de_entrada(raiz, familias):
    """Scripts que EXECUTAM ao importar — fora do portão de importação.

    Critério determinístico, os quatro juntos: (0) o arquivo NÃO
    faz parte de um pacote (sem nome pontilhado a partir da raiz —
    módulo de pacote é biblioteca por construção, importa-se
    sempre); (1) sem guarda `if __name__` no fonte; (2) nenhum
    outro arquivo do repo importa o nome dele; (3) não é suíte de
    testes. Importar um script desses rodaria o trabalho dele
    (rede, escrita, navegador) — não é teste de módulo, é
    execução. Ficam listados à parte.
    """
    todos = [c for fam in familias.values() for c in fam["modulos"] + fam["suites"]]
    importados = _nomes_importados(raiz, todos)
    entrada = set()
    for fam in familias.values():
        for caminho in fam["modulos"]:
            relativo = caminho.relative_to(raiz)
            if len(relativo.parts) > 1 and nome_pontilhado(raiz, caminho):
                continue        # módulo de pacote: biblioteca, sempre probado
            try:
                fonte = caminho.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            if "__main__" in fonte:
                continue
            pontilhado = nome_pontilhado(raiz, caminho)
            if caminho.stem in importados or (pontilhado and pontilhado in importados):
                continue
            entrada.add(caminho)
    return entrada


# ---------------------------------------------------------------- portão YAML

def verificar_yamls(raiz):
    """yaml.safe_load em todos os workflows. Devolve (total, falhas)."""
    pasta = raiz / ".github" / "workflows"
    arquivos = sorted(list(pasta.glob("*.yml")) + list(pasta.glob("*.yaml"))) \
        if pasta.exists() else []
    falhas = []
    try:
        import yaml
    except ImportError:
        return len(arquivos), [{"arquivo": "(portão YAML)",
                                "motivo": "pyyaml não instalado neste ambiente"}]
    for caminho in arquivos:
        try:
            yaml.safe_load(caminho.read_text(encoding="utf-8"))
        except Exception as exc:  # erro de parse é o achado — registrado, não escondido
            falhas.append({"arquivo": str(caminho.relative_to(raiz)),
                           "motivo": _trecho(str(exc))})
    return len(arquivos), falhas


# ------------------------------------------------- portão ferramenta no runner

# Suítes que exigem pdftotext (poppler-utils) no ambiente: a família
# procedimentos/papel lê PDF pelo olho de papel. Workflow que roda
# qualquer uma sem instalar o pacote reprova no runner limpo.
_SUITES_PAPEL = ("procedimentos.teste_procedimentos",
                 "procedimentos.teste_fabrica",
                 "procedimentos.teste_toquio",
                 "papel.teste_papel")


def verificar_ferramentas_workflows(raiz):
    """Workflow com suíte de papel sem poppler-utils instalado antes.

    Devolve lista de falhas [{arquivo, motivo}] com a prova: a suíte
    nomeada no workflow e a ausência da linha de instalação.
    """
    pasta = raiz / ".github" / "workflows"
    arquivos = sorted(list(pasta.glob("*.yml")) + list(pasta.glob("*.yaml"))) \
        if pasta.exists() else []
    falhas = []
    for caminho in arquivos:
        try:
            texto = caminho.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        suites = [s for s in _SUITES_PAPEL if s in texto]
        if suites and "poppler-utils" not in texto:
            falhas.append({
                "arquivo": str(caminho.relative_to(raiz)),
                "motivo": ("roda " + ", ".join(suites) +
                           " (exige pdftotext) sem instalar poppler-utils "
                           "antes — reprova no runner limpo"),
            })
    return falhas


# ------------------------------------------------- portão gravação crua

def verificar_gravacao_workflows(raiz):
    """Workflow que grava com push cru, sem padrão da frota nem retry.

    Push cru = linha de comando (fora de comentário) com `git push`
    num workflow que não usa salva.py. Laço próprio de
    `pull --rebase` NÃO salva: rebase conflita quando o main tocou
    o mesmo arquivo e a corrida morre igual (codigo.yml,
    2026-12-25: placar perdido no conflito). Exceção nomeada:
    procedimentos/toquio reaplicam saídas com mescla própria de
    fatos (rebase proibido lá por desenho). Devolve lista de
    falhas [{arquivo, motivo}] nomeando o workflow.
    """
    EXCECOES = {"procedimentos.yml", "procedimentos-toquio.yml"}
    pasta = raiz / ".github" / "workflows"
    arquivos = sorted(list(pasta.glob("*.yml")) + list(pasta.glob("*.yaml"))) \
        if pasta.exists() else []
    falhas = []
    for caminho in arquivos:
        try:
            texto = caminho.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        comandos = "\n".join(
            ln for ln in texto.splitlines()
            if not ln.lstrip().startswith("#"))
        if "salva.py" in comandos:
            # salva.py commita: sem identidade do git configurada o
            # commit morre no runner (Faxina, 2026-12-16 09:04 JST).
            if "git config user.email" not in comandos:
                falhas.append({
                    "arquivo": str(caminho.relative_to(raiz)),
                    "motivo": ("usa salva.py sem configurar identidade "
                               "do git (git config user.email) — o "
                               "commit morre no runner"),
                })
            continue
        if "git push" not in comandos:
            continue
        if caminho.name in EXCECOES:
            continue
        falhas.append({
            "arquivo": str(caminho.relative_to(raiz)),
            "motivo": ("grava com git push cru, sem salva.py (padrão "
                       "da frota) — laço de rebase na mão não cura "
                       "corrida quando outro robô publica no meio"),
        })
    return falhas


# ------------------------------------------------- portão ordem do tradutor

def verificar_ordem_tradutor_workflows(raiz):
    """Tradutor de notas sem montar antes e remontar depois.

    diretorio.traduzir_notas lê a página PT para achar texto sem
    tradução. Se ele roda antes de `python3 montagem.py`, lê a
    página antiga (já traduzida) e o texto novo que a montagem
    traz do banco entra sem tradução em EN/JP — o vigia das
    estações barra e a montagem morre (2026-12-16, 2x seguidas).
    Ordem sã: montagem.py -> traduzir_notas -> montagem.py.
    Devolve lista de falhas [{arquivo, motivo}].
    """
    pasta = raiz / ".github" / "workflows"
    arquivos = sorted(list(pasta.glob("*.yml")) + list(pasta.glob("*.yaml"))) \
        if pasta.exists() else []
    falhas = []
    for caminho in arquivos:
        try:
            texto = caminho.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        comandos = [ln.strip() for ln in texto.splitlines()
                    if not ln.lstrip().startswith("#")]
        pos_tradutor = [i for i, ln in enumerate(comandos)
                        if "diretorio.traduzir_notas" in ln]
        if not pos_tradutor:
            continue
        pos_montagem = [i for i, ln in enumerate(comandos)
                        if "python3 montagem.py" in ln]
        t = pos_tradutor[0]
        antes = any(i < t for i in pos_montagem)
        depois = any(i > t for i in pos_montagem)
        if not (antes and depois):
            falhas.append({
                "arquivo": str(caminho.relative_to(raiz)),
                "motivo": ("roda diretorio.traduzir_notas sem montar "
                           "antes e remontar depois (montagem.py -> "
                           "traduzir_notas -> montagem.py) — tradutor "
                           "lê página velha e texto novo entra sem "
                           "tradução em EN/JP"),
            })
    return falhas


# ---------------------------------------------------------------- portão import

_PROBE_CARREGADOR = (
    "import importlib.util, sys\n"
    "caminho, nome = sys.argv[1], sys.argv[2]\n"
    "spec = importlib.util.spec_from_file_location(nome, caminho)\n"
    "mod = importlib.util.module_from_spec(spec)\n"
    "sys.modules[nome] = mod\n"
    "spec.loader.exec_module(mod)\n"
)


def _probar_importacao(raiz, caminho):
    """Importa o módulo num subprocesso isolado. Devolve dict de resultado."""
    relativo = str(caminho.relative_to(raiz))
    pontilhado = nome_pontilhado(raiz, caminho)
    if pontilhado:
        comando = [sys.executable, "-c",
                   f"import importlib; importlib.import_module({pontilhado!r})"]
        ok, duracao, saida = _rodar(comando, raiz, IMPORT_TIMEOUT,
                                    {"PYTHONPATH": str(raiz)})
    else:
        # Sem cadeia de pacote até a raiz: carrega pelo caminho, com a
        # raiz, a pasta do módulo e a pasta-mãe no sys.path (é assim
        # que avaliacao/, seguranca/ e jornal/ se importam entre si).
        sys_path = [str(raiz), str(caminho.parent), str(caminho.parent.parent)]
        env = {"PYTHONPATH": os.pathsep.join(sys_path)}
        nome = "vigia_probe_" + caminho.stem.replace("-", "_")
        comando = [sys.executable, "-c", _PROBE_CARREGADOR, str(caminho), nome]
        ok, duracao, saida = _rodar(comando, raiz, IMPORT_TIMEOUT, env)
    resultado = {"arquivo": relativo, "ok": ok, "duracao_s": duracao}
    if not ok:
        resultado["motivo"] = _prova(saida)
    return resultado


# ---------------------------------------------------------------- suítes

def _comando_suíte(raiz, caminho):
    pontilhado = nome_pontilhado(raiz, caminho)
    if pontilhado:
        return [sys.executable, "-m", pontilhado]
    return [sys.executable, str(caminho.relative_to(raiz))]


def _rodar_suíte(raiz, caminho):
    ok, duracao, saida = _rodar(_comando_suíte(raiz, caminho), raiz,
                                SUITE_TIMEOUT, {"PYTHONPATH": str(raiz)})
    resultado = {"arquivo": str(caminho.relative_to(raiz)), "ok": ok,
                 "duracao_s": duracao}
    if not ok:
        resultado["prova"] = _prova(saida)
    return resultado


# ---------------------------------------------------------------- padrão salva.py

def _modo_texto(no):
    """True se a chamada open() é de texto (ou não dá pra provar binário)."""
    modo = None
    if len(no.args) >= 2:
        modo = no.args[1]
    for kw in no.keywords:
        if kw.arg == "mode":
            modo = kw.value
    if modo is None:
        return True                      # open(caminho) = modo 'r', texto
    if isinstance(modo, ast.Constant) and isinstance(modo.value, str):
        return "b" not in modo.value
    return False                         # modo não-literal: não dá pra provar — fora


def verificar_codificacao(raiz, familias):
    """open()/io.open()/read_text()/write_text() de texto sem encoding=.

    Incidente nomeado: salva.py quebrou com UnicodeDecodeError ao ler
    .pyc binário como texto (mitigado com PYTHONDONTWRITEBYTECODE=1;
    a reescrita da raiz segue pendente por decisão). A verificação
    vigia o PADRÃO, não o arquivo: texto sem codificação declarada
    depende da locale da máquina — quebra onde a locale não é UTF-8.
    Path.open fica fora da v1: pelo AST não dá pra distinguir Path
    de opener/pdfplumber sem adivinhar — e o vigia não adivinha.
    """
    achados = {}
    arquivos = [c for fam in familias.values() for c in fam["modulos"] + fam["suites"]]
    for caminho in sorted(arquivos):
        try:
            arvore = ast.parse(caminho.read_text(encoding="utf-8", errors="replace"))
        except (SyntaxError, OSError):
            continue
        for no in ast.walk(arvore):
            if not isinstance(no, ast.Call):
                continue
            func = no.func
            tipo = None
            if isinstance(func, ast.Name) and func.id == "open":
                tipo = "open()"
            elif (isinstance(func, ast.Attribute) and func.attr == "open"
                  and isinstance(func.value, ast.Name) and func.value.id == "io"):
                tipo = "io.open()"
            elif isinstance(func, ast.Attribute) and func.attr in ("read_text", "write_text"):
                tipo = func.attr + "()"
            if tipo is None:
                continue
            if any(kw.arg == "encoding" for kw in no.keywords):
                continue
            # Encoding POSICIONAL tambem declara: read_text("utf-8"),
            # write_text(dados, "utf-8"), open(p, "w", -1, "utf-8").
            # Sem isto o vigia acusava 15 falsos achados (2026-12-18:
            # avaliacao/documentos/jornal amarelos sem defeito).
            pos = {"read_text()": 0, "write_text()": 1,
                   "open()": 3, "io.open()": 3}[tipo]
            if len(no.args) > pos and isinstance(no.args[pos], ast.Constant) \
                    and isinstance(no.args[pos].value, str):
                continue
            if tipo in ("open()", "io.open()") and not _modo_texto(no):
                continue
            relativo = str(caminho.relative_to(raiz))
            achados.setdefault(relativo, []).append(
                {"arquivo": relativo, "linha": no.lineno, "tipo": tipo})
    return achados


# ---------------------------------------------------------------- a ronda

def executar_ronda(raiz):
    """Roda os seis portões e devolve o placar estruturado."""
    familias = descobrir_familias(raiz)
    entrada = scripts_de_entrada(raiz, familias)

    total_yaml, falhas_yaml = verificar_yamls(raiz)
    falhas_ferramentas = verificar_ferramentas_workflows(raiz)
    falhas_gravacao = verificar_gravacao_workflows(raiz)
    falhas_ordem = verificar_ordem_tradutor_workflows(raiz)
    achados_cod = verificar_codificacao(raiz, familias)

    placar_familias = {}
    tot_modulos = tot_modulos_ok = tot_suites = tot_suites_ok = 0
    for nome in sorted(familias):
        fam = familias[nome]
        resultados_import = []
        falhas_import = []
        for caminho in fam["modulos"]:
            if caminho in entrada:
                continue
            res = _probar_importacao(raiz, caminho)
            resultados_import.append(res)
            tot_modulos += 1
            if res["ok"]:
                tot_modulos_ok += 1
            else:
                falhas_import.append(res)
        resultados_suites = []
        for caminho in fam["suites"]:
            res = _rodar_suíte(raiz, caminho)
            resultados_suites.append(res)
            tot_suites += 1
            if res["ok"]:
                tot_suites_ok += 1
        achados_fam = []
        for caminho in fam["modulos"] + fam["suites"]:
            achados_fam.extend(achados_cod.get(str(caminho.relative_to(raiz)), []))
        scripts_fam = [str(c.relative_to(raiz)) for c in fam["modulos"]
                       if c in entrada]
        if falhas_import or any(not s["ok"] for s in resultados_suites):
            status = "vermelho"
        elif achados_fam or not resultados_suites:
            status = "amarelo"
        else:
            status = "verde"
        placar_familias[nome] = {
            "status": status,
            "modulos_ok": sum(1 for r in resultados_import if r["ok"]),
            "modulos_total": len(resultados_import),
            "falhas_import": falhas_import,
            "suites": resultados_suites,
            "achados_codificacao": achados_fam,
            "scripts_entrada": scripts_fam,
            "sem_suite": not resultados_suites,
        }

    contagem = {"verde": 0, "amarelo": 0, "vermelho": 0}
    for dados in placar_familias.values():
        contagem[dados["status"]] += 1
    return {
        "gerado_em": datetime.now(JST).strftime("%Y-%m-%d %H:%M JST"),
        "commit": os.environ.get("GITHUB_SHA", "")[:10] or "local",
        "resumo": {
            "familias": len(placar_familias),
            "verdes": contagem["verde"],
            "amarelas": contagem["amarelo"],
            "vermelhas": contagem["vermelho"],
            "yamls_ok": total_yaml - len(falhas_yaml),
            "yamls_total": total_yaml,
            "modulos_ok": tot_modulos_ok,
            "modulos_total": tot_modulos,
            "suites_ok": tot_suites_ok,
            "suites_total": tot_suites,
            "achados_codificacao": sum(len(v) for v in achados_cod.values()),
            "ferramentas_falhas": len(falhas_ferramentas),
            "gravacao_falhas": len(falhas_gravacao),
            "ordem_tradutor_falhas": len(falhas_ordem),
        },
        "yaml_falhas": falhas_yaml,
        "ferramentas_falhas": falhas_ferramentas,
        "gravacao_falhas": falhas_gravacao,
        "ordem_tradutor_falhas": falhas_ordem,
        "familias": placar_familias,
    }


# ---------------------------------------------------------------- relatório

_EMOJI = {"verde": "🟢", "amarelo": "🟡", "vermelho": "🔴"}


def gerar_relatorio(placar):
    r = placar["resumo"]
    linhas = [
        "# Vigia de código — ronda de saúde do código da frota",
        "",
        f"Gerado em {placar['gerado_em']} · commit `{placar['commit']}` · "
        "determinístico, zero LLM/olho.",
        "",
        "## Placar da frota",
        "",
        f"- **Famílias: {r['familias']}** — 🟢 {r['verdes']} verdes · "
        f"🟡 {r['amarelas']} amarelas · 🔴 {r['vermelhas']} vermelhas",
        f"- **Workflows YAML: {r['yamls_ok']}/{r['yamls_total']} válidos** "
        "(yaml.safe_load em todos)",
        f"- **Import-test: {r['modulos_ok']}/{r['modulos_total']} módulos importam**",
        f"- **Suítes: {r['suites_ok']}/{r['suites_total']} verdes**",
        f"- **Achados do padrão salva.py (texto sem encoding): "
        f"{r['achados_codificacao']}**",
        f"- **Workflows sem ferramenta do runner (poppler-utils): "
        f"{r.get('ferramentas_falhas', 0)}**",
        f"- **Workflows com gravação crua (push sem salva.py/retry): "
        f"{r.get('gravacao_falhas', 0)}**",
        f"- **Workflows com tradutor fora de ordem (lê página velha): "
        f"{r.get('ordem_tradutor_falhas', 0)}**",
        "",
        "Leitura: 🟢 tudo passa e sem achados · 🟡 portões passam, mas há "
        "achado de codificação ou a família não tem suíte · 🔴 import ou "
        "suíte falhou. O vigia **não conserta código alheio** — aponta o "
        "vermelho com a prova; conserto é trabalho despachado.",
    ]
    if placar["yaml_falhas"]:
        linhas += ["", "## 🔴 YAMLs inválidos", ""]
        for falha in placar["yaml_falhas"]:
            linhas.append(f"- `{falha['arquivo']}` — {falha['motivo']}")
    if placar.get("ferramentas_falhas"):
        linhas += ["", "## 🔴 Workflow sem ferramenta no runner", ""]
        for falha in placar["ferramentas_falhas"]:
            linhas.append(f"- `{falha['arquivo']}` — {falha['motivo']}")
    if placar.get("gravacao_falhas"):
        linhas += ["", "## 🔴 Workflow com gravação crua", ""]
        for falha in placar["gravacao_falhas"]:
            linhas.append(f"- `{falha['arquivo']}` — {falha['motivo']}")
    if placar.get("ordem_tradutor_falhas"):
        linhas += ["", "## 🔴 Workflow com tradutor fora de ordem", ""]
        for falha in placar["ordem_tradutor_falhas"]:
            linhas.append(f"- `{falha['arquivo']}` — {falha['motivo']}")
    linhas += ["", "## Por família", ""]
    for nome in sorted(placar["familias"]):
        fam = placar["familias"][nome]
        linhas.append(f"### {_EMOJI[fam['status']]} {nome}")
        linhas.append("")
        linhas.append(f"- Import-test: {fam['modulos_ok']}/{fam['modulos_total']} módulos")
        for falha in fam["falhas_import"]:
            linhas.append(f"  - 🔴 `{falha['arquivo']}` — {falha.get('motivo', '')}")
        if fam["suites"]:
            for suíte in fam["suites"]:
                marca = "✅" if suíte["ok"] else "🔴"
                linha = f"- Suíte `{suíte['arquivo']}`: {marca} ({suíte['duracao_s']}s)"
                linhas.append(linha)
                if not suíte["ok"]:
                    linhas.append(f"  - prova: {suíte.get('prova', '')}")
        else:
            linhas.append("- Suíte: ⚠️ família sem suíte de testes")
        for achado in fam["achados_codificacao"]:
            linhas.append(f"- 🟡 padrão salva.py: `{achado['arquivo']}:{achado['linha']}` "
                          f"— {achado['tipo']} de texto sem encoding declarado")
        for script in fam["scripts_entrada"]:
            linhas.append(f"- Script de entrada (fora do portão de importação, "
                          f"por desenho): `{script}`")
        linhas.append("")
    linhas += [
        "---",
        "Método: os seis portões do vigia — YAML com parser de verdade,",
        "import-test real (não só compilação), suítes de todas as famílias",
        "e o padrão dos incidentes nomeados (ver codigo/README.md).",
        "O vigia nunca apaga nada e só escreve codigo/RELATORIO.md e",
        "codigo/resultado.json.",
    ]
    return "\n".join(linhas) + "\n"


def main():
    placar = executar_ronda(RAIZ)
    destino = RAIZ / "codigo"
    destino.mkdir(exist_ok=True)
    (destino / "resultado.json").write_text(
        json.dumps(placar, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (destino / "RELATORIO.md").write_text(gerar_relatorio(placar), encoding="utf-8")
    r = placar["resumo"]
    print(f"vigia: {r['familias']} famílias — 🟢 {r['verdes']} · "
          f"🟡 {r['amarelas']} · 🔴 {r['vermelhas']}")
    print(f"vigia: YAML {r['yamls_ok']}/{r['yamls_total']} · "
          f"imports {r['modulos_ok']}/{r['modulos_total']} · "
          f"suítes {r['suites_ok']}/{r['suites_total']} · "
          f"achados de codificação {r['achados_codificacao']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
