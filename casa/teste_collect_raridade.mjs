import {readFileSync} from "node:fs";
const html=readFileSync(new URL("./cards/index.html",import.meta.url),"utf8");
const m=html.match(/\/\* TRIAGEM-RARIDADE-INICIO \*\/([\s\S]*?)\/\* TRIAGEM-RARIDADE-FIM \*\//);
if(!m){console.error("triagem nao encontrada");process.exit(1)}
const {nivelRaridade,triagemValor}=new Function(m[1]+";return{nivelRaridade,triagemValor}")();
const casos=[["C","comum"],["U","comum"],["R","rara"],["RR","rara"],["AR","rara"],["SAR","topo"],["UR","topo"],["MUR","topo"],["SEC-P","topo"],["","desconhecida"],["XYZ","desconhecida"]];
let falhas=0;
for(const [r,esp] of casos){const got=nivelRaridade(r);if(got!==esp){console.error(`FALHA ${r}: ${got} != ${esp}`);falhas++}}
if(triagemValor({rar:"C"}).label!=="Sem valor relevante"){console.error("FALHA label comum");falhas++}
if(triagemValor({rar:"SAR"}).label!=="Vale conferir"){console.error("FALHA label rara");falhas++}
for(const proibido of ["Catálogo de referência","Como funciona a verificação","Ranking — mais negociados"])
  if(html.includes(proibido)){console.error("FALHA secao removida voltou:",proibido);falhas++}
console.log(falhas?"FALHAS "+falhas:"triagem raridade ok: comum declara, rara vale conferir, secoes fora");
process.exit(falhas?1:0);
