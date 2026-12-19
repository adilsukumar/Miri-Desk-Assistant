import tempfile
import torch
from transformers import Qwen3Config,Qwen3ForCausalLM
from train import adapt,fit,dataset,encode,PeftModel
torch.set_num_threads(2)
torch.manual_seed(17)
class Tok:
    eos_token_id=2
    def apply_chat_template(self,msgs,**kw):return [1,3,4]
    def encode(self,text,**kw):return [5,6]
assert encode(Tok(),"a","b")==([1,3,4,5,6,2],[-100,-100,-100,5,6,2])
config=Qwen3Config(vocab_size=64,hidden_size=32,intermediate_size=64,num_hidden_layers=2,
                   num_attention_heads=4,num_key_value_heads=2,head_dim=8,max_position_embeddings=64)
base=Qwen3ForCausalLM(config)
initial={n:p.detach().clone() for n,p in base.named_parameters()}
net=adapt(base)
assert all("lora_" in n for n,p in net.named_parameters() if p.requires_grad)
with tempfile.TemporaryDirectory() as out:
    report=fit(net,[encode(Tok(),"a","b")]*8,[([1,4,4,5,6,2],[-100]*3+[5,6,2])],out)
    assert any(torch.count_nonzero(p) for n,p in net.named_parameters() if "lora_B" in n)
    for n,p in base.named_parameters():
        if "lora_" not in n:assert torch.equal(initial[n.replace(".base_layer","")],p)
    other=Qwen3ForCausalLM(config)
    other.load_state_dict(initial)
    restored=PeftModel.from_pretrained(other,out)
    x=torch.tensor([[1,3,4]])
    torch.testing.assert_close(restored.eval()(x).logits,net.eval()(x).logits)
print("PASS tiny CPU Qwen3 LoRA update, base unchanged, reload equivalent")
