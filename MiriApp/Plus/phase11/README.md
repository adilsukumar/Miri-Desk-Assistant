# Phase 11 · Listening, corrections and cloud voice timing

**The two-second target was missed on five of 21 attempts.** Two complete trials and a three-turn retest used the same nine new fictional prompts. These are repeated measurements during development, not 21 independent cases or a comparison against ChatGPT.

## What changed

- An English conversation check now distinguishes appreciation from consent, a private wish from pressure on someone else, and a pending opportunity from a decision. It passes fixed guidance to the model. It checks generated reflections for some contradictions and invented circumstances before speech.
- When the microphone detects a pause, local recognition can start 32 ms earlier. Short English clips skip trailing encoder padding. Uncertain or repetitive decodes retry with full padding. Longer utterances and ambient recognition retain their previous path.
- An optional second local recognizer can check a narrow “have” versus “half” ambiguity after an existing wake word. This can use extra memory and time. It must agree on the following group and verb. It cannot add a wake word.
- The existing authorized backup can start sooner when recognition or recent provider performance leaves too little time. Parallel requests may spend additional free quota. No extra provider was enabled. The model size, answer budget and review mode were preserved.
- Survey summaries now distinguish respondents from all participants. A narrow wording check applies before speech for summaries of restricted samples. These English checks are heuristics and cannot verify every possible statement.

## Measurements

Kokoro synthesized the user audio. A temporary Edge profile fed it through the room microphone pipeline with a temporary vault and shared fictional conversation history. All answers used live cloud models. The browser measured the end of voiced input to first detected Lessac output, in milliseconds. The timer includes recognition, routing and synthesis. A short spoken verdict like “No” counts as audio onset. The explanation can arrive later.

| Turn | Initial | Replay | Survey recheck |
| --- | ---: | ---: | ---: |
| Story read aloud | 1533 | 4782 | |
| Privacy correction | 1427 | 1674 | |
| Two-sentence boundary | 1789 | 2469 | |
| Brother's overseas job | 2119 | 2400 | |
| Private wish about a pending decision | 1882 | 1749 | |
| Supportive message | 1830 | 1535 | |
| Course survey | 1579 | 1846 | 1748 |
| Missing opinions | 1563 | 1391 | 1281 |
| Newsletter wording | 1898 | 1831 | 2397 |
| Started by 2000 ms | 8/9 | 6/9 | 2/3 |
| Median | 1789 | 1831 | 1748 |

OpenRouter and Free.ai hit free limits in the replay. Kilo served NVIDIA Nemotron 3.5 Super VL. BlockRun also returned quota errors. All turns received a reply. These timings do not establish consistent availability or prove equivalent quality across providers.

## What the trials caught

The first run wrongly said the speaker disliked the applause and misheard “half” as “have”. The replay recognized the fraction and addressed the privacy boundary directly, but still speculated about the applause and assumed the brother was preparing to leave. The newsletter also overstated who answered the survey. After further checks, the focused retest reported that half dropped out and those who finished the survey loved it. No reasons were attributed to nonrespondents in the final sentence.

A repeated intermediate transcript prompted one more local retry check. The final local speech pass recovered all nine prompts with a tense difference on “liked”. The final emotional checks were tested offline. The recordings predate those last changes. No physical microphone, human preference rating or full cloud rerun after final cleanup was used.

## Reproduce from MiriApp/Plus

Use the existing local voice dependencies, Edge and Playwright. Live trials send the fictional turns to enabled routes and spend free quota. Save copies before running again.

    python -B phase11/probes.py
    python -B voice_check.py --phase11 --live --intro --record
    python -B phase11/measure.py
    python -B -m unittest discover

The measurement script requires all nine turns. The optional three-turn survey rerun uses the same voice command with --only 6,7,8. Local audio and raw reports are excluded from Git.
