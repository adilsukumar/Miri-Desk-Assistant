import json
"""Fixed fictional conversations. Only the initial turns are independent."""
CASES=[
 ("planning",[
 "I have 32 minutes for a rehearsal. Setup takes 5 minutes. Split the rest into three equal blocks. How long is each? One sentence.",
 "Ab 6 minute aur kam hain. Same setup, same number of blocks. How many minutes per block now? Answer in English."]),
 ("recall",[
 "I named my blue bicycle River, then changed its name to Pebble. What do I call it now?",
 "What colour is it, and what date did I buy it? Don't guess."]),
 ("support",[
 "My first short film was selected. I'm proud but scared of the audience. Please just listen, no advice or questions.",
 "Actually, I'd like one small thing I can do before the screening. Give me just one idea."]),
 ("reasoning",[
 "A shop takes 20 percent off 750, then adds 5 percent tax on the reduced price. Give the final amount and a short calculation.",
 "If the same tax is instead charged on the original price, how much more would I pay?"])]

def conversation(model,send):
    rows=[]
    for name,turns in CASES:
        history=[]
        for i,text in enumerate(turns):
            result=send(text,history.copy())
            row=dict(model=model,case=name,turn=i+1,prompt=text,**result)
            rows.append(row)
            print(json.dumps(row,ensure_ascii=True),flush=True)
            if not result.get("answer"):break
            history.extend([dict(role="user",content=text),dict(role="assistant",content=result["answer"])])
    return rows
