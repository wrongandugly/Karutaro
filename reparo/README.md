# Robo de reparo padrao

Receita aprendida do conserto de 2026-12-14 (diretorio 797->386).
Vigia a cada 30 min na frota gratuita: compara paginas/diretorios
com o ultimo estado bom (`estado.json`). Regressao conhecida
(encolheu, marcador perdido, teto vazado, vazio, ausente) restaura
a ultima versao boa do historico e registra em `relatorio.md`.
Defeito novo ou sem restauracao segura: nao chuta, abre issue
`[reparo]` e chama humano. Nunca inventa conteudo.
