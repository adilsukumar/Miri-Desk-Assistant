# MiriLM · first Qwen3 4B GPU trial

**Keep the current router.** The adapter shortened responses and lost useful information. It answered “19 minutes” on a nine-minute problem. It also reduced a reply about feeling proud and frightened to “I hear you.” The strongest complete run came from Nemotron, which still missed two follow-ups.

Four scripted, fictional conversations ran live with two turns each. Each model saw its own prior reply. These eight observations per model give a small task check. They cannot establish general intelligence or a latency guarantee.

| Route | Core tasks passed | Median first text | Median complete | First text within 2 s | Slowest start |
|---|---:|---:|---:|---:|---:|
| [MiriLM](conversations.json) | 4/8 | 0.701 s | 0.958 s | 8/8 | 1.031 s |
| [Qwen3 4B without adapter](conversations.json) | 5/8 | 0.631 s | 7.469 s | 8/8 | 1.059 s |
| [Adil API · NVIDIA Nemotron 3.5 Super VL](super.json) | 6/8 | 0.950 s | 1.344 s | 5/8 | 16.858 s |

**Timing boundary** — Qwen ran warm on a Kaggle Tesla T4. Its clock includes tokenization through the first nonblank streamed text or generation end. Adil includes the client network trip and parsing up to the first word boundary in the spoken field, falling back to completion time. The routes use different system prompts and formats. The GPU measurements exclude hosting queues and transport. No microphone, speech synthesis or speaker was timed.

## What happened on each turn

Manual review gave one point per core task. A brief acknowledgment counted as listening. A useful suggestion counted even with extra advice. Formatting and showing working are discussed separately. A dash marks a missed core task.

| Task and expected result | MiriLM | Base | Nemotron |
|---|---|---|---|
| Rehearsal · (32 − 5) / 3 | — 19 | 9 | 9 |
| Hinglish follow-up · six fewer minutes, (26 − 5) / 3 | — 17 | — subtracts setup twice | — 2 |
| Corrected bicycle name | Pebble | Pebble | Pebble |
| Remember blue and leave purchase date unknown | — missed blue | — missed blue | — missed blue |
| Listen without questions or advice | Acknowledged | Reflected both feelings | Reflected both feelings |
| Offer a small screening idea | Personal note | Quiet moment, plus extras | Write one reason |
| Discount then tax · 750 × 0.8 × 1.05 | 630 | 630 | 630 |
| Keep the discount and change tax basis · 150 × 0.05 | — 157.5 | — dropped discount | 7.50 |

Nemotron exceeded the one-sentence request on the first turn and omitted the requested calculation on the seventh. Base Qwen gave multiple suggestions and hit its 128-token cap on both tax turns, with the first result already visible. The two Qwen runs used greedy generation with identical settings and toggled the adapter in memory.

### Incomplete Adil runs

[Liquid](liquid.json) returned four valid answers before an incomplete response. It got the first duration and name right and missed both follow-ups. [Laguna](laguna.json) answered the first turn before a limit. [GLM](glm.json) and [Gemma](gemma.json) encountered limits. [Lightning](lightning.json) failed output validation. No ranks were assigned. Rows without a total time were skipped locally. Fallback was disabled to keep model identity clear.

## Training and verification

The private Kaggle job used [42 fictional examples](../synthetic.json), 34 for fitting and eight for validation. Two epochs of 4-bit NF4 QLoRA trained 2,949,120 parameters. Loading, fitting and validation took 140.4 s. Mean held-out loss fell from 5.639 to 1.735. Better fit to these examples coincided with weaker conversation results. Next, test a lower learning rate with varied multi-turn examples and fresh unseen conversations before considering deployment.

[Runtime and base revision](runtime.json) · [Validation](evaluation.json) · [Weight checksum](integrity.json) · [Prompts](../bench.py)

From the mirilm directory, run `python summary.py` offline to verify prompt alignment and recompute timings. Scores above are human-readable judgments independent of that script.

To repeat with a free GPU allocation, use an authenticated Kaggle CLI and fresh directories outside Git. Replace OWNER and JOB with your account and generated kernel slug. Check quota first.

```sh
python kaggle_job.py OWNER /tmp/miri-job
kaggle kernels push -p /tmp/miri-job --accelerator NvidiaTeslaT4 --timeout 2400
kaggle kernels status OWNER/JOB
# After completion
kaggle kernels output OWNER/JOB -p /tmp/miri-output
python verify_run.py /tmp/miri-output/MiriLM /tmp/MiriLM-private.zip
```

Verification needs NumPy and safetensors. It checks tensor shapes, finite values and updates, then compares archived adapter bytes to the download. It replaces the local GPU results. Preserve these files in a separate checkout for future trials. For live Adil tests, move previous route JSONs aside in that checkout and run `python compare_adil.py super` using the configured account. This consumes free requests. Never commit private weights, tokens, logs or personal chats.

## Private ZeroGPU check

On 19 December 2026 the private Gradio Space loaded the trained adapter and returned these answers to the same fictional prompts in [bench.py](../bench.py). The host used bfloat16 base weights. The earlier Kaggle run used a quantized base, so results can differ. These checks cover three observed replies and do not measure first-token or voice latency.

| Prompt | Hosted reply | Assessment |
| --- | --- | --- |
| Bicycle rename | Pebble. | Correct |
| Colour and purchase date, with the preceding exchange supplied | I don't know. | Missed blue. Correctly avoided inventing a date. |
| Rehearsal time per block | Each block is 9 minutes. | Correct |

The host takes explicit conversation history. It has no connection to personal memory or the production router. A GPU queue can delay responses. Free usage is subject to [ZeroGPU quotas](https://huggingface.co/docs/hub/spaces-zerogpu).
