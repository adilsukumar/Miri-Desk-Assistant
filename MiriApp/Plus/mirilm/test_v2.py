"""Offline checks of the V2 corpus, compiled job and two-turn assistant mask."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from unittest.mock import patch
import hashlib
import json

from bench import CASES
from kaggle_job import build
from v2_data import generate, EXTRA


class DataTest(TestCase):
    def test_split(self):
        train, valid = generate()
        self.assertEqual([len(train), len(valid)], [2048, 64])
        rows = train + valid
        self.assertEqual(len({r[1] for r in rows}), len(rows))
        self.assertEqual({r[0] for r in train}, {r[0] for r in valid})
        questions = {s for _, pair in CASES + EXTRA for s in pair}
        for group, q, a, follow, reply in rows:
            self.assertTrue(all(x.strip() for x in (q, a, follow, reply)))
            self.assertTrue(questions.isdisjoint({q, follow}))

    def test_private_build(self):
        with TemporaryDirectory() as folder:
            build("test", folder, "v2")
            meta = json.loads(Path(folder, "kernel-metadata.json").read_text())
            self.assertTrue(meta['is_private'] and meta['enable_gpu'])
            data = Path(folder, "run.py").read_bytes()
            self.assertNotIn(b"load_secret", data)
            self.assertEqual(hashlib.sha256(data).hexdigest(),
                             "a42c9b66f9b36d06b2cf2b0c4ad09fe24685ec67d20b2a0faee060f2e0d3d6e3")


class TrainingTest(TestCase):
    def test_fit_and_reload(self):
        import torch
        from peft import get_peft_model, PeftModel, LoraConfig
        from transformers import Qwen3Config, Qwen3ForCausalLM
        from v2_train import fit, encode

        class Tokenizer:
            eos_token_id = 2
            pad_token_id = 0

            def encode(self, text, **kw):
                return [3 + len(text) % 17]

            def apply_chat_template(self, chat, add_generation_prompt=False, **kw):
                tokens = []
                for row in chat:
                    tokens.extend([1, *self.encode(row["content"]), 2])
                return tokens + ([1] if add_generation_prompt else [])

        torch.manual_seed(19)
        torch.set_num_threads(2)
        tok = Tokenizer()
        rows = generate()[0][:24]
        _, labels = encode(tok, rows[0])
        self.assertEqual([i for i, label in enumerate(labels) if label != -100], [7,8,13,14])
        config = Qwen3Config(vocab_size=24, hidden_size=32, intermediate_size=64,
                             num_hidden_layers=3, num_attention_heads=4,
                             num_key_value_heads=2, head_dim=8)
        base = Qwen3ForCausalLM(config)
        model = get_peft_model(base, LoraConfig(task_type="CAUSAL_LM", r=8,
                               target_modules=["q_proj","v_proj"], layers_to_transform=[2]))
        with TemporaryDirectory() as folder, patch.object(torch.Tensor, "cuda", lambda t:t):
            report = fit(model, tok, [rows[:16], rows[16:]], Path(folder))
            self.assertEqual(report["steps"], 1)
            self.assertTrue(any(p.count_nonzero() for n,p in model.named_parameters() if "lora_B" in n))
            x = torch.tensor([[1,3,4]])
            expected = model.eval()(x).logits.detach()
            loaded = PeftModel.from_pretrained(model.unload(), folder, local_files_only=True)
            torch.testing.assert_close(loaded.eval()(x).logits, expected)


if __name__ == "__main__":
    main()
