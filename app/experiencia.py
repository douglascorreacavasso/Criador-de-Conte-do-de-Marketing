"""Interface comum de experiência, sem rede externa."""
import os
from pathlib import Path
from .rede_grafo import RedeComGrafo

def pasta_dados(namespace):
    raiz=os.environ.get("ESPECIALISTA_DADOS")
    if raiz:return Path(raiz)/namespace
    return Path(os.environ.get("LOCALAPPDATA",str(Path.home()/".local/share")))/("Marketron."+namespace)

def rede_local(namespace):
    return RedeComGrafo(pasta_dados(namespace),namespace)

def argumentos(p):
    p.add_argument("--chamada-id",help="ID estável da chamada externa para deduplicação de observações")
    p.add_argument("--exportar-experiencias",type=Path)
    p.add_argument("--resumo-rede",action="store_true")
    p.add_argument("--avaliar",nargs=2,metavar=("EVENTO","NOTA"))
    p.add_argument("--sugerir",action="store_true",help="Próximos passos que mais deram certo")
    p.add_argument("--exportar-mnemos",type=Path,help="Grafo de aprendizado no formato do MNEMOS")

def comando_rede(a,namespace):
    import json
    if not (a.exportar_experiencias or a.resumo_rede or a.avaliar or a.sugerir or a.exportar_mnemos):return False
    r=rede_local(namespace)
    if a.exportar_experiencias:r.exportar(a.exportar_experiencias)
    elif a.avaliar:print(json.dumps({"nova_avaliacao":r.avaliar(a.avaliar[0],int(a.avaliar[1]))}))
    elif a.sugerir:print(json.dumps(r.sugerir(),ensure_ascii=False))
    elif a.exportar_mnemos:
        with a.exportar_mnemos.open("x",encoding="utf-8") as f:json.dump(r.exportar_mnemos(),f,ensure_ascii=False,indent=2)
    else:print(json.dumps(r.resumo(),ensure_ascii=False))
    return True
