"""Memória contextual opt-in, com o grafo local do especialista."""
import re

class MemoriaR05:
    def __init__(self, rede, opt_in=False):
        self.rede=rede
        self.opt_in=opt_in is True

    def observar(self, contexto, acao, id_sintetico, nota):
        if not self.opt_in:return False
        if contexto not in CONTEXTOS or acao not in ACOES or type(nota) is not int or nota not in (-1,1):
            raise ValueError("Contexto, ação ou nota de laboratório inválida")
        if not isinstance(id_sintetico,str) or not re.fullmatch(r"sint-[a-z0-9-]{3,42}",id_sintetico):
            raise ValueError("Use um identificador sintético sem conteúdo privado")
        servico=PREFIX+contexto+"."+acao
        eid=self.rede.observar(servico,{"caso":id_sintetico},{"nota_sintetica":nota},
                chamada_id=PREFIX+contexto+"."+acao+"."+id_sintetico)
        return self.rede.avaliar(eid,nota)

    def pesos(self, contexto):
        if not self.opt_in or contexto not in CONTEXTOS:return {}
        try:
            r=self.rede.resumo()
            return {e["servico"].split(".")[-1]:(e["suporte"]*e["peso"])/(e["suporte"]+4)
                    for e in r["feedbacks"] if e["servico"].startswith(PREFIX+contexto+".") and e["suporte"]>=4}
        except (OSError,RuntimeError):
            return {}
PREFIX="lab-r05-criador."
CONTEXTOS=("cartao_curto","guia_tecnico","ficha")
ACOES=("faq","demonstracao","educativo")
from .briefing import criar

def rank_necessidades(pedido,perfil,memoria):
    """Ordena receitas já permitidas por restrições de formato, sem criar aprovação."""
    base=criar(pedido) # preserva validação da revisão original do ResearchPack
    packs={}
    for rec in pedido["research_pack"]["receitas"]:
        arm=rec.get("id")
        if arm not in ACOES:continue
        try:packs[arm]=criar({**pedido,"receita_id":arm})
        except ValueError:continue
    # A primeira variante é um rascunho representativo para a régua de comprimento.
    regras={"cartao_curto":(24,120),"guia_tecnico":(64,180),"ficha":(39,150)}
    t,b=regras.get(perfil,(39,150))
    def custo(arm):
        v=packs[arm]['variantes'][0]
        return (max(0,len(v['titulo'])-t)+max(0,len(v['texto'])-b),len(v['titulo'])+len(v['texto']),arm)
    baseline=sorted(packs,key=custo)
    pesos=memoria.pesos(perfil)
    # Jamais ultrapassa a melhor classe de adequação determinística.
    empatados=[a for a in baseline if custo(a)[0]==custo(baseline[0])[0]]
    ranking=sorted(empatados,key=lambda a:(-pesos.get(a,0),custo(a)))
    mover=len(ranking)>1 and all(a in pesos for a in ranking) and ranking[0]!=baseline[0] and pesos[ranking[0]]-pesos[ranking[1]]>=.15
    out=ranking+[a for a in baseline if a not in ranking] if mover else baseline
    return {"estado":"rascunho","selecionada_original":base["receita_id"],"ranking":out,
            "baseline":baseline,"absteve":not mover,"custos":{a:custo(a)[0] for a in packs},"limite":"Requer escolha e revisão humana"}
