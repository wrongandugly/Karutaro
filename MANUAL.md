# KARUTARO — Manual do dono

*Você pede. Ele caça.*
Manual de operação do Karutaro, em linguagem simples. A vitrine
pública do projeto é o [`README.md`](README.md); este arquivo é o
manual interno de quem cuida do robô. Se o assistente que construiu
isto sumir, **este manual + este repositório são tudo o que qualquer
pessoa precisa para cuidar do Karutaro.**

---

## O mapa — são 4 peças

| Peça | O que é | Onde |
|---|---|---|
| **A página** | A vitrine onde você pede e lê as entregas | https://wrongandugly.github.io/Karutaro/ (com **K maiúsculo** — o endereço é sensível a isso) |
| **O robô** | O programa `hunter.py`, que varre Yahoo! Auctions, Yahooフリマ, Jimoty, Up Garage, Mercari e Rakuten | neste repositório |
| **A vigia** | O relógio do GitHub Actions (`.github/workflows/hunt.yml`) que acorda o robô **a cada 6 horas** e quando chega um pedido novo | aba **Actions** deste repositório |
| **O caderno** | Os arquivos `wants.json` (os pedidos), `board.json` e `results-N.json` (as entregas) e `facts.json` (a biblioteca de fatos lidos) | neste repositório |

## Como saber se está vivo (30 segundos)

1. **Abra a página.** No topo, "última varredura" mostra quando o robô trabalhou pela última vez. Nunca deve passar de ~6 horas.
2. **Aba Actions do repositório.** As corridas "karutaro-hunt" devem estar verdes. Vermelho = alguma fonte ou o robô falhou naquela rodada (a entrega anterior continua valendo).
3. **Commits chamados "caca: entrega atualizada".** É a assinatura do robô gravando uma entrega nova no caderno.

## Como pedir uma caça

1. Na página, preencha o formulário (o quê, tipo produto ou fato, teto, detalhes) e aperte o botão vermelho.
2. Abre a tela do GitHub com tudo preenchido — aperte o botão verde **Submit new issue**. (Essa tela é a confirmação; sem ela o pedido não entra.)
3. Em alguns minutos a entrega aparece na página (recarregue) e um comentário do robô aparece naquela issue.

## Se o assistente sumir

**Continua funcionando sozinho:**
- A vigia de 6 em 6 horas, as caçadas, as entregas na página, o formulário.
- O robô **não usa nenhuma chave do assistente para trabalhar** — ele roda com a permissão interna do próprio GitHub Actions.

**Para:**
- Consertos quando um site muda o formato (o robô marca a fonte como "não respondeu" e segue com as outras).
- Funções novas e a leitura dos fatos "indecisos" (o turno do olho).

**O que fazer:** qualquer programador ou outro assistente de IA consegue assumir. Mostre a essa pessoa **este manual e o arquivo `hunter.py`** — está tudo em um repositório público, sem peças escondidas.

## Chaves e contas — o que é de quem

- **A conta do GitHub do dono é a chave-mestra de tudo.** Guarde a senha e a verificação em duas etapas dela como guarda a chave de casa.
- **Tokens de assistente** podem ser revogados a qualquer momento em Settings → Developer settings → Personal access tokens. Revogar corta o acesso do assistente — **o robô não é afetado**.
- **Chaves de provedores de IA** (o "olho") ficam no cofre do GitHub: Settings do repositório → Secrets and variables → Actions. Nunca em código, nunca neste arquivo.

## Problemas conhecidos

- **Página dá 404:** confira o **K maiúsculo** no endereço (`/Karutaro/`). Se persistir, veja se o Pages está ligado: Settings → Pages → Deploy from a branch → main / (root).
- **Entrega veio vazia:** pode ser mercado (nada dentro do teto) ou fontes fora do ar naquela rodada — a própria página lista quais fontes não responderam.
- **Caça de fato diz "o olho ainda não foi ligado":** falta a chave do provedor no cofre (acima), ou a leitura está na fila.
- **Pedido duplicado:** enviar o formulário duas vezes cria dois pedidos iguais; um deles pode falhar na gravação — o caderno fica com um só. Sem dano.

## Os arquivos (uma linha cada)

- `index.html` — a página inteira (formulário + quadro de entregas).
- `hunter.py` — o robô: fontes, classificação, vereditos, o olho e a trava da citação.
- `intake.py` — transforma a issue do formulário em pedido no caderno.
- `wants.json` — todos os pedidos, com origem e estado carimbados (nada é apagado). `board.json` — a vitrine (só pedido de pessoa) + as seções do quadro: encerradas, arquivo e bastidor (é o que a página lê).
- `quadro.py` — a régua do quadro (limpeza de 14/12/2026): vitrine só com pedido de pessoa; fila de estações no bastidor com nome próprio; teste da frota arquivado com selo; produto expira em 14 dias pra aba Encerradas (reativar cria pedido novo); duplicatas consolidadas com contador. O hunter aplica a cada turno; `teste_quadro.py` trava a regra.
- `results-N.json` — a entrega de cada pedido. `facts.json` — a biblioteca de fatos (lugar, veredito, trecho, data).
- `.github/workflows/hunt.yml` — a vigia (gatilhos: pedido novo, mudança no caderno, relógio de 6h).
- `hunter.log` — o diário do robô, útil para qualquer pessoa diagnosticar uma falha.

---

*Manual original de 25/11/2026, movido do README para cá em
2026-12-11 quando o README virou a vitrine pública do projeto.*
