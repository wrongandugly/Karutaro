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

/* Laco que encaixa (2026-12-17, ideia do Fabricio; guia/toque horríveis
   na foto torta dele). Cena com cartas tortas: laco em volta de cada
   uma -> recorte encaixado; laco so mesa -> null (NAO DIZ). */
const fnLaco = html.slice(html.indexOf('function encaixarLaco'),
                          html.indexOf('function detectarVarias'));
const encaixarLaco = eval(fnLaco + '; encaixarLaco');
function cenaTorta() {
  const W = 1000, H = 760, rgba = new Uint8ClampedArray(W * H * 4);
  for (let i = 0; i < W * H; i++) { rgba[i*4]=238; rgba[i*4+1]=236; rgba[i*4+2]=230; rgba[i*4+3]=255; }
  const cores = [[190,60,90],[40,120,200],[240,170,30],[70,170,90],[130,70,190]];
  const cartas = [[200,190,-.16],[500,180,.12],[800,195,-.08],[330,520,.18],[660,530,-.13]];
  for (const [cx,cy,ang] of cartas) {
    const k = cartas.indexOf(cartas.find(c=>c[0]===cx&&c[1]===cy));
    const [r,g,b] = cores[k % cores.length], w=180, h=252;
    const cos=Math.cos(ang), sin=Math.sin(ang);
    for (let y=0;y<H;y++) for (let x=0;x<W;x++) {
      const dx=x-cx, dy=y-cy, lx=dx*cos+dy*sin, ly=-dx*sin+dy*cos;
      if (Math.abs(lx)<=w/2 && Math.abs(ly)<=h/2) {
        const o=(y*W+x)*4, n=((x*31+y*17)%23)/23;
        rgba[o]=r*(.55+.45*n); rgba[o+1]=g*(.55+.45*n); rgba[o+2]=b*(.55+.45*n);
      }
    }
  }
  return { W, H, rgba, cartas };
}
const ct = cenaTorta();
const lacoEmVolta = (cx, cy, rw, rh) => {
  const pts=[]; for (let i=0;i<40;i++){const a=i/40*Math.PI*2;
    pts.push({x:(cx+Math.cos(a)*rw)/ct.W, y:(cy+Math.sin(a)*rh)/ct.H});} return pts; };
let encaixadas = 0;
for (const [cx,cy] of ct.cartas) {
  const cantos = encaixarLaco(ct.rgba, ct.W, ct.H, lacoEmVolta(cx, cy, 125, 165));
  confere(!!cantos, `laco na carta (${cx},${cy}) encaixa`);
  if (cantos) {
    encaixadas++;
    const lado=(a,b)=>Math.hypot((a.x-b.x)*ct.W,(a.y-b.y)*ct.H);
    const prop=lado(cantos[0],cantos[1])/lado(cantos[1],cantos[2]);
    confere(prop>.55&&prop<.9, `recorte com proporcao de carta (${prop.toFixed(2)})`);
    const mx=cantos.reduce((a,p)=>a+p.x,0)/4*ct.W, my=cantos.reduce((a,p)=>a+p.y,0)/4*ct.H;
    confere(Math.hypot(mx-cx,my-cy)<45, `recorte centrado na carta (desvio ${Math.hypot(mx-cx,my-cy).toFixed(0)}px)`);
  }
}
confere(encaixadas===5, `5 lacos -> 5 recortes (veio ${encaixadas})`);
const vazio = encaixarLaco(ct.rgba, ct.W, ct.H, lacoEmVolta(80, 700, 60, 45));
confere(vazio===null, 'laco so mesa -> null, NAO DIZ, nada inventado');
confere(html.includes('packLaco') && html.includes('encaixarLaco'),
  'sala oferece laco');
confere(!html.includes('btnPackGuia') && !html.includes('btnPackToque'),
  'guia e toque fora da sala');
confere(!html.includes('const dets=detectarVarias(cv,5)'),
  'foto nova nao cai mais no detector automatico');


/* Identificacao por especie (2026-12-17): OCR real da foto torta dele
   leu com ruido; casamento aproximado com 1025 especies resolve.
   4 automaticas, Zubat vira sugestao tocavel (Golbat empata). */
const espSrc = html.slice(html.indexOf('/* ESPECIES-INICIO'), html.indexOf('/* ESPECIES-FIM'));
const sugerirEspecies = eval(espSrc + '; sugerirEspecies');
const casos = [['ヤジ ロン ツ','Baltoy',0],['ボク レニ','Phantump',1],
               ['ケン タロ ス 130','Tauros',0],['ホウ オウ','Ho-Oh',0],
               ['ズバット','Zubat',0],['クレ ー','Phantump',1],
               ['ホウ','Ho-Oh',2],['ウオ','Ho-Oh',2]];
for (const [lido, esperado, dist] of casos) {
  const top = sugerirEspecies([lido])[0];
  confere(top && top.en === esperado && top.dist === dist,
    `OCR "${lido}" -> ${esperado} (veio ${top && top.en}/${top && top.dist})`);
}
const zubat = sugerirEspecies(['ズル バッ ント']);
confere(zubat.some(s => s.en === 'Zubat'), 'OCR ruidoso de Zubat oferece Zubat tocavel');
const baltoy = sugerirEspecies(['ヤセ ジロ ジンジン']);
confere(baltoy.some(s => s.en === 'Baltoy'), 'OCR ruidoso de Baltoy oferece Baltoy tocavel');
confere(sugerirEspecies(['mesa vazia']).length === 0, 'sem kana -> sem sugestao, nada inventado');
confere(html.includes('data-sug'), 'sala oferece sugestao tocavel de especie');


