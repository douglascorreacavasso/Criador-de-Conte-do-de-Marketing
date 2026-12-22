import copy, json, sqlite3
from app.rede import Rede
from app.aprendizado_r05 import MemoriaR05, CONTEXTOS, ACOES
class RedeRAM(Rede):
    def __init__(self):
        self.uri='file:r05?mode=memory&cache=shared'
        self.anchor=sqlite3.connect(self.uri,uri=True)
        super().__init__('.', 'laboratorio-r05')
    def conectar(self):
        c=sqlite3.connect(self.uri,uri=True)
        c.execute('PRAGMA foreign_keys=ON')
        return c

def treino(r, prefer):
    mem=MemoriaR05(r,True)
    for perfil in CONTEXTOS:
        for i in range(6):
            for arm in ACOES:
                assert mem.observar(perfil,arm,f'sint-treino-{i:02d}',1 if arm==prefer[perfil] else -1)
    assert not mem.observar(CONTEXTOS[0],ACOES[0],'sint-treino-00',1 if ACOES[0]==prefer[CONTEXTOS[0]] else -1)
    return mem
from app.briefing import digest,criar
from app.aprendizado_r05 import rank_necessidades

def pedido(i,familia):
    nome=(familia+" sintético "+str(i)) if i%2 else ("Modelo técnico "+familia+" com instalação modular e acabamento isolante "+str(i))
    p={"tipo":"ResearchPack","schema_version":"1.0","produto":{"id":"sint-"+familia,"revisao":"1","nome":nome,"cta":"Consulte a ficha","fatos":["Carcaça com dois parafusos"]},"receitas":[{"id":a,"estado":"hipotese","versao":"1"} for a in [*ACOES,"oferta"]]}
    p["pack_id"]=digest(p)
    return {"research_pack":p,"receita_id":"demonstracao"}

def roda():
    # Preferência sintética de formato: não é conversão nem avaliação de conteúdo humano.
    prefer={"cartao_curto":"demonstracao","guia_tecnico":"educativo","ficha":"faq"}
    r=RedeRAM();mem=treino(r,prefer);before=r.resumo()
    rows=[]
    for i in range(30,48):
        perfil=CONTEXTOS[i%3]
        p=pedido(i,["suporte","calibracao","guia"][i%3]);pre=copy.deepcopy(p)
        z=rank_necessidades(p,perfil,mem)
        a,b=z["ranking"],z["baseline"]
        assert set(a)==set(b)==set(ACOES) and p==pre and z["estado"]=="rascunho"
        assert all(x["estado"]=="rascunho" for x in criar(p)["variantes"])
        custos=z["custos"]
        assert custos[a[0]]==custos[b[0]]
        alvo=prefer[perfil] if custos[prefer[perfil]]==custos[b[0]] else b[0]
        rows.append({"perfil":perfil,"cand":a,"base":b,"alvo":alvo,"absteve":z["absteve"],"custos":custos})
    p=pedido(100,"sintetico")
    try:rank_necessidades({**p,"receita_id":"oferta"},"ficha",mem);raise AssertionError("oferta restrita foi permitida")
    except ValueError:pass
    assert rank_necessidades(p,"fora",mem)["absteve"]
    assert rank_necessidades(p,"ficha",MemoriaR05(r))["absteve"]
    assert r.resumo()==before
    print(json.dumps({"treino":18,"reserva":len(rows),"experiencias":before["experiencias"],"arestas":before["arestas"],"abstencoes":sum(x['absteve'] for x in rows),"top1Nativo":sum(x["base"][0]==x["alvo"] for x in rows),"top1Candidato":sum(x["cand"][0]==x["alvo"] for x in rows),"top1RegraContextoInformado":len(rows),"penalidadeEditoraNativa":sum(x["custos"][x["base"][0]] for x in rows),"penalidadeEditoraCand":sum(x["custos"][x["cand"][0]] for x in rows),"rows":rows},indent=2,ensure_ascii=False))
if __name__=='__main__':roda()
