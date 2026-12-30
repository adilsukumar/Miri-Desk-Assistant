# Phase 6 · More responsive listening

## What changed

Miri checks the first sentence of a personal reflection against the current message and recent assistant replies. A pronoun swap or an already-used line can give way to a later sentence from the same model. The early speech path still requires a complete sentence and the grounding checks. The fallback text stream now feeds additional sentence boundaries into that check. Earlier user details remain available for a correction when the route has permission to see them.

The listening prompt asks for a short, personal opening and fuller comfort on the display. The writing path asks for sendable text and checks exclusions. The microphone path primes local speech synthesis, starts a recognition preview slightly earlier, and recognizes a closing request for one sentence. The homophone repair for a saved seat is limited to performance or venue language, with exclusions for gardening.

This changes instructions and validation. It does not train model weights. Word overlap can miss paraphrases and can discard a short phrase the speaker would have appreciated. Inferred feelings still need human review. The local recognition fix is a heuristic.

## Repeat the trial

From MiriApp/Plus on the configured Windows installation with local voice files, Python dependencies, Edge and Playwright, run the following commands.

~~~text
python phase6/probes.py
python voice_check.py --phase6 --live --intro --record
python phase6/measure.py
~~~

The live command consumes free quota. It uses fictional speech, a temporary vault and two separate three-turn histories. It enables free routes and conversation sharing for this disposable session. Generated audio and reports stay under the ignored voice-test paths. The recording is from the browser mixer. No human microphone or physical robot was used.

The first story tests missing a sibling’s performance, correcting the interpretation, then asking for a two-sentence text with no excuses or promises. The second tests a deliberately declined promotion, a request for celebration and a workplace message protecting weekends.

Times are milliseconds from the end of voiced input to detected output audio. The measurement script excludes isolated greetings and counts missing turns as misses. Read the transcript too. A fast sentence can still get the situation wrong.

## Development runs

| Run | Turn 1 | Turn 2 | Turn 3 | Turn 4 | Turn 5 | Turn 6 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Initial | 2814 | 1217 | 2152 | 1210 | 2443 | 1669 |
| After recognition fix | 5447 | 1740 | greeting | 4951 | 4791 | 3131 |
| Primary hit quota | 8089 | missed | missed | 2129 | 4073 | 8158 |
| Fallback retest | 4127 | 4408 | missed | 2704 | 7211 | 2224 |
| Final fallback run | 3942 | 2849 | 2458 | 3808 | 2198 | 2515 |

The final run used Free.ai Qwen and Kilo NVIDIA Nemotron. All six produced audio. The median was 2682 ms and none reached two seconds. Free quota, provider latency, local recognition and synthesis vary between runs. These are development results on repeated inputs, with no independent ChatGPT scoring.

Earlier trials confused a seat with a seed, reversed who wanted to see whom and added an excuse to a message. The final run corrected these, retained the weekend boundary and delivered the two-sentence message. It still described relief instead of fully joining a celebration, and one response imagined a scene involving an empty chair. After the recording, the last opening-filter change removed two generic leads in a text replay of the four listening turns. The live timings above predate that final filter. There is no guarantee of two-second speech, perfect grounding or accurate inference of feelings.
