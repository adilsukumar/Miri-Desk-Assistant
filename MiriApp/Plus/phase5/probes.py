"""Fictional conversations, three turns per fresh session."""

from pathlib import Path

QUESTIONS = [
    "Miri, I got the scholarship and my best friend is still waiting. I hid the letter when she walked in. Please just listen.",
    "Miri, I am not ashamed of winning. I miss telling her good news without rehearsing it first. Just listen.",
    "Miri, help me tell her in two sentences. Do not assume she was rejected.",
    "Miri, Dad fixed our old radio. For a second I expected Mum to shout from upstairs to turn it down. She died last year. Just listen.",
    "Miri, the funny part is that Mum was usually the loudest singer in the house. I laughed and then felt awful. Just listen.",
    "Miri, help me text Dad about the radio and her singing. Keep it warm and a little funny.",
]

if __name__ == "__main__":
    import sys

    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root))
    import neural_voice

    target = root / "voice-test"
    target.mkdir(exist_ok=True)
    for i, q in enumerate(QUESTIONS):
        path = target / f"inphase5{i}.wav"
        if not path.exists():
            path.write_bytes(neural_voice.synthesize(q.replace("Miri, help", "Miri. Help"), "af_bella", 1.0))
        print(i, path.stat().st_size, flush=True)
