"""Consome ResearchPack V1 e cria variantes textuais originais, sem publicação."""
import hashlib
import json

def digest(d):
    return hashlib.sha256(json.dumps(d,sort_keys=True,ensure_ascii=False).encode()).hexdigest()

def campo(obj,k,lim):
    v=obj.get(k)
    if not isinstance(v,str) or not v.strip() or len(v)>lim:raise ValueError("Campo inválido: "+k)
    return v.strip()

def criar(d):
    if not isinstance(d,dict):raise ValueError("Pedido inválido.")
    pack=d.get("research_pack")
    if not isinstance(pack,dict) or pack.get("tipo")!="ResearchPack" or pack.get("schema_version")!="1.0":
        raise ValueError("ResearchPack V1 exigido.")
    bruto={k:v for k,v in pack.items() if k not in ("pack_id","experiencia_id")}
    if pack.get("pack_id")!=digest(bruto):raise ValueError("ResearchPack alterado ou incompleto.")
    p=pack.get("produto")
    if not isinstance(p,dict):raise ValueError("Produto ausente.")
    nome=campo(p,"nome",160);pid=campo(p,"id",128);rev=campo(p,"revisao",128);cta=campo(p,"cta",160)
    fatos=p.get("fatos")
    if not isinstance(fatos,list) or not 1<=len(fatos)<=20:raise ValueError("Fatos confirmados exigidos.")
    fatos=[campo({"f":f},"f",300) for f in fatos]
    receitas=pack.get("receitas")
    if not isinstance(receitas,list) or not 1<=len(receitas)<=5 or any(not isinstance(x,dict) for x in receitas):
        raise ValueError("Receitas inválidas.")
    selecionada=[r for r in receitas if r.get("id")==d.get("receita_id")]
    if len(selecionada)!=1:raise ValueError("Selecione uma receita única.")
    r=selecionada[0];rid=r["id"]
    if r.get("estado")!="hipotese" or r.get("versao")!="1":raise ValueError("Versão de receita incompatível.")
    if rid not in ("faq","demonstracao","educativo"):
        raise ValueError("Oferta e comparação exigem condições e dados equivalentes adicionais; não gerar automaticamente.")
    f=fatos[0]
    if rid=="faq":
        propostas=[(f"O que saber sobre {nome}?",f"{f}. {cta}."),
                    (f"Informações sobre {nome}",f"{f}. {cta}."),
                    (nome,f"Quer conhecer este produto? {f}. {cta}.")]
    elif rid=="demonstracao":
        propostas=[(f"Conheça {nome}",f"{f}. {cta}."),
                    (nome,f"{f}. {cta}."),
                    (f, f"{nome}. {cta}.")]
    else:
        propostas=[(f"Saiba mais sobre {nome}",f"{f}. {cta}."),
                    (f"Antes de escolher: {nome}",f"{f}. {cta}."),
                    (nome,f"Informação do produto: {f}. {cta}.")]
    variantes=[]
    for titulo,txt in propostas:
        v={"titulo":titulo,"texto":txt,"estado":"rascunho"}
        v["id"]=digest(v)
        variantes.append(v)
    out={"tipo":"CreativePack","schema_version":"1.0","research_pack_id":pack["pack_id"],
         "produto":{"id":pid,"revisao":rev,"nome":nome},"receita_id":rid,"receita_versao":"1",
         "variantes":variantes,"estado":"rascunho","limite":"Fatos declarados pelo operador. Exige revisão e aprovação da variante; não comprova eficácia."}
    out["pack_id"]=digest(out)
    return out
