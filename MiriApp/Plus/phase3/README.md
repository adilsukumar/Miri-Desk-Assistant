# Phase 3 · Cross-session memory

Miri keeps the original words of archived turns in the encrypted local vault. A fresh session rebuilds recall from enabled cards. There is no second persistent memory index. Automatic search and archiving can be switched off independently. Explicitly saving a card still works when ordinary archiving is paused.

## Try a conversation

1. In Talk, say “Remember that my ceramics tutor is Lina. My studio number is 418.”
2. Say “Remember that I was nervous about the Aurora kiln because my first bowl cracked.”
3. With archiving enabled, say “Correction: my ceramics tutor is Farah.” This excludes the earlier card, preserves its other sentence as a separate entry and clears temporary chat. You can inspect the excluded original under Memory.
4. Reopen Miri with automatic recall and adaptation enabled. Ask “Who is my ceramics tutor?” and “What is my studio number?”
5. Try “I finally used the Aurora kiln again!” Look for the dated earlier moment below the answer. Use “Show me everything about Aurora kiln” or “/timeline Aurora kiln” for all available entries containing that phrase in order.
6. Say “Forget my ceramics tutor”. Read the complete records in the local dialog, uncheck anything you want to keep and confirm deletion. Cancel leaves the vault alone.

## What the controls mean

- Local memory commands and matched recall bypass cloud generation. A matching emotional passage can appear below the reply even when sharing is off. Only eligible notes can be included when vault sharing is explicitly enabled on a supported route. An anonymous route can still receive the current message or permitted recent history under separate settings.
- The emotion matcher uses explicit words, names and overlapping topics. It shows up to two related passages and can miss paraphrases or connect similar stories incorrectly. A past feeling is evidence of what someone said then. It does not establish how they feel now.
- For best results use the same subject in simple corrections, such as “My tutor is…” and “Correction: my tutor is…”. When the subject matches, older versions are disabled. This can affect multiple people if the description is ambiguous. Check excluded cards or use the individual Correct button for complex changes. Contradictory statements without a clear correction can prompt a clarification.
- Forget searches literal words, excluded entries, matching fact versions and linked conversation pairs. It removes whole selected records, clears temporary chat, and leaves other entries alone. Review other spellings, paraphrases, old exports, separate feedback examples, room notes, external services and other running sessions separately. Deleting a single card in Memory does not cascade. The app cannot revoke an earlier provider request.
- The vault supports up to 100,000 entries within 32 MB of serialized data and 65,536 characters per entry. Cloud context is smaller than the vault. Exact recall and the timeline give access to original passages. There is no guarantee of perfect semantic recall.

## Verification

Run node test_memories.js and python -B -m unittest test_memory_phase3 from MiriApp/Plus. The synthetic checks cover a 10,000-turn gap, an entry over 50,000 characters, disabled cards, conflicting names, linked replies, Unicode queries and cloud payload boundaries.

With Playwright and Edge installed, run python -B phase3/browser_test.py. The test uses three separate loopback servers, fresh browser contexts and a disposable encrypted vault. It checks corrections, preservation of an unrelated fact, an emotional callback, the timeline, cancellation, confirmed deletion and absence after reopening. It blocks external calls and uses no personal chats.
