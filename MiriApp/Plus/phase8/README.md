# Phase 8 · Reasoning and voice fallback

## What changed

Adil Auto can stagger two already enabled routes for live speech. The first starts immediately. A second can start after 480 ms without a usable opening, or sooner on a failed request. The coordinator alone publishes speech. Once it commits to an opening it never switches voices. A checked opening can be preserved if the connection breaks. Late output is discarded. An in-flight network request may still finish or consume quota.

Overlap requires automatic fallback, extra routes and streaming speech. It excludes requests carrying vault facts, review prompts, manual model selections and configured personal provider accounts as backups. It does not enable additional providers or history settings. Both eligible providers can receive the same turn under their existing sharing settings. Backups with permission to see the conversation are prioritized on follow-ups and recent timeouts affect ordering. The free service limits still apply.

Miri now solves supported single-trip capacity problems locally. The solver recomputes from consecutive user turns, uses a ceiling for whole vehicles and checks whether a proposed fleet would leave anyone behind. A correction replaces a group count. Unrelated turns, unknown sizes and some ambiguous arrangements cause it to defer. It assumes one seat per counted traveler and that the stated capacity is available to them. It is a narrow language parser and can miss unstated constraints.

For questions about other people's motives, the cloud prompt distinguishes observations from conclusions and asks for alternatives. A check screens for unsupported suspicion before playback. Listening guidance uses the latest information without assuming the user is relieved. These are reasoning tools and inference controls, not changes to model weights.

## Reproduce

From MiriApp/Plus on the configured Windows setup with local speech files, Edge and Playwright installed, run the following commands. The live command uses real free quota and sends fictional turns to the enabled providers. It uses a disposable browser and temporary vault. Recordings and raw reports stay local.

~~~text
python -B phase8/probes.py
python -B voice_check.py --phase8 --live --intro --record
python -B phase8/measure.py
python -B -m unittest test_phase8
~~~

The test uses a synthesized speaker and measures the time from the end of voiced input to detected browser audio. The recording mixes input and output. This is not a physical microphone test. The first three turns exercise local computation. The last three use live models. Provider attempts can overlap, so the attempt list is not an ordered list of winners.
## Development trials

The first conversation included two groups of travelers, a corrected student count and a proposed smaller fleet. Miri had to preserve the teacher count, recompute the minimum fleet and explain the shortfall in one sentence. The second conversation tested whether timing proves a motive, reconsidering the claim after new evidence, and drafting a reply without committing to a schedule change.

| Trial, first audio in ms | Fleet | Correction | Shortfall | Motive | New evidence | Message |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Initial | 1034 | 1030 | 1319 | 1902 | 6031 | 3737 |
| Prompt revision | 1006 | 991 | 1035 | 2600 | missed | 2358 |
| After prompt repair | 1020 | 1074 | 1064 | 1697 shortened | 1846 shortened | 2538 |
| Final full voice run | 977 | 1014 | 961 | 2680 | 3813 | 2196 |

All six final replies were complete. Three began within two seconds. Median first audio was 1.605 s across six turns, 0.977 s for local reasoning and 2.680 s for the cloud. None of the final cloud replies reached two seconds. The previous run had five fast starts but two truncated answers. The selection timeout now reserves time for another route only until the first usable answer, and an active winner has the remaining budget for details. A backup can start after 240 ms when OpenRouter is already capped or unavailable. Free quota, latency and availability remain external constraints.

The solver returned six vans for 42 people at eight seats each. Reducing the student count to 29 while keeping five teachers required five vans with six seats left. Four vans only seat 32 and would leave two people behind. The cloud correctly rejected timing as proof of a motive. It still assumed a worry was never voiced and ruled out other causes without evidence. A final filter removed these statements in a local replay of the captured text. That filter and a shorter minimum for preserving a complete explanation after a timeout were tested separately after the last live process started.

These were repeated development trials, not an independent model benchmark. The changes add local reasoning and checks to Adil API. They do not train new model weights or guarantee future response times.
