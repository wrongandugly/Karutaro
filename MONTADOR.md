# Montador de ondas (montador.py)

Mantém a fila de caçadas de fatos das michi-no-eki (`wants.json`) alimentada
**sem o Jarbas precisar montar onda à mão**.

## O que faz

A cada execução:

1. Conta a **profundidade da fila**: QUEROs de fato ativos ainda não entregues
   (sem `results-<n>.json` e sem lugar correspondente em `facts.json`).
2. Se a profundidade é **≥ 40**, não faz nada e sai limpo.
3. Se é **< 40**, escolhe a **próxima província da ordem** que ainda tem
   estações por ler e enfileira **todas** as estações não cobertas dela
   (numeração continua a partir do maior número existente).

Uma província por execução. O commit do `wants.json` dispara o turno de caça
(`hunt.yml`) sozinho — a onda começa a ser lida sem ninguém acordar o robô.

## Cobertura (quando uma estação conta como "já temos")

Regra estrita, a mesma das contagens do Jarbas: nome normalizado (NFKC, sem
道の駅， sem espaços/pontuação), igual ou prefixo, **e** município batendo
(a 所在地 do cadastro aparece na string do registro ou vice-versa, tolerando
tirar o 郡）. Vale cobertura por:

- lugar já entregue em `facts.json` (município vem do QUERO dono);
- QUERO de fato **ativo** em `wants.json` que nomeia a estação;
- QUERO com entrega `results-<n>.json`.

Nome bate mas o município não dá para provar → a estação é tratada como
**coberta** e anotada no log como ambígua (duplicar leitura é pior que pular).

## A ordem (varredura geográfica)

茨城県 → 東京都 → 神奈川県 → 山梨県 → 静岡県 → 愛知県 → 三重県 → 富山県 →
石川県 → 福井県 → 滋賀県 → 京都府 → 大阪府 → 兵庫県 → 奈良県 → 和歌山県 →
鳥取県 → 岡山県 → 広島県 → 山口県 → 徳島県 → 香川県 → 愛媛県 → 高知県 →
福岡県 → 佐賀県 → 長崎県 → 熊本県 → 大分県 → 宮崎県 → 鹿児島県 → 沖縄県

(As demais províncias já estavam lidas ou enfileiradas quando o montador
nasceu; o diff pula sozinho qualquer uma que já esteja coberta.)

## Arquivos

- `montador.py` — o montador (só biblioteca padrão; `--dry-run` mostra sem gravar).
- `cadastro-michi.json` — o cadastro oficial do MLIT em JSON (1.234 estações:
  província, nome, município, URL oficial).
- `.github/workflows/montador.yml` — o relógio: a cada 6 horas
  (`30 */6 * * *` UTC) + disparo manual + push em `montador.py`/`cadastro-michi.json`.

## Como parar

Desativar o workflow **Karutaro montador de ondas** na aba Actions do
repositório (botão "Disable workflow") — ou apagar `montador.yml`.
Sem o relógio, o montador não roda; a fila volta a ser manual.
