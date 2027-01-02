"""Ensaio de UI, WAV e MP4, sem dados reais nem chamadas externas."""
import io
import json
import math
import os
import struct
import tempfile
import wave
from pathlib import Path
from playwright.sync_api import sync_playwright
from .render_video import render
from .creativepack import build, verify

ROOT = Path(__file__).resolve().parent

def tone(path, hz):
    with wave.open(str(path), "wb") as w:
        w.setparams((1, 2, 24000, 24000, "NONE", "not compressed"))
        w.writeframes(b"".join(struct.pack("<h", int(12000 * math.sin(2*math.pi*hz*i/24000))) for i in range(24000)))

def rms(data, start, end):
    a = data[2*24000*start:2*24000*end:2]
    return math.sqrt(sum(x*x for x in a)/len(a))

def main():
    evidence = ROOT / "evidencias" / "v22"
    evidence.mkdir(parents=True, exist_ok=True)
    passed=[]
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
        tmp=Path(tmp)
        a,b=tmp/"voz.wav",tmp/"trilha.wav"
        tone(a,440); tone(b,660)
        opts={"headless":True}
        if os.environ.get("CHROMIUM_PATH"): opts["executable_path"]=os.environ["CHROMIUM_PATH"]
        browser=p.chromium.launch(**opts)
        q=browser.new_page(viewport={"width":1600,"height":1000},accept_downloads=True)
        errors=[]
        q.on("pageerror",lambda e:errors.append(str(e)))
        q.goto((ROOT/"estudio.html").as_uri())
        q.locator("#rail button").filter(has_text="Fotos").click()
        q.get_by_text("Criar imagem de teste").click()
        q.get_by_label("Contraste",exact=True).wait_for()
        original=q.evaluate("layer().src")
        before=q.evaluate("draw(true);canvas.toDataURL()")
        q.evaluate("draw()")
        q.get_by_label("Contraste",exact=True).evaluate("(e)=>{e.value='140';e.dispatchEvent(new Event('change'))}")
        after=q.evaluate("draw(true);canvas.toDataURL()")
        q.evaluate("draw()")
        assert before!=after and q.evaluate("layer().src")==original
        q.get_by_text("Restaurar original").click()
        assert q.evaluate("draw(true);canvas.toDataURL()")==before
        q.evaluate("draw()")
        passed.append("foto: original preservado e restauração")
        q.locator("#rail button").filter(has_text="Vídeo").click()
        q.get_by_label("Duração da cena atual").fill("1")
        q.get_by_label("Duração da cena atual").dispatch_event("change")
        q.get_by_text("Duplicar como nova cena").click()
        q.get_by_label("Duração da cena atual").fill("2")
        q.get_by_label("Duração da cena atual").dispatch_event("change")
        assert q.evaluate("doc.pages.map(p=>p.seconds).join()")=="1,2"
        passed.append("duas cenas de 1 e 2 segundos")
        q.locator("#rail button").filter(has_text="Áudio").click()
        for i,f in enumerate([a,b],1):
            q.locator("#leftcontent input[type=file]").set_input_files(str(f))
            q.wait_for_function("(n)=>doc.audioTracks?.length===n",arg=i)
        q.get_by_label("Posição (s) trilha.wav").fill("1")
        q.get_by_label("Posição (s) trilha.wav").dispatch_event("change")
        q.get_by_label("Ganho (0–1) trilha.wav").fill("0.4")
        q.get_by_label("Ganho (0–1) trilha.wav").dispatch_event("change")
        assert q.evaluate("doc.audioTracks[1].offset")==1
        assert q.evaluate("doc.audioTracks[1].gain")==0.4
        q.wait_for_function("document.querySelectorAll('#leftcontent canvas').length===2")
        q.screenshot(path=str(evidence/"audio.png"))
        passed.append("importação, ganho, posição e ondas de duas faixas")
        with q.expect_download() as d:
            q.get_by_text("Exportar mix WAV").click()
        mix=evidence/"mix.wav";d.value.save_as(str(mix))
        with wave.open(str(mix),"rb") as w:
            assert (w.getnchannels(),w.getframerate(),w.getnframes())==(2,24000,72000)
            raw=w.readframes(w.getnframes())
        samples=struct.unpack("<"+"h"*(len(raw)//2),raw)
        assert rms(samples,0,1)>1000 and rms(samples,1,2)>500 and rms(samples,2,3)<1
        assert rms(samples,0,1)>rms(samples,1,2)
        passed.append("WAV estéreo: níveis e silêncio conferidos por amostras")
        q.locator("#leftcontent button").filter(has_text="Silenciar faixa").nth(1).click()
        with q.expect_download() as d:
            q.get_by_text("Exportar mix WAV").click()
        muted=tmp/"mute.wav";d.value.save_as(str(muted))
        with wave.open(str(muted),"rb") as w:
            raw=w.readframes(w.getnframes())
        assert rms(struct.unpack("<"+"h"*(len(raw)//2),raw),1,2)<1
        q.locator("#leftcontent button").filter(has_text="Ativar faixa").click()
        passed.append("mute real")
        with q.expect_download() as d:
            q.get_by_text("Salvar projeto").click()
        project=tmp/"projeto.json";d.value.save_as(str(project))
        q.locator("#openfile").set_input_files(str(project))
        q.wait_for_function("document.getElementById('status').textContent.includes('reaberto')")
        assert q.evaluate("doc.audioTracks.length===2 && doc.audioTracks[1].offset===1")
        passed.append("persistência de fontes e posição")
        q.locator("#rail button").filter(has_text="Vídeo").click()
        with q.expect_download() as d:
            q.get_by_text("Exportar roteiro de vídeo").click()
        roteiro=tmp/"roteiro.json";d.value.save_as(str(roteiro))
        pack=json.loads(roteiro.read_text(encoding="utf-8"))
        assert pack["schema"]=="CreativeVideo.v2" and len(pack["scenes"])==2
        video=evidence/"campanha-multipista.mp4"
        if video.exists(): video.unlink()
        info=render(roteiro,video)
        assert info["audio"] and info["seconds"]>=2.99 and info["seconds"]<=3.15 and info["codec"]=="h264"
        passed.append("roteiro V2 renderizado em MP4 com áudio")
        archive=evidence/"campanha-revisao.zip"
        if archive.exists(): archive.unlink()
        manifest=build(project,roteiro,archive,video=True)
        assert verify(archive)==manifest
        assert {f["path"] for f in manifest["files"]}=={"project/projeto.json","media/peca-01.png","media/peca-02.png","media/mix.wav","media/video.mp4"}
        assert manifest["approval_state"]=="not_reviewed" and not manifest["published"]
        passed.append("pacote ZIP multimídia completo verificado, em rascunho")
        # Verificar falhas sem deixar arquivo de saída.
        pack["scenes"][1]["duration"]=3
        invalid=tmp/"invalido.json";invalid.write_text(json.dumps(pack),encoding="utf-8")
        out=tmp/"nao-criar.mp4"
        try: render(invalid,out)
        except ValueError: pass
        else: raise AssertionError("mix incompatível aceito")
        assert not out.exists()
        passed.append("rejeição de mix com duração incompatível")
        assert not errors,errors
        passed.append("sem erros JS")
        browser.close()
    report={"passed":passed,"render":info}
    (evidence/"testes.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False))

if __name__=="__main__":main()
