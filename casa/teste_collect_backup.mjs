// Backup ida-e-volta + link de visita, usando o núcleo real da página PT.
import fs from "node:fs";
const html = fs.readFileSync(new URL("./cards/index.html", import.meta.url), "utf8");
const core = html.match(/\/\*BACKUP-CORE-INICIO\*\/([\s\S]*?)\/\*BACKUP-CORE-FIM\*\//)[1];
const { montarBackup, lerBackup, montarVisita, codificarVisita, decodificarVisita } =
  new Function(core + ";return {montarBackup,lerBackup,montarVisita,codificarVisita,decodificarVisita}")();
let falhas = 0;
const ok = (c, m) => { console.log((c ? "ok  " : "FALHA"), m); if (!c) falhas++; };

const cartas = [
  { id: "a1", nome: "カメックス", jogo: "Pokémon", rar: "AR", cod: "081/078", cond: "A (美品)", qtd: 1, estimado: 1380, refFonte: "Card Rush", refData: "2026-12-11", foto: "data:image/jpeg;base64,/9j/abc" },
  { id: "b2", nome: "Sem foto", jogo: "Pokémon", rar: "", cod: "", cond: "Não sei", qtd: 2, estimado: 0, foto: null },
];
// exportar -> apagar (coleção local zerada) -> restaurar
const arquivo = JSON.stringify(montarBackup(cartas, "2026-12-17T12:00:00Z"));
let colecaoLocal = [];
colecaoLocal = lerBackup(JSON.parse(arquivo));
ok(colecaoLocal.length === 2, "backup ida-e-volta: contagem igual (2)");
ok(colecaoLocal[0].foto.startsWith("data:image/jpeg"), "backup carrega a foto");
ok(colecaoLocal[0].estimado === 1380 && colecaoLocal[0].refData === "2026-12-11", "backup carrega valor, fonte e data");
try { lerBackup({ tipo: "outra-coisa", cartas: [] }); ok(false, "arquivo estranho recusado"); }
catch (e) { ok(true, "arquivo estranho recusado"); }

// visita: só foto na vitrine, valor opcional, abre sem coleção local
const v = montarVisita(cartas, { nome: "Coleção do Fabricio", mostrarValor: true });
ok(v.cartas.length === 1, "visita: carta sem foto fora da vitrine");
ok(v.total === 1380, "visita: total soma só estimado conferido");
const link = codificarVisita(v);
const aberta = decodificarVisita(link);
ok(aberta.nome === "Coleção do Fabricio" && aberta.cartas[0].nome === "カメックス",
   "visita: link abre vitrine com nome e carta (UTF-8 intacto)");
ok(montarVisita(cartas, { mostrarValor: false }).mostrarValor === false,
   "visita: dono pode esconder o valor total");
try { decodificarVisita("lixo%%%"); ok(false, "link inválido recusado"); }
catch (e) { ok(true, "link inválido recusado"); }

console.log("FALHAS:", falhas || "nenhuma");
process.exit(falhas ? 1 : 0);
