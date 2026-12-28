# How Miri learns

## Everyday learning in V2

Leave learning and recent chat on to use the current session. Every eligible cloud chat turn receives a local ID and can link to the previous turn for up to 15 minutes. For reuse after a restart, set archiving and automatic recall once while Memory is unlocked. Unlocking restores your saved switches. Windows auto-unlock can do this at startup. Chat history and vault sharing have separate controls. The app rebuilds its local index from available messages whenever you ask a question.

- Repeat a question after a reply you corrected with “Correction: …”. Miri quotes your correction locally, including its source. Conflicting corrections prompt clarification. Matching ignores case and terminal punctuation. English, Hindi and Malayalam correction prefixes are supported for recognized questions.
- Two distinct requests for the same level of detail on a shared topic can set a default. For example, ask “Explain optics in detail” and “Explain optics and lasers detail mein”, then “Explain optics again”. The model receives a depth setting when the prior turns are allowed as evidence. Conflicting signals for that topic cancel the guess. Today's instruction and explicit controls take priority.
- If you share relevant vault entries, Miri can include up to two connected statements such as “It is blue” after “My bicycle is called Pebble”. These links are guesses. Inspect sources and remove stale information. Exact recall keeps its original matching rules.

Clear recent chat and disable or delete the saved sources to remove their influence. Disabling learning pauses these features. Separate feedback records can be forgotten under Memory. The automatic index stores no second copy of your chat. Ordinary replies do not count as correct training targets. Cloud fine-tuning uses a separate synthetic dataset. Nothing here automatically publishes chat logs or updates the 4B weights.

Automatic learning is on by default for cloud chat. React within 15 minutes of a reply. Miri recognizes phrases such as “That was too long” and “bas suno” locally. “That really helped” reinforces the previous style or its approximate length. When recent cloud history is shared and a direct match is missing, Miri also asks the answering model to interpret indirect feedback in that same request. Only a fixed choice of reply settings can be learned from its answer. It may misinterpret a reaction or miss it entirely. It has no access to unspoken reactions.

After a successful reply, Miri keeps one automatic example per setting, situation and cue. The cue is a local guess such as pressure, hurt or mixed. The record also includes a timestamp and ID. Chat archiving is separate. With an unlocked vault, saving and using preferences defaults to on. Otherwise learning lasts for this chat. Unlock after reloading to reuse saved preferences. Review, edit or forget examples under Memory. Turn off automatic learning to pause it. Clear chat removes temporary preferences.

Miri fits local softmax classifiers for style, tone and depth from the enabled examples each time she prepares a reply. Correcting or deleting an example changes the next fit. Two or more consistent cues can teach a shared preference for an unfamiliar cue in that situation. Conflicting examples limit transfer. Cloud language model weights remain unchanged.

**Teach Miri** is optional. Manual feedback has greater weight than inferred preferences. Use it to set a preference across situations or correct a mistaken interpretation.

Miri selects preferences separately for support, celebrations, learning, planning and conversation. Manual situation votes have weight four and general votes two. A model prediction above 0.6 gets a weight of one plus half its score. General automatic votes and recognized direct statements count as one. A tie leaves the default in place. Specific instructions like “just listen” and “in detail” take priority, and nondefault manual choices override the learned settings.

Miri also recognizes a limited set of explicit preferences from recent shared messages and enabled vault passages. Feedback is excluded from ordinary memory search and cloud notes. Only the resulting style, tone and depth are used for generation. Your original messages may still be archived or transmitted under the separate chat history and vault controls. Use outgoing preview to inspect the request.

**Feelings and routines** groups phrases in your own available messages by time of day, counting each day once. The examples are text cues, not verified feelings or a diagnosis. Enable automatic memory search to include enabled archived messages. Disable or correct a source to remove its influence. **Quiet suggestions** offers a button for a pattern seen on three or more days during the current time period. It never starts a timer or speaks on its own.

This feature adapts preferences through retrieval and feedback. It does not retrain the cloud model, learn from room recordings or infer whether advice succeeded without your feedback.


## Personal recall and listening preferences

With learning enabled, try “What did I tell you about my green bike?” or “When is my interview?” Miri checks allowed records locally before asking a provider. Supported questions include names, topic quotes, some weekday schedules, entry fees and earlier drafting requests. The original wording appears under Sources. A correction can supersede an earlier schedule. If two dates disagree without a clear correction, Miri can ask you to choose.

Local matching uses words and patterns. It can miss a paraphrase, confuse two events of the same kind or show an incomplete quote. Use Exact recall to review the original records. Quotes keep their original script, which an English voice may mispronounce.

“When I am overwhelmed, just listen” can teach a local support preference without clicking Teach Miri. English, Hinglish and Malayalam have different coverage. A request for advice can override listening for that turn. Local preferences do not retrain the provider's model. Locking clears the open session. After you unlock, Miri restores archiving, automatic search, adaptation and preference storage. Private reset pauses archiving, automatic search and preference storage across unlocks. Only the four on/off choices live in the local settings file. They are excluded from backups. Erasing the vault clears those choices. Cloud sharing is separate.

### Checks

From this folder run `node test_personal_memory.js` for corrections, missing evidence, multilingual preferences and recall across 1,000 unrelated records. Run `python -B test_adaptation_ui.py --long-memory` with Playwright and Edge for a disposable encrypted vault, a page reload and a mock provider.

Two live runs each used 12 typed messages per language in English, Hinglish and Malayalam with a simulated OpenRouter cap. Both used fictional data. The second run returned 24 generated replies and 12 local answers. All three threads retrieved the corrected schedule and pet name, declined to infer an unstated entry fee and applied the listening preference on a later support turn. Delivery did not guarantee accuracy. A model attributed a photo series to a cat and another changed a Malayalam name. These cases motivated separate prompt filtering and local quotation of the draft request.

## Windows auto-unlock

For Miri Plus on Windows, open or create a vault under Memory. Select **Enable automatic unlock for this Windows account**. On the next normal launch, Miri opens the vault before processing the first message. The setup page skips automatic unlock. Archiving, search and learning follow your saved choices. Vault sharing with cloud providers has its own control.

The server protects the vault passphrase with [Windows DPAPI](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptprotectdata) for the current user and stores the protected copy under `%LOCALAPPDATA%/MiriPlus`. The credential depends on the vault path. The Windows unlock route checks the connecting process owner, then gives the browser a temporary handle. Anyone or any program using the signed-in account may be able to access Memory. Lock Windows when you step away.

**Lock & clear chat**, Sleep and ten minutes of inactivity pause auto-unlock for this server. Use **Unlock with this Windows account** to return. A new server starts with auto-unlock available again. To turn it off, set a new vault passphrase under **Restore, change passphrase or erase** and select **Change & lock**.

**Before moving the app, changing Windows accounts or reinstalling**, use **Export encrypted**. In Windows mode, enter a separate backup passphrase twice. Store that passphrase and the exported file safely. A Windows-only vault created with a generated key has no user passphrase until you set one. Losing access to the Windows credential can make that vault unrecoverable without a backup. To restore, open a vault and review the exported file with its backup passphrase before replacing records.

Run `python -B -m unittest test_windows_vault` and `python -B windows_vault_ui.py` on Windows to check temporary credentials, account unlock, restart, manual lock, passphrase change and portable backups. The second check requires Edge and Playwright.
