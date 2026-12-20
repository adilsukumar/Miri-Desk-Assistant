# Hands-free voice tests

The user side was synthetic speech from two voices. A virtual microphone fed real-time audio into Edge. Miri ran the production audio worklet, local Whisper model, wake check, conversation router and Lessac playback. The test measured from the scheduled last input sample above 0.009 amplitude to the first output above 0.008, sampled every 5 ms after the volume controls. Browser scheduling introduces some variation. Neither physical speaker echo nor a human accent was tested.

See the [expanded Adil voice trial](voice-test/results/README.md) for the latest 16-clip evaluation and full traces.

## Recorded local run

| Input | Observation |
| --- | --- |
| How are you doing today? | No reply |
| Miri, what time is it? | 0.94 s to speech |
| Miri, stop. | Stop recognized after 1.24 s. The mic remained active. |
| Interrupt a long answer with a discount and tax question | 1.48 s to speech. Correct total 233.10 |
| I was talking to Miri about the moon. | No reply |
| Miri, what is fifteen percent of two hundred? | 1.18 s to speech. Correct answer 30 |

The interruptions start with scripted long replies to give the simulated speaker time to interrupt. The calculator supports a limited grammar. The recognizer added an extra word before the tax percentage on one run. This phrasing now works. A pause after Miri used to split a turn. The worklet now holds short segments longer and invalidates draft transcripts when speech resumes.

## Live cloud run

In an earlier run with spoken audio, the Moon phases question took 3.04 s to first answer audio. A spoken request for a simpler explanation took 5.71 s. The follow-up correctly referred to the illuminated part of the Moon. After local decoding was moved into the end pause, further attempts hit free provider rate limits. No final cloud speed improvement is claimed. Local tools remained available.

## Reproduction

In the Plus directory with Edge and Python Playwright installed, run python -B voice_check.py for local testing. Add --record to write voice-demo.webm. The optional --live switch loads the connected key and sends the scripted conversation over the free routes. It can consume quota. Use node test_room.js for deterministic boundary checks. The recording uses the browser mix. It contains no live room audio.
