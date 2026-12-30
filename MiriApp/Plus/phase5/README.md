# Phase 5 · Listening and first speech

The first sentence can play while the rest of a personal reflection loads. The early path checks sentence boundaries, overlap with the current message and unsupported claims before releasing speech. It skips advice, drafts, sensitive cues and verification tasks. These checks are heuristics. A missed nuance or invented detail can still slip through. If an accepted opening plays and the rest fails, the app retains that sentence as a shortened reply without starting a second voice.

Balanced microphone detection can finish after 400 ms of silence if local recognition has already heard an addressed closing cue such as “just listen”. Further speech cancels that shortcut. Direct writing requests can leave listening mode. A draft that reverses a single known direction such as turning the volume down is held for another attempt.

## Repeat the trial

Run from MiriApp/Plus with the app dependencies, local Kokoro voice, Playwright and Edge installed. The live command uses free provider quota and sends the fictional turns and their allowed history to those providers.

1. To create a baseline, copy capture.py and probes.py into a phase5 folder in the earlier checkout and run `python phase5/capture.py before`. Copy the resulting phase5/runs/before.json to the same relative location here. The script refuses to overwrite an existing baseline.
2. Run `python phase5/probes.py` to synthesize six questions and `python voice_check.py --phase5 --live --intro --record` for the two conversations. The second starts with a fresh history. The recordings use a synthetic microphone and the app's short voice mode with longer text on screen.
3. Run `python phase5/measure.py` to inspect first spoken lines and timing from the last voiced input sample to detected browser output audio. Review the actual words alongside these numbers. A quick echo can still be a weak response.
4. Run `python phase5/viewer.py` and open phase5/runs/compare.html. Run `python phase5/test_viewer.py` for a disposable browser test.

The three votes compare the earlier text route and the current voice route on the same intended questions. Recognition, prior replies, model routing and sampling may differ. This measures the experience of using Miri. It cannot isolate a model effect or establish parity with ChatGPT. The page stores choices locally when browser storage is available. Use Save votes for a durable copy. No ratings, generated pages, recordings or personal chat history belong in Git.

## Phase 5 trial

The final full synthetic microphone run returned six NVIDIA Nemotron 3.5 Super VL answers. The two stories covered a scholarship while a friend waited for a decision, then a family radio and the memory of a parent. Both moved from listening to a writing request.

| Turn | First audible output |
| --- | ---: |
| Good news, complicated timing | 1.432 s |
| Clarifying what felt different | 1.250 s |
| Two-sentence message | 1.949 s |
| Expecting a familiar voice | 1.392 s |
| Laughing and then feeling awful | 2.442 s |
| Text to Dad | 3.370 s |

Four of six started within two seconds. The median was 1.691 s rounded. This was one warm trial on a free service with variable latency. Some openings still echoed the user, and the model inferred a familiar song without evidence. The last draft included a stray reaction tag. A new filter removes that annotation before speech. For a follow-up check, preserve the full run first, then use --only 3,4,5 on the voice command. Save that result as voice-test/phase5-retest.json and restore the complete report. The viewer's --retest option uses the complete second conversation from the new recording.

The three-turn repeat produced audio at 2.469, 1.484 and 2.244 seconds with no reaction tag. Its draft still speculated about how the parent would have reacted. The comparison uses this repeat for the second story.
