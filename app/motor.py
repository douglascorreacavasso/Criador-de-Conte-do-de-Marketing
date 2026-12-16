import json

def processar(texto):
    d=json.loads(texto)
    if not isinstance(d,dict):
        raise ValueError("Informe um objeto JSON.")
    campos={}
    for k in ("produto","fato","cta"):
        v=d.get(k)
        if not isinstance(v,str) or not v.strip() or len(v)>300:
            raise ValueError("Campo obrigatório: "+k)
        campos[k]=v.strip()
    p,f,c=(campos[k] for k in ("produto","fato","cta"))
    return {"variantes":[{"titulo":p,"texto":f"{f}. {c}."},
        {"titulo":f,"texto":f"{p}. {c}."},
        {"titulo":c,"texto":f"{p}: {f}."}],
        "estado":"rascunho","limite":"Fatos fornecidos pelo operador; revisão humana obrigatória."}
