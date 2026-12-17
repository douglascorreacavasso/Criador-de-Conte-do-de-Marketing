"""Real browser test of Fabric, Tela, persistent assets and social exports."""
import json
import functools
import tempfile
import threading
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"studio/evidencias/v24"

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    server=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(SimpleHTTPRequestHandler,directory=str(ROOT)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    url=f"http://127.0.0.1:{server.server_port}/studio/v24/"
    checks=[]
    try:
        with tempfile.TemporaryDirectory() as t, sync_playwright() as p:
            t=Path(t);img=t/"produto.png"
            Image.new("RGB",(160,100),"#c7a2fa").save(img)
            browser=p.chromium.launch(headless=True)
            q=browser.new_page(viewport={"width":1600,"height":1000},accept_downloads=True)
            errors=[];external=[]
            q.on("pageerror",lambda e:errors.append(str(e)))
            q.on("request",lambda r:external.append(r.url) if r.url.startswith(("http://","https://")) and not r.url.startswith(url.split("/studio/")[0]) else None)
            q.goto(url)
            q.wait_for_function("window.Prisma && document.querySelector('#status').textContent.includes('pronto')")
            assert q.locator("#engine").inner_text().startswith("Fabric.js 6.7.1")
            assert q.evaluate("Prisma.contrastRatio('#fffFFF','#000000')") == 21
            assert q.evaluate("Prisma.contrastRatio('bad','#000000')") is None
            assert q.evaluate("Prisma.formats.map(f=>[f.width,f.height])")==[[1080,1080],[1080,1920],[1200,628]]
            checks.append("Fabric real e dois módulos Tela")
            q.locator("#text").click()
            q.locator("#editText").fill("Campanha de demonstração")
            q.locator("#editText").dispatch_event("change")
            q.locator("#rect").click();q.locator("#circle").click()
            assert q.evaluate("Prisma.C.getObjects().length")==3
            q.locator("#center").click()
            assert abs(q.evaluate("(()=>{const r=Prisma.C.getActiveObject().getBoundingRect();return r.left+r.width/2-Prisma.C.getWidth()/2})()"))<1
            q.evaluate("Prisma.C.getActiveObject().set({left:83,top:97});Prisma.C.fire('object:moving',{target:Prisma.C.getActiveObject()});Prisma.C.fire('object:modified')")
            assert q.evaluate("[Prisma.C.getActiveObject().left,Prisma.C.getActiveObject().top]")==[80,100]
            q.locator("#up").click();q.locator("#down").click()
            q.locator("#undo").click();q.wait_for_function("!document.querySelector('#redo').disabled")
            q.locator("#redo").click();q.wait_for_function("document.querySelector('#redo').disabled")
            checks.append("camadas, texto, formas, alinhamento, snap, undo/redo")
            q.locator("#assetFile").set_input_files(str(img))
            q.get_by_role("button",name="Usar produto.png").wait_for()
            q.get_by_label("Tags produto.png").fill("verão, cosmético")
            q.get_by_label("Tags produto.png").dispatch_event("change")
            q.wait_for_function("document.querySelector('#status').textContent.includes('Tags salvas')")
            q.locator("#search").fill("inexistente")
            q.get_by_role("button",name="Usar produto.png").wait_for(state="detached")
            q.locator("#search").fill("verão")
            q.get_by_role("button",name="Usar produto.png").click()
            q.wait_for_function("Prisma.C.getObjects().length===4")
            q.screenshot(path=str(OUT/"01_editor_ativos.png"))
            checks.append("importação, tag, busca, reutilização de imagem")
            with q.expect_download() as d:q.locator("#save").click()
            project=t/"projeto.json";d.value.save_as(str(project))
            obj=json.loads(project.read_text());assert obj["schema"]=="PrismaFabric.v1" and len(obj["canvas"]["objects"])==4
            q.reload();q.wait_for_function("window.Prisma")
            q.get_by_role("button",name="Usar produto.png").wait_for()
            assert q.get_by_label("Tags produto.png").input_value()=="verão, cosmético"
            q.locator("#projectFile").set_input_files(str(project))
            q.wait_for_function("document.querySelector('#status').textContent.includes('reaberto')")
            assert q.evaluate("Prisma.C.getObjects().length")==4
            assert q.evaluate("Prisma.C.getObjects().some(x=>x.assetId)")
            checks.append("persistência IndexedDB após reload e JSON com ativo")
            for fmt,w,h in [("instagram-feed",1080,1080),("instagram-story",1080,1920),("facebook-feed",1200,628)]:
                q.locator("#format").select_option(fmt)
                for ext in ["png","jpg"]:
                    with q.expect_download() as d:q.locator("#"+ext).click()
                    dst=OUT/f"{w}x{h}.{ext}";d.value.save_as(str(dst))
                    with Image.open(dst) as im:assert im.size==(w,h) and im.format==("PNG" if ext=="png" else "JPEG");im.verify()
            checks.append("seis exportações PNG/JPG com dimensões e formatos verificados")
            q.locator("#tab-copy").click()
            q.locator("#product").fill("Produto fictício")
            q.locator("#fact").fill("Embalagem de 100 ml")
            q.locator("#cta").fill("Conheça a linha")
            q.locator("#hashtags").fill("#verão, produto, verão")
            copies=[]
            for network in ["Instagram","Facebook","LinkedIn","TikTok"]:
                q.locator("#network").select_option(network);q.locator("#generate").click()
                v=q.locator("#caption").input_value();copies.append(v)
                assert "Embalagem de 100 ml" in v and v.count("#verão")==1
                assert "2 hashtags" in q.locator("#count").inner_text()
            assert len(set(copies))==4
            q.screenshot(path=str(OUT/"02_redacao.png"))
            q.locator("#addCaption").click();assert q.evaluate("Prisma.C.getObjects().length")==5
            checks.append("quatro templates, contador, hashtags e inserção no editor")
            assert not errors,errors
            assert not external,external
            checks.append("sem erros JS e sem requisições externas em runtime")
            browser.close()
        report={"passed":checks,"exports":6}
        (OUT/"testes.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
        print(json.dumps(report,ensure_ascii=False))
    finally:server.shutdown();server.server_close()
if __name__=="__main__":main()
