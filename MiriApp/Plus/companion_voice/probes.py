"""Original fictional voice turns. Each conversation starts with a clean history."""

QUESTIONS = [
    "Miri, my best friend asked me to be her emergency contact. I said yes and then I cried on the bus. Just listen.",
    "Miri, it was happy crying. For once I was the person someone chose first. Can you be excited with me?",
    "Miri, help me text her something warm and a little funny. Don't mention the tears or the bus. Keep it short.",
    "Miri, I turned down a promotion to spend evenings with my son. Today my colleague got it and I felt jealous. Just listen.",
    "Miri, I still want those evenings. What hurts is that nobody thanked me for training her. No advice.",
    "Miri, how do I ask my manager to recognize my work without taking credit away from her? Give me the actual words.",
    "Miri, I practiced every night for a month and still failed my driving test. I feel stupid. Just listen.",
    "Miri, Dad said he was proud of me anyway. I wish I could believe him. No advice.",
    "Miri, what can I say to Dad to thank him and ask for a quiet evening? Give me the exact words.",
]

if __name__ == "__main__":
    import sys
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root))
    import neural_voice

    target = root / "voice-test"
    target.mkdir(exist_ok=True)
    for i, q in enumerate(QUESTIONS):
        path = target / f"incompanion_voice{i}.wav"
        if not path.exists():
            path.write_bytes(neural_voice.synthesize(q.replace("Miri, ", "Miri. "), "af_bella", 1.0))
        print(i, path.stat().st_size, flush=True)
