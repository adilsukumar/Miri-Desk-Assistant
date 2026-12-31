"""New spoken conversations about recognition, boundaries and uncertain evidence."""

QUESTIONS = [
    "Miri, my teacher read my story aloud. Everyone clapped, but I spent lunch hiding in the bathroom. Just listen.",
    "Miri, I liked the applause. What hurt was that she read the private ending I asked her to skip. No advice.",
    "Miri, help me tell her that in two sentences. Thank her for the praise and set a boundary without mentioning lunch.",
    "Miri, my brother finally got a job abroad. I made him a cake and then cried washing the dishes. Just listen.",
    "Miri, he hasn't decided whether to take it. I feel guilty for hoping he stays. Please just listen.",
    "Miri, what could I say to him that is honest without making him responsible for my feelings?",
    "Miri, only people who finished our course answered the survey. Everyone loved it. Does that prove the course works?",
    "Miri, half the students dropped out. Can I say they all disliked it? Explain why.",
    "Miri, write one fair sentence for our school newsletter that includes both facts without guessing why anyone left.",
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
        path = target / f"inphase11{i}.wav"
        if not path.exists():
            path.write_bytes(neural_voice.synthesize(q.replace("Miri, ", "Miri. "), "af_bella", 1.0))
        print(i, path.stat().st_size, flush=True)
