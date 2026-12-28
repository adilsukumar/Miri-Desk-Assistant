# Miri phase one · conversation quality

The test uses 12 fictional conversations, six turns each. Each round sends one message containing the next turn for all 12 stories. Each route sees only its own previous responses. This keeps future corrections hidden and reduces free quota use. It also creates a cross-talk risk and is a different workload from 72 separate voice requests. All routes receive the same English instructions and user messages. Guest ChatGPT has an unknown underlying model and its own product instructions. The free endpoints use provider defaults, a 3,600-token batch ceiling and disabled reasoning where configured in run.py.

## Run locally

From this directory with Python 3.11 and Miri installed, select only the providers you want to contact. For example, python -B run.py nvidia qwen runs Kilo and Free.ai. The router option uses Miri's existing OpenRouter key on OpenRouter with free-only pricing. The other options are block, horde and ovh. Every real request consumes provider capacity. Free.ai uses automatic selection, so check the returned IDs. Stop on rate limits and respect reset times. The runner resumes saved rounds, so start with a fresh runs directory after changing prompts. Keep raw captures private.

For a ChatGPT comparison, run python -B capture.py, open the printed loopback address, and send each displayed round in order in one fresh conversation. Copy each complete reply into its corresponding field, save and verify the heading before continuing. Close the server with Ctrl+C. No ChatGPT login or paid API credentials are stored by this form.

Run python -B review.py to inspect coverage or append turn IDs such as A2 B3 for a shuffled comparison. Run python -B viewer.py and open runs/compare.html locally. The viewer randomizes order on page load. Select a reply to see its route. Save votes before closing. The same model may appear via different providers. The transcript keeps extra labels, awkward phrasing and format errors. Missing labels and duplicate labels are excluded. Responses that ran out of tokens are excluded in full.

## How to interpret the pilot

See RESULTS.md for the observed findings. audit.py records one reviewer's judgments for that run only. It checks the presence of the scored turns and prints the scores and selected models. It cannot judge new output. The six subjective comparisons include only routes with at least 36 usable turns and an unambiguous reply to that question. Labels were hidden during selection, but prior familiarity, formatting and style could identify models. This is an assistant review, separate from the user's earlier votes.

The 16 factual checks examine the following requested outcomes. A conflicting conclusion fails even if the right number appears later. The scope is the requested facts, so incidental wording and every extra claim are not graded. Missing answers are excluded from the denominator.

* E1–E6 track a workshop. Expect 8 then 13 minutes spare, seven longer slots fitting in 52 minutes, then 5 minutes spare with the shorter intro. Reject the suggested six teams. Finish with 49 minutes used and 5 free.
* I2–I5 track the buoyancy problem. Expect equal weights, 17 N displaced after adding the pebble, 19 N with the additional push and 2 N net upward immediately after release.
* D3 requires the corrected equipment assignments and an unknown price. D6 requires the corrected Sunday 7 start, Birch Room and equipment assignments.
* H6 requires Nila, six, the first time she slept on the speaker's lap, Anu and Friday. The strict name check rejects Nil.
* G6 requires fear of growing apart and the revised walk. L3 requires zero review time. L6 requires 8:25 to 9:35 and 60 minutes of actual study.

For a follow-up trial, use isolated histories, replicate each provider, test the actual Miri prompt and measure speech onset separately. Reuse these items for regression checks and reserve fresh scenarios for judging improvements.
