# Phase 4 · Reasoning checks

Miri can calculate some answers locally and show the working on the display. In normal chat the local check runs before cloud generation. The automatic Adil route also checks these problems before requesting a provider.

- Floating objects in water. Add a load, hold the object down at rest and release it. The release calculation assumes ideal still water, unchanged displacement at that instant and no other support.
- Team schedules. Recalculate equal slots after mergers, a single break, longer slots or a revised introduction.
- Study plans. Build timed blocks with breaks, handle a delayed start with a fixed end and distinguish planned work from reported completion. Times use a 12-hour clock and assume no clock change.
- Short arithmetic equalities. Check addition, subtraction, multiplication, division and parentheses with exact fractions.

The chat check uses at most eight recent eligible user messages. Disabling recent context removes that input. The check has no separate persistent store. Its local answers are excluded from automatic conversation sharing. Existing journal and optional vault sharing settings still apply.

These are limited English patterns. Unsupported requests continue through the normal assistant. The separate cloud check holds selected quantitative responses until generation completes and can reject a wrong standalone equation with an integer result before playback. This may add latency. It cannot verify arbitrary prose, units, every assumption or current facts.

## Reproduce

Run from MiriApp/Plus with Python and, for the browser test, Playwright and Microsoft Edge.

    python -B -m unittest test_reasoning
    python -B phase4/browser_test.py

The unit tests replay the Phase 1 workshop, buoyancy and study threads, vary loads and schedules, and simulate a provider returning an incorrect equation before a successful retry. The isolated browser test exercises thirteen typed turns with a temporary vault and external browser requests blocked. It checks a 27 N raft load, 33 N while held, 6 N upward on release, a revised showcase with three minutes spare, an incorrect product and a study plan crossing midnight, two source links and a simulated provider failure followed by a draft request. It does not measure microphone or speaker timing.

## Additional checks

**Average speed.** Two positive whole speeds in km/h support equal distances, equal times and a corrected first or second speed. Equal distances use the harmonic mean, while equal time uses the arithmetic mean. An unspecified split triggers a clarification. Time stopped, mixed units and additional legs fall outside this solver.

**Source-backed answers.** A small local astronomy reference uses [NASA’s Venus facts](https://science.nasa.gov/venus/venus-facts/) and [Mercury facts](https://science.nasa.gov/mercury/facts/). Venus’s approximate mean solar day is derived from retrograde rotation and orbital frequencies. The World Bank index contains 211 economies and territories with a capital listed in the [country directory](https://api.worldbank.org/v2/country?format=json&per_page=400), retrieved 2026-12-29. The display identifies the source and links to the record. The capital field can omit secondary seats of government. It cannot resolve historical or disputed claims. To update the snapshot, review the [country API](https://datahelpdesk.worldbank.org/knowledgebase/articles/898590-country-api-queries) and run python -B phase4/refresh.py. The refresh sends no personal data.

**Live lookups.** With cloud, free fallback and Wikipedia allowed, try “Look up inertia” or “Verify that Japan is an island country.” Only a short subject goes to Wikipedia. A simple classification must match the start of the article definition. Failure to match leaves it unconfirmed. This is single-source evidence. The full conversation is never sent to Wikipedia by this feature. Separate cloud history and archive choices still apply. Local checks decline selected current weather, prices and scores without live evidence. They do not detect every time-sensitive request.

**Corrections.** On selected cloud replies, Miri checks up to 24 allowed messages for explicitly changed venues, dates, budgets, names and other supported fields. The assistant’s own statements cannot establish those facts. A stale reply can be withheld and another provider tried. Explicit corrections sent with chat history permission can remain in the temporary context after an attempted provider failure. No reply is invented. Checks are limited to the text available to that route. They do not guarantee perfect memory or eliminate invented details. Draft and comfort checks remove some invented scenes, unsupported sign-offs and editing notes. A recently timed-out primary gets a shorter first attempt on eligible retries for 90 seconds, cleared by a successful answer.

## Voice reproduction

Run from MiriApp/Plus with installed speech models, Playwright, Edge and free provider access. The live test sends fictional prompts to configured providers and can use free quota. It runs with an isolated temporary vault, turns on context for the test, uses a generated microphone stream and measures onset at the browser audio output. It does not record the room. Keep the generated files local.

    python -B -m unittest test_reasoning test_verification
    python -B phase4/probes.py
    python -B voice_check.py --phase4 --live --intro --record
    python -B phase4/audit_voice.py voice-test/phase4.json
    python -B phase4/report.py

The report uses the matching full run and recording. The audit expects a reply, a matching spoken opening, audio and correct cloud provenance for each turn. Partial replays can be passed to the audit after a full file, with later entries taking precedence. Report test failures separately. The first nine prompts were used for development and guest comparison. The last three check geographic reasoning. [Read the trial notes](RESULTS.md).

If a listening response times out after a complete opening, Miri can retain complete sentences from the provider. This is limited to sufficiently long, relevant reflections and still goes through the normal checks. The display labels this case as shortened. For a local comparison with a second support replay, keep the full run under phase4.json and phase4.webm, save the additional three turns as phase4-retest.json and phase4-retest.webm beside them, and run python -B phase4/report.py --retest.
