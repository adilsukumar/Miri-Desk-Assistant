# Miri Desk Assistant

Miri is a Windows desk companion with an animated face, interruptible speech, a local memory vault and a round display preview. **[Miri Plus](MiriApp/Plus/Start%20here.md)** is the current application. The standalone HTML and parent MiriApp files are earlier prototypes. Plus does not need Ollama.

## Run Miri Plus

Use Windows with 64-bit Python 3.11 and a recent Edge or Chrome browser. From the repository root in PowerShell, run

~~~powershell
Set-Location MiriApp/Plus
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -B setup_audio.py
.\.venv\Scripts\python.exe -B miri.py
~~~

The audio setup downloads 14 local speech assets and checks their SHA-256 hashes against [assets.json](MiriApp/Plus/assets.json). The upstream projects are [faster-whisper](https://huggingface.co/Systran/faster-whisper-tiny), [YAMNet](https://huggingface.co/zeropointnine/yamnet-onnx), [Kokoro](https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX) and [Piper Lessac](https://huggingface.co/rhasspy/piper-voices). Review their terms before redistribution. You can skip the audio download for typed chat and local tools.

Use **Start Miri Plus.cmd** for subsequent launches. Quit from the header to shut down the local server. The standard launcher reuses a live server. Do not expose this loopback app to the internet.

## Try a conversation

1. Open **Tools** and enable **Allow anonymous OVHcloud chat in this tab** for a no-login standalone question. Try “How should I split 12 minutes of piano practice?” Public capacity varies. The [provider documents](https://docs.ovhcloud.com/en/guides/public-cloud/ai-machine-learning/ai-endpoints-getting-started) a per-model, per-IP limit. No credentials, vault entries or chat history are attached to this route. Anything in the current question goes to the provider.
2. For conversation history, connect an [OpenRouter](https://openrouter.ai/docs/api/reference/limits) key in Tools. Keep private material out of requests unless you intend to share it. Review the context and preview controls. Adil API chooses a model automatically. During a confirmed daily limit, all shared OpenRouter routes pause until the reported reset. Direct NVIDIA access requires your own eligible free developer key. Miri cannot verify its billing terms.
3. For hands-free chat open **Room** and confirm consent. Say “Miri, what time is it?” Interrupt with “Miri, stop” or ask a new question starting with her name. Turn off the mic with “Miri, stop listening”. Wake recognition can be wrong. Anyone nearby can trigger it.
4. Try a timer, a reminder or a list without a chat provider. To use optional Android mirroring, install [scrcpy](https://github.com/Genymobile/scrcpy) separately under MiriApp/Plus/bridge/scrcpy-win64-v5.1. Device actions need explicit local approval.

## Explore the project

- [Voice, storage and controls](MiriApp/Plus/Assistant%20guide.md) · [Voice test report](MiriApp/Plus/Hands-free%20tests.md) · [Synthetic audio demo](MiriApp/Plus/Miri%20voice%20test.wav)
- [Feedback and memory](MiriApp/Plus/Learning.md) · [Adil API and robot hardware](MiriApp/Plus/Adil%20API.md) · [Movement design](MiriApp/Moving%20body.md)
- [Miri QLoRA notebook](MiriApp/Plus/Miri-Qwen-QLoRA.ipynb) uses fictional conversations to train the structured voice and display reply format. [MiriLM](MiriApp/Plus/mirilm) is a separate adapter experiment with approved examples. Never publish personal training exports. Free GPU availability and permanent model hosting are separate issues.
- [MiriLM GPU trial and live Adil API comparison](MiriApp/Plus/mirilm/results) includes transcripts, timing checks and a reproduction guide. This experimental adapter remains private and is disabled in the assistant.
- [MiriLM V2](MiriApp/Plus/mirilm/results/v2) covers 2,048 synthetic training dialogues, a 14-turn test and the Adil API follow-up replay. Model weights remain private.

## Verify changes

From MiriApp/Plus with the virtual environment active, use Python and Node.js.

~~~powershell
python -B -m unittest test_adil test_cloud test_organizer
Get-ChildItem test_*.js | ForEach-Object { node $_.Name }
node edge/test.mjs
python -m pip install playwright
python -B test_routes_ui.py
python -B test_adaptation_ui.py
python -B voice_check.py
~~~

The browser checks require Edge. The routes test simulates a shared cap and a failed first provider. With the optional --live flag it sends a fictional question to the anonymous service. The voice test uses synthetic speech. Its --live flag uses the saved cloud account and consumes quota. Performance samples are individual trials and do not guarantee latency or accuracy.

## Private files

Keep secrets, vaults, recordings, real training sets, adapter weights and local databases out of Git. The ignore rules exclude common state and model files. Check staged files before publishing. Use the cloud provider controls to decide which conversations leave your computer.
