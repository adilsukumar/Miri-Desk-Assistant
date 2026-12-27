# Longer voice trials · 27 December 2026

Two six-turn conversations used synthesized input, local recognition in Edge, live cloud providers with a simulated OpenRouter cap and local Lessac speech. The microphone harness enabled extended history and spoke the introduction while displaying the full answer. The app normally speaks the full reply. Timing is end of synthetic input to first output signal, including transcription. No physical microphone or robot hardware was measured.

| Turn | First audio | Finding |
| --- | ---: | --- |
| Film decision | 2.735 s | Asked for context, a little bluntly |
| Phone versus cameras | 1.578 s | 128 words. Encouraged entry and suggested lighting and sound. Ended with an extra question. |
| Four evenings available | 1.927 s | 192 words with a filming plan |
| One evening lost | 2.092 s | 147 words. Adapted to three evenings but overstated how much time a setup costs. |
| Sister laughs at a sad scene | 2.243 s | Listened without giving advice |
| One-sentence draft | 3.285 s | Asked what felt funny without blame |
| Book club frequency | 2.760 s | 167 words arguing for monthly meetings |
| Library limit | 1.665 s | Switched to twice a month without explaining why the earlier recommendation changed |
| 12 speakers | 1.128 s | Local calculation, four minutes left |
| Two absent | 2.300 s | Local calculation, ten minutes left |
| Friend volunteers | 3.195 s | Recognition lost the past tense. The reply followed the intended meaning. |
| Message to friend | 2.206 s | Only the greeting was spoken in introduction mode. Excluded as a meaningful opening. |

Across the [film trial](film-trial.json) and [last book trial](book-final.json), four of twelve turns began playback within two seconds. Three of ten cloud turns met that threshold. Both local calculations are labelled separately. First audio alone is a weak measure of quality. The film clarification, recommendation and draft instructions have since been refined. A regression test now checks that a greeting is bundled with the following sentence. That last change has not been timed on a live rerun.

The [original book run](book-trial.json) incorrectly said 40 minus 30 was 14 and treated optional overhead as required. A [retry](book-retest.json) caught an inconsistent answer but failed to return a replacement. Direct, unambiguous equal speaking slots now use a local calculation. It has limited English pattern coverage. No claim of general mathematical reliability is intended.

Run from MiriApp/Plus with the project voice dependencies and Edge installed. The live test transmits the fictional prompts and shared history to external providers. Run each conversation separately and save fresh.json between runs.

    python voice_probes.py
    python voice_check.py --fresh --only 48,49,50,51,52,53 --capped --block --extra --long --intro --record
    python voice_check.py --fresh --only 54,55,56,57,58,59 --capped --block --extra --long --intro --record

For a local preference exercise, run python preference_check.py choices.html. It uses five pairs of published historical answers from mixed versions. It is a taste check, not a controlled model benchmark. Scores are only displayed in the tab.
