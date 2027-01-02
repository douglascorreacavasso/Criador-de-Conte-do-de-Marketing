"""Pacote multimídia de revisão, separado do CreativePack V1 textual do Publicador."""
import argparse
import base64
import hashlib
import io
import json
import re
import shutil
import tempfile
import zipfile
from pathlib import Path
from PIL import Image
from . import render_video

SCHEMA="CreativeMediaPack.v1"
FORMATS={(1080,1080),(1080,1350),(1080,1920),(1920,1080)}
MIB=1024*1024
MAX_TOTAL=256*MIB
ALLOWED=re.compile(r"(?:project/projeto\.json|media/peca-\d{2}\.png|media/video\.mp4|media/mix\.wav)\Z")
def digest(data): return hashlib.sha256(data).hexdigest()
def canonical(value): return json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode("utf-8")
def read_limited(path,limit):
    p=Path(path)
    if not p.is_file() or p.stat().st_size>limit: raise ValueError("Arquivo ausente ou acima do limite.")
    with p.open("rb") as f:
        raw=f.read(limit+1)
    if len(raw)>limit:raise ValueError("Arquivo acima do limite.")
    return raw
def parse(raw): return json.loads(raw.decode("utf-8-sig"))
def png(data):
    prefix="data:image/png;base64,"
    if not isinstance(data,str) or not data.startswith(prefix) or len(data)>28*MIB:raise ValueError("Imagem PNG ausente ou inválida.")
    raw=base64.b64decode(data[len(prefix):],validate=True)
    if len(raw)>20*MIB:raise ValueError("Imagem grande.")
    with Image.open(io.BytesIO(raw)) as im:
        size=im.size
        if im.format!="PNG" or size not in FORMATS:raise ValueError("Formato de imagem inválido.")
        im.verify()
    return raw,size
def build(project_path, storyboard_path, output, *, video=False):
    output=Path(output)
    if output.suffix.lower()!=".zip" or output.exists(): raise ValueError("Destino ZIP novo obrigatório.")
    raw_project=read_limited(project_path,40*MIB)
    project=parse(raw_project)
    raw_story=read_limited(storyboard_path,150*MIB)
    story=parse(raw_story)
    if not isinstance(project,dict) or project.get("version")!=1 or not isinstance(project.get("pages"),list):raise ValueError("Projeto V1 inválido.")
    if not isinstance(story,dict) or story.get("schema") not in {"CreativeVideo.v1","CreativeVideo.v2"}:raise ValueError("Roteiro incompatível.")
    scenes=story.get("scenes")
    if not isinstance(scenes,list) or not 1<=len(scenes)<=20 or len(scenes)!=len(project["pages"]):raise ValueError("Projeto e roteiro com páginas divergentes.")
    payload={"project/projeto.json":raw_project}
    descriptors={"project/projeto.json":{"kind":"editable-project"}}
    total=0
    for i,(s,p) in enumerate(zip(scenes,project["pages"]),1):
        if not isinstance(s,dict) or not isinstance(p,dict) or type(s.get("duration")) is not int or not 1<=s["duration"]<=15:raise ValueError("Cena inválida.")
        raw,size=png(s.get("image"))
        if size!=(p.get("w"),p.get("h")) or s["duration"]!=p.get("seconds",3):raise ValueError("Dimensão/duração de página divergente.")
        path=f"media/peca-{i:02d}.png";payload[path]=raw
        descriptors[path]={"kind":"image","width":size[0],"height":size[1],"duration":s["duration"]}
        total+=s["duration"]
    if (story.get("width"),story.get("height"))!=(project["pages"][0].get("w"),project["pages"][0].get("h")):raise ValueError("Formato do roteiro incompatível.")
    if story["schema"]=="CreativeVideo.v2":
        import wave
        prefix="data:audio/wav;base64,";src=story.get("audioMix")
        if not isinstance(src,str) or not src.startswith(prefix) or len(src)>40_000_000:raise ValueError("Mix inválido.")
        wav=base64.b64decode(src[len(prefix):],validate=True)
        with wave.open(io.BytesIO(wav),"rb") as w:
            if (w.getnchannels(),w.getsampwidth(),w.getframerate(),w.getnframes())!=(2,2,24000,total*24000) or len(w.readframes(total*24000))!=total*24000*4:
                raise ValueError("Mix incompatível com roteiro.")
        payload["media/mix.wav"]=wav;descriptors["media/mix.wav"]={"kind":"audio","seconds":total,"sample_rate":24000,"channels":2}
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        root=Path(tmp)
        if video:
            source=root/"roteiro.json";source.write_bytes(raw_story)
            dest=root/"video.mp4";info=render_video.render(source,dest)
            payload["media/video.mp4"]=read_limited(dest,MAX_TOTAL)
            descriptors["media/video.mp4"]={"kind":"video","width":info["width"],"height":info["height"],"seconds":info["seconds"],"codec":info["codec"],"audio":info["audio"]}
        if sum(map(len,payload.values()))>MAX_TOTAL:raise ValueError("Pacote acima do limite.")
        manifest={"schema":SCHEMA,"state":"draft","approval_state":"not_reviewed","published":False,
                  "checks":{"structure":"passed","claims":"pending","licenses":"pending","visual_equivalence":"pending","platform":"pending"},
                  "source_storyboard_sha256":digest(raw_story),
                  "files":[{"path":k,"size":len(v),"sha256":digest(v),**descriptors[k]} for k,v in sorted(payload.items())]}
        manifest["manifest_sha256"]=digest(canonical(manifest))
        archive=root/"pack.zip"
        with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED,compresslevel=3) as z:
            z.writestr("manifest.json",canonical(manifest))
            for k,v in payload.items(): z.writestr(k,v)
        verify(archive)
        try:
            with output.open("xb") as dst:
                try:
                    with archive.open("rb") as src:shutil.copyfileobj(src,dst)
                except BaseException:
                    dst.close();output.unlink();raise
        except FileExistsError:raise ValueError("Destino já existe.")
    return manifest
