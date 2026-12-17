"""Renderização local inicial: foto + título, com legenda e tags no manifesto."""
import argparse, hashlib, json, textwrap
from pathlib import Path
from urllib.parse import urlsplit
from PIL import Image, ImageDraw, ImageFont, ImageOps

FORMATOS={"quadrado":(1080,1080),"vertical":(1080,1920),"retrato":(1080,1350),"horizontal":(1920,1080)}
def renderizar(foto, titulo, legenda, tags, link, formato, destino):
    destino=Path(destino); foto=Path(foto)
    if not titulo.strip() or len(titulo)>100: raise ValueError("Título deve ter 1–100 caracteres")
    if urlsplit(link).scheme not in ("https","http") or not urlsplit(link).hostname: raise ValueError("Link comercial inválido")
    if not isinstance(tags,list) or any(not isinstance(t,str) for t in tags): raise ValueError("Tags devem ser lista de textos")
    w,h=FORMATOS[formato]; destino.mkdir(parents=True,exist_ok=True)
    png=destino/"arte.png"; manifesto=destino/"creative.json"
    if png.exists() or manifesto.exists(): raise FileExistsError("Escolha nova pasta de saída")
    with Image.open(foto) as original:
        if original.width*original.height>40_000_000: raise ValueError("Imagem acima de 40 MP")
        im=ImageOps.exif_transpose(original).convert("RGB")
    canvas=Image.new("RGB",(w,h),"#111827"); area=ImageOps.contain(im,(w-100,int(h*.66)))
    canvas.paste(area,((w-area.width)//2,(int(h*.68)-area.height)//2+20))
    d=ImageDraw.Draw(canvas)
    try: font=ImageFont.truetype("DejaVuSans.ttf",size=44)
    except OSError: font=ImageFont.load_default(size=36)
    lines=textwrap.wrap(titulo,width=max(10,(w-120)//32),break_long_words=True)
    y=int(h*.73)
    for line in lines:
        if d.textlength(line,font=font)>w-100 or y+55>h-50: raise ValueError("Título não cabe no formato")
        d.text((50,y),line,font=font,fill="white"); y+=55
    with png.open("xb") as f: canvas.save(f,format="PNG")
    r={"schema":"CreativePack/2","formato":formato,"dimensoes":[w,h],"titulo":titulo,"legenda":legenda,"tags":tags,"link":link,"midias":[{"arquivo":png.name,"sha256":hashlib.sha256(png.read_bytes()).hexdigest()}],"estado":"rascunho","revisao_direitos":"obrigatoria"}
    with manifesto.open("x",encoding="utf-8") as f: json.dump(r,f,ensure_ascii=False,indent=2)
    return r

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("foto"); p.add_argument("briefing",type=Path); p.add_argument("destino")
    a=p.parse_args(); x=json.loads(a.briefing.read_text(encoding="utf-8")); renderizar(a.foto,x["titulo"],x["legenda"],x["tags"],x["link"],x["formato"],a.destino)
if __name__=="__main__": main()
