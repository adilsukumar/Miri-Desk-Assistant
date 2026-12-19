# Miri Plus · First spoken answer

Measured from typed Send to the first audio samples above 0.008 amplitude on the Web Audio voice output, sampled every 5 ms in muted Edge. The browser used a warmed Lessac voice and live free cloud inference with scripted conversations. This excludes transcription, user approval time, cold startup and physical speaker delay. Answer ready means the completed response reached the browser.

| Test | First sound | Answer ready |
| --- | ---: | ---: |
| Split 15 minutes of guitar practice | 1.992 s | 3.34 s |
| Hinglish follow-up reducing it to four minutes | 0.979 s | 2.20 s |
| Poem, initial response | 1.338 s | 1.30 s |
| Why the Moon has phases | 1.227 s | 2.80 s |
| Poem, revised prompt | 1.212 s | 1.17 s |
| Split rehearsal time after setup | 1.018 s | 1.44 s |
| Discount and tax, cloud alone | 25.645 s | 27.01 s |
| Same question with local percentage calculation | 0.277 s | 33.94 s |

## What the answers showed

The guitar plan changed from five minutes each for warm-up, technique and songs to one, one and two minutes. The first poem answer missed part of the mixed emotion. The revised version acknowledged both pride and fear. The rehearsal plan correctly divided 24 minutes into three eight-minute blocks.

On the last test, the local calculator spoke “7.5 percent of 240 is 18.” The model's first text took 31.54 seconds. It verified 222 after discount, 11.10 tax and 233.10 total. The model repeated the opening sentence in speech. A subsequent fix passed a regression test using that exact response. The final spoken sequence was not remeasured live.

## Limits

These are individual development runs across revisions, including a repeated prompt. They do not establish typical latency or accuracy. Earlier provider stalls exceeded 40 seconds. Everyday requests can skip extended reasoning on supported models. Task detection can be wrong. Code, complex math and explicit checks can take much longer. A supported standalone percentage can run locally. For longer questions, only a recognized opening percentage is calculated early. Other results remain model-generated.

With retry on, a delayed backup can use additional free quota and receive the same context. Free capacity varies. For a physical robot, benchmark from the end of actual speech to speaker output next, including speech recognition and Wi-Fi.
