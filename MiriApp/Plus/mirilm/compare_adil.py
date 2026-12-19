"""Live tests with scripted fictional requests. Uses at most 8 free calls per model."""
from pathlib import Path
import sys, json, time, re
from bench import conversation
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import cloud,adil,quota

def run(key,route):
    public=route in cloud.PUBLIC
    if public:key=''
    last=[]
    def send(text,history):
        if quota.status(key) or adil.cooldown.get(route,0)>time.monotonic():
            return dict(error="quota or route paused",answer="",first_s=None,total_s=None)
        if public:
            if len(last)>=2:time.sleep(max(0,61-(time.monotonic()-last[-2])))
            last.append(time.monotonic())
            # Public routes receive only the current input. Embed this fictional fixture explicitly.
            if history:
                text='Previous exchange in this test conversation:\n'+'\n'.join(h['role']+': '+h['content'] for h in history)+'\nCurrent question: '+text
        start=time.perf_counter()
        marks=[]
        def emit(event):
            spoken=event.get('partial',{}).get('spoken','')
            if not marks and re.search(r'\S\s',spoken):marks.append(time.perf_counter())
        request=dict(text=text,public=public,context=True,history=history,model=route,cloud=True,depth='brief',fallback=False)
        request['_quick']=adil.direct_answer(request,adil.task_for(request))
        reply=adil.reply(request,key,emit)
        duration=time.perf_counter()-start
        answer='\n'.join(s for s in [reply.get('spoken'),reply.get('details')] if s)
        row=dict(answer=answer,selected=reply.get('model'),quick=request['_quick'],
                 first_s=round(marks[0]-start,3) if marks else (round(duration,3) if answer else None),
                 total_s=round(duration,3))
        if not answer:row['error']=reply.get('problem','no valid output')
        return row
    return conversation(route,send)

if __name__=='__main__':
    import miri

    dest=ROOT/'results'
    dest.mkdir(exist_ok=True)
    choices={'super':cloud.MODELS[1],'lightning':cloud.PLAIN[1],'glm':cloud.MODELS[0],'gemma':cloud.PLAIN[0],'laguna':cloud.PUBLIC[0],'liquid':'liquid/lfm-3-1.7b:free'}
    for name in sys.argv[1:] or ['super','lightning']:
        model=choices[name]
        target=dest/(name+'.json')
        if target.exists():continue
        key='' if model in cloud.PUBLIC else miri.load_secret()
        if not key and model not in cloud.PUBLIC:raise SystemExit("No connected OpenRouter account")
        rows=run(key,model)
        target.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
