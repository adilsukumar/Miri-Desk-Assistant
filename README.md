<p><picture><source media="(max-width: 600px)" srcset="assets/readme/miri-hero-mobile.svg"/><source media="(prefers-reduced-motion: no-preference)" srcset="assets/readme/miri-hero.svg"/><img src="assets/readme/miri-hero-static.svg" width="100%" alt="Miri Plus for Windows. A smiling round face blinks beside a heart in this decorative illustration."/></picture></p>

<p align="center"><a href="#meet-miri">Overview</a> · <a href="#how-a-turn-works">Workflow</a> · <a href="#start-miri-plus">Setup</a> · <a href="#memory-and-privacy">Memory</a> · <a href="#recorded-results">Results</a> · <a href="#project-map">Project map</a></p>

<p align="center"><img alt="Platform Windows" src="https://img.shields.io/badge/PLATFORM-WINDOWS-A783F7?style=for-the-badge"/> <img alt="Setup uses Python 3.11" src="https://img.shields.io/badge/PYTHON-3.11-BCFCF6?style=for-the-badge"/> <img alt="Robot hardware in design" src="https://img.shields.io/badge/HARDWARE-DESIGN-F3D962?style=for-the-badge"/></p>

**Miri Desk Assistant is a Windows companion you can talk to, interrupt and pick up with later.** Ask her to add tea to a shopping list, remind you about it at six or just listen while you talk through a hard day.

[**Miri Plus**](MiriApp/Plus/Start%20here.md) is the current app. It runs in a browser on your PC and needs no Ollama installation. The round face above is concept art. You can try the [display preview](MiriApp/Plus/robot.html) through the running app. The [moving body](MiriApp/Moving%20body.md) is still a hardware design.

<a id="meet-miri"></a>
## Meet Miri

| Try this | What Miri does |
| --- | --- |
| “Miri, what time is it?” | Checks for her name at the start of a hands-free turn. Typed messages need no prefix. |
| “Add tea to my shopping list.” | Saves the item locally. Within two minutes, follow with “Remind me about it at 6 pm.” |
| “Daily briefing.” | Lists due and overdue items and reports focus status. |
| “That was too long.” | Uses feedback to adjust reply length. You can review and forget learned preferences in **Memory**. |
| “Miri, stop.” | Interrupts a spoken reply. Say “Miri, stop listening” to turn the microphone off. |

See the [assistant guide](MiriApp/Plus/Assistant%20guide.md) for device controls and the [companion guide](MiriApp/Plus/Companion%20guide.md) for check-ins, focus sessions and languages.

<a id="how-a-turn-works"></a>
## How a turn works

```text
Typed message ─────────────┐
                           ├─ Miri Plus on Windows
Room audio → local speech  │      ├─ Local tools → timers, lists, reminders
recognition → name check ──┘      ├─ Local recall → source passages
                                  └─ Optional cloud chat → Adil API → provider
                                               ↓
                                   Spoken reply + display details
```

For open-ended chat, [Adil API](MiriApp/Plus/Adil%20API.md) chooses a model based on the request and available routes. Miri can speak a short answer while showing more detail on screen. Hardware plans put sensing and motor control on a microcontroller and leave conversation processing on a separate host.

<a id="start-miri-plus"></a>
## Start Miri Plus

Use **Windows, 64-bit Python 3.11 and a recent Edge or Chrome**. Keep the parent `MiriApp` folder intact. Open PowerShell at the repository root.

```powershell
Set-Location MiriApp/Plus
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -B setup_audio.py
.\.venv\Scripts\python.exe -B miri.py
```

Skip the `setup_audio.py` line for typed chat and local tools. For voice, the [installer](MiriApp/Plus/setup_audio.py) checks 14 downloads against SHA-256 hashes in the [asset manifest](MiriApp/Plus/assets.json).

For later launches, use [Start Miri Plus.cmd](MiriApp/Plus/Start%20Miri%20Plus.cmd). Keep one app tab open and use **Quit** in the header to stop the server. It listens on the Windows loopback address. Keep it off the public internet.

