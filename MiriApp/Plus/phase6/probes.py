"""Two fictional three-turn conversations with changes of intent."""

QUESTIONS = [
    "Miri, my little brother saved me a seat at his school play. I missed it because my bus broke down. Just listen.",
    "Miri, I am not worried he is angry. I wanted to be the face he could find in the crowd. Just listen.",
    "Miri, help me text him in two sentences. No excuses and no promises. I want to hear about his favorite part.",
    "Miri, I turned down a promotion so I could keep coaching on Saturdays. Everyone keeps saying sorry. Just listen.",
    "Miri, I actually feel relieved. I wish someone would celebrate the choice with me instead of the title. Just listen.",
    "Miri, how can I tell my manager I still want to grow without giving up my weekends? Give me one sentence.",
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
        path = target / f"inphase6{i}.wav"
        if not path.exists():
            path.write_bytes(neural_voice.synthesize(q.replace("Miri, ", "Miri. "), "af_bella", 1.0))
        print(i, path.stat().st_size, flush=True)
