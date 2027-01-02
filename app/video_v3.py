"""Render de storyboard com MoviePy/FFmpeg: fotos, clipes e trilha autorizados."""
import argparse,json,hashlib,tempfile,os
from pathlib import Path
from contextlib import ExitStack
from PIL import Image,ImageOps

FORMATOS={"quadrado":(1080,1080),"vertical":(1080,1920),"retrato":(1080,1350),"horizontal":(1920,1080)}

def renderizar_storyboard(cenas,destino,*,formato="vertical",trilha=None,resolucao=None,fps=24):
    from moviepy import ImageClip,VideoFileClip,AudioFileClip,CompositeVideoClip,ColorClip,concatenate_videoclips
    destino=Path(destino)
    if destino.suffix.lower()!=".mp4" or destino.exists():raise ValueError("Destino MP4 novo obrigatório")
    w,h=resolucao or FORMATOS[formato]
    if min(w,h)<32 or max(w,h)>1920 or w%2 or h%2 or not 1<=fps<=60:raise ValueError("Resolução par e fps válidos obrigatórios")
    if not 1<=len(cenas)<=50:raise ValueError("Use 1–50 cenas")
    total=sum(float(c["duracao"]) for c in cenas)
    if not 0<total<=180 or any(not 0.1<=float(c["duracao"])<=60 for c in cenas):raise ValueError("Duração inválida")
    destino.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destino.parent) as tmp, ExitStack() as stack:
        tmp=Path(tmp);clips=[]
        def track(c):stack.callback(c.close);return c
        for i,c in enumerate(cenas):
            p=Path(c["arquivo"]);d=float(c["duracao"])
            if not p.is_file():raise ValueError("Ativo ausente")
            if c["tipo"]=="imagem":
                with Image.open(p) as im:
                    if im.width*im.height>40_000_000:raise ValueError("Imagem acima do limite")
                    picture=ImageOps.contain(ImageOps.exif_transpose(im).convert("RGB"),(w,h))
                    frame=Image.new("RGB",(w,h),"#101827");frame.paste(picture,((w-picture.width)//2,(h-picture.height)//2));frame.save(tmp/f"{i}.png")
                clip=track(ImageClip(str(tmp/f"{i}.png")).with_duration(d))
            elif c["tipo"]=="video":
                raw=track(VideoFileClip(str(p)))
                if raw.duration is None or d>raw.duration+0.001:raise ValueError("Duração excede clipe")
                scaled=track(raw.subclipped(0,min(d,raw.duration)).resized(min(w/raw.w,h/raw.h)))
                clip=track(CompositeVideoClip([track(ColorClip((w,h),color=(16,24,39),duration=d)),scaled.with_position("center")],size=(w,h)).with_duration(d))
            else:raise ValueError("Tipo de cena inválido")
            clips.append(clip)
        film=track(concatenate_videoclips(clips,method="compose"))
        if trilha:
            a=track(AudioFileClip(str(trilha)))
            if a.duration<film.duration:raise ValueError("Trilha menor que storyboard; ajuste antes")
            film=track(film.with_audio(a.subclipped(0,film.duration)))
        temp=tmp/"render.mp4"
        film.write_videofile(str(temp),fps=fps,codec="libx264",audio_codec="aac",logger=None,threads=2)
        with destino.open("xb") as f,temp.open("rb") as src:
            import shutil;shutil.copyfileobj(src,f)
    return {"schema":"VideoArtifact/3","arquivo":str(destino),"sha256":hashlib.sha256(destino.read_bytes()).hexdigest(),"duracao_prevista":total,"dimensoes":[w,h],"fps":fps,"estado":"rascunho","motor":"MoviePy/FFmpeg"}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("storyboard",type=Path);p.add_argument("destino");a=p.parse_args()
    x=json.loads(a.storyboard.read_text(encoding="utf-8"));print(json.dumps(renderizar_storyboard(x["cenas"],a.destino,formato=x.get("formato","vertical"),trilha=x.get("trilha")),ensure_ascii=False))
if __name__=="__main__":main()
