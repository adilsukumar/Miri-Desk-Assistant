"""Verify a private synthetic Kaggle run, export its public metrics and package its adapter locally."""
import hashlib,json,sys
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import numpy as np
from safetensors.numpy import load
from deploy_space import bundle,FILES,BASE
from bench import CASES
ROOT=Path(__file__).resolve().parent

def check(folder, archive):
    folder,archive=Path(folder),Path(archive).resolve()
    if ROOT.parents[2] in archive.parents:raise ValueError('Place adapter archive outside the repository')
    if archive.exists():raise FileExistsError(archive)
    def read(name):return json.loads((folder/(name+'.json')).read_text('utf8'))
    runtime,evaluation,turns=map(read,['runtime','evaluation','conversations'])
    expected=[(model,name,i+1,q) for model in ['Qwen-base','MiriLM'] for name,qs in CASES for i,q in enumerate(qs)]
    if [(x['model'],x['case'],x['turn'],x['prompt']) for x in turns]!=expected:raise ValueError('Incomplete or unrecognized benchmark')
    for x in turns:
        if not x['answer'] or not 0<x['first_s']<=x['total_s']:raise ValueError('Invalid or empty answer')
    if runtime['base']!=BASE or [evaluation['training'],evaluation['held_out']]!=[34,8]:
        raise ValueError('Unexpected training recipe')
    original=bundle(folder)
    data=original['adapter/'+FILES[1]]
    tensors=load(data)
    if not all(np.isfinite(v).all() for v in tensors.values()):raise ValueError('Invalid weights')
    changed=[k for k,v in tensors.items() if 'lora_B' in k and np.count_nonzero(v)]
    if len(changed)!=72:raise ValueError('Missing updates in B matrices')
    report=dict(tensors=len(tensors),nonzero_B=len(changed),parameters=sum(v.size for v in tensors.values()),
                weights_sha256=hashlib.sha256(data).hexdigest())
    if report['parameters']!=2949120:raise ValueError('Unexpected adapter size')
    archive.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(archive,'x',compression=ZIP_DEFLATED) as z:
        for f in (*FILES,'evaluation.json','runtime.json','conversations.json'):
            z.write(folder/f,f)
        z.writestr('integrity.json',json.dumps(report,indent=2))
        z.writestr('README.txt','MiriLM synthetic QLoRA experiment\nBase: '+BASE+'\nLoad this folder with PEFT after extracting the ZIP. This archive contains adapter weights, not a standalone model. Read the benchmark before use.\n')
    if bundle(archive)!=original:raise ValueError('Reload failed')
    out=ROOT/'results'
    out.mkdir(exist_ok=True)
    for name,obj in [('runtime',runtime),('evaluation',evaluation),('conversations',turns),('integrity',report)]:
        (out/(name+'.json')).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(archive,report)

if __name__=='__main__':check(*sys.argv[1:])
