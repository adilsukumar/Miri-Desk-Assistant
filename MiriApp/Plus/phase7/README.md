# Phase 7 · Following the mood of a conversation

Miri now looks for invitations to share a win, join a joke, listen through a loss, or follow a correction. These are turn-local cues. No mood profile is stored. A writing request takes priority over the previous mood. Only the conversation history already permitted on that route is available. The changes affect prompting, delivery and validation. They do not train a model.

## Speech and display

- The face and the existing neural voice pacing can change when the opening arrives, before the full answer is ready.
- The celebration path checks for a restatement before releasing speech. A very short cheer can include the next complete sentence so the person hears what prompted it.
- Listening checks reject some invented reactions attributed to someone who died. A venue cleanup removes unsupported offers to host at home from the end of an invitation.
- For streamed voice requests with a backup and at least six seconds remaining, a preferred route now leaves at least 2.5 seconds for another attempt. After speaking starts, the router avoids starting a second answer.

These are narrow language checks. They can miss indirect cues or misread sarcasm. A provider can still invent context, use a cliché, or fail to answer. A smiling face or a quick opening is not a measure of empathy.

## Repeat the test

Run from MiriApp/Plus on the configured Windows installation with Edge, Playwright, local speech models and enabled free cloud routes.

~~~text
python -B phase7/probes.py
python -B voice_check.py --phase7 --live --intro --record
python -B phase7/measure.py
~~~

The live command uses free quota and shares the fictional conversations with enabled models in an isolated browser. It uses a temporary vault and generated microphone input. The recording captures browser audio, not a real room or robot. The report and audio remain local under voice-test. Save copies before repeating the run.

The two stories each have three turns. A first painting sale turns into a joke about the cat's share of the proceeds, then a wish to share the news with a late aunt. A student film wraps, the speaker clarifies that they miss the recurring Friday get-together, and they ask for a tea invitation without mentioning the film.

## Live checks

The initial run delivered six replies. It caught an echoed celebration, speculation about the aunt and an unrequested invitation venue. A second run had overlapping playback and recognition timeouts. The harness now waits for the input recording to finish before advancing. The next run delivered three of six, with multiple free providers timing out or reporting a limit. The draft on that run was “Tea next Friday?” and respected the omission and venue constraint. Those results prompted the fallback timing change.

| Trial | First sale | Cat joke | Missing aunt | Film ending | Friday routine | Tea invitation |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Initial | 3446 | 2931 | 4569 | 2890 | 2616 | 2144 |
| Playback issue | missed | missed | 7304 | 2714 | 2499 | missed |
| Clean rerun | 7208 | missed | missed | missed | 3176 | 7350 |
| Final live run | missed | missed | missed | 3825 shortened | 3736 | 4512 |

Values are milliseconds to first detected output audio. The final run lost the first three replies to provider limits and timeouts. One response was salvaged from completed sentences before a timeout. The final three replies had a median of 3825 ms. No turn met a two-second target. The initial six replies came from NVIDIA Nemotron via Kilo. Runs used the same prompts, so they are development checks rather than independent comparisons.

A local text replay of earlier replies confirmed that the echo filter advanced to a new sentence, the grief filter dropped speculative reactions, and the invitation omitted the invented venue. A final daypart guard was unit tested after the last live run because a model assumed the project occupied mornings. Other guesses can still slip through. No claim of equivalence to ChatGPT is implied.
