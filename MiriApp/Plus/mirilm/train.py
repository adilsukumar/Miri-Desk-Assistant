"""MiriLM. Train a new adapter from the entire approved set. No uploads."""
import json, random, math, hashlib
from pathlib import Path
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training, PeftModel

BASE="Qwen/Qwen3-4B-Instruct-2507"
SYSTEM="You are Miri. Give an accurate, warm, concise answer. Ask if essential information is missing. Never claim to have taken a device action."
def messages(q):
    return [{"role":"system","content":SYSTEM},{"role":"user","content":q}]

def dataset(lines):
    pairs={}
    for line in lines:
        if not line.strip():continue
        row=json.loads(line)
        if set(row)!={"question","answer","approved"} or row["approved"] is not True:
            raise ValueError("Only approved MiriLM exports are accepted")
        q,a=row["question"],row["answer"]
        if not all(isinstance(x,str) and 0<len(x.strip())<=4000 and "<|" not in x for x in (q,a)):
            raise ValueError("Review empty, long or special-token content")
        key=" ".join(q.casefold().split())
        if key in pairs and pairs[key][1]!=a:raise ValueError("Resolve conflicting answers before training")
        pairs[key]=(q,a)
    rows=list(pairs.values())
    if len(rows)<5:raise ValueError("Need at least five unique approved examples for a smoke test")
    random.Random(17).shuffle(rows)
    k=max(1,len(rows)//5)
    return rows[k:],rows[:k]

def encode(tok,q,a):
    start=tok.apply_chat_template(messages(q),tokenize=True,add_generation_prompt=True)
    end=tok.encode(a,add_special_tokens=False)+[tok.eos_token_id]
    if len(start)+len(end)>768:raise ValueError("Shorten long examples to 768 tokens including template")
    return start+end,[-100]*len(start)+end

def adapt(base):
    return get_peft_model(base,LoraConfig(task_type="CAUSAL_LM",r=8,lora_alpha=16,
          lora_dropout=0.05,target_modules=["q_proj","v_proj"],bias="none"))

def fit(model,train,valid,out,epochs=2):
    device=model.get_input_embeddings().weight.device
    def loss(pair):
        x,y=(torch.tensor([v],device=device) for v in pair)
        return model(input_ids=x,attention_mask=torch.ones_like(x),labels=y,use_cache=False).loss
    @torch.no_grad()
    def score():
        model.eval()
        return sum(float(loss(row)) for row in valid)/len(valid)
    before=score()
    opt=torch.optim.AdamW([p for p in model.parameters() if p.requires_grad],lr=2e-4)
    for epoch in range(epochs):
        model.train()
        random.Random(epoch).shuffle(train)
        for i in range(0,len(train),4):
            block=train[i:i+4]
            opt.zero_grad(set_to_none=True)
            for pair in block:
                value=loss(pair)/len(block)
                if not torch.isfinite(value):raise ArithmeticError("Non-finite loss")
                value.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),1.)
            opt.step()
        print("Epoch",epoch+1,"complete",flush=True)
    after=score()
    if not all(map(math.isfinite,[before,after])):raise ArithmeticError("Invalid score")
    model.save_pretrained(out,safe_serialization=True,save_embedding_layers=False)
    report=dict(training=len(train),held_out=len(valid),base_loss=before,adapter_loss=after,
                review="manual comparison required" if after<before else "do not deploy")
    Path(out,"evaluation.json").write_text(json.dumps(report,indent=2))
    print(report)
    return report

def run(lines,out):
    if not torch.cuda.is_available():raise RuntimeError("Choose a free GPU runtime. CPU fallback disabled.")
    if Path(out).exists():raise FileExistsError("Use a fresh output directory")
    torch.manual_seed(17)
    train,valid=dataset(lines)
    tok=AutoTokenizer.from_pretrained(BASE)
    data=[[encode(tok,*pair) for pair in group] for group in (train,valid)]
    dtype=torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
    config=BitsAndBytesConfig(load_in_4bit=True,bnb_4bit_quant_type="nf4",
           bnb_4bit_use_double_quant=True,bnb_4bit_compute_dtype=dtype)
    base=AutoModelForCausalLM.from_pretrained(BASE,device_map={"":0},dtype=dtype,quantization_config=config)
    base.config.use_cache=False
    model=adapt(prepare_model_for_kbit_training(base,use_gradient_checkpointing=True,
          gradient_checkpointing_kwargs={"use_reentrant":False}))
    model.print_trainable_parameters()
    fit(model,*data,out)
    return model,tok

if __name__=="__main__":
    import sys
    run(Path(sys.argv[1]).read_text(encoding="utf8").splitlines(),sys.argv[2])
