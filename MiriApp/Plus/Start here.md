# Miri Plus | Start here

See the [quality checklist and examples](Quality%20checklist.md) for local answers, memory controls and the round display.

## Conversation

When a decision needs more context, Miri can ask one focused question. Reply with the missing detail and she should give her take. Say “Just listen” for comfort, or “No more questions” to move on. Keep recent chat sharing enabled for follow-ups that need context across providers. See [conversation trials](voice-test/results/Conversations.md) for results and limitations.

## Voice and backup history

See the [live voice checks](voice-test/results/Guardrails.md) for the latest timings and failures. Auto prioritizes NVIDIA Super, then Free.ai Auto when permitted. When both are limited, Kilo can serve the same NVIDIA model. Each service has its own capacity limits.

To keep context during a switch, enable recent chat sharing and history for the backups you trust. The optional extended setting allows up to 24 shared messages within 16 KB for the selected backups. Clear the chat to start over. An unanswered turn may be absent from the next request. Repeat any essential numbers after a timeout.

## Conversations and robot buttons

Miri speaks the full conversational answer by default. Turn on **Speak only the introduction** for a short spoken opening while keeping the full text on the round display. **Mute** silences replies while the display keeps working. **Unmute** restores the previous volume and reads the latest completed reply from the beginning. F8 toggles mute and F9 reads the latest answer in the main app. Use **Stop speech** to interrupt playback without changing the volume. These controls affect speech output only. Room listening has its own switch.

For a USB button prototype, flash [MiriButtons](hardware/MiriButtons/MiriButtons.ino) to an ESP32-C3 SuperMini with USB CDC on boot enabled. With the board unplugged, connect momentary switches from GPIO4 and GPIO5 to ground. GPIO4 toggles speech and GPIO5 replays. Connect the board using a data cable, open the assistant in Edge or Chrome and click **Connect robot buttons**. Select the board. The browser accepts only MUTE and READ lines at 115200 baud. Locking disconnects the buttons. The laptop still runs speech and conversation. The sketch does not drive a standalone screen.

## Automatic routing, recovery and memory

Adil Auto prefers NVIDIA Nemotron 3.5 Super VL via OpenRouter. If the shared quota is exhausted, Miri skips OpenRouter. A connected direct NVIDIA developer route has its own limits. Among anonymous backups, Free.ai Auto is preferred when enabled and eligible. It reported Qwen3-30B-A3B-Instruct in our comparison. Auto can change the model it serves. Kilo Super, BlockRun and OVHcloud provide alternatives. Other choices consider history permission, time to first text, simultaneous calls and cooldowns.

Open **Tools → Live provider health** for the last requests on this server. The panel refreshes every three seconds while visible. It records route, provider-reported model, completion and failure counts, latency and estimated retry times. No chat text is stored in that monitor. A cooldown expiring makes the route eligible on the next request. A prior success cannot guarantee current capacity. No background inference or automatic replay of an old prompt is used.

**Allow AI Horde** is a separate, off-by-default option. Volunteer workers see your current text. Use it only for non-sensitive standalone questions. The router skips it when sending shared conversation history. Its queue can take much longer than other routes.

**Reuse repeated standalone definitions** holds up to 32 recent answers in this tab for 30 minutes. Matches require the same wording and reply preferences. History, memory sharing, explicit review, and many private or changing subjects bypass caching. A cached reply is labelled, may contain errors and is never evidence of a personal memory. Use **Clear cached answers** to start fresh. Clearing chat, locking, disabling the option or refreshing also removes cached answers.

[Read the model comparison and voice trials with an exhausted OpenRouter account](voice-test/results/Resilience.md).

## No-login cloud fallback

For the [live six-turn voice test](voice-test/results/Cloud-voice.md), we enabled **Allow automatic backups**, **Use Free.ai and Kilo**, and **Allow free BlockRun AI** in Tools. These external services are optional. Their availability and free limits vary. The combined route can run without an OpenRouter key. If you have one, the router skips OpenRouter during a known account cooldown.

For follow-ups, enable **Include recent cloud turns from now on** and the separate history permission for each backup you trust before starting a conversation. Free.ai and Kilo receive up to four shared messages and BlockRun up to six. Without these permissions the backup gets only the current text and fixed instructions. The app excludes vault notes and keys from these requests. Anything you include in the text itself can reach providers. Lock or refresh clears these backup permissions. In this mode, failed open-ended chat requests show an outage instead of substitute scripted comfort. Supported local commands and exact memory lookups still work.

For the lowest delay, use **Speak the first answer as it arrives**. The timed tests disabled per-message outgoing confirmation for synthetic prompts and used introduction-only speech. Leave confirmation on if you want to review text before sending it. The first sentence can play before the rest arrives. If the stream breaks after that, Miri avoids switching speakers or replaying the prompt elsewhere.

