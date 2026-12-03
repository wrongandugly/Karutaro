# codigo/ — o Vigia de Código

O ajudante de código do Jarbas (ordem do Fabricio, 2026-12-03): o
**portão central** e a **ronda de saúde** do código da frota
inteira. 100% determinístico — zero LLM, zero olho, zero rede.

Antes dele, cada família só rodava a própria suíte dentro do
próprio workflow, e ninguém respondia à pergunta simples: **"o
código da frota está saudável hoje?"** Agora quem responde é o
`RELATORIO.md` desta pasta, regenerado a cada ronda (o placar
estruturado fica em `resultado.json`).

## Os quatro portões — cada um nasce de um incidente nomeado

Só entra verificação com incidente real amarrado. Nada de lint
genérico infinito.

1. **YAML de todos os workflows, com parser de verdade**
   (`yaml.safe_load` em cada `.github/workflows/*.yml`).
   *Incidente (2026-11-24):* um `": "` dentro de um escalar comum
   (uma frase com "página: https") invalidou o workflow do vigia
   de caças do Karutaro — o arquivo inteiro ficou inválido e
   **todas** as corridas falharam com **zero jobs**, em silêncio.
2. **Import-test de todos os módulos** (importar de verdade num
   subprocesso isolado — não basta compilar).
   *Incidente (2026-11-24):* uma função definida **depois** da
   lista que a referencia é um `NameError` em tempo de execução,
   invisível ao `py_compile`. Só o import real pega.
3. **As suítes de todas as famílias, num lugar só.**
   Cada família já tinha a sua suíte, mas cada uma rodava só no
   próprio workflow — e suíte sem workflow ficava **sem portão**
   (ex.: `dados/teste_guarda_mencao.py` não era executada por
   workflow nenhum). O vigia roda **todas** as `teste_*.py` /
   `test_*.py` do repo e publica o resultado por família, com o
   trecho da saída que prova a falha.
4. **O padrão salva.py: texto sem codificação declarada.**
   *Incidente:* o `salva.py` quebrou com `UnicodeDecodeError` ao
   ler um `.pyc` binário como texto (mitigado com
   `PYTHONDONTWRITEBYTECODE=1`; a reescrita da raiz segue pendente
   por decisão). A verificação vigia o padrão em todo o repo:
   `open()`/`io.open()` em modo texto sem `encoding=`, e
   `Path.read_text()`/`write_text()` sem `encoding=`. Texto sem
   codificação declarada depende da locale da máquina — quebra
   onde a locale não é UTF-8.
   *Limite declarado:* `Path.open` fica fora da v1 — pelo AST não
   dá pra distinguir `Path` de `opener`/`pdfplumber` sem
   adivinhar, e o vigia não adivinha.

## Como ele classifica

- **Família** = pasta de topo com código Python; os módulos
  soltos da raiz formam a família `raiz`. O próprio `codigo/`
  entra no placar como qualquer família — quem vigia o vigia é a
  suíte dele, que roda no portão dele.
- **Status por família:** 🟢 verde = import e suítes passam, sem
  achados · 🟡 amarelo = os portões passam, mas há achado do
  padrão salva.py **ou** a família não tem suíte · 🔴 vermelho =
  algum módulo não importa ou alguma suíte falhou.
- **Scripts de entrada** ficam fora do portão de importação:
  arquivo **fora de pacote** (módulo de pacote é biblioteca por
  construção e é sempre importado), sem guarda `__main__`,
  importado por nenhum outro módulo, que **executa trabalho ao
  importar** (ex.: `intake.py`, que lê a issue e grava
  `wants.json`; `mercari-probe/probe.py`, que abre um navegador).
  Importar um deles seria executar o trabalho dele, não testar
  um módulo. Eles são listados à parte no relatório, com o motivo.

## Regras de ouro

- **Nunca conserta código alheio** (v1): aponta o vermelho com a
  prova. Conserto é trabalho despachado, com dono.
- **Nunca apaga nada.** Só escreve `codigo/RELATORIO.md` e
  `codigo/resultado.json`.
- **Corrida verde do workflow = "o vigia rodou".** A saúde da
  frota está no placar, não na cor da corrida.

## Agenda e gatilhos

- **Push** em qualquer `**.py` ou em `.github/workflows/**` —
  código novo entra e o portão roda.
- **Ronda diária às 05:00 JST** (cron `0 20 * * *` UTC) — a
  pergunta "está tudo verde hoje?" respondida sem ninguém
  perguntar.
- **Manual** (`workflow_dispatch`).

O workflow instala as ferramentas que as suítes alheias pedem
(poppler + tesseract pro olho de papel, `pyyaml` pro portão 1,
`pillow` pra suíte de visão) — o vigia roda as suítes nas mesmas
condições em que as famílias as rodam.
