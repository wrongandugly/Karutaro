/* Vigia do reconhecimento pela arte (Collect It, 2026-12-17).
   BRIEF proprio no aparelho contra banco de descritores derivados do
   conjunto M4 (banco-arte-m4.json, sem imagem de carta). Cena sintetica
   deterministica; a foto real do Fabricio fica fora do repo (privacidade)
   — prova dela registrada no bloco ARTE da sala: 5/5 com margem.
   Regra: margem forte identifica, sem margem e sugestao ou NAO DIZ,
   OCR e a reserva. Uso: node casa/teste_collect_arte.mjs */
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const raiz = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const html = fs.readFileSync(path.join(raiz, 'casa/cards/index.html'), 'utf8');
let falhas = 0;
const confere = (cond, msg) => {
  console.log((cond ? 'ok  ' : 'FALHA'), msg);
  if (!cond) falhas++;
};

const core = html.slice(html.indexOf('/*ARTE-INICIO*/'),
                        html.indexOf('/*ARTE-FIM*/'));
confere(core.includes('descritoresArte') && core.includes('casamentoArte'),
  'nucleo ARTE presente na sala');
const { descritoresArte, casamentoArte, ARTE_W, ARTE_H } =
  eval(core + ';({descritoresArte,casamentoArte,ARTE_W,ARTE_H})');

/* cena sintetica: textura por semente (grade de ruido + circulos),
   consulta deslocada 2px, mais clara e com ruido — como foto real */
function cena(seed, dx = 0, dy = 0, ganho = 1, ruido = 0) {
  let a = seed >>> 0;
  const rnd = () => { a = (a * 1664525 + 1013904223) >>> 0; return a / 4294967296; };
  const gw = 40, gh = 56, grade = Array.from({ length: gw * gh }, () => rnd() * 255);
  const circulos = Array.from({ length: 26 }, () =>
    [rnd() * ARTE_W, rnd() * ARTE_H, 8 + rnd() * 30, rnd() * 255]);
  let b = (seed ^ 0x9e3779b9) >>> 0;
  const rnd2 = () => { b = (b * 1664525 + 1013904223) >>> 0; return b / 4294967296; };
  const g = new Int32Array(ARTE_W * ARTE_H);
  for (let y = 0; y < ARTE_H; y++) for (let x = 0; x < ARTE_W; x++) {
    const sx = Math.min(ARTE_W - 1, Math.max(0, x + dx));
    const sy = Math.min(ARTE_H - 1, Math.max(0, y + dy));
    const fx = sx / ARTE_W * (gw - 1), fy = sy / ARTE_H * (gh - 1);
    const x0 = fx | 0, y0 = fy | 0, tx = fx - x0, ty = fy - y0;
    let v = grade[y0 * gw + x0] * (1 - tx) * (1 - ty)
          + grade[y0 * gw + x0 + 1] * tx * (1 - ty)
          + grade[(y0 + 1) * gw + x0] * (1 - tx) * ty
          + grade[(y0 + 1) * gw + x0 + 1] * tx * ty;
    for (const [cx, cy, r, cv] of circulos)
      if ((sx - cx) ** 2 + (sy - cy) ** 2 < r * r) v = cv;
    g[y * ARTE_W + x] = Math.max(0, Math.min(255,
      (v * ganho + (rnd2() - .5) * 2 * ruido) | 0));
  }
  return g;
}
const comoCarta = (seed, n) => {
  const d = descritoresArte(cena(seed));
  return { n, palavras: d.palavras, ndesc: d.n };
};
const banco = [comoCarta(11, 1), comoCarta(22, 2), comoCarta(33, 3), comoCarta(44, 4)];
confere(banco.every(c => c.ndesc >= 60),
  `descritores sinteticos suficientes (${banco.map(c => c.ndesc).join('/')})`);

for (const [seed, n] of [[11, 1], [22, 2], [33, 3], [44, 4]]) {
  const q = descritoresArte(cena(seed, 2, -2, 0.9, 6));
  const r = casamentoArte(q, banco);
  confere(r.topo.carta.n === n && r.veredito === 'forte',
    `consulta degradada ${n} -> topo ${r.topo.carta.n} margem ${r.topo.bons}/${r.segundo.bons} forte`);
}
/* sem margem: ruido puro e carta em branco nao afirmam nada */
let a = 12345;
const ruidoPuro = new Int32Array(ARTE_W * ARTE_H).map(() => {
  a = (a * 1664525 + 1013904223) >>> 0; return a % 256;
});
const rRuido = casamentoArte(descritoresArte(ruidoPuro), banco);
confere(rRuido.veredito === 'nao-diz',
  `ruido puro -> NAO DIZ (topo ${rRuido.topo.bons}/${rRuido.segundo.bons})`);
const branco = new Int32Array(ARTE_W * ARTE_H).fill(255);
const rBranco = casamentoArte(descritoresArte(branco), banco);
confere(rBranco.veredito === 'nao-diz' && rBranco.topo.bons === 0,
  'carta em branco -> NAO DIZ, zero bons');

/* banco real M4: forma, cobertura e nada de imagem */
const bancoReal = JSON.parse(fs.readFileSync(
  path.join(raiz, 'casa/cards/banco-arte-m4.json'), 'utf8'));
confere(bancoReal.conjunto === 'M4' && bancoReal.cartas.length === 120
  && bancoReal.totalOficial === 83, 'banco M4: 120 cartas, oficial 83');
confere(bancoReal.cartas.every((c, i) => c.n === i + 1 && c.jp
  && Buffer.from(c.desc, 'base64').length % 32 === 0
  && Buffer.from(c.desc, 'base64').length >= 32 * 60),
  'banco M4: numeros 1-120, nome JP e descritores em todas');
const por = n => bancoReal.cartas[n - 1];
confere(por(48).jp === 'ズバット' && por(48).rar === 'C'
  && por(67).jp === 'ケンタロス' && por(67).rar === 'U'
  && por(120).rar === 'MUR',
  'banco M4: Zubat 048 C, Tauros 067 U, topo 120 MUR (TCGdex)');
const bruto = fs.readFileSync(path.join(raiz, 'casa/cards/banco-arte-m4.json'), 'utf8');
confere(!bruto.includes('data:image') && bancoReal.fonteMeta.includes('TCGdex'),
  'banco sem imagem; metadados TCGdex declarados');

/* fiacao da sala: arte primeiro, OCR reserva, so M4 declarado */
const pack = html.slice(html.indexOf('async function identificarUmaPack'));
confere(pack.indexOf('reconhecerArte') < pack.indexOf('identificarCartaPack')
  && pack.includes('veredito==="forte"') && pack.includes('veredito==="sugestao"'),
  'pack: arte primeiro, forte identifica, fraca vira sugestao, OCR reserva');
confere(html.includes('Por enquanto só o conjunto Ninja Spinner (M4, 120 cartas)')
  && html.includes('ARTE_BANCO_URL="banco-arte-m4.json"'),
  'sala declara so M4 por enquanto; banco sob demanda');
for (const lang of ['en', 'ja']) {
  const h = fs.readFileSync(path.join(raiz, `casa/${lang}/cards/index.html`), 'utf8');
  confere(h.includes('"../../cards/banco-arte-m4.json"')
    && h.includes(lang === 'ja' ? 'ニンジャスピナー（M4）' : 'Ninja Spinner (M4'),
    `cards/${lang}: banco no caminho certo e M4 declarado`);
}
process.exit(falhas ? 1 : 0);
