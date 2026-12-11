# Sonda da fachada

Robô diário (07:00 JST) que abre a vitrine no GitHub Pages —
casa, empresa, placar JVGT, diretórios de estações e banhos,
bem-vindo e raiz — e confere:

1. **HTTP 200 + marcador de conteúdo** em cada página;
2. **Números cruzados**: letreiro da casa (estações lidas/total,
   banhos lidos, fatos verificados) × pulso dos diretórios ×
   `dados/metricas.json` (`total_fatos`). Divergência (ex.:
   letreiro 772 × diretório 771) vira alerta com os dois números;
   número ilegível vira "não li", nunca zero inventado;
3. **Idade do letreiro** ("números conferidos em …", limite 14 dias).

Problema abre/atualiza **uma issue viva só**
(`[sonda-fachada] …`); verde comenta e fecha. Relatório em
`relatorio.md` + `estado.json`, gravado a cada corrida.

Complementa o **sentinela** (silêncio das famílias, validades,
200 básico de 5 páginas): a sonda cobre placar/bem-vindo e é a
dona da conferência de números — o marcador fixo "772" do
sentinela não compara fontes.

- `sonda.py` — o robô (só stdlib; sai 0 sempre, quem alerta é o workflow)
- `teste_sonda.py` — suíte offline, rede mockada
- Workflow: `.github/workflows/sonda-fachada.yml`
  (cron 22:00 UTC = 07:00 JST; push nos paths dela dispara)