/* Fluxo travado (2026-12-17): um laco por carta, trava ate confirmar,
   duplicada barrada, teto 5, gesto duplicado nao cria caixa extra. */
const coreSrc = html.slice(html.indexOf('/*PACK-CORE-INICIO*/'),
                           html.indexOf('/*PACK-CORE-FIM*/'));
const core = eval(coreSrc + '; ({PACK_MAX, sobreposicaoCaixas, packPodeLacar})');
confere(core.PACK_MAX === 5, 'teto do pack declarado: 5');
const caixa = (x,y)=>[{x,y},{x:x+.2,y},{x:x+.2,y:y+.3},{x,y:y+.3}];
confere(core.sobreposicaoCaixas(caixa(.1,.1), caixa(.11,.11)) > .35,
  'recorte em cima de carta confirmada = duplicada barrada');
confere(core.sobreposicaoCaixas(caixa(.1,.1), caixa(.6,.1)) === 0,
  'carta vizinha separada nao e duplicada');
/* sequencia simulada da foto dele: 5 lacos, trava entre cada um */
let estado = {src:true, cartas:[], pendente:-1, identificando:false};
let confirmadas = 0;
for (let i=0;i<5;i++) {
  confere(core.packPodeLacar(estado), `carta ${i+1}: laco abre apos confirmar a anterior`);
  estado.cartas.push({pontos:caixa(.05+i*.18,.1)}); estado.pendente = i;
  confere(!core.packPodeLacar(estado), `carta ${i+1}: trava fecha o proximo laco`);
  /* gesto duplicado durante a trava nao cria caixa */
  if (core.packPodeLacar(estado)) estado.cartas.push({});
  confere(estado.cartas.length === i+1, `gesto duplicado na carta ${i+1} sem caixa extra`);
  estado.pendente = -1; confirmadas++;
}
confere(confirmadas === 5 && estado.cartas.length === 5, '5 lacos travados -> 5 cartas');
confere(!core.packPodeLacar(estado), 'pack completo: teto fecha o laco');
confere(html.includes('btnPackConfirmar') && html.includes('btnPackRefazer')
     && html.includes('btnPackDesfazer') && html.includes('packProg'),
  'sala oferece confirmar/refazer/desfazer e progresso');
confere(!html.includes('btnPackIdentificar'),
  'botao identificar no fim fora: identificacao e imediata por carta');

/* Moldura torta + raridade (2026-12-17, foto dele Baltoy): moldura e
   poligono nos 4 cantos, nunca caixa reta; raridade colada no numero. */
const drawSrc = html.slice(html.indexOf('function desenharPackStage'),
                           html.indexOf('function pontosExpandidos'));
confere(drawSrc.includes('createElementNS') && drawSrc.includes('"polygon"')
     && drawSrc.includes('c.pontos.map'),
  'moldura do pack e poligono nos 4 cantos da carta');
confere(!drawSrc.includes('Math.min(...xs)') && !html.includes('class="packbox"')
     && !html.includes('.packbox{'),
  'caixa reta fora: moldura acompanha a inclinacao');
confere(html.includes('id="packMolduras"') && html.includes('viewBox="0 0 100 100"'),
  'molduras no mesmo SVG do laco');
const rarSrc = html.slice(html.indexOf('const RAR_SIMBOLOS'),
                          html.indexOf('async function ocrRaridade'));
const lerRaridade = eval(rarSrc + '; lerRaridade');
const L = (texto, conf=70, palavras=[]) => ({texto, conf, palavras});
confere(lerRaridade([L('046/083 C')]).rar === 'C', 'raridade colada depois do numero: 046/083 C -> C');
confere(lerRaridade([L('AR 081/078')]).rar === 'AR', 'raridade antes do numero: AR 081/078 -> AR');
confere(lerRaridade([L('081/078AR')]).rar === 'AR', 'raridade grudada sem espaco: 081/078AR -> AR');
confere(lerRaridade([L('067/083 U'), L('067/083 U', 55)]).rar === 'U', 'voto entre passadas: U comum-incomum');
confere(lerRaridade([L('090/066 SAR')]).rar === 'SAR', 'topo colado: SAR');
confere(lerRaridade([L('mesa vazia sem carta')]).rar === '', 'sem simbolo -> NAO DIZ, nada inventado');
confere(lerRaridade([L('HP 130', 80, [{t:'C', c:20}])]).rar === '',
  'letra solta fraca nao vira raridade');
confere(html.includes('ocrRaridade(card)') && html.includes('[.02,.88,.42,.95]'),
  'passadas dedicadas no canto inferior esquerdo');


process.exit(falhas ? 1 : 0);

/* Enquadramento por laco sem ajuste manual (2026-12-17, desenho dele):
   laco enquadra sozinho pack e uma so, sem pontos vermelhos. */
confere(!html.includes('pontos vermelhos') && !html.includes('Ajustar cantos')
     && !html.includes('btnPackManual') && !html.includes('class="handle"'),
  'sem pontos vermelhos nem ajuste manual de cantos');
confere(html.includes('stageLacoLinha') && html.includes('enquadrarUma')
     && html.includes('encaixarLacoInfo'),
  'carta unica tambem enquadra por laco');
confere(html.includes('pontosExpandidos(c.pontos,1.13)')
     && html.includes('bw110'),
  'OCR le recorte expandido com variante binarizada');
