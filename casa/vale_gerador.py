#!/usr/bin/env python3
"""QUANTO VALE? novo (14/12/2026): digitar com sugestão (catálogo Wikidata CC0),
ano/km, estimativa instantânea por curva sobre base real (MOTA lida + comparáveis
caçados pelo Karutaro em Yahoo Leilões/Jimoty), faixa honesta, fonte/data, NÃO DIZ.
Gera PT/EN/JP nativos. Uso: python3 casa/vale_gerador.py
"""
import os
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = {
"pt": dict(lang="pt-BR", titulo="QUANTO VALE? — estimativa do seu carro · AGAINDEX",
 h1="Quanto vale o seu carro?", intro="Comece a digitar a marca ou o modelo e toque na sugestão. Depois ano e km: a estimativa sai na hora, calculada no seu aparelho sobre comparáveis reais que o robô caçou.",
 busca="Marca e modelo", ph="Ex.: CX, Prius, N-BOX…", ano="Ano", km="Km rodados",
 est="ESTIMATIVA", faixa="faixa honesta", base="base", comps="comparáveis caçados",
 mota="avaliações reais registradas (MOTA)", lido="lido em",
 naodiz="NÃO DIZ", naodiztxt="Ainda não há base suficiente deste modelo pra estimar sem chutar. O robô caça modelos novos toda semana; volte depois ou peça no quadro do Karutaro.",
 metodo="Como a conta funciona: cada comparável real é ajustado pela idade e pelo km até o seu carro; a estimativa é a mediana desses ajustes, e a faixa mostra a dispersão. Leilão e classificado tendem a ficar abaixo do preço de loja, e a página declara isso. Estimativa de referência, não oferta de compra nem avaliação oficial.",
 tabela="COMPARÁVEIS REAIS", th=["Ano","Km","Preço","Fonte","Lido em"], semkm="não diz",
 comBase="com base — estima hoje", semBase="ainda sem base", populares="Modelos com base hoje (toque):", cobertura="{n} de {total} modelos do catálogo estimam hoje; o resto diz NÃO DIZ.",
 pedir="Pedir caça no Karutaro", casa="← casa", resumo="Resumo citável: QUANTO VALE? estima o valor de um carro usado no Japão a partir de comparáveis reais caçados em leilão e classificados, com fonte e data; sem base suficiente, diz NÃO DIZ em vez de chutar. Método Againdex: fato com fonte e data, nunca palpite."),
"en": dict(lang="en", titulo="WHAT'S IT WORTH? — your car's estimate · AGAINDEX",
 h1="What's your car worth?", intro="Start typing the make or model and tap a suggestion. Then year and mileage: the estimate appears instantly, calculated on your device from real comparables the robot hunted down.",
 busca="Make and model", ph="E.g. CX, Prius, N-BOX…", ano="Year", km="Mileage (km)",
 est="ESTIMATE", faixa="honest range", base="base", comps="hunted comparables",
 mota="recorded real purchases (MOTA)", lido="read on",
 naodiz="NOT STATED", naodiztxt="There isn't enough base data for this model yet to estimate without guessing. The robot hunts new models every week; check back later or ask on the Karutaro board.",
 metodo="How the math works: each real comparable is adjusted for age and mileage to match your car; the estimate is the median of those adjustments, and the range shows the spread. Auction and classified prices tend to sit below shop prices, and this page says so. A reference estimate, not a buy offer or an official valuation.",
 tabela="REAL COMPARABLES", th=["Year","Km","Price","Source","Read on"], semkm="not stated",
 comBase="has data — estimates today", semBase="no data yet", populares="Models with data today (tap):", cobertura="{n} of {total} catalogue models estimate today; the rest say NOT STATED.",
 pedir="Request a hunt on Karutaro", casa="← home", resumo="Citable summary: WHAT'S IT WORTH? estimates a used car's value in Japan from real comparables hunted at auction and classifieds, with source and date; without enough base data it says NOT STATED instead of guessing. Againdex method: fact with source and date, never a hunch."),
"ja": dict(lang="ja", titulo="いくらの価値？ — あなたの車の見積もり · AGAINDEX",
 h1="あなたの車、いくらの価値？", intro="メーカーや車種を入力し始めると候補が出ます。タップして年式と走行距離を選べば、ロボットが集めた実際の比較対象から、その場で見積もりが出ます。計算はあなたの端末の中だけです。",
 busca="メーカーと車種", ph="例：CX、プリウス、N-BOX…", ano="年式", km="走行距離 (km)",
 est="見積もり", faixa="正直なレンジ", base="根拠", comps="集めた比較対象",
 mota="記録された実買取（MOTA）", lido="確認日",
 naodiz="記載なし", naodiztxt="この車種は、推測なしで見積もるにはまだデータが足りません。ロボットは毎週新しい車種を集めています。後でもう一度見るか、Karutaroの掲示板でリクエストしてください。",
 metodo="計算の仕組み：実際の比較対象を、年式と走行距離の差であなたの車に合わせて調整し、その中央値が見積もり、レンジはばらつきです。オークションと個人売買は店頭価格より低めになる傾向があり、このページはそれを明記します。参考見積もりであり、買取の申し出でも公式査定でもありません。",
 tabela="実際の比較対象", th=["年式","走行距離","価格","出典","確認日"], semkm="記載なし",
 comBase="データあり — 今日見積もれます", semBase="まだデータなし", populares="今日データのある車種（タップ）：", cobertura="カタログ{total}車種中{n}車種が今日見積もれます。残りは「記載なし」です。",
 pedir="Karutaroでリクエスト", casa="← 家", resumo="引用できる要約：「いくらの価値？」は、オークションと個人売買で集めた実際の比較対象から、日本の中古車の価値を出典と日付つきで見積もります。根拠が足りなければ、推測せず「記載なし」と言います。Againdexの方法：出典と日付のある事実だけ、当てずっぽうなし。"),
}
CSS = """*{box-sizing:border-box}body{margin:0;font-family:system-ui,sans-serif;background:#fbfbfa;color:#111}
main{max-width:760px;margin:0 auto;padding:20px 16px 60px}h1{font-size:2rem;margin:.4em 0}
label{display:block;font-weight:700;margin:18px 0 6px}input,select{width:100%;padding:14px;font-size:1.1rem;border:2px solid #111;border-radius:12px;background:#fff}
.linha{display:grid;grid-template-columns:1fr 1fr;gap:12px}#sug{list-style:none;margin:6px 0;padding:0}
#sug li{padding:12px 14px;border:1.5px solid #111;border-radius:10px;margin:6px 0;background:#fff;cursor:pointer;font-size:1.05rem}
#sug li b{color:#b8860b}.cartao{border:2.5px solid #111;border-radius:16px;padding:20px;margin-top:24px;background:#fff;box-shadow:6px 6px 0 #111}
.selo{font-size:.8rem;letter-spacing:.15em;font-weight:800}.valor{font-size:2.6rem;font-weight:900;margin:6px 0}
table{width:100%;border-collapse:collapse;margin-top:10px}td,th{padding:8px 6px;border-bottom:1px solid #ddd;text-align:left}
.chip{padding:10px 14px;border:1.5px solid #111;border-radius:999px;background:#fff;cursor:pointer;font-size:1rem;margin:0 6px 8px 0}
.miudo{color:#555;font-size:.92rem;line-height:1.5}a{color:#111}"""
JS = r"""
var CAT=[],DADOS={modelos:{}},sel=null;
var $=function(id){return document.getElementById(id)};
function yen(v){return '¥'+Math.round(v/1000)*1000 .toLocaleString('en-US').replace(/,/g,'.')}
function mediana(a){a=a.slice().sort(function(x,y){return x-y});return a.length?a[Math.floor(a.length/2)]:null}
function quartil(a,q){a=a.slice().sort(function(x,y){return x-y});return a[Math.min(a.length-1,Math.floor(q*a.length))]}
/* Nome do catalogo x nome da base: caixa e geracao nao podem esconder base. */
function chave(nome){return nome.replace(/\s*\(.*\)$/,'').toLowerCase()}
function entradaDe(nome){
  var k=chave(nome);
  for(var n in DADOS.modelos){if(chave(n)===k)return {nome:n,e:DADOS.modelos[n]}}
  return null;
}
function temBase(nome){
  var r=entradaDe(nome);if(!r)return false;
  return (r.e.comparaveis&&r.e.comparaveis.length>=5)||!!r.e.mota;
}
function modelosComBase(){
  return Object.keys(DADOS.modelos).filter(function(n){return temBase(n)});
}
fetch(BASE+'vale-catalogo.json').then(function(r){return r.json()}).then(function(d){CAT=d.itens;populares()});
fetch(BASE+'vale-dados.json').then(function(r){return r.json()}).then(function(d){DADOS=d;populares();calcula()});
/* Sala nunca vazia: chips dos modelos que estimam hoje + cobertura declarada. */
function populares(){
  var box=$('populares');if(!box||!CAT.length)return;
  var comBase=modelosComBase();
  if(!comBase.length){box.innerHTML='';return}
  box.innerHTML='<p class=miudo><b>'+TXT.populares+'</b></p>'+
    comBase.map(function(n){
      return '<button type=button class=chip data-modelo="'+n+'">'+n+'</button>'}).join(' ')+
    '<p class=miudo>'+TXT.cobertura.replace('{n}',comBase.length)
      .replace('{total}',CAT.length.toLocaleString('en-US'))+'</p>';
  Array.prototype.forEach.call(box.querySelectorAll('.chip'),function(b){
    b.onclick=function(){sel=b.getAttribute('data-modelo');
      $('busca').value=sel;$('sug').innerHTML='';calcula()};
  });
}
$('busca').addEventListener('input',function(){
  sel=null;var q=this.value.trim().toLowerCase(),ul=$('sug');ul.innerHTML='';
  if(q.length<2){calcula();return}
  var achados=CAT.filter(function(i){return (i[0]+' '+i[1]+' '+i[2]).toLowerCase().indexOf(q)>=0})
    .sort(function(a,b){return (temBase(b[0]+' '+b[1])?1:0)-(temBase(a[0]+' '+a[1])?1:0)})
    .slice(0,8);
  achados.forEach(function(i){var li=document.createElement('li');
    var base=temBase(i[0]+' '+i[1]);
    li.innerHTML='<b>'+i[0]+'</b> '+i[1]+(i[2]?' <span class=miudo>'+i[2]+'</span>':'')+
      ' <span class=miudo>'+(base?'● '+TXT.comBase:'○ '+TXT.semBase)+'</span>';
    li.onclick=function(){sel=i[0]+' '+i[1];$('busca').value=sel;ul.innerHTML='';calcula()};
    ul.appendChild(li)});
  calcula();
});
['ano','km'].forEach(function(id){$(id).addEventListener('input',calcula)});
function estima(modelo,ano,km){
  var r=entradaDe(modelo);if(!r)return null;var e=r.e;
  var centros=[];
  if(e.mota&&e.mota.anos[ano]){
    var a=e.mota.anos[ano],centroAno=Math.sqrt(a[0]*a[1]);
    var faixas=Object.keys(e.mota.km).map(function(k){return [ +k,Math.sqrt(e.mota.km[k][0]*e.mota.km[k][1])]});
    var med=mediana(faixas.map(function(f){return f[1]}));
    var perto=faixas.reduce(function(p,f){return Math.abs(f[0]-km)<Math.abs(p[0]-km)?f:p});
    centros.push(centroAno*(perto[1]/med));
  }
  var comps=e.comparaveis||[];
  if(comps.length>=5){
    var ajustados=comps.map(function(c){
      return c.preco*Math.exp(-0.09*(ano-c.ano))*Math.exp(-0.000004*(km-(c.km==null?km:c.km)))});
    centros.push(mediana(ajustados));
    var q1=quartil(ajustados,.25),q3=quartil(ajustados,.75);
    var centro=Math.exp(centros.reduce(function(s,c){return s+Math.log(c)},0)/centros.length);
    var medA=mediana(ajustados);
    var min=centro*Math.max(.55,Math.min(.9,q1/medA));
    var max=centro*Math.min(1.8,Math.max(1.12,q3/medA));
    return {centro:centro,min:min,max:max,e:e};
  }
  if(centros.length)return {centro:centros[0],min:centros[0]*.72,max:centros[0]*1.35,e:e};
  return {naodiz:true,e:e};
}
function calcula(){
  var ano=+$('ano').value,km=+$('km').value||0,box=$('resultado');
  if(!sel){box.innerHTML='';return}
  var r=estima(sel,ano,km);
  if(!r||r.naodiz){
    box.innerHTML='<div class=cartao><div class=selo>'+TXT.naodiz+'</div><p>'+TXT.naodiztxt+'</p>'+
    '<p><a href="'+KARUTARO+'">'+TXT.pedir+' →</a></p></div>'+tabela(r?r.e:null);return;
  }
  var e=r.e,base=[];
  if(e.comparaveis&&e.comparaveis.length)base.push(e.comparaveis.length+' '+TXT.comps);
  if(e.mota)base.push(e.mota.total.toLocaleString('en-US')+' '+TXT.mota+' · '+TXT.lido+' '+e.mota.lido_em);
  box.innerHTML='<div class=cartao><div class=selo>'+TXT.est+' · '+sel+' '+ano+' · '+km.toLocaleString('en-US')+' km</div>'+
   '<div class=valor>'+yen(r.centro)+'</div><div>'+TXT.faixa+': <b>'+yen(r.min)+' – '+yen(r.max)+'</b></div>'+
   '<p class=miudo>'+TXT.base+': '+base.join(' · ')+'</p></div>'+tabela(e);
}
function tabela(e){
  if(!e||!e.comparaveis||!e.comparaveis.length)return '';
  var linhas=e.comparaveis.slice(-12).reverse().map(function(c){
    return '<tr><td>'+c.ano+'</td><td>'+(c.km==null?TXT.semkm:c.km.toLocaleString('en-US'))+'</td><td>'+yen(c.preco)+
    '</td><td><a href="'+c.url+'" rel=noopener>'+c.fonte+'</a></td><td>'+c.lido_em+'</td></tr>'}).join('');
  return '<h3>'+TXT.tabela+'</h3><table><tr>'+TXT.th.map(function(h){return '<th>'+h+'</th>'}).join('')+'</tr>'+linhas+'</table>';
}
"""
def pagina(lang):
    t=T[lang]; base="" if lang=="pt" else "../"
    karutaro="../" if lang=="pt" else "../../"
    langsel={'pt': '<span class="langsel"><a class="on" aria-current="true" href="./vale-laudo2.html">PT</a><a href="en/vale-laudo2.html">EN</a><a href="ja/vale-laudo2.html">日本語</a></span>', 'en': '<span class="langsel"><a href="../vale-laudo2.html">PT</a><a class="on" aria-current="true" href="./vale-laudo2.html">EN</a><a href="../ja/vale-laudo2.html">日本語</a></span>', 'ja': '<span class="langsel"><a href="../vale-laudo2.html">PT</a><a href="../en/vale-laudo2.html">EN</a><a class="on" aria-current="true" href="./vale-laudo2.html">日本語</a></span>'}[lang]
    anos="".join(f'<option{" selected" if a==2018 else ""}>{a}</option>' for a in range(2026,2004,-1))
    import json
    txt=json.dumps({k:t[k] for k in ("est","faixa","base","comps","mota","lido","naodiz","naodiztxt","tabela","th","semkm","pedir","comBase","semBase","populares","cobertura")},ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="{t['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t['titulo']}</title>
<meta name="agx-build" content="2026-12-15-dinheiro-vale">
<style>{CSS}</style>
</head>
<body>
<div style="max-width:760px;margin:0 auto;padding:0 16px"><nav class="agxnav agxnav-v3"><a class="agxlogo" href="{karutaro}casa/{'' if lang=='pt' else lang+'/'}">AGAINDEX <small>{t['casa']}</small></a>{langsel}<span class="agxnav-dir"><a class="agxemp-destaque" href="{karutaro}empresa/">Empresas ↗</a></span></nav></div>
<main>
<p hidden><a href="{karutaro}casa/{'' if lang=='pt' else lang+'/'}">{t['casa']}</a> · <b>AGAINDEX</b></p>
<h1>{t['h1']}</h1>
<p class="miudo">{t['intro']}</p>
<label for="busca">{t['busca']}</label>
<input id="busca" type="text" placeholder="{t['ph']}" autocomplete="off">
<ul id="sug"></ul>
<div id="populares"></div>
<div class="linha">
<div><label for="ano">{t['ano']}</label><select id="ano">{anos}</select></div>
<div><label for="km">{t['km']}</label><input id="km" type="number" value="80000" min="0" step="5000"></div>
</div>
<div id="resultado"></div>
<p class="miudo">{t['metodo']}</p>
<footer class="miudo"><p>{t['resumo']}</p></footer>
</main>
<script>var BASE="{base}",KARUTARO="{karutaro}",TXT={txt};{JS}</script>
</body>
</html>
"""
if __name__=="__main__":
    for lang,path in [("pt","casa/vale-laudo2.html"),("en","casa/en/vale-laudo2.html"),("ja","casa/ja/vale-laudo2.html")]:
        open(os.path.join(RAIZ,path),"w",encoding="utf-8").write(pagina(lang))
        print("gerado",path)
