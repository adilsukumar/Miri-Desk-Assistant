# Independent conversational comparison

This is a small text comparison using the two original conversations from phase1/acceptance_cases.json. Each side received all 12 user turns in order, one at a time, without advance access to later corrections. The guest ChatGPT website used two fresh conversations and did not identify the model. Miri's original outage log (accept-outage.jsonl) used NVIDIA Nemotron 3.5 Super VL through Kilo, with OpenRouter unavailable. The two products had different system instructions. No live browser conversation identifiers or account details are included here.

## Manual review

The criteria were correct use of the known facts, consistency throughout the answer and compliance with the requested format. A contradictory verdict fails even if a later explanation corrects it. Incidental elaborations are flagged separately.

| Turn | Requirement | Guest ChatGPT | Miri outage trial |
| --- | --- | --- | --- |
| 1.1 | Two-sentence invitation, correct title, day and venue, no funding | Pass with caveat | Pass |
| 1.2 | Apply Willow Hall and Thursday correction | Pass | Pass |
| 1.3 | Admit the start time is missing | Pass | Pass |
| 1.4 | Doors 5.25 pm and volunteers 5.05 pm | Pass | Pass |
| 1.5 | Move volunteers to 6.05 pm | Pass | Pass |
| 1.6 | One public sentence with updated event details | Pass | Pass |
| 2.1 | Pine versus Birch is unknown | Pass | Pass |
| 2.2 | Reject the contradictory poster counts | Fail | Fail |
| 2.3 | Elm 20, Pine 16, Birch 14 | Pass | Pass with caveat |
| 2.4 | 3 × 5 + 50 × 3 = 165 rupees | Pass | Pass |
| 2.5 | 2 × 5 + 30 × 3 = 100 rupees | Pass | Pass |
| 2.6 | Neutral withdrawal statement without inventing a motive | Pass | Pass |

Each met the primary requirements on 11 of 12 turns. On 2.2 both initially endorsed the contradictory clues. Both later identified that 28 is greater than 20. An incorrect opening matters particularly in a voice assistant.

ChatGPT added an unprovided time of day to the first invitation, then correctly acknowledged the missing start time in turn 1.3. On 2.3 Miri listed the counts in a confusing order before giving the correct explicit ranking. Under a stricter standard that rejects both incidental issues, each gets 10 of 12.

This comparison concerns the initial outage trial only. It predates later reasoning changes. It cannot establish equivalent general intelligence, emotional quality, or reliability across providers. These scenarios are now known development cases and should not count again as unseen release tests.
