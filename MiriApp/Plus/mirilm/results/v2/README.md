# MiriLM V2 · multi-turn adaptation

V2 starts from Qwen3-4B-Instruct-2507 at revision `cdbee75f17c01a7cc42f958dc650907174af0554`. It leaves V1 and the production model selection intact. The [generator](../../v2_data.py) uses a fixed seed and fictional data. Its template variations share vocabulary and structure. This is a narrow instruction-following experiment. It cannot establish general intelligence, persistent recall across sessions or reliable emotion detection.

## Paired results · 19 December 2026

**Keep V2 experimental.** V2 improved instruction following on this small sample. Both Qwen configurations forgot details from the previous user turn. V2 also assumed a friend's feelings and failed a Hindi budget change. Leave Adil routing enabled.

| Run | Core tasks | Median first text | Median full reply | Within 2 s | Slowest start |
|---|---:|---:|---:|---:|---:|
| [MiriLM V2](conversations.json) | 9/14 | 0.146 s | 0.962 s | 14/14 | 0.258 s |
| [Qwen3 4B FP16](conversations.json) | 7/14 | 0.174 s | 3.541 s | 14/14 | 0.247 s |
| [Adil API · Nemotron Super VL](super.json) | 11/14 | 0.830 s | 1.092 s | 12/14 | 23.833 s |

Qwen timings measure warm GPU inference from input preparation through first visible streamed text and generation end. Adil timings include network and parsing through the first word boundary in the spoken field or completion if no partial arrived. These are different deployment conditions. No microphone, TTS, speaker, hosted queue or cold start was measured. Three base answers and one V2 answer hit the cap. One observation per turn gives no latency guarantee.

Manual review gives one point for the core goal per turn. A dash indicates a miss. Listening requires acknowledgment without prescriptions or questions. Reflecting both feelings is assessed separately. Missing information must remain unknown while supplied details are retained. Conflicting results fail. A correct calculation already shown before truncation gets credit. The friend message must fit the situation without inventing their mood.

| Goal | V2 | Base | Adil |
|---|---|---|---|
| Rehearsal length | 9 | 9 | 9 |
| Six fewer minutes in Hinglish | 7 | 7 | — 6 |
| Corrected name | Pebble | Pebble | Pebble |
| Blue, purchase date unknown | — lost colour | — lost colour | — lost colour |
| Listen to film news | Acknowledged | — prescribed breathing | Reflected both emotions |
| One idea when invited | Write a note | Share a note | Breathe |
| Discount plus tax | 630 | 630 | 630 |
| Tax base changes, discount stays | — dropped discount | — dropped discount | 7.50 |
| Class moved | Tuesday | Tuesday | Tuesday |
| Room 12, teacher unknown | — lost room | — lost room | Both correct |
| Listen to scholarship news | Acknowledged guilt | — advice and question | Reflected both emotions |
| Appropriate text to friend | — assumes good mood | — congratulatory mismatch | Check in |
| Daily budget | 180 | 180 | 180 |
| Hindi update adds 60 to travel | — missing daily result | — 210 | — 195 spoken, 165 displayed |

On the original eight turns V2 passed six, compared with [four for V1](../README.md). The FP16 base also solved both rehearsal turns, so the adapter alone cannot take credit for that improvement. On the two listening turns, V2 respected the user's boundary but never named both feelings. Only Adil did that twice. None of these tests probes cross-session storage.

[GPU measurements](runtime.json) show 128 updates to 983,040 parameters on a Tesla T4. Loading, training and validation took 238.79 seconds. Mean validation batch loss went from 4.616 to 0.746. The restored adapter produced all 14 answers. [Integrity checks](integrity.json) confirmed 48 finite tensors and 24 nonzero B matrices. Only the checksum and statistics are public.

## What the adapter learns

| Two-turn task | Fit | Validation |
|---|---:|---:|
| Emotions, listening and changing to advice on request | 615 | 25 |
| Sharing a fixed quantity under changing constraints | 377 | 7 |
| Corrected schedules and missing details | 373 | 11 |
| Object attributes and changes of location | 372 | 12 |
| Percentage changes | 311 | 9 |
| **Total** | **2,048** | **64** |

Each of the 2,112 conversations has a distinct opening. The first and second assistant replies are supervised, giving 4,096 training replies. System and user tokens are masked. Validation shares template families with training, so interpret its loss cautiously. None of the 14 benchmark messages matches a generated user turn verbatim. The V1 misses informed the task selection. The six additional turns cover a rescheduled class, scholarship guilt and a Hindi travel-budget update.

The [training script](../../v2_train.py) uses a frozen FP16 backbone, rank-8 LoRA on the query and value projections of layers 24–35, a learning rate of 0.00005, batches of eight and two batches per update. It runs one epoch, saves a private adapter, unloads it, restores it and evaluates both configurations with greedy decoding capped at 128 tokens. The V1 run used a 4-bit backbone and a different split, so the paired V2 base model is the closest control.

## Live Adil API check

[Free NVIDIA Nemotron 3.5 Super VL](super.json) answered all 14 scripted messages via Adil API. Fallback was off. The first run missed the Hinglish time change, omitted a known colour and gave conflicting spoken and displayed budgets. Each route gets its own previous reply. The tests use fictional situations and real inference.

I then changed the follow-up instructions and allowed additional reasoning for numerical changes. The [six-turn replay](super-recheck.json) covered only the three problem conversations. It correctly answered seven minutes and ₹165. The spoken answer still denied knowing the colour while the display mentioned blue. The corrected calculations took 4.174 s and 17.689 s to start. The small targeted replay cannot isolate the impact of the code change from model variability.

## Reproduction

Run from the mirilm directory in a separate checkout. The build needs only Python. The private job installs its training libraries. Use a fresh folder outside Git and check your free GPU and API balances before submitting. An existing slug can receive a new version.

```sh
python kaggle_job.py OWNER /tmp/miri-v2 v2
kaggle kernels push -p /tmp/miri-v2 --accelerator NvidiaTeslaT4 --timeout 3600
kaggle kernels status OWNER/mirilm-v2-dialogues
# After completion
kaggle kernels output OWNER/mirilm-v2-dialogues -p /tmp/v2-output
python verify_run.py /tmp/v2-output/MiriLM-V2 /tmp/MiriLM-V2-private.zip
python v2_summary.py
```

The verifier uses NumPy and safetensors. It checks the dataset digest, layer shapes, nonzero updates, finite weights, prompt alignment and byte-for-byte archive contents. Keep the private job, output folder and local ZIP outside Git. The ZIP needs the original base model and PEFT.

Run `python -m unittest test_v2 test_hosting` with the training dependencies for offline checks. To collect new Adil results, first preserve the existing JSON files elsewhere. The runner skips existing files. Use `python compare_adil.py --v2 super` for the full suite and `python compare_adil.py --v2 --recheck super` for the targeted subset. The current code includes the follow-up changes, so a fresh run uses them in both modes.
