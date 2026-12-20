# Voice tests during an OpenRouter account cap

An isolated Edge session received synthetic Bella and Emma audio through a virtual microphone. Miri used local speech recognition and Lessac speech output. The test measured time from the last input sample above the silence threshold to the first detected output audio after volume control. Browser playback was muted at the operating system boundary. No personal chats or microphone recordings were used.

| Voice input | Result | First audio |
| --- | --- | ---: |
| I forgot to water the plants | No wake word, no speech or cloud request | — |
| Friends went out without me | Local support | 816 ms |
| What should I say to them? | Draft grounded in the preceding turn | 718 ms |
| Failed exam after studying all week | Comfort without advice | 857 ms |
| What is photosynthesis? | [Wikipedia contributors](https://en.wikipedia.org/wiki/Photosynthesis), [CC BY-SA](https://creativecommons.org/licenses/by-sa/4.0/) | 1,690 ms |
| Hours in three weeks | 504 hours | 669 ms |
| Finished a painting | Acknowledged the painting | 683 ms |
| Exhausted with work left | Acknowledged fatigue | 843 ms |

[Seven spoken answers and one wake control](companion.json) used introduction-only speech. Median onset was 816 ms. The Wikipedia passage was omitted from the published trace. An earlier run took 2,745 ms for that lookup. The new speech splitter starts a long sentence at a phrase boundary. Network and system load also varied. A [separate full playback](companion-full.json) of the exam response started at 925 ms and sent all six sentences to synthesis.

These tests measure this laptop under a specific workload. They do not establish performance for arbitrary generated answers, physical microphones, room echo, or robot speakers. OpenRouter was capped. No live generative model produced these seven replies. The browser integration test uses simulated providers and a simulated serial stream. The ESP32 sketch awaits a physical board test.

Run from MiriApp/Plus after installing the desktop speech models and Playwright with Edge. The live commands may consume free requests if the account has capacity. The second run overwrites the temporary trace, so save it first.

~~~powershell
python -B voice_probes.py
python -B voice_check.py --fresh --only 16,17,18,19,20,21,22,23 --live --reference --record --intro
python -B voice_summary.py
python -B voice_check.py --fresh --only 19 --live --record
python -B voice_summary.py
python -B test_routes_ui.py
~~~
