> Earlier companion features. For current setup, cloud privacy, device controls and wake behavior use Start here.md and Assistant guide.md. Those take precedence over this earlier guide.

# Miri Plus · Daily companion

Launch **Start Miri Plus.cmd**. Use the newly opened tab. An older server from before this upgrade cannot provide the new features. One instance at a time is recommended. Use Quit at the end. The app runs while the local service and browser tab are open. It has no remote agent, internet search or control of external apps.

## Four ways to talk

- **Companion** supports open conversation. Try “I finally submitted my project, but I’m nervous about tomorrow.” If the guess is off, choose the next reaction in Feel. The override applies even if you pressed Preview.
- **My day** invites reflection. Day check-in rotates gentle prompts. Today’s notes displays your available messages in local date order. It is a record of what you shared. It cannot reconstruct unsaved events.
- **Advice** asks the local model to weigh alternatives and suggest a first step. Include your constraints. For example, “I only have 45 minutes. How should I split my time between practicing and revising?” Advice is generated and can contain mistakes.
- **Records only** bypasses generated chat. Use this for personal facts. Timer and clock commands are deterministic. Exact recall forces lookup even for phrases that could also be commands. Results are matching passages, not independent verification of what happened. Check source text, spelling and timestamps. Quote a distinctive phrase to narrow a search.

The memory vault and settings from Plus still apply. Turn on the two switches inside Memory after unlocking if you want automatic archive and retrieval. Locking resets both. The generative model does not see the entire archive at once. Corrections and disabled cards work as described in Start here. Generated answers are labelled. Filters catch some unsupported memory and action claims in English. They cannot reliably catch every mistake in every language.

## A focus session

Say or type “I’m studying” or “start a Pomodoro”. Press Send after recording. Tell Miri “I’m relaxing” to pause. “Resume”, “timer status”, “pause” and “stop timer” work too. Room audio does not issue commands. Natural-language commands cover a limited set of phrases. Use the buttons if the app misses one.

The timer defaults to 25 minutes of focus, 5 minutes of rest and a 15-minute break after four rounds. Set the lengths in Feel before beginning. The break starts automatically. The following focus period waits for you unless repeat is enabled. A manual pause takes priority over app detection. Ending a cycle turns off app detection. Sleep pauses the timer. The ten-minute automatic privacy lock clears chat, vault access and audio, while the timer can continue without those. Closing or refreshing the page resets the timer. Browser throttling or computer sleep may delay prompts.

In **Feel**, optional Windows detection compares the active executable against your two editable lists. Use names such as Code or vlc without paths. It samples roughly every ten seconds when enabled. Two minutes of a matching work app starts a timer. A minute of a relaxation app pauses a running focus period. Returning to work can resume an app-paused timer. Unknown or overlapping names are neutral. Switching browser tabs cannot distinguish studying from videos. A foreground app is a clue and may not reflect attention. No camera, screen images, keystrokes, browser history, titles or process log are collected. The browser gets only the category. This option starts off and stays active through an automatic vault lock until switched off, manual lock, sleep, ending the cycle or closing the page.

## Emotional support and languages

Feel controls quiet company, practical help, playful replies, activity sensing, expression strength and optional encouragement. Explicit tiredness can trigger a short pep talk with a 15-minute cooldown. A focus interval lasting at least 10 minutes between 10 pm and 5 am can trigger one late-night reminder per night. The default keeps unsolicited nighttime cues visual only. Motivate me requests encouragement immediately. The selected voice is cleared on lock.

Choose **Room → Speech language** for transcription, **Feel → Reply language** for generation and a local voice under Talk for playback. The installed multilingual Whisper Tiny model now exposes Assamese, Gujarati, Nepali, Punjabi, Sanskrit, Sindhi and Urdu in addition to Hindi, Malayalam, Tamil, Telugu, Kannada, Bengali and Marathi. Hinglish and Odia are text choices without dedicated recognition settings. Automatic speech detection may work for mixed speech. Only voices installed on the PC can speak. Speech quality, script and code-switching vary by language. Menus and some built-in replies are English. Short encouragement lines are available in English, Hinglish, Hindi, Malayalam, Tamil, Telugu, Kannada, Bengali, Marathi, Gujarati, Punjabi and Urdu. Other languages use English for those lines.

All sensing is optional. Background listening and Windows detection are separate. There is no inference of your physical state beyond what you share and the optional activity category. Use the room privacy instructions in Start here.
