"""Check a private personal Space with the same fictional prompts as bench.py."""
import inspect
import json
import re
import sys
import time
from bench import conversation

def connect(name):
    from huggingface_hub import HfApi, SpaceHardware, get_token
    from gradio_client import Client
    if not re.fullmatch('[a-zA-Z0-9][a-zA-Z0-9-]{1,55}',name):raise ValueError("Invalid personal Space name")
    token=get_token()
    if not token:raise RuntimeError("Sign in locally with hf auth login first")
    api=HfApi(token=token)
    repo=api.whoami()['name']+'/'+name
    runtime=api.get_space_runtime(repo)
    if (api.space_info(repo).private is not True or runtime.hardware!=SpaceHardware.ZERO_A10G
            or runtime.stage!='RUNNING'):
        raise RuntimeError("Wait for your private ZeroGPU Space to be running")
    key="token" if "token" in inspect.signature(Client).parameters else "hf_token"
    return Client(repo,verbose=False,**{key:token})

def send(client,text,history):
    start=time.perf_counter()
    answer=client.predict(text,json.dumps(history,ensure_ascii=False),api_name='/answer')
    elapsed=time.perf_counter()-start
    if not isinstance(answer,str) or not answer.strip():raise ValueError("Empty answer")
    # The API returns a complete message. Avoid presenting network time as first-token latency.
    return dict(answer=answer,first_s=None,total_s=round(elapsed,3))

if __name__=='__main__':
    client=connect(sys.argv[1])
    conversation('MiriLM-ZeroGPU',lambda q,h:send(client,q,h))
