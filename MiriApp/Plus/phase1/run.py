import json, time, sys, http.client
from concurrent.futures import ThreadPoolExecutor
from suite import ROOT, rounds, parse
sys.path.insert(0,str(ROOT.parent))
import cloud,blockrun,quota,catalog

def send(host,path,model,messages,key=''):
    headers={'Content-Type':'application/json'}
    body=dict(model=model,messages=messages,max_tokens=3600,stream=False)
    if host=='openrouter.ai':
        if not model.endswith(':free') or not key:raise ValueError('Only free routes are supported')
        body['provider']=dict(max_price=dict(prompt=0,completion=0,request=0))
        headers['Authorization']='Bearer '+key
    elif key:raise ValueError
    if 'nvidia/' in model or host==blockrun.HOST:body['reasoning']={'enabled':False}
    c=http.client.HTTPSConnection(host,timeout=100)
    try:
        c.request('POST',path,json.dumps(body),headers)
        r=c.getresponse()
        if r.status==429:
            d=quota.limited(r,host!='openrouter.ai')
            if key:quota.remember(key,d)
            return dict(error=429,scope=d['scope'],reset=d.get('reset'))
        if r.status!=200:return dict(error=r.status)
        data=json.loads(r.read(2000000))
        ch=data['choices'][0]
        return dict(text=ch['message']['content'] or '',finish=ch['finish_reason'],served=data.get('model','unknown'))
    finally:c.close()

def run(name,host,path,model,key=''):
    out=ROOT/'runs'/name
    out.mkdir(parents=True,exist_ok=True)
    log=out/'errors.jsonl'
    if log.exists():
        last=json.loads(log.read_text().splitlines()[-1])
        if (last.get('reset') or 0)>time.time():return last.get('scope','error')
    msgs=[]
    for i,q in enumerate(rounds,1):
        dest=out/f'{i}.json'
        msgs.append(dict(role='user',content=q))
        if dest.exists():
            r=json.loads(dest.read_text(encoding='utf8'))
        else:
            if key and quota.status(key):return 'account'
            start=time.monotonic()
            try:r=send(host,path,model,msgs,key)
            except Exception as e:r=dict(error=type(e).__name__)
            r.update(requested=model,seconds=round(time.monotonic()-start,2),round=i)
            print(name,i,r.get('served'),r.get('error'),len(parse(r.get('text',''))),r['seconds'],flush=True)
            if 'error' in r:
                with (out/'errors.jsonl').open('a') as f:print(json.dumps(r),file=f)
                return r.get('scope','error')
            dest.write_text(json.dumps(r,ensure_ascii=False),encoding='utf8')
        if not r.get('text') or len(parse(r['text']))<8 or r.get('finish')=='length':return 'format'
        msgs.append(dict(role='assistant',content=r['text']))
        if i<6 and not dest.with_name(f'{i+1}.json').exists():time.sleep(2)
    return 'ok'

def router():
    import miri
    k=miri.load_secret()
    if not k:return
    free=[m['id'] for m in catalog.get('openrouter.ai','/api/v1/models') if catalog.free(m['id'],m['pricing']) and 'text' in m['architecture']['output_modalities']]
    for mid in sorted(free,key=lambda m:next((i for i,t in enumerate(['glm-5.3','gemma-4-31','ultra','intellect','lightning','gemma-4-26']) if t in m),9)):
        if mid==cloud.MODELS[1] and (ROOT/'runs/nvidia/6.json').exists():continue
        if run('or-'+mid.split('/')[1][:-5],'openrouter.ai','/api/v1/chat/completions',mid,k)=='account':break

def horde():
    for m in cloud.HORDE:
        if run('horde-'+m.split('/')[1],'oai.aihorde.net','/v1/chat/completions',m[6:])=='route':break

def ovh():
    for m in cloud.PUBLIC:
        if run('ovh-'+m[4:],cloud.OVH_HOST,'/v1/chat/completions',m[4:])=='route':break

if __name__=='__main__':
    jobs=dict(nvidia=lambda:run('nvidia','ai-gateway.kilo.ai','/api/v1/chat/completions',cloud.KILO_SUPER[5:]),
        qwen=lambda:run('freeai',*cloud.EXTRA['freeai:auto'],'auto'),
        block=lambda:run('laguna',blockrun.HOST,'/api/v1/chat/completions',blockrun.MODELS[0][6:]),
        router=router,ovh=ovh,horde=horde)
    if not sys.argv[1:]:raise SystemExit('Select providers: '+' '.join(jobs))
    with ThreadPoolExecutor(5) as pool:
        futures=[pool.submit(jobs[j]) for j in sys.argv[1:] or jobs]
        for f in futures:
            try:print(f.result(),flush=True)
            except Exception as e:print(type(e).__name__,flush=True)
