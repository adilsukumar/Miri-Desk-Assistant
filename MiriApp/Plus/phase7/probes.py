"""Two fictional three-turn conversations with changes of tone."""

QUESTIONS = [
    "Miri, guess what! A stranger bought my very first painting today. Please celebrate with me!",
    "Miri, the funny part is my cat walked across the wet paint and now he wants a cut. Play along.",
    "Miri, jokes aside, I used to paint with my aunt. She died in April. I wish I could tell her about the sale. Just listen.",
    "Miri, we finally finished our student film after eight months. Everyone is cheering and I feel strangely empty. No advice.",
    "Miri, I actually love the film. I just miss having a reason to see those people every Friday. Just listen.",
    "Miri, help me text the group in one sentence. Invite them for tea next Friday without mentioning the film.",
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
        path = target / f"inphase7{i}.wav"
        if not path.exists():
            path.write_bytes(neural_voice.synthesize(q.replace("Miri, ", "Miri. "), "af_bella", 1.0))
        print(i, path.stat().st_size, flush=True)
