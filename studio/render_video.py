"""Render CreativeVideo.v1 offline via installed FFmpeg; no external calls."""
import argparse, base64, json, pathlib, shutil, subprocess, tempfile, struct, os, wave

def render(source, output, audio=None):
    source, output = pathlib.Path(source), pathlib.Path(output)
    if output.suffix.lower() != '.mp4' or output.exists(): raise ValueError('Saída deve ser MP4 inexistente.')
    if source.stat().st_size > 150*1024*1024: raise ValueError('Roteiro maior que 150 MiB.')
    p=json.loads(source.read_text(encoding='utf-8-sig'))
    if p.get('schema') == 'CreativeVideo.v2':
        if audio is not None: raise ValueError('V2 já contém mix; não combine com --audio.')
        prefix = 'data:audio/wav;base64,'
        data = p.get('audioMix')
        if not isinstance(data, str) or not data.startswith(prefix) or len(data)>40_000_000:
            raise ValueError('Mix WAV inválido ou acima do limite.')
        scenes=p.get('scenes')
        if not isinstance(scenes,list) or not 1<=len(scenes)<=20 or any(not isinstance(s,dict) or type(s.get('duration')) is not int or not 1<=s['duration']<=15 for s in scenes):
            raise ValueError('Cenas ou duração inválidas.')
        raw = base64.b64decode(data[len(prefix):], validate=True)
        with tempfile.TemporaryDirectory() as td:
            root=pathlib.Path(td); mix=root/'mix.wav'; mix.write_bytes(raw)
            with wave.open(str(mix), 'rb') as wv:
                if (wv.getnchannels(),wv.getsampwidth(),wv.getframerate()) != (2,2,24000):
                    raise ValueError('Mix deve ser PCM estéreo 24 kHz/16-bit.')
                expected=sum(s['duration'] for s in p['scenes'])*24000
                if wv.getnframes()!=expected or len(wv.readframes(expected))!=expected*4:
                    raise ValueError('Duração ou integridade do mix incompatível.')
            p['schema']='CreativeVideo.v1'; p.pop('audioMix'); p.pop('audioInfo',None)
            roteiro=root/'roteiro.json'; roteiro.write_text(json.dumps(p),encoding='utf-8')
            info=render(roteiro,output,mix);info['schema']='CreativeVideo.v2';return info
    if p.get('schema')!='CreativeVideo.v1': raise ValueError('Esquema incompatível.')
    w,h=p['width'],p['height']; scenes=p['scenes']
    if (w,h) not in [(1080,1080),(1080,1350),(1080,1920),(1920,1080)] or not 1<=len(scenes)<=20: raise ValueError('Formato ou número de cenas inválido.')
    ff=shutil.which('ffmpeg'); probe=shutil.which('ffprobe')
    if not ff or not probe: raise RuntimeError('Instale FFmpeg e FFprobe no PATH.')
    def run(args): subprocess.run([ff,'-nostdin','-hide_banner','-loglevel','error','-y',*args],check=True,timeout=300)
    with tempfile.TemporaryDirectory() as td:
        root=pathlib.Path(td); entries=[]; total=0
        for i,s in enumerate(scenes):
            sec=s['duration']; data=s['image']; prefix='data:image/png;base64,'
            if type(sec) is not int or not 1<=sec<=15 or not data.startswith(prefix): raise ValueError('Cena inválida.')
            raw=base64.b64decode(data[len(prefix):],validate=True)
            if len(raw)>20*1024*1024 or raw[:8]!=b'\x89PNG\r\n\x1a\n' or raw[12:16]!=b'IHDR': raise ValueError('PNG inválido.')
            iw,ih=struct.unpack('>II',raw[16:24]);
            if (iw,ih) not in [(1080,1080),(1080,1350),(1080,1920),(1920,1080)]: raise ValueError('Dimensões PNG inválidas.')
            src=root/f'{i}.png'; src.write_bytes(raw); clip=root/f'{i}.mp4'
            run(['-loop','1','-framerate','30','-i',str(src),'-t',str(sec),'-vf',f'scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1','-an','-c:v','libx264','-threads','2','-preset','fast','-crf','20','-pix_fmt','yuv420p',str(clip)])
            entries.append(f"file '{clip.name}'\n"); total+=sec
        manifest=root/'concat.txt'; manifest.write_text(''.join(entries),encoding='ascii'); joined=root/'joined.mp4'
        run(['-f','concat','-safe','1','-i',str(manifest),'-c','copy',str(joined)])
        final=root/'final.mp4'
        if audio:
            run(['-i',str(joined),'-i',str(pathlib.Path(audio).resolve()),'-map','0:v:0','-map','1:a:0','-af','apad','-t',str(total),'-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',str(final)])
        else: run(['-i',str(joined),'-c','copy','-movflags','+faststart',str(final)])
        info=json.loads(subprocess.check_output([probe,'-v','error','-show_streams','-show_format','-of','json',str(final)],timeout=30))
        stream=next(s for s in info['streams'] if s['codec_type']=='video'); actual=float(info['format']['duration'])
        if (stream['width'],stream['height'])!=(w,h) or abs(actual-total)>.15: raise RuntimeError('Validação do vídeo falhou.')
        if audio and not any(s['codec_type']=='audio' for s in info['streams']): raise RuntimeError('Áudio ausente.')
        with output.open('xb') as dest, final.open('rb') as f: shutil.copyfileobj(f,dest)
        return {'width':w,'height':h,'seconds':actual,'codec':stream['codec_name'],'audio':bool(audio),'scenes':len(scenes)}
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__); a.add_argument('roteiro'); a.add_argument('saida'); a.add_argument('--audio',help='Trilha local autorizada, opcional'); args=a.parse_args()
    try: print(json.dumps(render(args.roteiro,args.saida,args.audio),ensure_ascii=False))
    except Exception as e: a.exit(1,f'Falha: {e}\n')
