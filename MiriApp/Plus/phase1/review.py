"""Read local captures. A missing or ambiguous label is never scored."""
import json,random
from suite import ROOT,rounds,parse
prompts={line[0]+str(i):line[2:] for i,q in enumerate(rounds,1) for line in q.splitlines()[2:]}
answers={}
models={}
for folder in sorted((ROOT/'runs').iterdir()):
    rows=[json.loads(f.read_text(encoding='utf8')) for f in sorted(folder.glob('*.json'))]
    if not rows: continue
    models[folder.name]=' / '.join(dict.fromkeys(r['served'] for r in rows))
    answers[folder.name]={letter+str(r['round']):text for r in rows if r.get('finish')!='length' for letter,text in parse(r['text']).items()}

def blind(turn):
    names=[n for n in answers if turn in answers[n] and len(answers[n])>=36]
    random.Random('phase1-'+turn).shuffle(names)
    return names

if __name__=='__main__':
    import sys
    for n,d in answers.items():
        print(n,len(d),models[n])
    for turn in sys.argv[1:]:
        print(turn,prompts[turn])
        for i,n in enumerate(blind(turn),1):print(i,answers[n][turn])
