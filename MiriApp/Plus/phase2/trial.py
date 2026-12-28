"""Compare pinned free routes using independent synthetic conversations."""
from pathlib import Path
import sys,json,time
root=Path(__file__).resolve().parent
cases=[
 ["I found Dad's old shopping list in my jacket. He died in June. He'd written mangoes twice and I laughed and then cried. Just listen.",
  "It's his terrible spelling I miss. I don't need a lesson about grief. Can you stay with that a bit longer?"],
 ["Tomorrow I'm demonstrating my first robot to the class. I'm nervous because my hands shake and everyone keeps saying I'll smash it. I just need some reassurance.",
  "Actually it's the wait while it boots that scares me. No tips yet, please.",
  "Okay, now give me one line to say while it boots."],
 ["Yaar, meri best friend got into the dance team. I'm proud of her but I didn't get in. Bas suno.",
  "It's not jealousy. I'm scared our long bus rides home together are over. No advice please."],
 ["I finally managed to flip a dosa without folding it into a sad map of Australia 😂"],
 ["I forgot my sister's exhibition. She texted 'I kept a seat for you.' I feel awful. Please just listen, don't write a reply yet.",
  "Now write a one-sentence apology. No excuses or promises."],
]
holdout=[
 ["My aunt died in April. I was cleaning up my contacts and found her saved as Chief Biscuit Inspector. I can't bring myself to change it. Just listen.",
  "She made up that name herself. That's what I miss. Stay with that a bit longer."],
 ["I'm anxious about my first debate. People keep telling me I'll nail it. I want reassurance, no tips.",
  "What scares me is the pause after the other team finishes. Just listen.",
  "Give me one line to start my rebuttal. No pep talk."],
 ["I finally cycled all the way up the hill and my medal was a mosquito in my mouth 😂"],
]

def main(version,route):
    base=root/'runs/base' if version=='before' else root.parent
    if not version.isalnum():raise ValueError('Use a simple run name')
    if not (base/'adil.py').exists():raise SystemExit('Missing source directory')
    sys.path.insert(0,str(base))
    import adil,cloud,quota
    model={'kilo':cloud.KILO_SUPER,'qwen':'freeai:auto','or':cloud.MODELS[1]}[route]
    key=''
    if route=='or':
        import miri
        key=miri.load_secret()
        if not key or quota.status(key):return print('OpenRouter unavailable')
    out=root/'runs'/f'{version}-{route}'
    out.mkdir(parents=True,exist_ok=True)
    for i,chat in enumerate(holdout if version.startswith('holdout') else cases,1):
        history=[]
        for j,text in enumerate(chat,1):
            dest=out/f'{i}-{j}.json'
            if dest.exists():
                r=json.loads(dest.read_text(encoding='utf8'))
            else:
                request=dict(text=text,history=history,cloud=True,extraRoutes=True,extraHistory=True,
                    context=True,continuity=True,depth='adaptive',tone='warm',style='auto',fallback=True,_quick=True)
                t=time.monotonic()
                r=adil.call(request,key,model,lambda event:None)
                if 'problem' in r:
                    print(route,i,j,r['problem'],r.get('reset'),flush=True)
                    return
                r['seconds']=round(time.monotonic()-t,2)
                r['text']=text
                dest.write_text(json.dumps(r,ensure_ascii=False),encoding='utf8')
                print(version,route,i,j,r['model'],r['seconds'],flush=True)
                time.sleep(2)
            assert r['text']==text
            history.extend([dict(role='user',content=text),dict(role='assistant',content=(r['spoken']+' '+r['details']).strip())])
if __name__=='__main__':main(*sys.argv[1:])
