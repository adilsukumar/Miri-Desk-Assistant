"""Private Gradio evaluation Space. Use only with your own unmodified adapter."""
import json
from dialog import dialog
from pathlib import Path
import spaces
import gradio as gr
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

BASE="Qwen/Qwen3-4B-Instruct-2507"
ROOT=Path(__file__).parent/"adapter"
if not ROOT.is_dir(): ROOT=Path(__file__).parent
if not (ROOT/"adapter_model.safetensors").is_file():
    raise RuntimeError("Add the reviewed MiriLM adapter in a private Space first.")
config=json.loads((ROOT/"adapter_config.json").read_text(encoding="utf8"))
if config["base_model_name_or_path"]!=BASE or config["peft_type"]!="LORA":
    raise ValueError("Unexpected adapter base or type")
tok=AutoTokenizer.from_pretrained(BASE)
base=AutoModelForCausalLM.from_pretrained(BASE,dtype=torch.bfloat16)
model=PeftModel.from_pretrained(base,str(ROOT),torch_device="cpu",local_files_only=True).eval().to("cuda")

@spaces.GPU(duration=45)
@torch.inference_mode()
def answer(text,history="[]"):
    try:
        chat=dialog(text,history)
    except ValueError as exc:
        raise gr.Error("Invalid message or history. Use up to four complete turns.") from exc
    x=tok.apply_chat_template(chat,return_tensors="pt",return_dict=False,add_generation_prompt=True).to("cuda")
    if x.shape[1]>2048:raise gr.Error("Shorten your question or history.")
    y=model.generate(input_ids=x,attention_mask=torch.ones_like(x),do_sample=False,
                     max_new_tokens=128,pad_token_id=tok.eos_token_id)
    return tok.decode(y[0,x.shape[1]:],skip_special_tokens=True).strip()

if __name__=="__main__":
    with gr.Blocks(title="MiriLM · private evaluation") as app:
        gr.Markdown("## MiriLM · private evaluation")
        text=gr.Textbox(label="Question",lines=2)
        history=gr.Textbox(label="Optional prior turns in JSON",value="[]")
        result=gr.Textbox(label="Answer",interactive=False)
        gr.Button("Ask Miri").click(answer,[text,history],result,api_name="answer",concurrency_limit=1)
    app.launch()
