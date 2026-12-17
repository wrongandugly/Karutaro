/* Vigia do detector de pack (Collect It).
   Nasceu do defeito real de 2026-12-17: foto com 5 cartas soltou 8 caixas
   (vazia, cortando, sobreposta). Regra: caixa vazia morre (conteudo interno),
   terco vazio morre, sobreposicao dura, largura da familia, teto de 5.
   Cena sintetica deterministica; a foto real fica fora do repo (privacidade).
   Uso: node casa/teste_collect_pack.mjs */
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const raiz = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const html = fs.readFileSync(path.join(raiz, 'casa/cards/index.html'), 'utf8');
const fn = html.slice(html.indexOf('function detectarVarias'),
                      html.indexOf('/* identificacao leve'));
if (!fn.includes('inner')) { console.error('detector sem filtro de conteudo'); process.exit(1); }

function fakeCanvas() {
  return { width: 0, height: 0, getContext: () => ({
    drawImage(src) { this._src = src; },
    getImageData(x, y, W, H) {
      const s = this._src, out = new Uint8ClampedArray(W * H * 4);
      for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
        const fx = i * s.width / W, fy = j * s.height / H;
        const x0 = Math.min(s.width - 2, fx | 0), y0 = Math.min(s.height - 2, fy | 0);
        const tx = fx - x0, ty = fy - y0, oo = (j * W + i) * 4;
        for (let c = 0; c < 3; c++) {
          const p00 = s.rgba[(y0 * s.width + x0) * 4 + c], p10 = s.rgba[(y0 * s.width + x0 + 1) * 4 + c];
          const p01 = s.rgba[((y0 + 1) * s.width + x0) * 4 + c], p11 = s.rgba[((y0 + 1) * s.width + x0 + 1) * 4 + c];
          out[oo + c] = (p00 * (1 - tx) + p10 * tx) * (1 - ty) + (p01 * (1 - tx) + p11 * tx) * ty;
        }
        out[oo + 3] = 255;
      }
      return { data: out };
    } }) };
}
globalThis.document = { createElement: () => fakeCanvas() };
const detectarVarias = eval(fn + '; detectarVarias');

/* mesa clara + 5 cartas com arte/texto internos (textura deterministica) */
function cena(cartas) {
  const W = 1000, H = 760, rgba = new Uint8ClampedArray(W * H * 4);
  for (let i = 0; i < W * H; i++) { rgba[i*4] = 238; rgba[i*4+1] = 236; rgba[i*4+2] = 230; rgba[i*4+3] = 255; }
  const cores = [[190,60,90],[40,120,200],[240,170,30],[70,170,90],[130,70,190]];
  cartas.forEach(([cx, cy], k) => {
    const w = 190, h = 265, [r, g, b] = cores[k % cores.length];
    for (let y = cy; y < cy + h; y++) for (let x = cx; x < cx + w; x++) {
      const o = (y * W + x) * 4, ly = y - cy;
      let R = r, G = g, B = b;
      const lx = x - cx;
      if (lx < 7 || lx >= w - 7 || ly < 7 || ly >= h - 7) { R = 250; G = 214; B = 60; } // moldura
      else if (ly > h * .55) { R = 245; G = 242; B = 235;               // caixa de texto
        if (ly % 18 < 3 && lx > 16 && lx < w - 16) { R = 90; G = 90; B = 90; } }
      else { const n = ((x * 31 + y * 17) % 23) / 23;                    // arte com textura
        R = r * (.55 + .45 * n); G = g * (.55 + .45 * n); B = b * (.55 + .45 * n);
        if (ly < 30 && lx % 17 < 9) { R = 30; G = 30; B = 30; } }        // nome/HP
      rgba[o] = R; rgba[o+1] = G; rgba[o+2] = B;
    }
  });
  return { width: W, height: H, rgba };
}

let falhas = 0;
const confere = (ok, msg) => { console.log((ok ? 'ok  ' : 'FALHA ') + msg); if (!ok) falhas++; };

const cinco = detectarVarias(cena([[60,60],[330,60],[600,60],[195,400],[465,400]]), 5);
confere(cinco.length === 5, `5 cartas na mesa -> 5 caixas (veio ${cinco.length})`);
for (let i = 0; i < cinco.length; i++) for (let j = i + 1; j < cinco.length; j++) {
  const A = cinco[i].pontos, B = cinco[j].pontos;
  const ix = Math.max(0, Math.min(A[1].x, B[1].x) - Math.max(A[0].x, B[0].x));
  const iy = Math.max(0, Math.min(A[2].y, B[2].y) - Math.max(A[0].y, B[0].y));
  const menor = Math.min((A[1].x-A[0].x)*(A[2].y-A[0].y), (B[1].x-B[0].x)*(B[2].y-B[0].y));
  confere(ix * iy / menor <= .15, `caixas ${i+1}/${j+1} sem sobreposicao dura`);
}
const vazia = detectarVarias(cena([]), 5);
confere(vazia.length === 0, `mesa vazia -> 0 caixas, nunca inventa (veio ${vazia.length})`);
const uma = detectarVarias(cena([[400, 240]]), 5);
confere(uma.length === 1, `1 carta -> 1 caixa (veio ${uma.length})`);

/* Guia + toque (2026-12-17, foto torta do Fabricio: 5 cartas, 4 caixas erradas).
   Guia recorta por posicao; toque nasce onde ele toca. Foto real fora do repo. */
const fnGT = html.slice(html.indexOf('function guiaPontos'), html.indexOf('function detectarVarias'));
const { guiaPontos, toquePontos } = eval(fnGT + '; ({guiaPontos, toquePontos})');
const guia = guiaPontos();
confere(guia.length === 5, `guia tem 5 lugares (veio ${guia.length})`);
confere(guia.every(q => q.every(pt => pt.x >= 0 && pt.x <= 1 && pt.y >= 0 && pt.y <= 1)),
  'guia inteira dentro da foto');
/* centros aproximados das 5 cartas da foto torta dele */
const toques = [[.30,.55],[.68,.58],[.26,.75],[.54,.79],[.82,.79]];
const caixas = toques.map(([x,y]) => toquePontos(x, y, .75));
confere(caixas.length === 5, '5 toques -> 5 recortes, sem caixa inventada');
caixas.forEach((q,i) => {
  const [cx,cy] = toques[i];
  confere(q[0].x <= cx && cx <= q[2].x && q[0].y <= cy && cy <= q[2].y,
    `recorte ${i+1} contem o toque`);
  const prop = (q[2].x-q[0].x) / ((q[2].y-q[0].y) / .75);
  confere(Math.abs(prop - .716) < .02, `recorte ${i+1} com proporcao de carta (${prop.toFixed(3)})`);
});
confere(html.includes('btnPackGuia') && html.includes('btnPackToque'),
  'sala oferece guia e toque');
confere(!html.includes('const dets=detectarVarias(cv,5)'),
  'foto nova nao cai mais no detector automatico');

process.exit(falhas ? 1 : 0);
