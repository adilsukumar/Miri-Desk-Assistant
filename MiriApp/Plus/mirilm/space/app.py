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
v2=config.get("layers_to_transform")==list(range(24,36))
version="V2" if v2 else "V1"
revision="cdbee75f17c01a7cc42f958dc650907174af0554" if v2 else None
tok=AutoTokenizer.from_pretrained(BASE,revision=revision)
base=AutoModelForCausalLM.from_pretrained(BASE,revision=revision,dtype=torch.float16 if v2 else torch.bfloat16)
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
    with gr.Blocks(title=f"MiriLM {version} · private evaluation") as app:
        gr.Markdown(f"## MiriLM {version} · private evaluation\nThis tab keeps four exchanges for follow-ups. Clear the chat to start over. Answers can be wrong.")
        thread=gr.State([])
        def chat(question,turns):
            response=answer(question,json.dumps(turns))
            updated=turns+[dict(role='user',content=question),dict(role='assistant',content=response)]
            return response,updated[-8:],""
        text=gr.Textbox(label="Question",lines=2)
        result=gr.Textbox(label="Answer",interactive=False)
        ask=gr.Button("Ask Miri",variant="primary")
        send=gr.on([ask.click,text.submit],chat,[text,thread],[result,thread,text],api_visibility="private",concurrency_limit=1)
        gr.Button("Clear chat").click(lambda: ("","",[]),None,[text,result,thread],cancels=[send],api_visibility="private")
        with gr.Accordion("Independent benchmark",open=False):
            sample=gr.Textbox(label="Standalone question")
            history=gr.Textbox(label="Optional prior turns in JSON",value="[]")
            reply=gr.Textbox(label="Benchmark answer",interactive=False)
            gr.Button("Run benchmark").click(answer,[sample,history],reply,api_name="answer",concurrency_limit=1)
    app.launch()