def verify(path):
    with zipfile.ZipFile(path,"r") as z:
        infos=z.infolist();names=[i.filename for i in infos]
        if len(names)!=len(set(names)) or len(names)>24 or "manifest.json" not in names or any(n!="manifest.json" and not ALLOWED.fullmatch(n) for n in names):raise ValueError("Entradas ZIP inválidas.")
        if sum(i.file_size for i in infos)>MAX_TOTAL+MIB or z.getinfo("manifest.json").file_size>MIB:raise ValueError("ZIP acima do limite.")
        m=parse(z.read("manifest.json"))
        if m.get("schema")!=SCHEMA or m.get("state")!="draft" or m.get("published") is not False or m.get("approval_state")!="not_reviewed":raise ValueError("Estado do pacote incompatível.")
        if m.get("manifest_sha256")!=digest(canonical({k:v for k,v in m.items() if k!="manifest_sha256"})):raise ValueError("Manifesto alterado.")
        fs=m.get("files")
        if not isinstance(fs,list) or len(fs)!=len(names)-1 or set(f["path"] for f in fs)!=set(names)-{"manifest.json"} or "project/projeto.json" not in names or not any(n.endswith(".png") for n in names):raise ValueError("Manifesto incompleto.")
        for f in fs:
            p=f["path"];h=hashlib.sha256();n=0
            with z.open(p) as stream:
                for block in iter(lambda:stream.read(MIB),b""):
                    n+=len(block)
                    if n>MAX_TOTAL:raise ValueError("Entrada excessiva.")
                    h.update(block)
            if f["size"]!=n or f["sha256"]!=h.hexdigest():raise ValueError("Hash ou tamanho divergente: "+p)
        return m
def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="command",required=True)
    b=sub.add_parser("build");b.add_argument("project");b.add_argument("storyboard");b.add_argument("output");b.add_argument("--video",action="store_true")
    v=sub.add_parser("verify");v.add_argument("pack");a=p.parse_args()
    try:print(json.dumps(build(a.project,a.storyboard,a.output,video=a.video) if a.command=="build" else verify(a.pack),ensure_ascii=False,indent=2))
    except Exception as e:p.exit(1,f"Falha: {e}\n")
if __name__=="__main__":main()
