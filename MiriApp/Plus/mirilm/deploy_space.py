"""Deploy only the two validated files of a MiriLM run to a new private ZeroGPU Space."""
import argparse
import json
import re
from pathlib import Path
from zipfile import ZipFile

BASE="Qwen/Qwen3-4B-Instruct-2507"
FILES=("adapter_config.json","adapter_model.safetensors")
ROOT=Path(__file__).resolve().parent/"space"

def bundle(path):
    from safetensors import deserialize
    path=Path(path)
    if path.is_dir():
        if any((path/f).is_symlink() or (path/f).stat().st_size>64*1024**2 for f in FILES):
            raise ValueError("Unexpected adapter file")
        data={f:(path/f).read_bytes() for f in FILES}
    else:
        with ZipFile(path) as z:
            data={}
            for f in FILES:
                matches=[m for m in z.infolist() if m.filename==f]
                if len(matches)!=1 or matches[0].file_size>64*1024**2:
                    raise ValueError("Expected exactly one "+f+" at the archive root")
                data[f]=z.read(matches[0])
    c=json.loads(data[FILES[0]])
    if (c.get('base_model_name_or_path')!=BASE or c.get('peft_type')!='LORA'
        or c.get('r')!=8 or set(c.get('target_modules',[]))!={'q_proj','v_proj'}
        or c.get('task_type')!='CAUSAL_LM' or c.get('modules_to_save') or c.get('auto_mapping')):
        raise ValueError('Adapter does not match the Qwen3 4B MiriLM training recipe')
    # Qwen3 4B has 36 attention layers. A and B are saved without the PEFT adapter name.
    expected={}
    layers=c.get("layers_to_transform")
    if layers is not None and layers != list(range(24,36)):
        raise ValueError("Unrecognized layer selection")
    for i in layers or range(36):
        for target,width in (('q_proj',4096),('v_proj',1024)):
            for suffix,shape in [('A',[8,2560]),('B',[width,8])]:
                key=f"base_model.model.model.layers.{i}.self_attn.{target}.lora_{suffix}.weight"
                expected[key]=shape
    tensors=deserialize(data[FILES[1]])
    actual={k:t['shape'] for k,t in tensors if t['dtype'] in ('F32','F16','BF16')}
    if actual!=expected or len(tensors)!=len(expected):
        raise ValueError('Unexpected tensor names, shapes or types')
    return {'adapter/'+k:v for k,v in data.items()}

def publish(api,name,files):
    from huggingface_hub import CommitOperationAdd,SpaceHardware
    if not re.fullmatch('[a-zA-Z0-9][a-zA-Z0-9-]{1,55}',name):
        raise ValueError("Use a new Space name on your personal account")
    repo=api.whoami()['name']+'/'+name
    api.create_repo(repo,repo_type='space',private=True,exist_ok=False,space_sdk='gradio',
                    space_hardware=SpaceHardware.ZERO_A10G)
    info=api.space_info(repo)
    runtime=api.get_space_runtime(repo)
    if info.private is not True or (runtime.requested_hardware or runtime.hardware)!=SpaceHardware.ZERO_A10G:
        raise RuntimeError("Stopped before upload. A private ZeroGPU Space is required.")
    sources={f:(ROOT/f).read_bytes() for f in ('app.py','README.md','requirements.txt','dialog.py')}
    if set(files)!={'adapter/'+f for f in FILES}:raise ValueError('Unexpected files')
    ops=[CommitOperationAdd(path_in_repo=f,path_or_fileobj=v) for f,v in {**sources,**files}.items()]
    api.create_commit(repo,operations=ops,repo_type='space',parent_commit=info.sha,
                      commit_message='Serve the reviewed MiriLM adapter')
    print('Uploaded. Check build and run a conversation before using https://huggingface.co/spaces/'+repo)
    return repo

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('adapter',help='Path to trusted Kaggle training zip or adapter directory')
    parser.add_argument('--publish-new',metavar='NAME',help='Create a new private ZeroGPU Space')
    args=parser.parse_args()
    files=bundle(args.adapter)
    if args.publish_new:
        from huggingface_hub import HfApi
        publish(HfApi(token=True),args.publish_new,files)
    else:print("Validated locally. No upload requested.")
