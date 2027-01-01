# Companion voice trial

Three fictional conversations tested how Miri responded to a change of emotional meaning, a request to listen and a later request for words to send. Each had a clean history. Kokoro supplied synthetic speech through Edge, local speech recognition transcribed it, live providers generated replies and Web Audio measured the first playback of Lessac speech after the input ended. These timings exclude physical room and speaker effects. A quick opening can still be an echo.

| Conversation | OpenRouter | First audio in seconds by turn |
| --- | --- | --- |
| Being chosen by a friend, happy tears, playful text | Normal routing | 2.891 / 2.409 / 1.770 |
| Declined promotion, overlooked work, request for credit | Simulated quota limit | 2.063 / 3.742 / 1.940 |
| Failed driving test, Dad's support, quiet evening | Simulated quota limit | 2.029 / 1.755 / missing |

Eight of nine delivered. Three of nine started within two seconds. Median among delivered replies was 2.046 seconds. During the simulated outage five of six delivered and two of six started within two seconds. An earlier setup attempt with cloud disabled produced local responses and was excluded. The harness now checks cloud settings before each turn.

Miri recognized the effort behind the failed driving test and avoided giving advice when asked to listen. Some openings repeated the story, and references such as bedtime assumed details the user never gave. These observations led to stricter echo checks and guidance against imaginary details. The trials span development changes and do not establish the final build's acceptance score.

The last draft hit an undefined variable in wording validation. After fixing it and adding a provider regression test, we replayed only that question in isolation. Kilo returned HTTP 503 and Free.ai delivered a thank-you and request for a quiet evening. Audio began at 2.760 seconds. The draft assumed the evening would be spent together. This diagnostic had no prior conversation and is excluded from the original score.

## Reproduction

Run from MiriApp/Plus with the project's speech dependencies and Edge installed. These commands contact live providers and use free quota. Archive previous local recordings before reusing the same filenames. Use fresh questions for release decisions.

    python companion_voice/probes.py
    python voice_check.py --companion --live --intro --record --only 0,1,2
    python voice_check.py --companion --capped --extra --block --intro --record --only 3,4,5
    python voice_check.py --companion --capped --extra --block --intro --record --only 6,7,8
    python companion_voice/measure.py

See [the separate guest comparison](COMPARISON.md) for the text reasoning checks.
