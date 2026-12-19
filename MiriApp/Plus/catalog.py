"""Public metadata only. Discovery never receives a conversation or a key."""
import http.client
import json
import re
import time
from pathlib import Path
from decimal import Decimal, InvalidOperation

PATH=Path(__file__).with_name('model_directory.json')
NIM='nim:'
rows=[]
if PATH.exists():
    try:rows=json.loads(PATH.read_text('utf8'))['models']
    except (ValueError,KeyError):pass

def get(host,path):
    c=http.client.HTTPSConnection(host,timeout=15)
    try:
        c.request('GET',path,headers={'User-Agent':'Miri-Adil/1.0'})
        r=c.getresponse()
        if r.status!=200:raise OSError(r.status)
        return json.loads(r.read(12000000))['data']
    finally:c.close()

def free(model,pricing):
    if not model.endswith(':free') or model.startswith(('~','scaledown/')):return False
    try:
        return all(Decimal(str(pricing.get(k,'-1' if k in ('prompt','completion') else '0')))==0
                   for k in ('prompt','completion','request','internal_reasoning'))
    except InvalidOperation:return False

def refresh():
    global rows
    entries=[]
    for m in get('openrouter.ai','/api/v1/models'):
        a=m.get('architecture',{})
        if not all('text' in a.get(k,[]) for k in ('input_modalities','output_modalities')):continue
        mid=m['id']
        if not re.fullmatch(r'[\w~.:/-]+',mid):continue
        entries.append(dict(id=mid,name=m.get('name',mid),ctx=m.get('context_length',0),
                            route='pool' if mid=='openrouter/free' else 'free' if free(mid,m['pricing']) else 'reference',
                            schema='structured_outputs' in m.get('supported_parameters',[])))
    if not entries:raise ValueError('Empty directory')
    try:
        for m in get('integrate.api.nvidia.com','/v1/models'):
            mid=m['id']
            if not re.match(r'^(qwen/qwen|moonshotai/kimi|minimaxai/minimax|z-ai/glm|google/gemma|nvidia/nemotron-3|stepfun-ai/step)',mid):continue
            if re.search('embed|decision',mid):continue
            entries.append(dict(id=NIM+mid,name=mid,ctx=0,route='developer',schema=False))
    except (OSError,ValueError,KeyError,http.client.HTTPException):
        entries.extend(r for r in rows if r['route']=='developer')
    tmp=PATH.with_suffix('.new')
    tmp.write_text(json.dumps(dict(updated=int(time.time()),models=entries),ensure_ascii=False),'utf8')
    tmp.replace(PATH)
    rows=entries

def eligible(mid):
    return next((r for r in rows if r['id']==mid and (
        r['route']=='free' and mid.endswith(':free') or r['route']=='developer' and mid.startswith(NIM))),None)

if __name__=='__main__':
    from collections import Counter
    refresh()
    print(Counter(x['route'] for x in rows))
    print([r['id'] for r in rows if r['route']=='free'])
