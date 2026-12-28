"""Independent CAIN R24 planning and original CAIN graph feedback; local drafts only."""
import copy,hashlib,json,os,sqlite3,subprocess
from pathlib import Path
from contextlib import closing
from .experiencia import pasta_dados

ENGINE=Path(__file__).parent/'cain24'
def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def call(script,payload):
    p=subprocess.run([os.environ.get('CAIN_NODE','node'),str(ENGINE/script)],input=json.dumps(payload,ensure_ascii=False),capture_output=True,text=True,encoding='utf8',timeout=8,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    if p.returncode:raise ValueError('CAIN declined')
    data=json.loads(p.stdout)
    if data.get('ok') is not True:raise ValueError('CAIN declined')
    return data
def connect(namespace):
    root=pasta_dados(namespace)/'cain24';root.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(root/'experience.sqlite')
    db.execute('CREATE TABLE IF NOT EXISTS receipts(receipt TEXT PRIMARY KEY,project TEXT,source TEXT,target TEXT,verdict INTEGER)')
    db.execute('CREATE TABLE IF NOT EXISTS graphs(project TEXT PRIMARY KEY,state TEXT)')
    return db
def graph_state(db,project):
    row=db.execute('SELECT state FROM graphs WHERE project=?',(project,)).fetchone()
    return json.loads(row[0]) if row else None
def feedback(namespace,receipt,verdict):
    if type(verdict) is not bool:raise ValueError('Feedback booleano exigido')
    with closing(connect(namespace)) as db,db:
        row=db.execute('SELECT project,source,target,verdict FROM receipts WHERE receipt=?',(receipt,)).fetchone()
        if not row or row[3] is not None:raise ValueError('Recibo desconhecido ou avaliado')
        project,source,target,_=row
        r=call('ccs-graph.cjs',{'action':'learn','project':project,'source':source,'target':target,'receipt':receipt,'accepted':verdict,'state':graph_state(db,project)})
        db.execute('INSERT OR REPLACE INTO graphs VALUES (?,?)',(project,json.dumps(r['state'],ensure_ascii=False)))
        db.execute('UPDATE receipts SET verdict=? WHERE receipt=?',(int(verdict),receipt))
        return r['stats']
def action(id,requires,assign):
    return {'id':id,'role':id,'requires':requires,'delta':[],'assign':assign}
def request(initial,limits,target,actions,domain,budget=2048,alternatives=3):
    q={'version':3,'goal':'plan','id':'marketing-'+digest([initial,limits,target,actions])[:16],'context':{'domain':domain,'initial':initial,'limits':limits,'target':target,'actions':actions,'horizon':16},'constraints':{'budget':budget,'alternatives':alternatives}}
    r=call('bridge-r24.cjs',{'action':'request','request':q})['result']
    if type(r.get('used')) is not int or not 0<=r['used']<=budget:raise ValueError('Orcamento invalido')
    # Independent replay, not merely trusting the planner output.
    by_id={a['id']:a for a in actions};verified=[]
    for alternative in r.get('alternatives',[]):
        state=initial[:];path=alternative.get('path')
        if not isinstance(path,list) or not 1<=len(path)<=16:continue
        for step in path:
            a=by_id.get(step)
            if a is None or not all(lo<=state[i]<=hi for i,lo,hi in a['requires']):break
            old=state[:]
            for i,v in a['assign']:state[i]=v
            if state==old or not all(0<=v<=limits[i] for i,v in enumerate(state)):break
        else:
            if state==alternative.get('state') and all(lo<=state[i]<=hi for i,lo,hi in target):
                verified.append(path)
    return verified,r['used'],r.get('route')
def remember(db,project,source,target,baseid,plan):
    receipt=digest(['CAIN-R24',project,source,target,baseid,plan])
    db.execute('INSERT OR IGNORE INTO receipts VALUES (?,?,?,?,NULL)',(receipt,project,source,target))
    return receipt
def rank(db,project,source):
    state=graph_state(db,project)
    if not state:return []
    return [x['destino'] for x in call('ccs-graph.cjs',{'action':'rank','project':project,'source':source,'state':state})['ranking'] if x['acertos']>x['erros']]
def attach(out,hypotheses,used,route):
    result=copy.deepcopy(out);result['cain24']={'engine':'R24','route':route,'used':used,'proposals':hypotheses,'status':'rascunho','scope':'hipoteses locais; nao demonstram eficacia'}
    result.pop('pack_id',None);result['pack_id']=digest(result);return result

def extend(text,base,namespace):
    out=base(text)
    if out.get('tipo')!='CreativePack':return out
    d=json.loads(text);prod=d['research_pack']['produto'];facts=[f.strip() for f in prod['fatos']]
    if len(facts)<2 or len(facts)>8 or len(set(facts))!=len(facts):return out
    # Native templates already used every fact: no unnecessary CAIN invocation.
    observed=' '.join(v['titulo']+' '+v['texto'] for v in out['variantes'])
    if all(f in observed for f in facts):return out
    project=digest([namespace,prod['id']]);source='facts'
    try:
        with closing(connect(namespace)) as db,db:
            preferred=rank(db,project,source);n=len(facts)
            indexes=list(range(n))
            if preferred:
                first=preferred[0].split(':')
                if len(first)==n and set(first)=={str(i) for i in indexes}:indexes=list(map(int,first))
            actions=[action('product',[[0,0,0]],[[0,1]])]
            for i in indexes:actions.append(action('fact_'+str(i),[[0,1,1],[i+1,0,0]],[[i+1,1]]))
            actions.append(action('cta',[[0,1,1]]+[[i+1,1,1] for i in range(n)],[[0,2]]))
            paths,used,route=request([0]*(n+1),[2]+[1]*n,[[0,2,2]],actions,'marketing-facts',4096,2)
            result=copy.deepcopy(out);hypotheses=[]
            for path in paths:
                if path[0]!='product' or path[-1]!='cta' or len(path)!=n+2:continue
                order=[int(s.split('_')[1]) for s in path[1:-1] if s.startswith('fact_')]
                if set(order)!=set(range(n)) or len(order)!=n:continue
                # Only fields already validated by the native briefing. No invented claims.
                parts=[prod['nome'].strip()]+[facts[i] for i in order]+[prod['cta'].strip()]
                variant={'titulo':prod['nome'].strip(),'texto':' · '.join(parts),'estado':'rascunho'}
                if any(v['titulo']==variant['titulo'] and v['texto']==variant['texto'] for v in result['variantes']):continue
                variant['id']=digest(variant)
                if not all(f in variant['texto'] for f in facts):continue
                rid=remember(db,project,source,':'.join(map(str,order)),out['pack_id'],path)
                result['variantes'].append(variant)
                hypotheses.append({'receipt':rid,'variant_id':variant['id'],'facts_used':len(facts),'estado':'rascunho'})
            if not hypotheses:return out
            return attach(result,hypotheses,used,route)
    except (OSError,ValueError,sqlite3.Error,subprocess.TimeoutExpired):return out
