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

The unit tests replay the Phase 1 workshop, buoyancy and study threads, vary loads and schedules, and simulate a provider returning an incorrect equation before a successful retry. The isolated browser test exercises nine new typed turns with a temporary vault and external browser requests blocked. It checks a 27 N raft load, 33 N while held, 6 N upward on release, a revised showcase with three minutes spare, an incorrect product and a study plan crossing midnight. It does not measure microphone or speaker timing.
