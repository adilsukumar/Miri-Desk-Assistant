# Phase 2 · How Miri listens

Miri now asks for a fuller answer when someone shares a difficult moment or asks for reassurance. A short spoken opening and the longer display text form one reply. The model receives the request with the current turn. Brief mode, direct tasks and explicit length limits take priority. The app uses only permitted user history to choose this guidance and does not save a new mood profile. A narrow check can remove unsupported places, days and imagined scenes on held listening turns. It cannot verify every assertion.

## New conversation comparison

Five independent fictional chats, ten turns total, including seven comfort turns. The remaining three were a joke, a one-line demonstration opener and an apology. The two Miri runs pinned Nemotron 3.5 Super VL via each gateway and used actual Adil API calls. Each chat received its own history. The comparison used the last complete OpenRouter pair before the final checks, with the same questions on Kilo. Partial runs count only where labeled.

| Free gateway | Replies before / updated | Median comfort words before → updated | Median complete comfort text before → updated |
|---|---|---|---|
| OpenRouter | 10 / 10 | 22 → 102 | 1.25 → 4.95 seconds |
| Kilo | 10 / 9 | 36 → 93 | 1.92 → 3.69 seconds |

Kilo missed the final apology due to a quota limit. Free.ai returned 429 before the first turn. The slowest updated OpenRouter comfort reply took 11.22 seconds. These are single runs of pinned text calls, including network time. They bypass the production race between providers. No microphone, synthesis or first-audio measurement was involved.

ChatGPT guest received the same ten messages in three progressive batches using letter labels and a separate companion instruction. Its model version was unavailable. The comparison is qualitative and subject to differences in formatting and context.

* **Grief.** The old OpenRouter reply mistakenly addressed the user as Miri. The update returned to the father's spelling and the repeated item on the shopping list. ChatGPT stayed closer to the memory. Miri invented a weekday in one response and a kitchen in another. Those errors motivated the additional checks.
* **Performance anxiety.** The old Kilo reply treated encouragement as a warning about breaking a robot. Both updated runs understood the praise and the pressure. A narrow idiom clarification changes only the provider-facing copy of certain performance statements. Stored text is unchanged.
* **Friendship.** Miri picked up the shift from a dance-team result to a fear of losing bus rides together. ChatGPT more consistently left the outcome open. Miri still sometimes treats an uncertain loss as settled.
* **Humor and accountability.** ChatGPT made more of the dosa joke and mentioned the saved seat in the apology. Miri honored the one-sentence constraint but dropped that detail. Length alone does not establish empathy.

## Follow-up checks

Three additional conversations covered an aunt's contact nickname, a debate and a cycling milestone. All six turns returned in the first OpenRouter run. The debate response included a fragment. The revised code rejected that fragment in an offline check. Five turns completed live on the next run, including a 105-word response to the same debate request. The cycling rerun and a fresh full rerun were interrupted by connectivity and the OpenRouter free cap. The offline replay of 19 previous responses accepted all 19 and edited five. This checks output processing only. No model weights were changed.

## Reproduction

Run from MiriApp/Plus. For the old version, extract the Python sources from commit ecdcdfc in this directory into phase2/runs/base. Use a fresh runs directory for a new experiment. Only synthetic prompts are used. Each live call consumes free capacity.

- Run python -B phase2/trial.py before or and python -B phase2/trial.py final or for the main pair. Replace or with kilo for the second gateway or qwen for the Free.ai auto route. Inspect the returned model before labeling results.
- Run python -B phase2/trial.py holdout or and use holdout2 for a separate repeat. Each run resumes at the first missing answer. Wait for any quota reset before repeating.
- Run python -B phase2/reference.py to print the guest comparison prompts. Send the batches in order in a fresh chat.
- Run python -B phase2/replay.py to exercise current checks on saved responses and python -B phase2/review.py to build the local HTML review. The viewer shows raw answers from the benchmark. Captures, timings and HTML stay out of Git.
- Run python -B -m unittest discover for offline regression tests.
