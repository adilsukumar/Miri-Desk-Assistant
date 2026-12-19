"""CPU-only conversation trial on a separate small, pretrained model and fictional data."""
import sys, tempfile
from pathlib import Path
import torch
from train import AutoModelForCausalLM, AutoTokenizer, adapt, dataset, encode, fit, messages

def trial(path):
    torch.set_num_threads(2)
    torch.manual_seed(17)
    tok=AutoTokenizer.from_pretrained(path,local_files_only=True)
    base=AutoModelForCausalLM.from_pretrained(path,local_files_only=True)
    net=adapt(base)
    rows=dataset(Path(__file__).with_name('demo.jsonl').read_text(encoding='utf8').splitlines())
    with tempfile.TemporaryDirectory() as tmp:
        fit(net,*[[encode(tok,*p) for p in split] for split in rows],tmp,epochs=3)
        net.eval()
        @torch.inference_mode()
        def talk(dialog):
            x=tok.apply_chat_template(dialog,tokenize=True,add_generation_prompt=True,return_tensors="pt")
            y=net.generate(input_ids=x,attention_mask=torch.ones_like(x),max_new_tokens=48,
                           do_sample=False,pad_token_id=tok.eos_token_id)
            return tok.decode(y[0,x.shape[1]:],skip_special_tokens=True)
        for q,follow in [('Where should my Teal Finch go before calibration?', 'What if I hold it in my hand?'),
                         ('I am nervous about my exam tomorrow.', 'I wanted someone to listen, please.'),
                         ('What is 18 times 7?', 'Please check the multiplication.')]:
            d=messages(q)
            with net.disable_adapter():
                print('Before:',talk(d),flush=True)
            a=talk(d)
            print('User:',q,'\nCandidate:',a,flush=True)
            print('User:',follow,'\nCandidate:',talk(d+[dict(role='assistant',content=a),dict(role='user',content=follow)]),flush=True)

if __name__=='__main__':trial(sys.argv[1])
