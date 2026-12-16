"""Interface comum de experiência, sem rede externa."""
import os
from pathlib import Path
from .rede import Rede

def pasta_dados(namespace):
    raiz=os.environ.get("ESPECIALISTA_DADOS")
    if raiz:return Path(raiz)/namespace
    return Path(os.environ.get("LOCALAPPDATA",str(Path.home()/".local/share")))/("Marketron."+namespace)

def rede_local(namespace):
    return Rede(pasta_dados(namespace),namespace)

def argumentos(p):
    p.add_argument("--chamada-id",help="ID estável da chamada externa para deduplicação de observações")
    p.add_argument("--exportar-experiencias",type=Path)
    p.add_argument("--resumo-rede",action="store_true")
    p.add_argument("--avaliar",nargs=2,metavar=("EVENTO","NOTA"))

def comando_rede(a,namespace):
    import json
    if not (a.exportar_experiencias or a.resumo_rede or a.avaliar):return False
    r=rede_local(namespace)
    if a.exportar_experiencias:r.exportar(a.exportar_experiencias)
    elif a.avaliar:print(json.dumps({"nova_avaliacao":r.avaliar(a.avaliar[0],int(a.avaliar[1]))}))
    else:print(json.dumps(r.resumo(),ensure_ascii=False))
    return True
