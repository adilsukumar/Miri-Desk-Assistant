"""Passive per-process telemetry. No transcript, audio, keys or external probes."""
import time
from threading import Lock

_guard=Lock()
_data={}

def provider(model):
    for prefix,label in [('freeai:','Free.ai'),('kilo:','Kilo'),('block:','BlockRun'),
                         ('groq:','Groq'),('gemini:','Gemini'),
                         ('horde:','AI Horde'),('ovh:','OVHcloud'),('nim:','NVIDIA direct')]:
        if model.startswith(prefix):
            return label
    return 'OpenRouter'


def start(model):
    with _guard:
        row=_data.setdefault(model,dict(ok=0,failed=0,busy=0))
        row['busy']+=1
    return time.monotonic()


def finish(model,started,response):
    with _guard:
        row=_data[model]
        row['busy']-=1
        ok=bool(response.get('spoken')) and not response.get('problem')
        row['ok' if ok else 'failed']+=1
        row['state']='Answered' if ok else 'Failed'
        row['at']=int(time.time())
        row['duration']=round(time.monotonic()-started,2)
        if response.get("timeout"):
            row["slow_until"]=time.monotonic()+90
        if ok:
            row.pop("slow_until",None)
            row['served']=response.get('model',model)


def recently_timed_out(model):
    with _guard:
        return _data.get(model,{}).get("slow_until",0)>time.monotonic()


def first_answer(model,seconds):
    with _guard:
        row=_data.get(model)
        if row is not None:row["first"]=round(seconds,3)


def estimate(model,default):
    with _guard:
        # Transfer only recent delays to related routes. Old congestion expires.
        seen=[r['first'] for m,r in _data.items() if provider(m)==provider(model)
              and r.get('first') and time.time()-r.get('at',0)<180]
        return max(default,sum(seen)/len(seen)) if seen else default


def penalty(model):
    with _guard:
        # Avoid stacking concurrent calls on a slow or busy provider.
        return 4*sum(r['busy'] for m,r in _data.items() if provider(m)==provider(model))


def snapshot(cooldown,limit):
    now=time.monotonic()
    with _guard:
        rows=[]
        for model,stats in _data.items():
            left=max(0,cooldown.get(model,0)-now)
            if provider(model)=='OpenRouter' and limit:
                left=max(left,limit.get('reset',time.time()+1)-time.time())
            state='In progress' if stats['busy'] else 'Cooling down' if left else stats['state'] if stats['state']=='Answered' else 'Ready to retry'
            rows.append(dict({k:v for k,v in stats.items() if k!="slow_until"},route=model,provider=provider(model),state=state,retry=round(left)))
        return sorted(rows,key=lambda r:r.get('at',0),reverse=True)[:24]
