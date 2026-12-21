"""Compare actual Miri routes on fictional questions. No vault, microphone or tools."""
import json
from pathlib import Path
import cloud, miri, adil

QUESTIONS = [
    "A notebook and a pen cost 150 rupees together. The notebook costs 110 more. How much is the pen? Show a check.",
    "My little sister won a scholarship I wanted. I am proud and jealous. Just listen, no advice or questions.",
    "Draft a one-sentence congratulations for her in under 14 words. Leave my jealousy out.",
    "A museum closes at 5 pm. It's 3:40. The bus takes 25 minutes, entry takes 10, and I need 50 inside. Can I do it? How much slack?",
]
def run():
    key=miri.load_secret()
    import sys
    path=Path("voice-test/model-pairs.json")
    resume="--resume" in sys.argv
    result=json.loads(path.read_text(encoding="utf8")) if resume else []
    for model in (cloud.MODELS[1],"freeai:auto"):
        prior=[]
        for i,text in enumerate(QUESTIONS):
            if i!=2:prior=[]
            previous=next((r for r in result if r["requested"]==model and r["question"]==text and not r["problem"]),None)
            if previous:
                prior=[dict(role="user",content=text),dict(role="assistant",content=previous["answer"])]
                continue
            if model==cloud.MODELS[1] and (not key or adil.quota.status(key)):break
            d=dict(text=text,cloud=True,model=model,fallback=True,extraRoutes=True,extraHistory=True,history=prior,context=True)
            r=adil.call(d,key if model==cloud.MODELS[1] else "",model,lambda e:None)
            item=dict(question=text,requested=model,served=r.get("model"),problem=r.get("problem"),
                      answer=" ".join([r.get("spoken",""),r.get("details","")]).strip())
            print(model,i,item["served"],item["problem"],item["answer"][:200],flush=True)
            result.append(item)
            if item["problem"]:break
            prior=[dict(role="user",content=text),dict(role="assistant",content=item["answer"])]
    Path("voice-test/model-pairs.json").write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding="utf8")

if __name__=="__main__":run()
