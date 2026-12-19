"""Private Gradio evaluation Space. Use only with your own unmodified adapter."""
import json
from pathlib import Path
import spaces
import gradio as gr
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

BASE="Qwen/Qwen3-4B-Instruct-2507"
ROOT=Path(__file__).parent/"adapter"
if not (ROOT/"adapter_model.safetensors").is_file():
    raise RuntimeError("Add the reviewed MiriLM adapter in a private Space first.")
config=json.loads((ROOT/"adapter_config.json").read_text(encoding="utf8"))
if config["base_model_name_or_path"]!=BASE or config["peft_type"]!="LORA":
    raise ValueError("Unexpected adapter base or type")
tok=AutoTokenizer.from_pretrained(BASE)
base=AutoModelForCausalLM.from_pretrained(BASE,dtype=torch.bfloat16)
model=PeftModel.from_pretrained(base,str(ROOT),local_files_only=True).eval().to("cuda")

@spaces.GPU(duration=45)
@torch.inference_mode()
def answer(text):
    if not text.strip() or len(text)>2000 or "<|" in text:
        raise gr.Error("Enter a short question in plain text.")
    dialog=[{"role":"system","content":"You are Miri. Give an accurate, warm, concise answer. Ask if essential information is missing. Never claim to have taken a device action."},
            {"role":"user","content":text}]
    x=tok.apply_chat_template(dialog,return_tensors="pt",add_generation_prompt=True).to("cuda")
    if x.shape[1]>1024:raise gr.Error("Shorten your question.")
    y=model.generate(input_ids=x,attention_mask=torch.ones_like(x),do_sample=False,
                     max_new_tokens=128,pad_token_id=tok.eos_token_id)
    return tok.decode(y[0,x.shape[1]:],skip_special_tokens=True)

if __name__=="__main__":
    gr.Interface(answer,"text","text",title="MiriLM · private evaluation",flagging_mode="never").launch()
