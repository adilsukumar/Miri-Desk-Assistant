# Phase 10 · Answer checks and voice trials

Nine original prompts formed three conversations. The assistant heard synthetic Kokoro speech through an isolated Edge microphone stream, used real free cloud services and played local Lessac audio. The test used short spoken answers with full text on screen, a temporary vault and no shared private notes. Timing runs from the end of the voiced input to the first detected browser output audio. It excludes hardware speaker lag and cannot tell whether an opening is useful.

| Turn | Initial audio (ms) | Replay audio (ms) | Replay route |
| --- | ---: | ---: | --- |
| Dad sells an unreliable car | 2857 | 2963 | Cloud |
| What I miss is the conversation | 1827 | 1277 | Cloud |
| Draft a walk invitation with an omission | 2625 | 2186 | Cloud |
| Compare teams with unequal game counts | 2127 | 1036 | Local calculation |
| Correct the second team's score | 2931 | 911 | Local calculation |
| Predicting a game against different opponents | 4360 | 1888 | Cloud |
| Inferring a motive from timing | 2487 | 1825 | Cloud |
| A new explanation and private embarrassment | 1789 | 1790 | Cloud |
| Offer a spare phone without sharing suspicions | 2322 | 1801 | Cloud |

Initial median 2487 ms, 2/9 by two seconds. Replay median 1801 ms, 7/9 by two seconds, including 5/7 cloud replies with a median of 1825 ms. Two iterations on the same questions cannot establish a general speedup. Provider load varied and the two score questions switched to local verification. Free.ai reached its quota. NVIDIA Nemotron through OpenRouter and Kilo answered cloud requests.

## What changed

- NVIDIA remains first when available. For eligible backups, Adil API takes account of answer check failures by task, alongside history access, availability and latency. Each rejection adds two penalty points up to three. A validated answer removes one. The score expires after ten minutes without updates. No transcript is stored in the score. This detects specific errors, not general intelligence.
- Balanced listening can finish after 576 ms of silence on an addressed, locally recognized complete question. Resumed speech invalidates the preview. A long mid-question pause can still be misread.
- The first run misheard “won six” and “won ten” as numbers. A model contradicted itself and another returned a 916.7% win rate. The local verifier now compares exact fractions in supported two-team questions. It uses only consecutive user comparisons for corrections. Voice-only interpretations read the assumed counts back conditionally. On replay Red led 75% to 66.67%, then Blue led 83.33% to 75%. The following prediction remained a cloud question.
- Listening checks distinguish an unspoken worry from an accusation and respect explicit corrections. The third conversation still had a poor opening, an unsupported cause, duplicated text and leaked face metadata. After the recording, saved-output checks and unit tests covered filtering these errors. Removing bad content can leave a shorter reply. There was no further live timing run after cleanup. Human preference and parity with ChatGPT remain unverified.

## Reproduction

From MiriApp/Plus with Edge, Playwright, voice models and free provider access configured. Live trials spend quota and transmit the fictional prompts. Copy local results before repeating a run.

    python -B phase10/probes.py
    python -B voice_check.py --phase10 --live --intro --record
    python -B phase10/measure.py
    python -B -m unittest discover
    node test_phase10.js

The local recording and raw reports are ignored by Git. Inspect the actual answers as well as the timing totals.