In Tools, enable **Allow anonymous OVHcloud chat in this tab**. Use it for standalone questions. Without an OpenRouter key, this enables cloud mode and keeps the outgoing preview on. With OpenRouter connected, leave **Allow automatic backups** on. When a shared account cap is known, Miri skips OpenRouter until the reported reset. A separate direct NVIDIA key, if supplied, takes priority over anonymous routes.

The OVHcloud route sends the current question and fixed Miri instructions only. Any personal details you put directly in the question are sent too. It excludes past messages, vault entries, audio and credentials. It can miss references like “make that shorter”. Lock or refresh clears permission. Busy models cool down. An answer that has already started never switches voices to a different model midstream.

For simple English definitions, turn on **Allow Wikipedia when AI is unavailable** and keep automatic backup enabled. The lookup sends the extracted topic to English Wikipedia, which may identify a person if you ask about them. It omits chat history and memory cards. Miri shows the article link and attribution. Ambiguous pages, redirects and failed lookups may return no answer. Lock or refresh clears this permission. Wikipedia is independent of OpenRouter and provides article excerpts only.

During outages, local rules can respond to disappointment, fatigue, exclusion, loneliness, anxiety and wins. For example, say “Miri, my friends went out without me” followed by “Miri, what should I say to them?” with recent chat enabled. Say “just listen” for comfort without suggestions. Permitted, unambiguous name notes can personalize these responses when adaptation is enabled. Local rules have limited coverage. They do not replace a general language model. See the [voice measurements](voice-test/results/Companion.md).

## Continuous voice

Open Room, check consent and choose Listen for Miri. The microphone starts off. Say “Miri” followed by your request in the same breath. Start each follow-up with her name. While she talks, try “Miri, stop” or ask another question. The mic stays on until “Miri, stop listening”, the mic button, lock, sleep, page exit or inactivity timeout. Stop cancels local speech and display. It cannot reverse actions already performed.

Balanced waits about 0.51 seconds, extending to 0.75 seconds for longer questions with sentence breaks. Quick waits 0.29 seconds and More thinking time waits 0.81 seconds. Short clips allow extra time for a pause after the name. A turn over 30 seconds may be discarded. Speech detection is sensitive to noise. Use headphones to reduce echo. Neural playback gets quieter as soon as voice activity is detected, including other people speaking. Recognition can mistake a word for the wake name or miss it. Anyone nearby can address Miri. Leave the mic off for private conversations.

Recognition runs on this PC and can begin during a pause. Interim transcripts are never submitted to cloud chat. The final addressed request follows your cloud, context and vault settings. Room notes are optional. The English setting uses a name hint. Select the appropriate language or Automatic for other languages.

The normal launcher reuses a running server from this folder. Tabs have separate conversation state. Quit ends the shared server. Quit and reopen after Python updates.

## Chat and voice

Use Start Miri Plus.cmd. Type normally in Talk. Only hands-free speech needs the name Miri at the beginning. Microphones start off. With a connected key, free online chat and recent chat context start on. Each chat turn goes to OpenRouter and the selected provider. Switch on outgoing preview if you want to check each request. Vault sharing stays off by default. Lock and Private reset turn off cloud for the current page. Refresh re-enables chat with a loaded key and clears unsaved turns.

