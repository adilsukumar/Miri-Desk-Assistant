"""V2 training entry point for the private GPU job."""
import hashlib
import json
import platform
import random
import time
from pathlib import Path

import peft
import torch
import transformers
from peft import LoraConfig, get_peft_model, PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

BASE = "Qwen/Qwen3-4B-Instruct-2507"
REV = "cdbee75f17c01a7cc42f958dc650907174af0554"
SYSTEM = "You are Miri. Give an accurate, warm, concise answer. Ask if essential information is missing. Never claim to have taken a device action."


def messages(q):
    return [dict(role="system", content=SYSTEM), dict(role="user", content=q)]


def encode(tok, row):
    _, q, a, follow, reply = row
    chat = messages(q) + [dict(role="assistant", content=a), dict(role="user", content=follow),
                          dict(role="assistant", content=reply)]
    ids = tok.apply_chat_template(chat, tokenize=True)
    labels = [-100] * len(ids)
    for i in (2, 4):
        start = len(tok.apply_chat_template(chat[:i], tokenize=True, add_generation_prompt=True))
        target = tok.encode(chat[i]["content"], add_special_tokens=False) + [tok.eos_token_id]
        if ids[start:start+len(target)] != target:
            raise ValueError("Unexpected assistant boundaries")
        labels[start:start+len(target)] = target
    return ids, labels


def fit(model, tok, groups, out):
    def batches(group):
        pairs = sorted((encode(tok, row) for row in group), key=lambda x: len(x[0]))
        result = []
        for offset in range(0, len(pairs), 8):
            chunk = pairs[offset:offset+8]
            n = max(len(x) for x, _ in chunk)
            x = torch.tensor([ids + [tok.pad_token_id]*(n-len(ids)) for ids, _ in chunk])
            y = torch.tensor([lab + [-100]*(n-len(lab)) for _, lab in chunk])
            result.append((x, y))
        return result

    train, valid = map(batches, groups)
    random.Random(19).shuffle(train)
    core = model.get_base_model()
    def loss(batch):
        x, y = (a.cuda() for a in batch)
        # Causal attention cannot see right padding. Only project supervised tokens.
        hidden = core.model(input_ids=x, use_cache=False).last_hidden_state[:, :-1]
        targets = y[:, 1:]
        mask = targets != -100
        logits = core.lm_head(hidden[mask]).float()
        return torch.nn.functional.cross_entropy(logits, targets[mask])

    @torch.no_grad()
    def score():
        model.eval()
        return sum(loss(b).item() for b in valid) / len(valid)

    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(params, lr=5e-5)
    before = score()
    print("Before", before, "trainable", sum(p.numel() for p in params), flush=True)
    model.train()
    for i, batch in enumerate(train, 1):
        value = loss(batch)
        if not torch.isfinite(value):
            raise ArithmeticError("Invalid loss")
        (value / 2).backward()
        if i % 2 == 0:
            torch.nn.utils.clip_grad_norm_(params, 1., error_if_nonfinite=True)
            opt.step()
            opt.zero_grad(set_to_none=True)
        if i == 1 or i % 32 == 0:
            print("Dialogues", i*8, "loss", value.item(), flush=True)
    after = score()
    if not 0 < after < float("inf"):
        raise ArithmeticError("Invalid validation")
    model.save_pretrained(out, safe_serialization=True, save_embedding_layers=False)
    return dict(training=len(groups[0]), held_out=len(groups[1]), base_loss=before,
                adapter_loss=after, steps=len(train)//2, trainable=sum(p.numel() for p in params))


def run_v2():
    torch.manual_seed(19)
    out = Path("MiriLM-V2")
    if out.exists() or not torch.cuda.is_available():
        raise RuntimeError("Requires fresh GPU run")
    start = time.perf_counter()
    groups = generate()
    assert list(map(len, groups)) == [2048, 64]
    info = dict(base=BASE, revision=REV, gpu=torch.cuda.get_device_name(0),
                python=platform.python_version(), torch=torch.__version__,
                peft=peft.__version__, transformers=transformers.__version__,
                data_sha256=hashlib.sha256(json.dumps(groups).encode()).hexdigest())
    print(info, flush=True)
    tok = AutoTokenizer.from_pretrained(BASE, revision=REV)
    base = AutoModelForCausalLM.from_pretrained(BASE, revision=REV, dtype=torch.float16,
                                               device_map={"": 0})
    config = LoraConfig(task_type="CAUSAL_LM", r=8, lora_alpha=16, lora_dropout=0.05,
                        target_modules=["q_proj", "v_proj"], layers_to_transform=list(range(24,36)))
    model = get_peft_model(base, config)
    info.update(fit(model, tok, groups, out))
    info.update(seconds=round(time.perf_counter()-start, 2), peak_bytes=torch.cuda.max_memory_allocated())
    print("Trained", info, flush=True)
    (out/"runtime.json").write_text(json.dumps(info, indent=2))
    base = model.unload()
    del model
    restored = PeftModel.from_pretrained(base, str(out), local_files_only=True).eval()
    CASES.extend(EXTRA)
    evaluate(restored, tok, out, adapter_name="MiriLM-V2")
