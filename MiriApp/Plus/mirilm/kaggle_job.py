"""Build a private Kaggle script from reviewed source and synthetic examples only."""
from pathlib import Path
import sys, json, hashlib, re
ROOT=Path(__file__).parent
def build(owner, folder, version="v1"):
    if not re.fullmatch('[a-zA-Z0-9_-]+',owner):raise ValueError('Kaggle account name required')
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=True)
    if set(p.name for p in folder.iterdir())-{'kernel-metadata.json','run.py'}:raise ValueError('Use a dedicated folder')
    def read(name):return (ROOT/name).read_text(encoding='utf-8-sig')
    if version == "v2":
        source = "\n".join([read("bench.py"), read("gpu_eval.py"), read("v2_data.py"), "", read("v2_train.py")])
        source += "\nrun_v2()\n"
    elif version == "v1":
        source=read('train.py').split('if __name__')[0]+'\n'+read('bench.py')+'\n'+read('gpu_eval.py')
        data=json.loads(read('synthetic.json'))
        assert len(data)==42 and all(r['approved'] is True for r in data)
        source+='\nlines='+repr([json.dumps(row,ensure_ascii=False) for row in data])+'\n'
        source+="""
import platform, transformers, peft, bitsandbytes
out=Path('MiriLM')
info=dict(gpu=torch.cuda.get_device_name(0),python=platform.python_version(),torch=torch.__version__,
              transformers=transformers.__version__,peft=peft.__version__,bnb=bitsandbytes.__version__,
              train_valid=list(map(len,dataset(lines))),base=BASE)
print(info,flush=True)
start=time.perf_counter()
model,tok=run(lines,out)
info['load_train_validation_s']=round(time.perf_counter()-start,2)
info['commit']=getattr(model.config,'_commit_hash',None)
info['peak_allocated_bytes']=torch.cuda.max_memory_allocated()
(out/'runtime.json').write_text(json.dumps(info,indent=2))
evaluate(model,tok,out)
"""
    else:
        raise ValueError("Unknown version")
    compile(source,'job','exec')
    script="""import os, subprocess, sys
os.environ.update(USE_TF="0",USE_FLAX="0",HF_HUB_DISABLE_TELEMETRY="1",HF_HUB_DISABLE_IMPLICIT_TOKEN="1",HF_HUB_DOWNLOAD_TIMEOUT="180",HF_HUB_DISABLE_PROGRESS_BARS="1",TOKENIZERS_PARALLELISM="false")
subprocess.run(["nvidia-smi","--query-gpu=name,memory.total","--format=csv"],check=True)
subprocess.run([sys.executable,"-m","pip","install","-q","--disable-pip-version-check","transformers==4.57.3","peft==0.18.0","accelerate==1.12.0","bitsandbytes>=0.48.2","huggingface-hub==0.36.0","tokenizers==0.22.1"],check=True)
"""+source
    compile(script,'run.py','exec')
    (folder/'run.py').write_bytes(script.encode())
    meta=dict(id=owner+'/mirilm-qwen4b-conversation-trial',title='MiriLM Qwen4B Conversation Trial',code_file='run.py',language='python',kernel_type='script',is_private=True,enable_gpu=True,enable_internet=True,dataset_sources=[],competition_sources=[],kernel_sources=[])
    if version == "v2":
        meta.update(id=owner+'/mirilm-v2-dialogues', title='MiriLM V2 Dialogues')
    (folder/'kernel-metadata.json').write_text(json.dumps(meta,indent=2))
    print('Job SHA256',hashlib.sha256(script.encode()).hexdigest())
if __name__=='__main__':build(*sys.argv[1:])
