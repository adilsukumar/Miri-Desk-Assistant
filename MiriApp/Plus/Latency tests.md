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

## Free AI defaults and spoken conversations

The desktop launcher recognises a local, untracked permission marker at `private/free-ai.enabled`. With that marker, regular launches enable cloud chat, automatic fallback, OVHcloud, BlockRun, Free.ai and Kilo. An existing OpenRouter key remains eligible. There is no automatic registration or paid retry. New providers receive the current message when selected. Their history permissions and vault sharing start off. Lock clears these permissions for the tab. The marker is local to this checkout.

When permitted, typing or a locally detected wake phrase can start a TLS handshake. Providers can see a connection from your IP. This step sends no HTTP request, speech or prompt. The app still waits for the actual question before generation.

### Installed route trial

[Eight measured turns](voice-test/results/installed.json) used synthetic microphone clips in muted Edge, with the Lessac voice and spoken introductions enabled. The timer starts at the last audible input sample and ends at the first observed audio in the playback graph. This includes recognition, cloud routing and local voice synthesis. It excludes physical speaker delay. The speech input to the synthesizer was checked against the beginning of each displayed answer.

| Topic | First audio | Complete response |
| --- | ---: | ---: |
| Feeling left out | 2.011 s | 5.44 s |
| Message to friends | 1.597 s | 1.86 s |
| Greenhouse fan | 1.584 s | 4.51 s |
| Hotter outdoor air | 2.089 s | 4.06 s |
| Promotion advice | 1.708 s | 6.85 s |
| Short personal draft | 1.621 s | 1.93 s |

All six used the free NVIDIA Nemotron 3.5 Super VL route through OpenRouter. Median onset was 1.665 seconds. Four started within two seconds. The first was a brief emotional acknowledgement. The greenhouse follow-up had awkward wording about when ventilation helps. These are small development samples, with repeated prompts and variable provider load. They do not establish an accuracy score or a guaranteed response time.

[Earlier run](voice-test/results/prepared-live.json) and [CPU tuning run](voice-test/results/prepared-cpu.json) used different versions of the speech pipeline. An intervening trial spoke 50 km/h before correcting itself to 45 on screen. A calculator now handles supported equal-time and equal-distance questions directly. The [calculator retest](voice-test/results/prepared-final.json) and the last two installed turns are separate from the AI timing figures. The latter produced 40 and 45 km/h in 1.096 and 1.033 seconds respectively.

To repeat from this directory with the local installation permission, installed voice assets and existing test clips, run the following command. It spends free quota and replaces the installed trial report.

~~~powershell
python -B voice_check.py --live --installed --fresh --pairs --intro --only 17,18,24,25,26,27,28,29
~~~
