# Miri · Desktop test build

Double-click **Start Miri.cmd** on this Windows PC. Keep the console open. Miri opens at a temporary address on 127.0.0.1 in your browser. Use **Quit** in the app when finished. Closing only the tab leaves the server running. If the tab does not open, copy the local address printed in the console.

The header shows **Local Qwen · 1.7B** when open-ended chat is available. **Scripted mode** means the model did not load. That mode uses a few preset lines and still lets you test touch, recording, memory and movement. Launch one copy and use one tab. The app has no cloud conversation fallback.

## Your first ten minutes

1. Stroke across her forehead, tap a cheek, try Cuddle and Celebrate, then put her to sleep. Sleep locks the vault, stops movement and clears chat.
2. Choose a local English voice at the bottom of Talk. Try Microsoft Zira if present. Try voice speaks a sample. Voice off is the default. Headphones help in shared spaces.
3. Type “I finally made the first pancake without tearing it!” Try the same story with Affectionate, Cheerleader and Quiet company. Clear chat between tests. Miri's face uses simple text cues. She can misread sarcasm or mixed feelings. No camera or continuous listening is used.
4. Press Record and grant microphone access only if desired. Press Finish recording. Check the draft and press Send. The capture limit is 30 seconds. Stop cancels. Switching tabs discards an active recording. The mic permission belongs to the temporary local address and may be requested again next launch.
5. Create a vault in Memory with a unique passphrase. Save a harmless example such as “I named my bicycle Mango.” You can also press Save memory below a message and edit it before confirmation.
6. In Talk, expand the memory selector. Check only the cards you want to share. Ask “What did I name my bicycle?” Expand Cards supplied on your message to check what was sent. Selected cards remain selected across turns until you deselect, lock, refresh or update the vault. Up to five cards can be supplied per turn. An enabled card is available for selection. Disabled cards never enter a new prompt.
7. Deselect the card. The chat clears to avoid carrying the information forward. Ask again. A small model may guess. The supplied card list and conversation context are the reliable record of what the app actually sent.
8. Use the recent exchanges checkbox to remove previous turns from new prompts. Switching it off resets that context, but older bubbles stay visible until Clear chat. Only the latest three completed exchanges are reused, with a 600-character limit per message in history. Highly verbose input can also exceed the model context.
9. Export an encrypted backup and test restoring it with dummy data. Import requires an unlocked vault, the export passphrase and confirmation. Restore replaces all current cards. If starting fresh, first create an empty vault. Lock removes the app's current card selection and chat. Changing the password does not change earlier exports.
10. In Movement, tap the green map area. Watch the wheel-driven simulation move toward it. Try Explore, Brake and Return home. Place an obstacle in her path. If you place it on her, remove it before driving again. The movement simulation uses the overhead view for direction and the large portrait for expression. Home is the center of the test desk.

## What stays where

- The app stores an encrypted file named private.miri next to miri.py only when a vault is created. It uses a random salt, scrypt and AES-GCM. Card text, category, ID, date and enabled state are encrypted together. The vault replaces its encrypted contents on each change. Lock after use. There is no password reset service.
- Only your deliberate saves become long-term memories. No automatic summaries, emotion diary, vector store, training, voiceprints, transcript files or audio archive. A conversation is held temporarily in the page and inference processes. Stop ignores a late reply. An already submitted generation may finish in the background. Use Quit to end the local service and its model process.
- Encrypted exports are separate files. Store them outside synced folders if you want strict offline storage. Erase removes the working vault after confirmation. Old backups, filesystem snapshots and device-level traces are outside this app's control.
- Miri uses a browser, local Python process, a private instance of Ollama with cloud disabled, local Whisper files and English browser voices marked local. The app binds only to loopback and does not require an internet connection after setup. No Windows firewall changes are needed. A connected computer, browser extensions, password managers, OS dictation, swap and other software remain outside the app's privacy boundary. For the strongest test disconnect Wi-Fi and Ethernet, use a clean browser profile without sync or extensions and avoid synced directories. Use a dedicated offline host for the physical version.
- This is a single-user prototype. Other privileged software on the PC could access unlocked information. Avoid sharing a session. The idle lock is a convenience timer and can be delayed by browser suspension. Lock manually before walking away.

## Runtime

This copy targets the existing Windows setup with Python 3.11 at C:\Python311, cryptography, av, numpy, tokenizers, huggingface_hub, tqdm, onnxruntime, PyYAML and Ollama on PATH. The application includes local copies of faster-whisper and CTranslate2 in vendor and the English Whisper tiny model in speech. The launcher does not download dependencies. These Windows binaries are not portable to ARM Linux.

For maintenance, index.html, style.css and app.js implement the interface, expression engine and simulator. miri.py provides the private vault, speech recognition and local chat endpoints. No physical motor control is enabled. The linked hardware proposal is a separate engineering step.

If chat is slow, keep the first prompt short, close competing apps and wait for the cold model load. Stop prevents the reply being displayed or spoken. If a device reports no local voices, typing and transcription remain available. If no text appears after recording, check browser permission and whether the correct microphone is selected.
