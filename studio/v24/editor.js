import {Canvas, Rect, Circle, IText, FabricImage, version} from 'fabric';
import {AD_FORMATS} from './vendor/tela/formats.ts';
import {contrastRatio} from './vendor/tela/contrast.ts';
const $=id=>document.getElementById(id);
const status=s=>$('status').textContent=s;
const formats=AD_FORMATS.filter(x=>['instagram-feed','instagram-story','facebook-feed'].includes(x.id));
const C=new Canvas('art',{width:1080,height:1080,backgroundColor:'#291b3f',preserveObjectStacking:true,selection:false});
const custom=['name','assetId'];
let history=[],cursor=-1,busy=false,seq=0;
const snapshot=()=>JSON.stringify({schema:'PrismaFabric.v1',width:C.getWidth(),height:C.getHeight(),canvas:C.toJSON(custom)});
/* Fabric 6 toJSON ignores extra properties; use toObject for metadata. */
const state=()=>({schema:'PrismaFabric.v1',width:C.getWidth(),height:C.getHeight(),canvas:C.toObject(custom)});
function record(){if(busy)return;const s=JSON.stringify(state());if(history[cursor]===s)return;history=history.slice(0,cursor+1);history.push(s);if(history.length>20)history.shift();cursor=history.length-1;renderPanel()}
function fit(){const width=C.getWidth(),height=C.getHeight(),limit=Math.min(680,Math.max(260,document.querySelector('.stage').clientWidth-45)),scale=Math.min(limit/width,600/height);C.setDimensions({width:Math.round(width*scale),height:Math.round(height*scale)},{cssOnly:true});$('dimensions').textContent=width+' × '+height+' px';C.calcOffset()}
function active(){return C.getActiveObject()}
function renderPanel(){const a=active();$('name').value=a?.name||'';$('editText').value=a?.text||'';$('editText').disabled=!(a instanceof IText);$('color').disabled=!a||a instanceof FabricImage;if(typeof a?.fill==='string'&&/^#[0-9a-f]{6}$/i.test(a.fill))$('color').value=a.fill;$('background').value=C.backgroundColor;
 const f=formats.find(x=>x.width===C.getWidth()&&x.height===C.getHeight());if(f)$('format').value=f.id;
 $('undo').disabled=busy||cursor<=0;$('redo').disabled=busy||cursor>=history.length-1;
 $('layers').replaceChildren(...C.getObjects().slice().reverse().map(o=>{let row=document.createElement('div');row.className='layer';const b=document.createElement('button');b.textContent=o.name||o.type;b.className=o===a?'selected':'';b.onclick=()=>{C.setActiveObject(o);C.requestRenderAll();renderPanel()};const eye=document.createElement('button');eye.textContent=o.visible?'◉':'○';eye.setAttribute('aria-label','Visibilidade '+(o.name||o.type));eye.onclick=()=>{o.set('visible',!o.visible);C.discardActiveObject();C.requestRenderAll();record()};row.append(b,eye);return row}));
 const ratio=a instanceof IText&&typeof a.fill==='string'?contrastRatio(a.fill,C.backgroundColor):null;
 $('quality').textContent=ratio===null?'Selecione um texto para avaliar contraste nominal (Tela).':'Contraste nominal Tela: '+ratio.toFixed(2)+':1 · '+(ratio>=4.5?'≥ 4,5':'< 4,5')+' · fundo plano; não mede sobreposição.';
}
function add(o,n){if(busy)return;if(C.getObjects().length>=100)throw Error('Limite de 100 camadas');o.set({name:n+' '+(++seq),left:80,top:80});C.add(o);C.setActiveObject(o);C.requestRenderAll();record()}
function makeText(t){add(new IText(t,{fontFamily:'Arial',fontSize:54,fill:'#f2effa'}),'Texto')}
function format(id){const f=formats.find(x=>x.id===id);if(!f)return;C.setDimensions({width:f.width,height:f.height});fit();C.requestRenderAll();record();status('Formato aplicado sem distorcer objetos; revise o enquadramento.')}
function valid(s){if(!s||s.schema!=='PrismaFabric.v1'||!formats.some(f=>f.width===s.width&&f.height===s.height)||!s.canvas||!Array.isArray(s.canvas.objects)||s.canvas.objects.length>100||!/^#[0-9a-f]{6}$/i.test(s.canvas.background||''))return false;
 if(Object.keys(s.canvas).some(k=>!['version','objects','background'].includes(k)))return false;
 const allowed=new Set(['rect','circle','i-text','image','itext','fabricimage']);return s.canvas.objects.every(o=>o&&allowed.has(String(o.type).toLowerCase())&&[o.left,o.top,o.width,o.height,o.scaleX,o.scaleY].every(x=>Number.isFinite(x)&&Math.abs(x)<=20000)&&(!o.src||/^data:image\/(png|jpeg|webp);base64,[A-Za-z0-9+/=]+$/.test(o.src))&&(!o.fill||typeof o.fill==='string')&&(!o.stroke||typeof o.stroke==='string')&&!o.clipPath&&!o.path&&!o.shadow&&(!o.filters||Array.isArray(o.filters)&&o.filters.length===0)&&!o.resizeFilter&&(!o.styles||Array.isArray(o.styles)&&o.styles.length===0||typeof o.styles==='object'&&Object.keys(o.styles).length===0));
}
async function load(s){if(!valid(s))throw Error('Projeto incompatível ou ativo externo bloqueado');busy=true;try{C.discardActiveObject();C.setDimensions({width:s.width,height:s.height});await C.loadFromJSON(s.canvas);fit();C.requestRenderAll()}finally{busy=false;renderPanel()}}
async function moveHistory(d){if(busy||cursor+d<0||cursor+d>=history.length)return;try{await load(JSON.parse(history[cursor+d]));cursor+=d;renderPanel();status(d<0?'Ação desfeita':'Ação refeita')}catch(e){status(e.message)}}
function download(blob,name){const u=URL.createObjectURL(blob),a=document.createElement('a');a.href=u;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(u),1000)}
function out(fmt){if(busy)return;C.discardActiveObject();C.renderAll();const data=C.toDataURL({format:fmt,quality:.92,multiplier:1});const a=document.createElement('a');a.href=data;a.download='peca-'+C.getWidth()+'x'+C.getHeight()+'.'+(fmt==='jpeg'?'jpg':'png');a.click();status('Peça exportada');renderPanel()}
function snap(o){if(!$('snap').checked)return;o.set({left:Math.round(o.left/10)*10,top:Math.round(o.top/10)*10});o.setCoords()}
C.on('object:moving',e=>snap(e.target));C.on('object:modified',record);C.on('text:editing:exited',record);for(const ev of ['selection:created','selection:updated','selection:cleared'])C.on(ev,renderPanel);
$('format').replaceChildren(...formats.map(f=>new Option(f.label+' · '+f.width+'×'+f.height,f.id)));$('format').onchange=e=>format(e.target.value);
$('text').onclick=()=>makeText('Seu texto aqui');$('rect').onclick=()=>add(new Rect({width:310,height:170,fill:'#b89aff',rx:18,ry:18}),'Forma');$('circle').onclick=()=>add(new Circle({radius:115,fill:'#79e8cf'}),'Círculo');
function edit(k,v){const a=active();if(!a||busy)return;a.set(k,v);a.setCoords();C.requestRenderAll();record()}
$('name').onchange=e=>edit('name',e.target.value.slice(0,160));$('color').onchange=e=>edit('fill',e.target.value);$('editText').onchange=e=>{if(active() instanceof IText)edit('text',e.target.value.slice(0,3000))};$('background').onchange=e=>{C.backgroundColor=e.target.value;C.requestRenderAll();record()};
$('delete').onclick=()=>{const a=active();if(!a||busy)return;C.remove(a);C.discardActiveObject();C.requestRenderAll();record()};
$('up').onclick=()=>{if(active()){C.bringObjectForward(active());C.requestRenderAll();record()}};$('down').onclick=()=>{if(active()){C.sendObjectBackwards(active());C.requestRenderAll();record()}};
function align(k){const a=active();if(!a||busy)return;const r=a.getBoundingRect();if(k==='left')a.set('left',a.left-r.left);else if(k==='center')a.set('left',a.left+(C.getWidth()-r.width)/2-r.left);else a.set('top',a.top+(C.getHeight()-r.height)/2-r.top);a.setCoords();C.requestRenderAll();record()}
for(const k of ['left','center','middle'])$(k).onclick=()=>align(k);
$('undo').onclick=()=>moveHistory(-1);$('redo').onclick=()=>moveHistory(1);
$('new').onclick=()=>{if(busy)return;C.discardActiveObject();C.remove(...C.getObjects());C.backgroundColor='#291b3f';format('instagram-feed');record()};
$('save').onclick=()=>{if(!busy)download(new Blob([JSON.stringify(state())],{type:'application/json'}),'projeto-fabric.json')};
$('open').onclick=()=>$('projectFile').click();$('projectFile').onchange=async e=>{try{const f=e.target.files[0];if(!f||f.size>40*1024*1024)throw Error('Limite de 40 MiB');await load(JSON.parse(await f.text()));record();status('Projeto reaberto')}catch(x){status(x.message)}finally{e.target.value=''}};
$('png').onclick=()=>out('png');$('jpg').onclick=()=>out('jpeg');
const DB='PrismaCriativoAtivosV1';
const db=new Promise((resolve,reject)=>{const q=indexedDB.open(DB,1);q.onupgradeneeded=()=>q.result.createObjectStore('assets',{keyPath:'id'});q.onsuccess=()=>resolve(q.result);q.onerror=()=>reject(q.error)});
async function op(mode,fn){const d=await db;return new Promise((resolve,reject)=>{const tx=d.transaction('assets',mode),r=fn(tx.objectStore('assets'));tx.oncomplete=()=>resolve(r.result);tx.onerror=()=>reject(tx.error);tx.onabort=()=>reject(tx.error)})}
const all=()=>op('readonly',s=>s.getAll());
function dataURL(file){return new Promise((resolve,reject)=>{const r=new FileReader();r.onload=()=>resolve(r.result);r.onerror=()=>reject(r.error);r.readAsDataURL(file)})}
async function useAsset(a){try{const im=await FabricImage.fromURL(a.src);im.scaleToWidth(Math.min(400,im.width));im.set('assetId',a.id);add(im,a.name);status('Ativo reutilizado')}catch(e){status(e.message)}}
async function showAssets(){try{const q=$('search').value.toLowerCase(),rows=(await all()).filter(a=>(a.name+' '+a.tags).toLowerCase().includes(q));$('assetList').replaceChildren(...rows.map(a=>{const box=document.createElement('div');box.className='asset';const img=document.createElement('img');img.src=a.src;img.alt='';const n=document.createElement('span');n.textContent=a.name;const p=document.createElement('p');const tags=document.createElement('input');tags.style.width='100%';tags.value=a.tags;tags.setAttribute('aria-label','Tags '+a.name);tags.onchange=async()=>{try{await op('readwrite',s=>s.put({...a,tags:tags.value.slice(0,200)}));await showAssets();status('Tags salvas')}catch(e){status(e.message)}};p.append(tags);const b=document.createElement('button');b.textContent='Usar '+a.name;b.onclick=()=>useAsset(a);const del=document.createElement('button');del.textContent='Remover';del.onclick=async()=>{await op('readwrite',s=>s.delete(a.id));await showAssets()};box.append(img,n,p,b,del);return box}))}catch(e){status('Biblioteca indisponível: '+e.message)}}
$('importAsset').onclick=()=>$('assetFile').click();$('assetFile').onchange=async e=>{try{const f=e.target.files[0];if(!f||!['image/png','image/jpeg','image/webp'].includes(f.type)||f.size>5*1024*1024)throw Error('PNG/JPG/WebP até 5 MiB');const src=await dataURL(f);const im=await FabricImage.fromURL(src);if(im.width*im.height>25e6)throw Error('Imagem acima de 25 MP');const rows=await all();if(rows.length>=100||rows.reduce((n,a)=>n+a.src.length,0)+src.length>40*1024*1024)throw Error('Biblioteca cheia');await op('readwrite',s=>s.put({id:crypto.randomUUID(),name:f.name.slice(0,180),tags:'',src}));await showAssets();status('Ativo importado na biblioteca')}catch(x){status(x.message)}finally{e.target.value=''}};
$('search').oninput=showAssets;
const limits={Instagram:2200,Facebook:2000,LinkedIn:3000,TikTok:2200};function count(){const n=[...$('caption').value].length;$('count').textContent=n+' / '+limits[$('network').value]+' caracteres · '+($('caption').value.match(/#[\p{L}\p{N}_]+/gu)||[]).length+' hashtags (meta editorial)'}
$('caption').oninput=count;$('network').onchange=count;
$('generate').onclick=()=>{const p=$('product').value.trim(),f=$('fact').value.trim(),c=$('cta').value.trim();if(!p||!f||!c)return status('Preencha produto, fato e CTA');const tags=[...new Set($('hashtags').value.split(/[\s,]+/).map(t=>t.replace(/^#+/,'')).filter(t=>/^[\p{L}\p{N}_]+$/u.test(t)))].map(t=>'#'+t).join(' ');const n=$('network').value;const texts={Instagram:p+'\n\n'+f+'\n\n'+c,Facebook:'Conheça '+p+'.\n'+f+'\n'+c,LinkedIn:p+' | Informação do produto\n\n'+f+'\n\n'+c,TikTok:p+' — '+f+'\n'+c};$('caption').value=texts[n]+(tags?'\n\n'+tags:'');count();status('Legenda gerada com fatos fornecidos; revise')};
$('addCaption').onclick=()=>{if($('caption').value.trim())makeText($('caption').value.slice(0,3000))};
$('tab-assets').onclick=()=>{$('assets').hidden=false;$('copy').hidden=true;showAssets()};$('tab-copy').onclick=()=>{$('assets').hidden=true;$('copy').hidden=false;count()};
window.addEventListener('resize',fit);$('engine').textContent='Fabric.js '+version+' · Tela MIT';fit();record();showAssets();status('Editor local pronto');window.Prisma={C,state,valid,load,record,snap,contrastRatio,formats};
