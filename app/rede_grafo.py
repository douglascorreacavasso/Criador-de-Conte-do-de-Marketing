"""Liga a rede de experiências ao grafo de aprendizado padrão (estado --ação--> estado).

A rede guarda as experiências; o grafo guarda acerto e erro de cada passo, sugere o próximo
e exporta para o MNEMOS. Nenhum conteúdo digitado vai para o grafo, só nomes de serviços.
"""
from contextlib import contextmanager
from pathlib import Path

from .grafo_aprendizado import GrafoAprendizado
from .rede import Rede

INICIO="inicio"
DESTINOS={"observed":"concluido","failed":"falhou","cancelled":"cancelado"}

class RedeComGrafo(Rede):
    def __init__(self,pasta,namespace):
        super().__init__(pasta,namespace)
        self.caminho_grafo=Path(pasta)/"grafo-aprendizado.sqlite"
    @contextmanager
    def grafo(self):
        g=GrafoAprendizado(self.caminho_grafo,self.namespace)
        try:yield g
        finally:g.fechar()
    @staticmethod
    def _estado_atual(g):
        """Destino do último passo gravado: é de onde o próximo passo parte."""
        arestas=g.arestas()
        return max(arestas,key=lambda a:a["ultimo"])["destino"] if arestas else INICIO
    def observar(self,servico,entrada,saida,estado="observed",origem="local",chamada_id=None):
        eid=super().observar(servico,entrada,saida,estado,origem,chamada_id)
        if estado in DESTINOS:
            try:
                with self.grafo() as g:
                    g.registrar(self._estado_atual(g),servico,f"{servico}:{DESTINOS[estado]}",
                                sucesso=estado=="observed",evento_id=eid)
            except Exception:
                pass  # o aprendizado nunca derruba a operação que já terminou
        return eid
    def avaliar(self,eid,nota):
        nova=super().avaliar(eid,nota)
        if nova:
            with self.grafo() as g:
                passo=next((e for e in g.exportar_mnemos() if e["event_id"]==eid),None)
                if passo:
                    x=passo["x"]
                    # mesma data do passo: avaliar depois não muda o estado atual
                    g.registrar(x["origem"],x["acao"],x["destino"],sucesso=nota==1,
                                evento_id="avaliacao:"+eid,quando=passo["created"])
        return nova
    def sugerir(self,limite=3):
        with self.grafo() as g:
            return g.sugerir(self._estado_atual(g),limite)
    def exportar_mnemos(self):
        with self.grafo() as g:
            return g.exportar_mnemos()
