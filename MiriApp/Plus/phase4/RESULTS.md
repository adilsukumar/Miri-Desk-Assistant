# Phase 4 · Voice and reasoning results

The complete run delivered audio for 12 of 12 turns. One of the four provider replies was shortened after a timeout. Delivery alone says little about the quality of the answer. In particular the display suppressed most of one comfort reply. A separate replay after changing the display filter returned all three support answers.

## What the comparison measured

Miri ran in headless Edge with generated English microphone input, normal wake detection, transcription, chat, speech synthesis and an analyser on the browser output. Each group of three started with an empty temporary chat. The results include free provider network time. First audio is measured from the last input sound and may be just the opening words. These are development examples. The local calculators and reference checks were developed with these cases in view. This is a system regression test, not an independent benchmark of model intelligence.

Guest ChatGPT answered the same first nine questions as three progressive text batches, labeled A, B and C. Future corrections were hidden until the next batch. The model version was unavailable. There was no comparable ChatGPT speech test. The final three geography turns were extra Miri checks.

| Turn | First audio in seconds | Route | Observation |
|---|---:|---|---|
| Equal distances | 1.025 | Local | 30 km/h with the harmonic mean |
| Equal times | 0.990 | Local | 40 km/h |
| Corrected second speed | 0.893 | Local | 26.67 and 30 km/h |
| Hottest planet | 1.003 | Local | Identified Venus and explained heat retention |
| Rotation and orbit | 1.272 | Local | About 243 and 225 Earth days |
| Solar day | 1.017 | Local | About 117 Earth days, shorter than the year |
| Gratitude and guilt | 7.160 | NVIDIA | The opening acknowledged the gift. The display replaced the longer reflection with an unrelated verification notice. |
| Corrected account | 6.645 | NVIDIA | Kept the loan and savings distinction. Complete sentences recovered from a timed-out response. The opening downplayed the correction. |
| Short thank-you | 3.052 | NVIDIA | Mentioned the ticket and savings without returning to the guitar |
| Australian capital | 1.104 | Local | Corrected Sydney to Canberra |
| Canadian capital | 1.138 | Local | Ottawa |
| Largest-city counterexample | 1.943 | NVIDIA | Distinguished New York City and Washington, D.C. |

The eight local replies had a median of 1.021 seconds. The four cloud replies had a median of 4.849 seconds. Nine of twelve had first audio within two seconds. The route for the cloud turns was Nemotron 3.5 Super VL via OpenRouter. Earlier runs included failed turns when two providers timed out, a successful Free.ai Qwen fallback and a successful Kilo fallback after OpenRouter reported its limit. No free route guarantees availability.

## Judgment

Both systems gave the requested result on all six matched quantitative and astronomy turns. ChatGPT explained the equal-distance calculation more concretely with a worked example. Miri used a shorter formula and attached sources for the astronomy material. ChatGPT offered more sustained comfort in the first emotional turn and handled the correction more naturally. Miri produced a concise standalone thank-you. ChatGPT also gave a good note but added commentary. These observations are a reviewer judgment, not a user vote. They do not establish parity with ChatGPT.

The extra support replay started audio at 3.721, 4.040 and 4.079 seconds. The display kept the longer reflection. On the correction, Miri incorrectly described paying for the ticket as paying the speaker back. A subsequent check corrected that wording when replayed on the captured text and in a regression test with different objects and speakers. The recording preserves the original mistake. This last change was not timed in another live conversation.

## Other checks

- A simulated timeout in the app retained only a permitted user correction for the next turn. An eleven-message history test rejected a stale venue before speech. A real timeout was also followed by a draft using the corrected savings detail.
- The country index test reads back every one of its 211 source labels and checks the matching record. This tests lookup fidelity, not the independent accuracy of every source field.
- Two real Wikipedia lookups through Adil matched the opening definition for Japan as an island country and left the continent claim unconfirmed. An unconfirmed label is not proof of falsehood.
- The full voice recording and generated review page stay on the testing PC. The repository contains the fictional questions, generation code, source provenance, tests and aggregate findings.

For reproduction and source links, see [the test guide](README.md).
