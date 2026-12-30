"""Two fictional multi-turn conversations about planning and conflicting evidence."""

QUESTIONS = [
    "Miri, we have thirty seven students and five teachers. Each van holds eight people. How many vans do we need?",
    "Miri, correction, only twenty nine students are coming. How many empty seats will we have now?",
    "Miri, help me tell the teachers why we cannot take just four vans. Keep it to one sentence.",
    "Miri, my friend left our robotics team the morning after I became captain. Does that prove she was upset with me?",
    "Miri, she just told me her new bus leaves before practice ends. I feel awful for assuming the worst. Just listen.",
    "Miri, help me text her in two sentences. Ask if an earlier practice would help, without promising a schedule change.",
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
        path = target / f"inphase8{i}.wav"
        if not path.exists():
            path.write_bytes(neural_voice.synthesize(q.replace("Miri, ", "Miri. "), "af_bella", 1.0))
        print(i, path.stat().st_size, flush=True)
