# Releitor de frescor — o laço de releitura

O guardião mede a idade do banco e o robô de validade monta a
fila de revisita (`dados/validade.json` → `fila_revisita`).
Faltava quem **relê a fonte**. É este robô, em **modo seguro**:
ele propõe, nunca reescreve o banco.

## Como funciona

1. **Candidatos** — vencidos da fila pública; se
   `dados/dataset-v1.jsonl` estiver no checkout, também os
   **vencendo** (≥ 80% da janela da categoria, mesmas janelas de
   `dados/validade.py`: preço 30d, política/NÃO DIZ 180d,
   estação/procedimento 365d). **Preço velho primeiro**, página
   alterada pula na frente, depois mais dias vencido.
   Limitação declarada: sem o dataset local, a lista pública só
   expõe vencidos — o relatório diz isso em toda corrida.
2. **Releitura** — URL oficial pela escada existente
   (`analise/motor/busca.py::buscar`: direto → Jina → Arquivo),
   teto de chamadas por corrida (`RELEITOR_CAP`, padrão 20),
   uma busca por URL.
3. **Veredito determinístico, sem olho** — âncora = citação
   verbatim (quando há) ou valores ¥ do próprio fato:
   - 🟢 `confirmar` — âncora inteira na página relida →
     proposta de `data_verificacao` nova.
   - 🟡 `revisar_valor` — valor ¥ sumiu, página mostra outros →
     evidência listada, valor novo **não** é escolhido por
     regra; fato fica NÃO DIZ até decisão do Jarbas.
   - ⚪ `nao_diz` — busca falhou / âncora ausente / fato sem
     âncora conferível / teto excedido → NÃO DIZ com o motivo
     gravado. Dúvida nunca vira confirmação.

## Saída e alerta

`propostas.json` + `relatorio.md` + `estado.json` nesta pasta.
O workflow mantém **uma issue viva** `[releitor]` enquanto
houver proposta pendente e a fecha quando a fila zerar.
Aplicar proposta no banco é passo separado, com aval — a v1
não toca em dataset nem em `validade.json`.

## Rodar

- Suíte (fixtures, zero rede): `python3 -m releitor.teste_releitor`
- Corrida: `python3 -m releitor.releitor`
- Workflow: `.github/workflows/releitor.yml`, diário
  06:10 JST (= 21:10 UTC) + push na pasta. Só `GITHUB_TOKEN`.
