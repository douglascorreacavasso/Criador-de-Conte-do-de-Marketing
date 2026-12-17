/* V2.2 — mixer local, não destrutivo. WAV, 6 faixas, 12 MiB de fontes. */
(() => {
"use strict";
const MAX=12*1024*1024, RATE=24000, MAX_SECONDS=300;
const tracks=()=>doc.audioTracks||[];
const duration=()=>doc.pages.reduce((s,p)=>s+seconds(p),0);
const prefix="data:audio/wav;base64,";
const byteSize=s=>Math.floor((s.length-prefix.length)*3/4);
const validTrack=t=>t && typeof t.id==="string" && typeof t.name==="string" && t.name.length<=180 &&
 typeof t.src==="string" && t.src.startsWith(prefix) && /^[A-Za-z0-9+/]+={0,2}$/.test(t.src.slice(prefix.length)) &&
 Number.isFinite(t.duration) && t.duration>=0.05 && t.duration<=MAX_SECONDS &&
 Number.isFinite(t.offset) && t.offset>=0 && t.offset<=MAX_SECONDS &&
 Number.isFinite(t.trimStart) && Number.isFinite(t.trimEnd) && t.trimStart>=0 &&
 t.trimEnd>t.trimStart && t.trimEnd<=t.duration &&
 Number.isFinite(t.gain) && t.gain>=0 && t.gain<=1 && typeof t.mute==="boolean";
const oldValid=validExtras;
validExtras=d=>oldValid(d) && (d.audioTracks===undefined || Array.isArray(d.audioTracks) &&
 d.audioTracks.length<=6 && d.audioTracks.every(validTrack) &&
 new Set(d.audioTracks.map(t=>t.id)).size===d.audioTracks.length &&
 d.audioTracks.reduce((s,t)=>s+byteSize(t.src),0)<=MAX);
const bytes=src=>Uint8Array.from(atob(src.slice(prefix.length)),c=>c.charCodeAt(0));
function wavHeader(a){
 if(a.length<44 || String.fromCharCode(...a.slice(0,4))!=="RIFF" || String.fromCharCode(...a.slice(8,12))!=="WAVE")throw Error("Apenas WAV RIFF local.");
 const d=new DataView(a.buffer,a.byteOffset,a.byteLength); let format=false, data=false,rate,align;
 for(let p=12;p+8<=a.length;){
  const tag=String.fromCharCode(...a.slice(p,p+4)),n=d.getUint32(p+4,true),q=p+8;
  if(q+n>a.length)throw Error("WAV truncado");
  if(tag==="fmt " && n>=16){
   const enc=d.getUint16(q,true),ch=d.getUint16(q+2,true),bits=d.getUint16(q+14,true);
   rate=d.getUint32(q+4,true);align=d.getUint16(q+12,true);
   if(enc!==1||![1,2].includes(ch)||bits!==16||rate<8000||rate>48000||align!==ch*2)throw Error("Use WAV PCM 16-bit mono/estéreo, 8–48 kHz.");
   format=true;
  }
  if(tag==="data"){if(!format||!align||n%align||n/align/rate<0.05||n/align/rate>MAX_SECONDS)throw Error("Duração WAV inválida");data=true;break}
  p=q+n+(n%2);
 }
 if(!format||!data)throw Error("WAV sem dados");
}
const decodeCache=new Map();
async function decode(src){
 if(decodeCache.has(src))return decodeCache.get(src);
 const raw=bytes(src);wavHeader(raw);
 const ctx=new OfflineAudioContext(2,1,RATE);
 const b=await ctx.decodeAudioData(raw.buffer);
 if(b.duration<0.05||b.duration>MAX_SECONDS)throw Error("Duração inválida.");
 if(decodeCache.size>=8)decodeCache.delete(decodeCache.keys().next().value);
 decodeCache.set(src,b);return b;
}
const toData=blob=>new Promise((resolve,reject)=>{const r=new FileReader();r.onerror=()=>reject(Error("Leitura falhou"));r.onload=()=>resolve(prefix+String(r.result).split(",")[1]);r.readAsDataURL(blob)});
async function importAudio(file){
 const target=doc;
 if(!file)return;
 if(tracks().length>=6||file.size+tracks().reduce((s,t)=>s+byteSize(t.src),0)>MAX-3)throw Error("Limite de 6 faixas e 12 MiB de fontes.");
 const src=await toData(file),b=await decode(src);
 if(doc!==target||tracks().length>=6||byteSize(src)+tracks().reduce((s,t)=>s+byteSize(t.src),0)>MAX)throw Error("Projeto mudou ou limite atingido.");
 change(()=>{(doc.audioTracks??=[]).push({id:id(),name:file.name.slice(0,180),src,duration:b.duration,offset:0,trimStart:0,trimEnd:b.duration,gain:0.8,mute:false})},"Faixa WAV importada");
}
function wave(buffer){
 const c=document.createElement("canvas");c.width=340;c.height=52;c.style="width:100%;height:34px;background:#11101b;border-radius:4px";
 const x=c.getContext("2d"),a=buffer.getChannelData(0);x.fillStyle="#79e8cf";
 for(let i=0;i<c.width;i++){let lo=0,hi=0;const start=Math.floor(i*a.length/c.width),end=Math.floor((i+1)*a.length/c.width);
 for(let j=start;j<end;j++){lo=Math.min(lo,a[j]);hi=Math.max(hi,a[j]);}x.fillRect(i,26-hi*24,1,Math.max(1,(hi-lo)*24));}return c;
}
function field(t,k,label,min,max,step){
 const l=document.createElement("label");l.className="field";l.textContent=label;
 const i=document.createElement("input");i.type="number";i.min=min;i.max=max;i.step=step;i.value=Number(t[k].toFixed(4));i.setAttribute("aria-label",label+" "+t.name);
 i.onchange=()=>{const v=Number(i.value),next={...t,[k]:v};if(!validTrack(next)){i.value=t[k];status("Valor inválido");return}change(()=>t[k]=v,"Faixa atualizada")};l.append(i);return l;
}
let player=null;
function stop(){if(player){player.pause();URL.revokeObjectURL(player.src);player=null}}
function panel(a){
 a.innerHTML='<div class="eyebrow">BANCADA / ÁUDIO V2.2</div><h2>Mixer multipista</h2><p class="muted">WAV PCM local · 6 faixas · mix estéreo 24 kHz. A duração segue as cenas.</p>';
 const f=document.createElement("input");f.type="file";f.accept=".wav,audio/wav";f.hidden=true;f.onchange=async()=>{try{await importAudio(f.files[0])}catch(e){status(e.message)}};a.append(f);
 button(a,"＋ Importar faixa WAV",()=>f.click());
 button(a,"▷ Ouvir mix",async()=>{try{stop();const m=await mix();player=new Audio(URL.createObjectURL(m.blob));await player.play();status("Mix em reprodução · pico "+m.peak.toFixed(2)+(m.scale<1?" · ganho global reduzido":""))}catch(e){stop();status(e.message)}});
 button(a,"■ Parar áudio",stop);
 button(a,"↓ Exportar mix WAV",async()=>{try{const m=await mix();download(m.blob,"mix-campanha.wav");status("WAV exportado · "+m.seconds+" s")}catch(e){status(e.message)}});
 const info=document.createElement("div");info.className="notice";info.textContent=tracks().length+" faixa(s) · "+duration()+" s de vídeo";a.append(info);
 for(const t of tracks()){
  const box=document.createElement("div");box.style="margin:12px 0;border:1px solid #504262;border-radius:8px;padding:8px";
  const title=document.createElement("h3");title.textContent=t.name;title.style="overflow-wrap:anywhere;margin:4px 0";box.append(title);
  const w=document.createElement("div");box.append(w);decode(t.src).then(b=>{if(w.isConnected)w.replaceChildren(wave(b))}).catch(e=>{w.textContent=e.message});
  const rail=document.createElement("div");rail.style="height:9px;background:#11101b;border-radius:4px;overflow:hidden;position:relative";
  const bar=document.createElement("span");bar.style="position:absolute;height:100%;background:"+(t.mute?"#665577":"#b89aff")+";left:"+Math.min(100,t.offset/duration()*100)+"%;width:"+Math.min(100,(t.trimEnd-t.trimStart)/duration()*100)+"%";rail.append(bar);box.append(rail);
  box.append(field(t,"offset","Posição (s)",0,300,.05),field(t,"trimStart","Entrada (s)",0,t.duration,.01),field(t,"trimEnd","Saída (s)",.01,t.duration,.01),field(t,"gain","Ganho (0–1)",0,1,.05));
  button(box,t.mute?"Ativar faixa":"Silenciar faixa",()=>change(()=>t.mute=!t.mute,"Silêncio alterado"));
  button(box,"Remover faixa",()=>change(()=>doc.audioTracks=tracks().filter(x=>x.id!==t.id),"Faixa removida"));
  a.append(box);
 }
 a.insertAdjacentHTML("beforeend",'<div class="notice">ORFEU, MLT e VID&A não conectados. Os originais são preservados; mix local pelo Web Audio.</div>');
}
function encodeWav(b,scale){
 const n=b.length,channels=2,out=new ArrayBuffer(44+n*channels*2),d=new DataView(out);
 function s(p,str){for(let i=0;i<str.length;i++)d.setUint8(p+i,str.charCodeAt(i))}
 s(0,"RIFF");d.setUint32(4,out.byteLength-8,true);s(8,"WAVE");s(12,"fmt ");d.setUint32(16,16,true);
 d.setUint16(20,1,true);d.setUint16(22,channels,true);d.setUint32(24,RATE,true);d.setUint32(28,RATE*channels*2,true);d.setUint16(32,channels*2,true);d.setUint16(34,16,true);s(36,"data");d.setUint32(40,n*channels*2,true);
 const data=[b.getChannelData(0),b.getChannelData(1)];
 for(let i=0;i<n;i++)for(let c=0;c<channels;c++){const v=Math.max(-1,Math.min(1,data[c][i]*scale));d.setInt16(44+4*i+2*c,Math.round(v*(v<0?32768:32767)),true)}
 return new Blob([out],{type:"audio/wav"});
}
async function mix(){
 const snap=deep(doc),sec=snap.pages.reduce((s,p)=>s+seconds(p),0),ts=snap.audioTracks||[];
 if(!ts.length||!validExtras(snap)||sec<=0||sec>MAX_SECONDS)throw Error("Faixas ou duração inválidas (máx. 300 s).");
 const ctx=new OfflineAudioContext(2,Math.round(sec*RATE),RATE);
 for(const t of ts){
  const b=await decode(t.src);
  if(t.trimEnd>b.duration+1/RATE)throw Error("Recorte excede a faixa decodificada.");
  if(t.mute||t.gain===0||t.offset>=sec)continue;
  const n=Math.min(t.trimEnd-t.trimStart,sec-t.offset,b.duration-t.trimStart);if(n<=0)continue;
  const source=ctx.createBufferSource(),gain=ctx.createGain();source.buffer=b;gain.gain.value=t.gain;source.connect(gain).connect(ctx.destination);source.start(t.offset,t.trimStart,n);
 }
 const b=await ctx.startRendering();let peak=0;
 for(let c=0;c<2;c++)for(const v of b.getChannelData(c))peak=Math.max(peak,Math.abs(v));
 const scale=peak>0.98?0.98/peak:1;
 if(JSON.stringify(doc)!==JSON.stringify(snap))throw Error("Projeto alterado durante a mixagem.");
 return {blob:encodeWav(b,scale),seconds:sec,peak,scale,tracks:ts.length};
}
const oldLeft=left,oldRefresh=refresh;
left=()=>{stop();if(active==="Áudio")panel($("leftcontent"));else oldLeft()};
refresh=()=>{stop();oldRefresh();if(active==="Áudio")panel($("leftcontent"))};
const oldExport=exportSequence;
exportSequence=async()=>{if(!tracks().length)return oldExport();try{
 const snap=JSON.stringify(doc),pack=await collectScenes(),m=await mix(),wav=await toData(m.blob);
 if(JSON.stringify(doc)!==snap)throw Error("Projeto alterado durante a exportação.");
 pack.schema="CreativeVideo.v2";pack.audioMix=wav;pack.audioInfo={seconds:m.seconds,tracks:m.tracks,peak:m.peak,scale:m.scale};
 json(pack,"roteiro-video-v2.json");status("Roteiro com mix estéreo exportado");
 }catch(e){status(e.message)}};
const oldVideo=videoPanel;
videoPanel=a=>{oldVideo(a);if(tracks().length){a.insertAdjacentHTML("beforeend",'<div class="notice">Mix multipista incluído no roteiro V2. A prévia de cenas permanece silenciosa; ouça o mix na bancada Áudio.</div>')}};
window.StudioAudio={mix,importAudio};
})();