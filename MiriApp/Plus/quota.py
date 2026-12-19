"""Store only confirmed OpenRouter account cooldowns. Never save prompts or keys."""
from pathlib import Path
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import hashlib,json,os,time,threading

ROOT=Path(os.environ.get('LOCALAPPDATA',Path.home()))/'MiriPlus'
lock=threading.Lock()
cache={}

def limited(response,direct=False):
    try:
        err=json.loads(response.read(32768)).get('error',{})
        if not isinstance(err,dict):err={}
    except (ValueError,AttributeError):err={}
    headers=(err.get('metadata') or {}).get('headers',{}) if isinstance(err.get('metadata'),dict) else {}
    def value(name):
        return str(response.getheader(name) or (headers.get(name) if isinstance(headers,dict) else '') or '')
    now=time.time()
    reset=value('X-RateLimit-Reset')
    retry=value('Retry-After')
    until=0
    if reset.isdigit() and len(reset)<=16:
        until=int(reset)/(1000 if len(reset)>11 else 1)
    if retry:
        try:
            when=now+int(retry) if retry.isdigit() else parsedate_to_datetime(retry).timestamp()
            until=max(until,when)
        except (ValueError,TypeError,OverflowError):pass
    daily=not direct and 'free-models-per-day' in str(err.get('message','')).lower()
    shared=daily or (not direct and 'free-models-per-minute' in str(err.get('message','')).lower())
    out=dict(problem='Free limit reached. Try another available route.',scope='account' if shared else 'route')
    if now<until<=now+172800:out['reset']=int(until+0.999)
    limit=value('X-RateLimit-Limit')
    if daily and limit.isdigit() and len(limit)<8:
        out.update(daily=int(limit),remaining=0)
    return out

def identifier(key):
    return hashlib.sha256(key.encode()).hexdigest()[:24]

def remember(key,info):
    if info.get('scope')!='account':return
    item={k:info[k] for k in ('reset','daily','remaining') if type(info.get(k)) is int}
    tag=identifier(key)
    with lock:
        cache[tag]=dict(item,until=item.get('reset',time.time()+60))
        if 'reset' in item:
            try:
                ROOT.mkdir(parents=True,exist_ok=True)
                path=ROOT/('limit-'+tag+'.json')
                tmp=path.with_suffix('.tmp')
                tmp.write_text(json.dumps(item),'ascii')
                tmp.replace(path)
            except OSError:pass

def status(key):
    if not key:return {}
    tag=identifier(key)
    with lock:
        if tag not in cache:
            try:
                item=json.loads((ROOT/('limit-'+tag+'.json')).read_text('ascii'))
                cache[tag]={k:item[k] for k in ('reset','daily','remaining') if isinstance(item,dict) and type(item.get(k)) is int}
            except (OSError,ValueError):cache[tag]={}
        item=cache[tag].copy()
    now=time.time()
    until=item.pop('until',item.get('reset',0))
    if not now<until<=now+172800:return {}
    if item.get('reset'):
        when=datetime.fromtimestamp(until,timezone.utc).astimezone().strftime('%d %b %Y at %H:%M:%S %Z')
        item['problem']='OpenRouter free quota exhausted. Reset '+when+'. Local tools remain available.'
    else:item['problem']='OpenRouter free quota exhausted. No reset supplied. Requests paused briefly.'
    return item
