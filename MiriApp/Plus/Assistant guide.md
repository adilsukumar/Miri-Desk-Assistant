# Miri Plus · Voice and device assistant

Use **Start Miri Plus.cmd** on the MotoBook. Keep the parent MiriApp folder intact and use one local server and tab. Quit using the header button before running the launcher again. Close any old Miri version that you no longer need. This version uses the existing Plus vault. Voice, organizer and device instructions here supersede the older guides.

## The quiet default

- Begin hands-free messages with **Miri,**. Typed requests need no prefix. Say the name and the request together. “Miri, what time is it?” works. “I was telling Miri about it” is ignored in hands-free mode. Miri waits for a fresh name on every audio turn. Direct button clicks are explicit actions.
- For hands-free use, click Hands-free, confirm people nearby agree, select a speech language if needed and press Listen for Miri. The header shows when listening is active. Stop it there. Recording a single draft is a different feature and requires pressing Send after reviewing the recognized words.
- Miri processes short microphone windows locally. The name check runs on the recognized text. It is not speaker verification. A similar name, nearby person, TV or accidental transcription can trigger it. Use Stop mic when privacy matters. Ten minutes without interaction, locking, or sleeping ends listening. A suspended browser or sleeping laptop cannot reliably hear commands.
- Background observations are optional and stay quiet inside Room. Keep that option off to discard ordinary transcripts. With it enabled the most recent 60 observations remain temporarily for review. Do not mistake machine guesses for verified facts. An utterance addressed to Miri can enter chat and the optional archive.
- Automatic timer and activity changes stay visual. Scheduled reminders show a due badge. Spoken reminders are a separate opt-in in Tools and say only “Reminder due. Check Tools.” They stay silent during Room listening, sleep, recording and active replies. A reminder that came due silently remains visible.
- The Talk slider controls Miri independently of Windows volume. Choose an installed local voice and try Test voice. Tools adds speed, pitch, mute and preview. Changes apply to the next utterance. Mute or Stop interrupts speech. Lock clears the voice selection. A local voice that matches your language is required for good pronunciation.

## Try these requests

| Request | What happens |
|---|---|
| Miri, remind me in 20 minutes to stretch | Creates a one-time reminder |
| Miri, remind me to call Amma tomorrow at 7 pm | Resolves the date in local laptop time |
| Miri, remind me to send the form on 2027-01-12 at 16:45 | Uses an explicit date and time |
| Miri, remind me to water the plants later | Asks for timing. Follow with “Miri, in ten minutes” |
| Miri, add tea to my shopping list | Creates an item in a named list |
| Miri, remind me about it at 6 pm | Attaches a reminder to the immediately preceding addition within two minutes |
| Miri, show my shopping list | Reads the open items |
| Miri, daily briefing | Lists items due today or overdue and the focus status |
| Miri, set your volume to 35 percent | Changes only Miri’s voice |
| Miri, calculate (78 + 22) / 4 | Uses local arithmetic |
| Miri, I’m studying | Starts the focus cycle when text actions are enabled |
| Miri, pause | Pauses the current timer |
| Miri, how should I choose between these two projects? | Requests model-generated advice |

Use Tools for exact time entry, snooze, Done, Reopen or Delete. A time without a date uses the next occurrence. Use AM/PM or an explicit 24-hour time. No recurring reminders, outbound messages or calendar sync. English is the primary command grammar. Some Hindi and Malayalam relative reminder patterns are included. Use the form if a sentence is ambiguous.

Tasks live in tasks.dpapi, protected by the current Windows user account. They are separate from the password-protected memory vault. Anyone using your unlocked Windows session can use Tools. Deleting a task does not erase a separately archived conversation or backup. The stored items survive a restart, and Miri checks for overdue items when reopened. The tab must remain running and the laptop awake for timely alerts. This is not a system alarm.

## Device connections

All device sessions start disabled. In Tools select your MotoBook 60 or match the connected Android devices to the Infinix Note 50s and Moto Pad 60 Neo slots. Enable selected devices for ten minutes. Confirm each action in the dialog. The dialog is the final check of target and requested action. Disable closes Miri-managed Android mirror windows. The model has no access to arbitrary shell commands.

**MotoBook 60** supports media keys, volume, mute toggle, Calculator and Notepad. Try “Miri, volume up on my laptop”. A success message means the command was dispatched. Other apps can ignore media keys.

**Infinix and Moto Pad** use local Android Debug Bridge (ADB). On each device you own, enable Developer options and USB debugging, connect with a data-capable cable, unlock it and inspect the computer approval prompt. Approve only your trusted laptop. Click Find Android devices in Tools, identify each by model and serial suffix, assign its slot and enable it. If the laptop has only one free port, test one device at a time. Disconnect or revoke USB debugging authorizations on the device when finished. See [Android’s ADB guide](https://developer.android.com/tools/adb).

Try “Miri, go home on my phone”, “Miri, volume down on my tablet” or “Miri, mirror my phone”. Mirroring uses [scrcpy](https://github.com/Genymobile/scrcpy) over the authorized connection. You control the displayed Android screen with your mouse and keyboard. Automatic clipboard synchronization and mirrored audio are disabled. Close the mirror window when done. Some secure apps block capture or touch. Miri does not bypass the lock screen. USB debugging grants broad capabilities to the trusted computer, independent of Miri's restrictions.

## Intelligence and privacy

Miri uses OpenRouter with free model IDs and zero token and request price limits. No launcher starts Ollama. Local tools and check-ins work without a key. For account setup, provider data handling and memory controls see Start here.md. Cloud answers can contain mistakes. No live web search is connected.

The robot screen is a separate, same-computer browser window. Audio comes from the laptop's selected output. Send Windows audio to the robot's USB speaker when installed. The software cannot detect or verify the physical wiring. Turn off cloud conversation for private sessions.
