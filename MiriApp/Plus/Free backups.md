# Free backups in Adil Auto

With cloud access and fallback enabled, Miri uses only routes permitted in Tools. Each turn has one active request at a time. After any words have been released, the router stops trying alternatives for that turn. A provider can run out of capacity and all services can be unavailable at once.

## No new account needed

Free.ai and Kilo can answer with permitted recent context. BlockRun has a separate history switch. Anonymous OVHcloud receives only the current message. Its [anonymous quota](https://docs.ovhcloud.com/en/guides/public-cloud/ai-machine-learning/ai-endpoints-capabilities) applies per model. Adil Auto with extra routes enabled tries at most three eligible OVHcloud models per turn within the existing response budget. AI Horde remains a separate choice because volunteers see the question.

## Two optional accounts

Only use dedicated free accounts with billing disabled. Miri cannot check the billing tier of an arbitrary key. Leave these settings empty if the account could be charged. No key is needed for the anonymous routes.

| Provider | Environment variable read at startup | Model |
| --- | --- | --- |
| [Groq free plan](https://console.groq.com/docs/rate-limits) | `MIRI_GROQ_FREE_KEY` | llama-3.3-70b-versatile |
| [Gemini free tier](https://ai.google.dev/gemini-api/docs/pricing#gemini-3.1-flash-lite) | `MIRI_GEMINI_FREE_KEY` | gemini-3.1-flash-lite |

Supply secrets only through the local process environment. Each credential goes only to its provider. The extra routes and extra history switches apply to these accounts too. Providers may retain shared text. Turning off extra routes prevents these calls. No account is created, upgraded or topped up by Miri.

## Reproduce the restart check

On Windows with Edge and Python Playwright installed, run `python -B english_restart.py --live` from this directory. It sends fictional messages to live keyless routes and consumes free quota. It starts a separate vault, closes the first app and browser after 20 turns and starts fresh processes for the next 20. It checks corrections, missing information and learned preferences. The ignored local report under `private/` records attempted routes and full text responses. Review the wording separately. Audio is muted and the recorded time measures a completed turn.
