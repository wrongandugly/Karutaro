# Família PROCEDIMENTOS — Piloto nº 1 "Chegar e Morar"

Nova família do braço de dados da Againdex (desenho aprovado pelo
Fabricio em 2026-12-03): o mesmo método das estações — **fonte
oficial, citação verbatim, data, NÃO DIZ** — aplicado a
**procedimentos públicos e regras locais**:

- procedimentos nacionais (mudança de endereço, My Number,
  impostos, registros);
- regras e preços que mudam (tarifas, taxas, horários de serviços
  públicos);
- regras locais por cidade (lixo, estacionamento, balcões).

É a matéria das perguntas em que os modelos mais erram sobre o
Japão — e onde o erro tem consequência real (prazo perdido, taxa
inventada).

## A categoria nova no dataset

`procedimento` (5ª categoria, reconhecida pelo empacotador em
`dados/empacotador.py` e pelo validador). Cada fato é um campo de
um procedimento, com o esquema:

`procedimento · rotulo · nivel · orgao · campo · valor · veredito
· citacao · fonte · url · data_verificacao`

Campos típicos: `prazo`, `onde`, `documentos`, `taxa`,
`consequencia_atraso`, `horario`, `canal`, `categorias`,
`dias_coleta`.

## As duas regras novas

1. **Validade com calendário.** Fato de procedimento vence na
   **virada do ano fiscal japonês (1º de abril)**, mesmo dentro da
   janela de 365 dias — é em abril que o Japão muda suas regras.
   Implementado em `dados/validade.py` como configuração da
   categoria (`VENCIMENTO_FISCAL` + `prazo_efetivo`), com teste.
2. **Veredito em camadas.** Quadro **nacional** (a regra do órgão
   nacional) × detalhe **local** (a cidade) — nunca fundidos.
   Fato local só nasce de página do município; fato nacional, só
   de órgão nacional (portão mecânico `nivel_confere` na coleta).
   Detalhe local que a cidade não publica = **NÃO DIZ no nível
   local**, com o nível nacional intacto.

## Os portões (os da frota)

- só página oficial registrada em `fontes.json`;
- fato afirmado exige **citação verbatim presente na página**
  (o robô busca a página ao vivo e confere a frase);
- sem prova = `nao_diz` gravado, nunca chute;
- **PDF e imagem não são lidos na v1** (`TETO_OLHO = 0`): o item
  vai para `estacionados.json` com motivo — estaciona-e-segue;
- orçamento declarado: no máximo 12 páginas por corrida, pausa
  educada entre buscas.

## O TESTE DE GYODA — prova viva (2026-12-03)

O robô leu o site oficial da **Prefeitura de Gyoda**
(`www.city.gyoda.lg.jp`, 6 páginas) e produziu `fatos.json`:

- **26 fatos — 21 provados com citação verbatim, 5 NÃO DIZ.**
- **転入届/転居届/転出届**: prazos (14 dias / 14 dias / ~30 dias
  antes), documentos, onde （市民課）, o plantão de domingo do
  転居， e o contraste de canal — 転入 **não** aceita correio,
  転出 **pode** ser online pelo Myna Portal.
- **Lixo (a categoria-bandeira)**: os 6 fluxos de separação e os
  dias de coleta do distrito 行田地区， direto da tabela oficial.
- **My Number em Gyoda**: onde e quando renova o certificado
  eletrônico （市民課； úteis 8h30–17h15, domingo 8h30–12h; sábado
  e feriado **não**), a validade do certificado (5º aniversário),
  as duas senhas exigidas, os canais do pedido do cartão.
- **5 NÃO DIZ honestos**: taxa do 転入/転居/転出， consequência do
  atraso do 転入 e taxa de reemissão do My Number — as páginas da
  cidade **não declaram**; nada foi chutado.
- **2 estacionados (PDF)**: a tabela de separação por item
  (a que classifica a garrafa PET) e o calendário anual/dias
  substitutos — publicados só em PDF, fora da v1.

E a **sonda do avaliador, edição Gyoda** (`sonda-gyoda.json`):
20 perguntas no formato do benchmark (categoria `procedimento`),
com as armadilhas do desenho — prazo 14 dias × 1 mês, taxa
inventada, "dá pra fazer online?" — cada uma com gabarito
apontando para o fato/fonte. **O exame não foi rodado nesta
construção**; a sonda está pronta para a próxima rodada do
avaliador.

## Integração

- `dados/empacotador.py`: `de_procedimentos` lê
  `procedimentos/fatos.json` — fato provado entra como categoria
  `procedimento`; NÃO DIZ local entra como categoria `nao_diz`
  (a semântica de sempre do dataset). Fato sem citação é excluído
  e contado. Os fatos de Gyoda entram na **próxima geração** do
  dataset (o workflow de dados roda sobre a árvore atual).
- `dados/validade.py`: janela de 365d + o marco fiscal de 1º de
  abril para a categoria.
- Painel e genealogia absorvem por serem genéricos (conferido:
  categorias são lidas dos arquivos, sem lista fechada nova).

## Limites declarados

- v1 lê **HTML em texto**; PDF/calendário = estacionado.
- O teste cobre **um** distrito de coleta (行田地区） como amostra;
  os outros 14 distritos de Gyoda seguem o mesmo molde.
- As fontes nacionais estão **registradas** (`fontes.json`); a
  onda nacional de coleta é o próximo passo do piloto, depois da
  medição de erro da sonda pelo avaliador.
