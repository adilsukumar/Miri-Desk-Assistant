# How Miri learns

## Everyday learning in V2

Leave learning and recent chat on to use the current session. Every eligible cloud chat turn receives a local ID and can link to the previous turn for up to 15 minutes. For reuse after a restart, unlock Memory, enable archiving before the conversation, then unlock it and turn on automatic recall when needed. Chat history and vault sharing have separate controls. The app rebuilds its local index from available messages whenever you ask a question.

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
