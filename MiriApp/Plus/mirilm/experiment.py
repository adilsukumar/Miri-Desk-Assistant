from pathlib import Path
import json
root=Path(__file__).parent
def read(f):return (root/f).read_text('utf-8-sig')
def cell(kind,s):
    c=dict(cell_type=kind,metadata={},source=s.strip().splitlines(True))
    if kind=='code':
        if not s.startswith('%'):compile(s,'cell','exec')
        c.update(execution_count=None,outputs=[])
    return c
script=read('train.py').split('if __name__')[0]+'\n'+read('bench.py')+'\n'+read('gpu_eval.py')
script+='\nlines='+repr([json.dumps(r,ensure_ascii=False) for r in json.loads(read('synthetic.json'))])+'\n'
script+="""
import shutil
out='MiriLM-'+str(time.time_ns())
print('GPU',torch.cuda.get_device_name(0),'train/valid',list(map(len,dataset(lines))),flush=True)
model,tok=run(lines,out)
shutil.make_archive(out,'zip',out)
evaluate(model,tok,out)
shutil.make_archive(out,'zip',out)
print('ARTIFACT',out+'.zip',flush=True)
"""
cells=[cell('markdown',"""# MiriLM • GPU experiment
Use a free Colab GPU. This runs a Qwen3 4B QLoRA experiment with fictional data, followed by four two-turn conversations on both the base and adapter. No keys, Drive or private chats. Download the ZIP before disconnecting. Timings cover text generation inside the runtime, excluding speech."""),
cell('code',"""import torch
assert torch.cuda.is_available(), 'A GPU is required'
print(torch.cuda.get_device_name(0))"""),
cell('code',"""%pip -q install transformers==4.57.3 peft==0.18.0 accelerate==1.12.0 'bitsandbytes>=0.48.2' huggingface-hub==0.36.0 tokenizers==0.22.1"""),
cell('code',"""import os,sys,subprocess
from pathlib import Path
os.environ.update(USE_TF='0',HF_HUB_DISABLE_TELEMETRY='1',HF_HUB_DISABLE_IMPLICIT_TOKEN='1',HF_HUB_DISABLE_XET='1',HF_HUB_DOWNLOAD_TIMEOUT='120')
program=r'''"""+script+"""'''
Path('run_miri.py').write_text(program,encoding='utf8')
with subprocess.Popen([sys.executable,'-u','run_miri.py'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True) as proc:
    for line in proc.stdout:
        if 'it/s]' not in line and '%|' not in line:print(line,end='',flush=True)
    if proc.wait():raise RuntimeError('See training output above')"""),
cell('code',"""from google.colab import files
files.download(str(max(Path('.').glob('MiriLM-*.zip'),key=lambda p:p.stat().st_mtime)))""")]
for i,c in enumerate(cells):c['id']='run-%d'%i
(root/'GPU-run.ipynb').write_text(json.dumps(dict(nbformat=4,nbformat_minor=5,metadata=dict(accelerator='GPU',kernelspec=dict(name='python3',display_name='Python 3',language='python3')),cells=cells),indent=1)+'\n','utf8')
compile(script,'experiment','exec')