Tools accepts a free [OpenRouter key](https://openrouter.ai/keys). Remember on this PC saves an encrypted copy under %LOCALAPPDATA%/MiriPlus/openrouter.dpapi. Programs running as your signed-in Windows account can decrypt it. Forget key removes the saved copy and clears the current server key. Quit older instances separately. A separately configured OPENROUTER_API_KEY remains independent.

**Adil API chooses the model automatically.** See Tools for a read-only directory, task checks and sample responses. The service classifies each request into planning, emotional support, language, writing, coding, learning, reasoning or general conversation using text patterns. Some short follow-ups inherit the previous task. It ranks available candidates by sample checks and speed, or uses hand-set priorities for untested tasks. Failed routes cool down for two minutes. Time observations stay in process memory. A rate limit does not mean an answer was wrong. Disable retry in Tools to stop automatic second attempts on single-answer requests. Chat comparisons use one model. The separate adil/compare API mode can use two drafts and a review. This shares approved context with multiple providers and can take substantially longer. Agreement cannot prove accuracy.

Tools shows the last reported OpenRouter account limit and local reset time. On account exhaustion, Adil skips all shared routes until reset. When no reset is supplied, a short local pause applies. Route-specific errors leave alternative families available. No messages queue for automatic replay. If you have an eligible free developer account, Tools accepts a direct NVIDIA key for this tab. It stays out of the vault and is cleared on lock or refresh. Direct usage has its own terms and limits. Disconnect it or disable backup to avoid sending requests to this additional service.

The bundled directory is a snapshot. Run python -B catalog.py in Plus and restart to refresh it. Only free candidates or the free fallback can be routed through OpenRouter. Price ceilings are zero. The directory also contains excluded paid or incompatible entries. NVIDIA Nemotron already works through OpenRouter. Only for an eligible free NVIDIA developer prototype account, the optional MIRI_NVIDIA_FREE_DEV_KEY environment variable enables a separate direct route. Never use a paid key. Direct NVIDIA usage has its own terms and no OpenRouter price filter. No direct key is required for normal use.

Lessac is the default local neural voice. It warms up when the app starts. In Talk expand Voice settings to audition Kokoro voices including Heart. Keep the voice folder and Lessac model card in place.

Early speech reads an opening phrase while the screen fills in. Turn it off to wait for the complete reply. For hands-free turns, timing starts at the last detected speech frame and includes recognition. Preview approval resets the clock. The voice timestamp is the browser playback call. Stop cancels local playback and display. It cannot undo a transmission. With retry enabled, a second free route can receive the same approved context after failure before any speech text arrives. This can consume extra quota. See [Latency tests](Latency%20tests.md).

- Under Talk, choose Adaptive, Brief or In depth. Shorter and Explain more prepare editable follow-ups. Save reply style prepares a preference for your review in an unlocked vault. Enable memory search and vault sharing to apply that preference to later Adaptive requests. Direct preferences may conflict, so correct outdated entries.
- Talk it through runs a guided local check-in. Start each reply with Miri. Say “Miri, end check-in” to leave. You can interrupt with a local timer or calculator command. Archiving can still save your check-in and saved material can become future context under your sharing choices.

## What leaves the computer

A cloud turn sends the addressed transcript or typed message, its mode, language, style, estimated feeling and late-night flag. The request includes fixed instructions and an answer format. Local microphone audio, passive room notes, passwords and task databases are excluded. A user message can itself contain private information. Enabling additional context can send sensitive material. Cancelling a preview prevents transmission but does not undo optional local archiving. Stopping after Send cannot recall a request.

OpenRouter and the chosen model provider receive the submitted content. Free providers may retain or use it for training. Review [provider policies](https://openrouter.ai/docs/guides/privacy/data-collection) and avoid sensitive details. Keep the computer and browser profile private.

## Learning from your conversations

1. Enable recent cloud turns under Tools for follow-ups from that point forward. This uses up to 48 recent message and reply entries within a shared 48,000-byte prompt budget. Changes in sharing controls reset continuity. Prior model output can still be wrong.
2. For later sessions, create or unlock the encrypted vault in Memory. [Windows auto-unlock](Learning.md#windows-auto-unlock) can open it at startup under the same Windows account. Select Archive to save addressed messages and replies. For selective storage, use Save memory on individual messages instead. Check the saved text before relying on speech recognition.
3. Pin specific cards or allow automatic search across enabled memories. In Tools separately enable sharing vault passages if you want the cloud model to use them. Miri includes pinned cards first, up to six short preference statements and relevant matches as space allows. Up to 24 source passages can be sent. Long passages may be excerpted. Original records stay intact. Inspect the preview. A pinned card may be skipped if it does not fit.
4. Correct, disable or delete outdated entries in Memory. Clear chat to remove current session copies. Retained replies, backups and separate task records may contain older information. Exact recall and Records only search local sources without calling the model. Use quoted words for precise lookup. Some common Indian-language family, exam and preference terms match across scripts. Name questions use direct statements. Search can miss paraphrases or transcription errors.
5. This adaptation uses retrieval. It does not change model weights. For personal facts, read the original passage and its date. Neither perfect memory nor zero factual errors is guaranteed.

## Round hardware display

For the first physical build, use a round display with an HDMI controller that presents a square desktop to Windows. Connect touch via USB if supported. Choose Extend in Windows display settings and map touch to the second screen. Power the display using its controller instructions. A raw SPI panel needs a different driver and cannot plug straight into this browser window.

In Tools open Robot screen, drag the new window to that monitor and double-tap the top to enter full screen. Enable Hide Talk messages if desired. This hides the laptop transcript visually. It does not erase the underlying chat or hide approval dialogs. The transcript returns when the robot window closes. Use left and right taps or arrow keys to page, centre or Space for the face. Try “Miri, next page”, “Miri, previous page”, “Miri, show face” and “Miri, show answer”. The latest answer remains until replaced or cleared. Enable introduction-only speech for a short opening. Use Read aloud for the whole answer.

Test first on the laptop. Confirm the final line fits on a physical panel, microphone pickup while the speaker plays, correct touch mapping, sleep and lock. The laptop still hosts the service and display. This build does not include an independent robot computer, motor firmware or a physical display.

See Assistant guide.md for hands-free, reminders and device permissions.
