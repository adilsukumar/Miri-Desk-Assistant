# Phase 1 · Intelligence and Adil API acceptance

**Open.** The fresh final automatic outage sample scored 10/12 (83.3%). The release threshold is at least 11/12 with no incorrect checked calculations. All trials here used fictional text. Completion times include generation, not microphone input or speech. No claim of voice latency, universal accuracy or model parity follows from these results.

## What was tested

| Sample | Delivered | Strict result | Median full reply |
| --- | ---: | ---: | ---: |
| OpenRouter Nemotron Super VL after reset, first sample | 12/12 | 12/12 | 8.524 s |
| Two six-turn chats with OpenRouter unavailable | 12/12 | 11/12 | 1.079 s |
| One continuous twelve-turn conversation without OpenRouter | 12/12 | 10/12 | 0.969 s |
| New final sample, two six-turn chats without OpenRouter | 12/12 | 10/12 | 1.180 s |
| Kilo Nemotron Lightning, first sample | 3/12 | Incomplete | 11.265 s on three completions |

The three automatic outage tests ran with no primary key, no direct NVIDIA key, no backup account credentials and no personal history. Permission to share the fictional conversation was enabled. Kilo Nemotron 3.5 Super VL produced every completed automatic answer. The recorded primary OpenRouter account was capped, with a reported reset of 1 January 2027 at 05:30 IST. After reset, the pinned primary route completed the original invitation and poster chats. It correctly explained why 28 posters could not be fewer than 20, tracked both schedule changes and calculated both fees. The longest full reply took 23.172 s. These matched prompts were run at different times with different gateway conditions, model instructions and time budgets. The primary was pinned without automatic retries, while the outage group used automatic routing. The primary run also followed the addition of consistency checks. The scores describe those runs only and do not establish a general ranking.

The independent Lightning run produced two incomplete attempts and seven unattempted turns. It stopped on cooldown, resumed only missing turns and stopped again. Free.ai provided no completed answer. A different gateway to the same NVIDIA model is not an independent model comparison.

- In the invitation and poster sample, the corrected venue and times and fees of 165 and 100 were right. Turn 2.2 answered yes to a consistency question then explained the contradiction. Turn 2.3 included the correct final ranking after listing individual counts in a different order. The main chat independently tested the same prompts in guest ChatGPT and reported correct revised times and fees but the same verdict error. This is a qualitative cross-check, not a complete blind score for ChatGPT.
- In the continuous repair cafe conversation, Miri retained corrections and got all four seating results. Turn 8 offered two possible reasons instead of one. Turn 12 correctly refused to assume free admission but asserted that a decision had not been made.
- [Final scoring key](FINAL_KEY.md) was written before the final run. Turn 1.5 offered two alternatives joined by “or”. Turn 2.1 returned the correct minimum of four but used an erroneous intermediate count and then retracted it. Both count as misses. No answers were resampled.
- Subsequent offline replay flagged all five misses and none of the other 31 transcripts. These are regression checks on known examples, not new acceptance passes. Rejection may cause another provider call or no answer. A separate unseen evaluation is needed.

## Implementation and limits

- Local exact arithmetic supports up to twelve ordered operations, including repeated changes by percentages. Unknown instructions defer. A missing equal-share count can prompt a clarification and use the next user response. Tests compare 150 generated plans with independent exact calculations.
- A guarded comparison detects contradictory numeric conclusions with the same explicit label and unit. An exact pair of duplicate drafts avoids a third review request. Conflicting results are reported as unverified. These checks do not parse every paraphrase.
- Pre-speech checks for consistency questions, unsupported decisions, abandoned calculations and excess alternatives are conservative heuristics. They may add latency or reject a valid answer.
- Opt-in reference checking now handles simple classification questions and ordinal definitions. The live Saturn test supported planet and left moon unverified. A missing match cannot disprove a claim. Only a parsed topic goes to the reference service. Broad multi-source verification remains open.

## Reproduce from MiriApp/Plus

Run python -B -m unittest test_decision_checks and python -B -m unittest discover for offline tests. For live tests, python -B phase1/acceptance.py --live accepts primary, outage, lightning, transfer or final. Each uses the matching bundled prompts and saves replies to ignored phase1/runs files. Runs resume by turn number. Do not change the prompt files when resuming. Live calls consume provider quotas. Keep raw response files, private notes and credentials out of Git.
