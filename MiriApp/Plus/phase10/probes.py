"""Three fictional conversations for synthetic microphone replay."""

QUESTIONS = [
    "Miri, Dad sold the old car today. I hated how often it broke down, but I cried when he handed over the keys. Just listen.",
    "Miri, I don't miss the car. I miss the ten minutes we had to talk on the way to school. No advice.",
    "Miri, help me text Dad in two sentences. Ask him to take a walk with me tomorrow without mentioning the car.",
    "Miri, the red team won six out of eight games. The blue team won eight out of twelve games. Which team had the higher win rate?",
    "Miri, correction. The blue team won ten out of twelve games. Which team has the higher win rate now?",
    "Miri, does that prove they will win the next game if they played weaker opponents? Explain why.",
    "Miri, my friend left our group chat right after I shared a photo. Does that mean she hated it?",
    "Miri, it turns out her phone was stolen. I'm embarrassed that I assumed the worst. I never actually accused her. Just listen.",
    "Miri, write her a short message offering to lend her my spare phone. Don't mention the photo or my suspicions.",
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
        path = target / f"inphase10{i}.wav"
        if not path.exists():
            path.write_bytes(neural_voice.synthesize(q.replace("Miri, ", "Miri. "), "af_bella", 1.0))
        print(i, path.stat().st_size, flush=True)
