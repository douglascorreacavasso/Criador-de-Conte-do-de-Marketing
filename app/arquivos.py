"""Troca local de arquivos com limite e preservação de dados."""
import json
from pathlib import Path

MAX_BYTES=8*1024*1024

def ler_entrada(path):
    with Path(path).open("rb") as f:
        raw=f.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES:raise ValueError("Arquivo acima de 8 MiB.")
    return raw.decode("utf-8-sig")

def exportar_resultado(path,resultado):
    if not isinstance(resultado,dict):raise ValueError("Resultado inválido.")
    raw=(json.dumps(resultado,ensure_ascii=False,indent=2,allow_nan=False)+"\n").encode("utf-8")
    if len(raw)>MAX_BYTES:raise ValueError("Resultado acima de 8 MiB.")
    with Path(path).open("xb") as f:f.write(raw)

class ResultadoSessao:
    def __init__(self):
        self.limpar()
    def limpar(self):
        self.entrada=None;self.resultado=None;self.aula=True
    def guardar(self,entrada,resultado,aula):
        self.entrada=entrada;self.resultado=resultado;self.aula=aula
    def obter(self,entrada,aula):
        if self.resultado is None or self.entrada!=entrada or self.aula or aula:
            raise ValueError("Execute novamente a entrada atual em modo real antes de exportar.")
        return self.resultado
