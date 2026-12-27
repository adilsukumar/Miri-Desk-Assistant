# Miri conversation plan · 27 December 2026

The goal is a companion Adil would choose to keep talking to. A longer response, a successful API call and a high test count are all weak proxies. The dates below assume active work each day. They are estimates, not a scheduled background job or a promise of parity with ChatGPT.

## Baseline today

Two unfamiliar six-turn conversations used synthetic microphone input and real free models with OpenRouter disabled. The first involved a film contest, scheduling, sibling criticism and a sensitive draft. The second involved a club decision, attendance changes and encouragement. The book club responses exposed a bad subtraction and a confusion between the stated schedule and a suggested buffer. See [voice evidence](voice-test/results/Long-conversations.md).

## Days 1–3 · 28–30 December · Decide whether the models are good enough

1. Freeze the current version. Prepare 12 unseen situations with six turns each, covering everyday conversation, support, practical advice, explanations, corrections and mixed-language input. Keep half hidden from development. Use fictional details or examples Adil explicitly chooses to share.
2. Run identical clean transcripts through NVIDIA and Qwen. Hide names, shuffle order and score the replies before viewing latency. Compare with the current Miri build and a small set of reference answers Adil genuinely likes. Include ChatGPT as a named comparison only with real, authorized outputs.
3. Rate warmth, specificity, usefulness, factual accuracy and restraint separately from 1 to 5. Mark invented personal facts, ignored boundaries and arithmetic errors as failures. Ask Adil to listen to five short blind pairs and choose the one he would actually keep talking to. Permit neither.
4. Decision on 30 December. If neither free model earns at least four acceptable picks out of five with correct context, stop tuning the voice. Compare alternative free models or narrow the supported tasks. If text is good but delivery feels robotic, prioritize speech. Keep fast weak models out of sensitive tasks.

## Days 4–7 · 31 December–3 January · Get the conversation right

- Track the current goal, stated facts, corrections, known unknowns and whether Miri already asked for clarification. Resolve contradictions against user statements. Test deletion, lock and cross-provider boundaries.
- For advice, give a position, evidence specific to the user's situation, a fair objection and a first step. For emotional support, avoid diagnosing, invented history, forced optimism and advice when asked to listen.
- Check arithmetic and schedule changes independently. Verify that fewer attendees, lost time, cancellations and counterexamples change the answer correctly.
- Exit target on unseen turns: at least 90% context and instruction accuracy, no invented personal facts, no repeat clarification loops and no incorrect checked calculations. Report denominators and failures.

## Days 8–10 · 4–6 January · Delivery and latency

- Measure speech end, transcript readiness, first meaningful model phrase, first synthesized audio, completed display and interruption separately. Use warm and cold starts, capped providers and natural mid-sentence pauses.
- Compare two voices with the same replies. Test names, code-switching, pace and emphasis on laptop speakers and headphones. Keep recording opt-in. Never count fillers, silence or a cached test answer as fast.
- Goal over at least 50 fresh spoken turns: median at or below 2 s, 90th percentile at or below 3 s and at least 95% completed answers. Report the fraction within 2 s and every timeout. A missed goal stays visible.

## Days 11–14 · 7–10 January · Daily use and release decision

- Run three 15-minute conversations with interruptions, corrections, a restart and a provider outage. Include English, Hinglish and Malayalam. Check whether Adil would voluntarily continue the conversation.
- Repeat the blind comparison on held-out situations. Require at least four of five acceptable comparisons, no invented memory or unintended action, and an explicit record of any speed misses.
- Publish the scorecard, anonymized synthetic examples and reproducible tests. Keep audio, credentials, personal messages, settings and weights out of Git. If the quality bar is missed, identify the failing layer and make a go/no-go decision before spending time on hardware or additional features.
