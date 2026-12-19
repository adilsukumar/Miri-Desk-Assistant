# Adil API and the Miri hardware split

The working service lives inside miri.py on loopback. Browser requests use the session header X-Miri and same-origin checks. It is unsuitable for direct internet exposure. The Adil API endpoints are POST /adil/v1/models, /adil/v1/scores, /adil/v1/chat and /adil/v1/stream. The last streams newline-delimited JSON with partial and final records. The app uses /stream, an alias. No raw reasoning is forwarded.

## Testing

Run python -B -m unittest test_adil test_cloud test_organizer and node edge/test.mjs from Plus. The bundled adil_scores.json holds fictional answers only. To repeat live tests, python -B adil_benchmark.py uses a saved OpenRouter key and up to 12 free requests. Check the text before trusting the keyword scores. The selection logic does not retrain a model. Compare the latency and accuracy on repeated prompts before changing the priorities.

## Electronics

Use the ESP32-C3 SuperMini for pet sensing, switches, mute indicator, motion sensors and motor control. Keep cliff detection, motor current limits and a fail-stop watchdog on the device. If the host goes silent, stop movement locally. Keep open-ended language output away from motor commands.

Keep the MotoBook as host for the current Windows UI, audio, memory and inference gateway. The prototype screen is HDMI with touch over USB. For independent hardware, prototype an ESP32-S3 with PSRAM, an attached supported display and I2S audio as a network terminal. A standalone Linux board is another option for a browser and local audio. Neither is a drop-in port of this Windows code. A 720 by 720 frame at two bytes per pixel is 1,036,800 bytes, so a C3 would require tiled rendering or a display controller with its own memory. The current prototype has no flashed firmware.

## Optional hosting

The edge directory contains a separate text-only Cloudflare Worker proof of concept with a mocked unit test. It uses the Workers AI binding, not the full desktop router. It has not been published or tested on a real account. Provision only on the Workers Free plan. After account setup, use Wrangler in edge to configure a random MIRI_DEVICE_TOKEN secret of at least 32 characters. Do not put provider keys in the robot. Use TLS and send the device token in a Bearer authorization header on POST /adil/v1/chat with JSON containing text. Give each deployed device revocable authentication and rate limits before real deployment. The prototype cannot promise permanent free quotas, uptime or unlimited use. Never expose the Windows server or its organizer and device endpoints publicly.
