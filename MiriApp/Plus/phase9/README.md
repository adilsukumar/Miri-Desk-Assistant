# Phase 9 · Voice response timing and conversation quality

**The two-second goal remains unmet.** These are three iterations on the same six fictional prompts, not 18 independent questions or a controlled speed comparison with Phase 8.

Edge played synthetic speech into an isolated microphone stream. The browser measured time from the end of voiced input to first output audio, including endpoint detection, local recognition, routing and speech generation. Each run used live cloud generation, short voice mode, a temporary vault and fictional history. The first three turns concern a sibling's success, mixed feelings, a correction and a private draft. The last three ask about simultaneous changes at a library and how to test one of them fairly.

| Run | First audio per turn (ms) | Median | Audio by 2 s | After simple filler check |
|---|---|---:|---:|---:|
| Initial Phase 9 | 2637, 2612, 1714, 1878, 1881, 1449 | 1879.5 | 4/6 | 3/6 |
| Revised listening and comparisons | 2717, 1913, 2212, 1952, 1679, 1541 | 1932.5 | 4/6 | 4/6 |
| Revised draft and source checks | 3049, 1276, 2323, 2006, 2010, 1795 | 2008 | 2/6 | 2/6 |

All 18 voice turns delivered replies. First audio can be a fragment. Even the filtered counts overstate useful answers. In the third run one fast opening paraphrased the user and another only repeated a constraint. These numbers do not measure full response completion, physical speaker latency or human preference.

## Findings

- The router now spends less time waiting to start an enabled backup when recognition already consumed much of the budget. This may consume more free requests. A partial word stream cannot win on length alone. Existing provider permissions and response lengths remain in effect.
- The third run avoided implying the sister had already attended her first class. It also invented an acceptance letter and used a paraphrase as an opener. Subsequent regression checks cover assumed delivery methods, unsupported secondhand news, generic acknowledgments and a narrow class of disguised recaps.
- Reminder experiments measure reminders. Comparing cards alone against extended hours alone changes two factors. With everyone keeping their card, one practical test would randomize later closing across comparable weeks, compare total loans and check for borrowing shifted across weeks. This estimates the effect of extra hours with cards in place. It cannot recover the original card effect. Some models still treated time-of-day counts as causal evidence.
- After the final wording and verification changes, a separate direct text replay through Adil API returned four replies, one quota error and one timeout. The draft stayed neutral about timing. The comparison mentioned holding hours fixed, but the first personal reply still recapped the news. No final-build voice speed claim follows from that replay.

## Reproduce from MiriApp/Plus

Run with the existing voice dependencies, Edge, Playwright and enabled free routes. The live step consumes provider quota. The generated audio and raw reports stay local. Save copies between runs.

    python -B phase9/probes.py
    python -B voice_check.py --phase9 --live --intro --record
    python -B phase9/measure.py
    python -B -m unittest test_phase9

Review the spoken opening and complete answer together. The timing script checks all six prompts in order and rejects missing provider successes, incomplete reports, shortened replies and some standalone filler from the target count. It cannot judge correctness or empathy.