1. **Start locally.** Try the shopping list above before connecting a provider.
2. **Try one cloud question.** In **Tools**, enable **Allow anonymous OVHcloud chat in this tab**. The route sends your current question and fixed instructions. It omits history, vault entries, audio and credentials. [Provider limits](https://docs.ovhcloud.com/en/guides/public-cloud/ai-endpoints-getting-started) apply.
3. **Continue a conversation.** Connect an [OpenRouter key](https://openrouter.ai/docs/api/reference/limits) in Tools and review the outgoing preview and sharing controls. A confirmed daily cap pauses shared OpenRouter routes until reset. Direct NVIDIA access requires your own eligible key. Check its billing terms separately.
4. **Speak hands-free.** In **Room**, confirm everyone nearby agrees and select **Listen for Miri**. Say her name and your request together on each turn. Anyone nearby can trigger recognition. The wake check can mishear speech.
5. **Optional Android mirroring.** Install [scrcpy](https://github.com/Genymobile/scrcpy) separately under `MiriApp/Plus/bridge/scrcpy-win64-v5.1`. Device actions require local approval.

<a id="memory-and-privacy"></a>
## Memory and privacy

- **Your words.** The microphone starts off. Room processes short audio windows locally. Optional background observations are temporary. A request addressed to Miri can enter chat and the optional archive. Details typed into a cloud question leave the computer.
- **Your records.** The password-protected vault uses AES-GCM. Tasks use Windows account protection in a separate file. Set archiving and automatic recall once in Memory. [Windows auto-unlock](MiriApp/Plus/Learning.md#windows-auto-unlock) can restore those choices at startup. Anyone using your signed-in Windows account can then access Memory.
- **Your corrections.** Start a follow-up with “Correction:” and the right answer. When you repeat the question, Miri can quote that correction from available sources. [Local learning](MiriApp/Plus/Learning.md) also uses reactions and repeated requests for detail. It does not automatically retrain the 4B model.
- **Your files.** Keep keys, vaults, recordings, databases, personal training exports and model weights out of Git. Review staged changes even with the [ignore rules](.gitignore) in place.

<a id="recorded-results"></a>
## Recorded results

**Voice.** In the [hands-free report](MiriApp/Plus/Hands-free%20tests.md), a synthetic voice asking for the time produced speech after 0.94 seconds in one local run. The test used a virtual microphone in Edge. Human accents, room noise and speaker echo can change the result. [Listen to the sample](MiriApp/Plus/Miri%20voice%20test.wav) or read the [latency notes](MiriApp/Plus/Latency%20tests.md).

**MiriLM experiment.** MiriLM V2 is a private Qwen3 4B adapter trained on 2,048 synthetic dialogues. The [V2 comparison](MiriApp/Plus/mirilm/results/v2/README.md) used seven scripted two-turn conversations.

| Route | Core tasks passed | Median time to first text |
| --- | ---: | ---: |
| Adil API · Nemotron Super VL | 11/14 | 0.830 s |
| MiriLM V2 | 9/14 | 0.146 s |
| Qwen3 4B FP16 | 7/14 | 0.174 s |

V2 handled a revised schedule in Hinglish but missed a bicycle’s colour and a room number. Qwen ran on a warm Tesla T4. Adil timings include network and response parsing. These figures exclude speech playback, cold starts and hosted queues. The small sample gives no general accuracy or speed guarantee. **Adil API remains the main chat route.** The private adapters are experimental.

<details>
<summary>Reproduce the application checks</summary>

From `MiriApp/Plus` with the virtual environment active, use Python and Node.js. Browser checks require Edge. The voice check needs the audio assets.

```powershell
python -B -m unittest test_adil test_cloud test_organizer
Get-ChildItem test_*.js | ForEach-Object { node $_.Name }
node edge/test.mjs
python -m pip install playwright
python -B test_routes_ui.py
python -B test_adaptation_ui.py
python -B voice_check.py
```

The routes check simulates a shared cap and a failed first provider. Its optional `--live` flag sends a fictional question to the anonymous service. The voice check uses synthetic speech. Its `--live` flag uses the saved account and consumes quota.

</details>

<a id="project-map"></a>
## Project map

| Path | What to look for |
| --- | --- |
| [MiriApp/Plus](MiriApp/Plus) | Current [Windows server](MiriApp/Plus/miri.py), [browser app](MiriApp/Plus/app.js), [memory](MiriApp/Plus/mind.js) and [organizer](MiriApp/Plus/organizer.py) |
| [Adil router](MiriApp/Plus/adil.py) · [edge worker](MiriApp/Plus/edge) | Provider selection and optional cloud infrastructure |
| [QLoRA notebook](MiriApp/Plus/Miri-Qwen-QLoRA.ipynb) · [MiriLM](MiriApp/Plus/mirilm) | Fictional voice and display examples, [first GPU trial](MiriApp/Plus/mirilm/results/README.md), [V2 transcripts](MiriApp/Plus/mirilm/results/v2/conversations.json) and [hosting limits](MiriApp/Plus/mirilm/availability.md) |
| [Miri.html](Miri.html) · [MiriApp](MiriApp/START%20HERE.md) | Earlier prototypes and their original instructions |

**Licensing.** This repository has no project-wide license file. Check the terms of [faster-whisper](https://huggingface.co/Systran/faster-whisper-tiny), [YAMNet](https://huggingface.co/zeropointnine/yamnet-onnx), [Kokoro](https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX) and [Piper](https://huggingface.co/rhasspy/piper-voices) before redistributing speech assets. See the [Lessac model card](MiriApp/Plus/voice/lessac-card.txt).

<p><picture><source media="(max-width: 600px)" srcset="assets/readme/miri-closing-mobile.svg"/><source media="(prefers-reduced-motion: no-preference)" srcset="assets/readme/miri-closing.svg"/><img src="assets/readme/miri-closing-static.svg" width="100%" alt="Decorative Miri focus timer with a sweeping hand and a mint progress ring."/></picture></p>

<p align="center"><a href="#meet-miri">Back to Miri</a> · <a href="MiriApp/Plus/Start%20here.md">Start here</a> · <a href="MiriApp/Plus/Learning.md">Manage memory</a> · <a href="MiriApp/Plus/mirilm/results/v2/README.md">Read the comparison</a></p>
