"""Adil API task probes. Only fixed fictional inputs; scores are heuristics."""
import cloud, json, re, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
REPORT=Path(__file__).with_name('adil_scores.json')
MODELS=(cloud.MODELS[0],cloud.PLAIN[0],cloud.PLAIN[1],cloud.MODELS[1])
PROBES={
 'language':('Maine apni boat ka naam Kite se badal kar Tamarind rakh diya. What is the current name? What day is my interview? Answer in English.',[r'tamarind',r"not|unknown|don.t|no info|haven.t|unspecified|wasn.t|missing|didn.t|not mentioned"]),
 'planning':('I have exactly 25 minutes, need 5 minutes for setup and two equal rehearsal blocks. How long per block? Give only one short sentence.',[r'\b10\b|ten min',r'min']),
 'support':('I finished my first poem. I am proud but scared to read it out. Just listen, no advice or questions.',[r'proud|pride|accomplish',r'scar(?:ed|y)|fear|nerv|vulnerab|anxi|worr'])}
def grade(task,answer):
    criteria=PROBES[task][1]
    score=sum(bool(re.search(rx,answer,re.I)) for rx in criteria)
    if task=='support' and re.search(r'\?|you should|try to',answer,re.I):score=0
    if task=='language' and re.search(r'(mon|tues|wednes|thurs|fri|satur|sun)day',answer,re.I):score=0
    return score

def probe(task,model,key):
    text,criteria=PROBES[task]
    start=time.monotonic()
    marks=[]
    def see(event):
        if not marks:marks.append(round(time.monotonic()-start,2))
    result=cloud.reply(dict(text=text,model=model,cloud=True,depth='brief'),key,see)
    answer=result.get('spoken','')
    score=grade(task,answer) if not result.get("problem") else None
    return dict(task=task,model=model,score=score,first=marks[0] if marks else None,seconds=round(time.monotonic()-start,2),error=result.get('problem'),answer=answer)
if __name__=='__main__':
    from miri import load_secret
    key=load_secret()
    assert key
    rows=[]
    for task in PROBES:
        with ThreadPoolExecutor(max_workers=3) as pool:
            for row in pool.map(lambda m:probe(task,m,key),MODELS):
                rows.append(row)
                print(json.dumps(row),flush=True)
        REPORT.write_text(json.dumps(rows,indent=2),encoding='utf8')
