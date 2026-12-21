# Miri voice checks with free providers

Six new synthetic voice clips went through a virtual microphone in Edge, local transcription, Adil Auto, live cloud generation and local Lessac speech. Each pair starts a new chat. The second turn may use shared history. No stored memories or personal recordings were used. The test enables the selected backup histories for these fictional exchanges. Audio onset is the first measured output signal after the voice volume control, relative to the end of input. Display time is the completed chat bubble. Physical speaker, room acoustics and robot screen latency are unmeasured.

## What failed during tuning

- [Initial outage run](guard-first.json) produced no usable replies. A natural pause split one question. The time allowance for checked replies was too short during provider congestion.
- [Installed routes](guard-installed.json) hit actual limits on OpenRouter and Free.ai. Kilo served NVIDIA Super on all six turns. Audio started in 2.67 to 6.42 seconds with a 3.18 second median. The first answer repeated a misheard force unit. The emotional answer inferred a new opportunity without evidence.
- [Forced outage retest](guard-capped.json) corrected the unit. Five turns produced audio. The raft question timed out and the follow-up lacked its original history, so only four turns passed the paired audit. A failed request is not automatically added to shared history.

## Changes

All routes use common reasoning and conversation guidance. For free flotation at rest under gravity and buoyancy, displaced water weighs exactly as much as the supported load. A check before speech rejects several incorrect inequalities. This is a limited text check. It cannot prove general physics claims. A spoken force unit correction only applies to a number in a force or weight context. Listening requests get an additional check for unwanted questions and advice. Guidance asks the model to avoid inventing reasons for personal changes.

Auto limits the wait for an opening, avoids busy providers and reserves time for a retry when practical. Once output has begun, it avoids overlapping responses and allows long answers to finish. The ten-second browser cutoff applies while waiting for an opening or completed answer. It cannot guarantee that a provider answers, that playback starts on time or that all details finish within ten seconds. The changes adjust the application and prompts. They do not modify model weights.

## Final outage test

[Raw results](guard-final.json) show all six live replies from NVIDIA Nemotron 3.5 Super VL via Kilo. The harness simulated a capped OpenRouter account and disabled direct NVIDIA. Free.ai returned HTTP 502. Median time to first audio was 3.097 seconds. One turn met two seconds and all six met ten seconds. These observations cannot establish quality parity for other models or future availability.

| Input | First audio (s) | Full display (s) | Review |
| --- | ---: | ---: | --- |
| Floating raft | 2.794 | 2.622 | Correct 600 N force balance |
| Add a 90 N crate | 4.017 | 3.174 | Correct 690 N and greater draft |
| Best friend moved away | 3.400 | 3.265 | Reflected happiness and loneliness without advice. Daily contact was unconfirmed. |
| Clarification and draft | 1.807 | 1.918 | Used the evening walks and correction. The phrase “your new days” was awkward. |
| Printing rate | 2.136 | 2.551 | Correct 48 pages |
| Two minutes stopped | 5.114 | 4.426 | Correct 36 pages |

The audit checks provider results, history counts and matching speech onset. Content review is separate. To repeat with the local voice dependencies and generated fixtures, run the following in MiriApp/Plus. The live test sends fictional text to the selected external providers.

    python voice_probes.py
    python voice_check.py --fresh --only 36,37,38,39,40,41 --capped --block --extra --pairs --intro --record
    python voice_ai_audit.py

To check the saved results without sending any requests, run `python voice_ai_audit.py voice-test/results/guard-final.json`.
