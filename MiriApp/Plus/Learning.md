# How Miri learns

Automatic learning is on by default for cloud chat. React within 15 minutes of a reply. Miri recognizes phrases such as “That was too long” and “bas suno” locally. “That really helped” reinforces the previous style or its approximate length. When recent cloud history is shared and a direct match is missing, Miri also asks the answering model to interpret indirect feedback in that same request. Only a fixed choice of reply settings can be learned from its answer. It may misinterpret a reaction or miss it entirely. It has no access to unspoken reactions.

After a successful reply, Miri keeps one automatic example per setting, situation and cue. The cue is a local guess such as pressure, hurt or mixed. The record also includes a timestamp and ID. Chat archiving is separate. With an unlocked vault, saving and using preferences defaults to on. Otherwise learning lasts for this chat. Unlock after reloading to reuse saved preferences. Review, edit or forget examples under Memory. Turn off automatic learning to pause it. Clear chat removes temporary preferences.

Miri fits local softmax classifiers for style, tone and depth from the enabled examples each time she prepares a reply. Correcting or deleting an example changes the next fit. Two or more consistent cues can teach a shared preference for an unfamiliar cue in that situation. Conflicting examples limit transfer. Cloud language model weights remain unchanged.

**Teach Miri** is optional. Manual feedback has greater weight than inferred preferences. Use it to set a preference across situations or correct a mistaken interpretation.

Miri selects preferences separately for support, celebrations, learning, planning and conversation. Manual situation votes have weight four and general votes two. A model prediction above 0.6 gets a weight of one plus half its score. General automatic votes and recognized direct statements count as one. A tie leaves the default in place. Specific instructions like “just listen” and “in detail” take priority, and nondefault manual choices override the learned settings.

Miri also recognizes a limited set of explicit preferences from recent shared messages and enabled vault passages. Feedback is excluded from ordinary memory search and cloud notes. Only the resulting style, tone and depth are used for generation. Your original messages may still be archived or transmitted under the separate chat history and vault controls. Use outgoing preview to inspect the request.

**Feelings and routines** groups phrases in your own available messages by time of day, counting each day once. The examples are text cues, not verified feelings or a diagnosis. Enable automatic memory search to include enabled archived messages. Disable or correct a source to remove its influence. **Quiet suggestions** offers a button for a pattern seen on three or more days during the current time period. It never starts a timer or speaks on its own.

This feature adapts preferences through retrieval and feedback. It does not retrain the cloud model, learn from room recordings or infer whether advice succeeded without your feedback.
