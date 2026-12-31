"""Two original three-turn voice conversations. All six should go to a live model."""

QUESTIONS = [
    "Miri, my sister got into the dance academy. I was rejected last year. I am proud of her and jealous at the same time. Just listen.",
    "Miri, what hurts is that she hid the news to protect me. I miss being the first person she calls. No advice.",
    "Miri, help me text her in two sentences. Celebrate her news and ask about her first class without mentioning my rejection.",
    "Miri, our school library stayed open later and book loans doubled. Can we conclude that longer hours caused the increase?",
    "Miri, the same week every student got a free library card. What comparison would separate those two effects?",
    "Miri, we only have one library. Suggest a fair test without taking anyone's card away. Keep it practical.",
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
        path = target / f"inphase9{i}.wav"
        if not path.exists():
            path.write_bytes(neural_voice.synthesize(q.replace("Miri, ", "Miri. "), "af_bella", 1.0))
        print(i, path.stat().st_size, flush=True)
