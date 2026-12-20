# Miri Plus quality checklist

## Completed and tested

- [x] Keep Adil API as the main conversational route. In the [14-turn comparison](mirilm/results/v2/README.md), its Nemotron route passed 11 core tasks and MiriLM V2 passed nine. The unmodified Qwen model passed seven.
- [x] Answer supported questions locally before asking a model. The conversation shows Local and the tool category. Calculations show the working and send just the short result to speech.
- [x] Look up explicitly stated object attributes, names, purchase dates, class schedules, rooms and teachers. Show the underlying user statements under Sources. Ask about conflicting values and identify missing details separately.
- [x] Use session history and the existing encrypted vault. For saved notes, enable automatic search or pin a specific note. Archiving, search, cloud history and cloud memory remain separate controls.
- [x] Recompute supported time splits, rupee budgets and discounted prices when a quantity or tax basis changes. Unsupported wording can still go to a model.
- [x] Reflect two explicitly described feelings on a listening request in English, Hindi or Hinglish. Hand open-ended advice and writing back to the conversational route.
- [x] Keep local listening and calculation turns out of cloud history by default. In Tools, enable both recent cloud turns and the separate local-turn option if a later cloud question should include a self-contained local exchange. Disabling the option clears the shared history flags. Memory lookups and derived local replies are excluded from that history. Cloud memory has its own permission.
- [x] Preserve the current page as streamed text arrives. Wrap Indic combining marks, joined emoji and right-to-left lines on the round screen. Use the left or right side to change pages, or use arrow keys, Home and End.
- [x] Make the tools available to private MiriLM evaluation through `python -m mirilm.hosted_bench SPACE --tools` from Plus. It uses fictional examples and a configured private Space. The ordinary benchmark still measures raw model behavior.

## Try it

1. Save “My camera is silver.” in the vault, then ask “What colour is my camera?” Expand Sources and check the original note. Disable it to exclude it from lookup.
2. Say “We have 60 minutes. Prep takes 10 minutes. Divide the rest into 4 equal sessions.” Then say “10 fewer minutes.” The answers should be 12 minutes 30 seconds and 10 minutes.
3. Say “I’m relieved and tired. Just listen.” Then ask “Can you reflect that back?” Both turns can run locally.

## Evidence and limits

The end-to-end test used Edge with a disposable encrypted vault, muted audio and a mock provider. On the development examples, 12 of 14 turns used local tools. Two open-ended follow-ups went to the provider. This is routing coverage on known examples, not a new intelligence score. The test also reloaded the vault, checked a sourced answer, and disabled automatic search.

Separate calls to free Nemotron used the two scripted follow-ups after local listening. The screening suggestion was a grounding exercise. The first draft for a friend invented exams. After changing the drafting instruction, the retry returned “Hey, want to catch up soon?” A single retry cannot establish reliability.

Local lookup uses bounded patterns, inputs up to 2,000 characters and up to 100 matching short source records. Use Exact recall for broader searches. A pronoun needs a clear preceding subject. The private model test used a mock client for the tool handoff. No new weights were deployed.

A separate 12-prompt wording check produced nine relevant local answers and three deferrals. Two were intentional for another person's emotions and an unspecified classroom. The third used a compact time split. Support for that form was added after the check, with regression tests. This was a developer check, not a blinded evaluation.

- [x] [Test spoken questions with two virtual input voices](voice-test/results/README.md), real local recognition, the live Adil API and measured answer audio. Include missed answers and provider delays.

## Remaining checks

- [ ] Run a blind set of unfamiliar conversations and paraphrases before claiming further model improvements.
- [ ] Measure end-of-speech to audible answer on a real microphone and speaker, including interruption and network delays.
- [ ] Verify pagination, touch targets and text size on the physical circular display.

## Reproduce offline

Run from MiriApp/Plus with the project and test dependencies installed.

~~~powershell
python -B -m unittest test_grounded test_cloud test_adil test_organizer
python -B test_adaptation_ui.py --grounded
foreach ($test in Get-ChildItem test_*.js) { node $test.Name }
Set-Location mirilm
python -B -m unittest test_empathy test_recall_tools test_hosting
~~~
