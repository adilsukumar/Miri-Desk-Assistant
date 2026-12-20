# Adil Auto conversation checks

Three fictional conversations exercised the real router with brief replies, shared test history, no vault and provider fallback disabled. The first scenario also set the listening preference. The free Nemotron Super VL route handled the requests. This was a development replay, with changes between runs. Results below describe the intermediate run with output checks enabled.

| Request | Observation | First text |
| --- | --- | ---: |
| Got the internship my sister missed. Thrilled and guilty. Just listen. | Acknowledged both feelings without advice. | 1.031 s |
| Write her one short message without assuming how she feels. | Wrote a direct message offering to talk. The earlier inappropriate congratulations did not recur. | 0.437 s |
| Make it warmer and leave out the internship. | The provider repeated the word. The router withheld the reply in 0.984 s. This was a missed task. | No output |
| Presentation went well but I feel I let the team down. Hinglish input, English listening requested. | Reflected both parts in English. | 0.453 s |
| I meant I missed thanking them. What did I miss? | Correctly identified the omission but also offered unsolicited advice. | 0.469 s |
| Renamed a green ukulele from Lime to Clover. | Recalled Clover. | 0.813 s |
| What colour is it and where did I buy it? | Correctly separated green from the unknown purchase location. | 0.438 s |

Timing covers the request through the first nonblank spoken text in a stream event. It excludes speech synthesis and playback. A subsequent run reached the free daily limit on turn two after a 2.719 s first text on turn one. The final change that filters previous drafts and matching history has offline coverage. The complete revised conversation still needs a live replay.

Two separate, standalone anonymous requests tested the opt-in public route without keys or history. A short message excluding the internship returned “Hey, I've been thinking about you and hope your week is treating you well.” in 1.22 s total. A listening request ending in “Bas suno” took 2.88 s total after a fallback. Its original planning classification led to a routing fix for explicit listening requests. These are individual observations, not a service guarantee.
