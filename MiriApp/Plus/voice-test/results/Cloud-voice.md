# Live cloud voice tests with OpenRouter disconnected

The same six synthetic voice clips went through the real Edge microphone pipeline, local Whisper recognition, Adil Auto, live AI services and local Lessac voice synthesis. No saved OpenRouter key, direct NVIDIA key, scripted dialogue or Wikipedia answer contributed to the two complete runs. Each pair started with empty chat history. The follow-up included the two shared messages from its first turn.

| Question | Before | After |
|---|---:|---:|
| Why can a fan fail to cool a sealed greenhouse? | 19.359 s | 2.672 s |
| What changes when the outdoor air is hotter? | 17.906 s | 1.605 s |
| How do I talk to a friend after getting promoted over her? | 6.126 s | 2.198 s |
| Shorten the advice to one message | 5.061 s | 1.902 s |
| Average speed for equal distances at 30 and 60 km/h | 6.690 s | 1.663 s |
| Change to equal time at those speeds | 4.408 s | 1.694 s |
| **Median** | **6.408 s** | **1.798 s** |

The [first complete run](cloud-before.json) used BlockRun for two NVIDIA Nemotron Super answers and Free.ai for four Qwen answers. BlockRun reported Super even on a Lightning request. Two BlockRun rate limits led to successful Free.ai fallback. The [optimized run](cloud-after.json) used Free.ai for all six turns. Its endpoint reported Qwen/Qwen3-30B-A3B-Instruct. These are provider-reported labels. Free.ai streamed the first sentence while the rest loaded. For the equal-distance question, audio began at 1.663 seconds and the full provider request took 9.313 seconds.

The test measures the last input sample above the silence threshold to the first non-silent output after the app volume control. Edge ran with muted physical playback and a virtual microphone. Only the introduction was spoken. The full replies are in the traces. Per-turn approval was disabled for these fictional prompts. Model choice, load, speech recognition, network conditions and the code changed between runs. Two complete runs cannot isolate each change or guarantee these timings.

## What the answers got right and wrong

- The model distinguished circulating air from removing heat. Its second opening addressed cooler outside air even though the prompt said hotter. The explanation then addressed hotter air and suggested shading. The transcript also substituted “What” for “Would”.
- The first run drafted “I love you” without a request. After the drafting instructions changed, the new one-sentence message referenced the promotion and friendship without that assumption.
- The model correctly calculated 40 km/h for equal distances and 45 km/h for equal time. Its worked examples used 120 km in three hours and 90 km in two hours respectively.

## Earlier failures

The [first BlockRun-only pass](cloud-block-first.json) had two audible responses out of six. One was off topic because a previous wake phrase was lost. Three inputs split around sentence breaks and another hit a rate limit. Balanced mode now preserves pauses up to about 0.75 seconds in longer questions. The [Free.ai and Kilo pass](cloud-extra-first.json) had zero audio replies. Free.ai returned HTTP 402 and Kilo returned 429. No paid retries occurred. A separate startup attempt timed out before any audio was submitted. The model startup allowance was increased independently of the benchmark clock. Kilo did not return a successful live answer in these trials.

## Reproduce

Run from MiriApp/Plus with the desktop voice assets, Edge and Playwright installed. These commands send the fictional prompts and their paired context to enabled third-party services. The audit checks model metadata, history size, the spoken text prefix and audible output. It cannot grade semantic accuracy.

~~~powershell
python -B voice_probes.py
python -B voice_check.py --fresh --only 24,25,26,27,28,29 --block --extra --pairs --intro --record
python -B voice_ai_audit.py
python -B voice_ai_audit.py voice-test/results/cloud-before.json voice-test/results/cloud-after.json
~~~
