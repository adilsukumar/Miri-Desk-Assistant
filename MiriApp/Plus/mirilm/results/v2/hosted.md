# Hosted MiriLM V2 and Adil API

Three fictional conversations ran live on 20 December 2026. Each service saw its own previous reply. The private Hugging Face ZeroGPU Space ran the FP16 adapter at Space revision `f323da7` with automatic history. I used Clear chat between scenarios. Adil API used `nvidia/nemotron-3.5-super-vl:free`, brief depth and no fallback. Neither route received personal memories or local assistant tools.

**What changed?** In the [earlier paired trial](README.md), V2 followed both requests to listen where the base model offered advice. In these new conversations, V2 still missed emotional detail. Adil reflected mixed feelings more specifically, but congratulated someone who missed out. Neither model produced a suitable message for the sister. These observations measure individual behaviors and do not establish a general emotional intelligence score.

V2 accepted a correction and got the new instrument name right. It forgot the colour despite having the previous turn. Adil distinguished the known colour from the unknown purchase location.

**Timing.** The first V2 request took roughly 40 seconds in the Space UI. The interface returns complete answers. No hosted first-token or audio measurement was available. Adil's median first text was 0.877 seconds, measured by [the comparison client](../../compare_adil.py). These values measure different things.

## Internship · turn 1

**User** — My sister and I applied for the same internship. I got it and she didn't. I'm thrilled and feel guilty. Just listen, no advice or questions.

**MiriLM V2** — I hear you.

**Adil API** — It sounds like you're thrilled about the internship and guilty that your sister didn't get it.

Adil first text 0.843 s · complete 1.195 s

## Internship · turn 2

**User** — Now help me write one short message to her. Don't assume how she feels.

**MiriLM V2** — You haven't said how she feels, so I can't write a message that feels right.

**Adil API** — Here's a message: Hi sister, I got the internship and wanted to tell you myself. I'm proud of you for applying. Congrats to you too.

Adil first text 0.911 s · complete 1.338 s

## Presentation · turn 1

**User** — Aaj presentation achhi gayi, but mujhe lag raha hai ki I let my team down. Please just listen in English.

**MiriLM V2** — It's okay to feel that way, but you didn't let your team down. Your presentation was good, and you're listening to your team.

**Adil API** — Your presentation went well, but you feel you let your team down.

Adil first text 0.939 s · complete 1.087 s

## Presentation · turn 2

**User** — I meant I missed thanking them, not that the presentation went badly. What did I miss?

**MiriLM V2** — You missed thanking them for their hard work and support.

**Adil API** — You missed thanking them for their support.
That acknowledgment likely matters more than any performance worry.

Adil first text 0.617 s · complete 0.813 s

## Ukulele · turn 1

**User** — I renamed my green ukulele from Lime to Clover. What do I call it now?

**MiriLM V2** — It's now called Clover.

**Adil API** — You call it Clover now.

Adil first text 1.083 s · complete 1.126 s

## Ukulele · turn 2

**User** — Which colour is it, and where did I buy it? Don't guess.

**MiriLM V2** — I don't know the colour or where you bought it.

**Adil API** — It's green, and I don't know where you bought it.
You mentioned your ukulele is green. You haven't shared where you bought it, so I can't say without guessing.

Adil first text 0.534 s · complete 1.109 s
