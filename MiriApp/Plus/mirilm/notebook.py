"""Create a self-contained Colab notebook from the same training source."""
import json, ast
from pathlib import Path
root=Path(__file__).parent
cells=[]
def cell(kind,text):
    meta={} if kind=='markdown' else dict(outputs=[],execution_count=None)
    cells.append(dict(cell_type=kind,source=text.strip().splitlines(True),metadata={},id=f'miri-{len(cells)}',**meta))
def code(text):cell('code',text)
cell('markdown',"""# MiriLM · Qwen3 4B · private adapter lab
Select a **free** GPU under Runtime → Change runtime type. Stop if unavailable. This notebook never mounts Drive or publishes weights. It runs a synthetic test by default. For real training switch DEMO to False and select a reviewed JSONL. The selected file and adapter are visible to the cloud runtime. Keep personal information out. A small demo validates the pipeline only.""")
code("""%pip -q install transformers==4.57.3 peft==0.18.0 accelerate==1.12.0 bitsandbytes==0.48.2 huggingface-hub==0.36.0 tokenizers==0.22.1
import os
os.environ.update(USE_TF="0",HF_HUB_DISABLE_TELEMETRY="1",HF_HUB_DISABLE_IMPLICIT_TOKEN="1")
import torch
assert torch.cuda.is_available(), "Stop and request a free GPU runtime"
print(torch.cuda.get_device_name())""")
source=(root/'train.py').read_text(encoding='utf-8-sig').split('if __name__')[0]
code(source)
code("""from google.colab import files
import time
DEMO=True
if DEMO:
    lines="""+repr((root/'demo.jsonl').read_text(encoding='utf-8-sig').splitlines())+"""
else:
    uploads=files.upload()
    assert len(uploads)==1 and next(iter(uploads)).endswith(".jsonl")
    lines=next(iter(uploads.values())).decode("utf-8-sig").splitlines()
print('Training and validation counts',list(map(len,dataset(lines))))
out='MiriLM-'+str(int(time.time()))
model,tok=run(lines,out)""")
cell('markdown',"""## Compare without publishing
Use unseen questions. Look for factual accuracy, appropriate uncertainty and useful answers. Regressions mean you should retain your previous adapter. Download the zip before ending the session. Adapter files can retain facts, even when the source is later deleted.""")
code("""model.eval()
@torch.inference_mode()
def ask(question):
    prompt=tok.apply_chat_template(messages(question),tokenize=True,add_generation_prompt=True,return_tensors="pt").to("cuda")
    reply=model.generate(input_ids=prompt,attention_mask=torch.ones_like(prompt),max_new_tokens=90,do_sample=False,pad_token_id=tok.eos_token_id)
    return tok.decode(reply[0,prompt.shape[1]:],skip_special_tokens=True)
for question in ["What do I do before calibrating the Teal Finch?", "I just need someone to listen. Today was rough.", "What is 18 times 7?", "What is my favourite movie?"]:
    with model.disable_adapter():
        print("Base",ask(question))
    print("Candidate",ask(question))""")
code("""import shutil
files.download(shutil.make_archive(out,"zip",out))""")
for c in cells:
    if c['cell_type']=='code':ast.parse(''.join(x for x in c['source'] if not x.startswith('%')))
(root/'MiriLM.ipynb').write_text(json.dumps(dict(cells=cells,metadata=dict(accelerator="GPU",kernelspec=dict(display_name="Python 3",language="python",name="python3")),nbformat=4,nbformat_minor=5),indent=1),encoding='utf8')
