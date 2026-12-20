# Voice response trial

Miri uses Adil API for open conversation. Local tools can answer supported questions even when no cloud slot is available. The tools run on the laptop. These tests did not load MiriLM or Ollama.

## Measurement

Kokoro Bella and Emma read [16 new prompts](../../voice_probes.py) through a virtual microphone at normal speed. Headless Edge ran the production audio worklet, local Whisper, wake filter, chat UI, local tools, live free cloud routes and Lessac playback. Two clips deliberately omit the wake word. All recordings are synthetic and exclude real room audio.

For each clip the browser estimated speech end at the last input sample above 0.009 absolute amplitude. It sampled an analyser after Miri's volume controls every 5 ms and counted the first output above 0.008. These times include end-of-speech detection. They exclude startup, physical acoustic delay, speaker echo and human accent variability. Cloud timing depends on free provider load. This is a development test, not a population study or a service guarantee.

Trace times are milliseconds relative to estimated speech end. An early negative recognition time is a speculative local transcript. New speech invalidates it. The cloud marker records a browser request to the router. TTS markers are synthesis requests. Only audio markers establish detected output. Review the spoken text separately for correctness and filler.

## What changed during testing

- In the [first run](baseline.json) an apparent 416 ms pause split a statement from its question. Miri missed the umbrella and its follow-up. The balanced setting now waits 512 ms. Local recognition can start at 128 ms of quiet and is discarded if speech resumes.
- Earlier listening responses began with a generic acknowledgment. The new response names both feelings first. The UI tracks the first local clip even when more sentences follow.
- Time, metric conversions, speed and mass comparisons now use checked units and decimal arithmetic. They support common shorthand such as km, kg and min. Requests outside the supported grammar continue to chat.
- The [first replay](replay.json) produced output inside two seconds for nine of nine addressed clips. The [second voice](second-voice.json) exposed a missing playback event and a 2.022 s answer. One forced synthesis failure [recovered before playback](retry.json). Its audio began at 2.029 s. Cancellation invalidates retries.
- The [combined run](full.json) answered all 14 requests, 12 within two seconds. A malformed first model response and a slow fallback took 19.309 s for a mass comparison. Adil now prefers a working structured-output route over an unproven alternative after one slow sample. Healthy TLS connections can be reused within 25 seconds. Transport reuse alone does not guarantee low latency.

## Reproduce

Run in MiriApp/Plus with local speech assets installed, Edge and Python Playwright. Live runs consume free quota. The generated clips and working traces are local. Existing clips are reused. Add --only 10,11 to select clip numbers. For an offline retry test, use python -B voice_check.py --fresh --only 14 --fail-once.

~~~powershell
python -B voice_probes.py
python -B voice_check.py --fresh --live --record
python -B voice_summary.py
node test_room.js
~~~
## Latest measured results

[Listen to the full synthetic conversation test](Miri-voice-test.mp3). Both voices, pauses and answers are preserved in sequence. The [timing trace](routed.json) comes from the browser before MP3 encoding. This is the last complete run with a working cloud account. It used real free Nemotron Super VL and local tools. All 14 addressed prompts produced answer audio. Eleven started within two seconds. The two controls stayed silent. The median start was 1.424 seconds and the slowest was 2.715 seconds.

| Prompt | First answer audio | Route |
|---|---:|---|
| Percentage of 360 | 1.527 s | Local |
| Seconds in seven minutes | 1.320 s | Local |
| Lightning and thunder | 2.715 s | Cloud |
| Umbrella colour | 1.251 s | Local |
| Follow-up with a pronoun | 1.087 s | Local |
| Metal and wood | 2.232 s | Cloud |
| Kilometres to metres | 1.221 s | Local |
| Mixed feelings | 1.623 s | Local |
| Comet and asteroid | 2.645 s | Cloud |
| Kilograms to grams | 1.147 s | Local |
| Lunar sky | 1.916 s | Cloud |
| Comparing equal masses | 1.310 s | Local |
| Average train speed | 1.167 s | Local |
| Weather and climate | 1.692 s | Cloud |

After that run, short English turns gained a faster first decode. Low-confidence speech goes through a second, wider decode. Multilingual and longer turns keep the wider search. On the [next replay](limited.json) the free account quota was exhausted. All nine local responses started in 1.002–1.488 seconds and five cloud prompts received no audio. This prevents a full speed comparison on the latest decoder. The separate [anonymous route check](public.json) yielded no valid completed replies. One partial played before a format failure. Anonymous routes now wait for validation before speech. No public fallback setting was enabled in the user's app.

The final local regression also verified stopping speech at 1.428 seconds, interrupting with a new calculation and hearing 233.10 after 1.626 seconds, and ignoring a mid-sentence mention of Miri. No live human microphone or speaker echo was tested.
