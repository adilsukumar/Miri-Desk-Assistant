"""GPU evaluation using the same two-turn conversations as the production routes."""
from contextlib import nullcontext
import time
from transformers import TextStreamer

class FirstText(TextStreamer):
    def on_finalized_text(self,text,stream_end=False):
        if text.strip() and self.first is None:self.first=time.perf_counter()

def evaluate(model,tok,out,adapter_name="MiriLM"):
    model.eval()
    @torch.inference_mode()
    def send(text,history):
        probe=FirstText(tok,skip_prompt=True,skip_special_tokens=True)
        probe.first=None
        torch.cuda.synchronize()
        start=time.perf_counter()
        chat=[messages(text)[0],*history,messages(text)[1]]
        ids=tok.apply_chat_template(chat,tokenize=True,add_generation_prompt=True,return_tensors="pt").to("cuda")
        ans=model.generate(input_ids=ids,attention_mask=torch.ones_like(ids),max_new_tokens=128,do_sample=False,
            streamer=probe,pad_token_id=tok.eos_token_id,use_cache=True)
        reply=tok.decode(ans[0,ids.shape[1]:],skip_special_tokens=True).strip()
        torch.cuda.synchronize()
        return dict(answer=reply,first_s=round(probe.first-start,3) if probe.first else None,
            total_s=round(time.perf_counter()-start,3),truncated=bool(ans[0,-1].item()!=tok.eos_token_id))
    rows=[]
    for name in ['Qwen-base',adapter_name]:
        with model.disable_adapter() if name=='Qwen-base' else nullcontext():
            send('Say hello in two words.',[])
            rows.extend(conversation(name,send))
            Path(out,'conversations.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False),encoding='utf8')
    print('EVALUATION COMPLETE',len(rows),flush=True)
