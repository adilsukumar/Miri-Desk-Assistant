"""Development voice prompts. Audio stays in the ignored voice-test directory."""

from pathlib import Path

QUESTIONS = [
    "Miri, a cyclist rides equal distances at twenty and sixty kilometers per hour. What is the average speed and why?",
    "Miri, what if she spends equal time at those two speeds instead?",
    "Miri, actually the second speed was forty kilometers per hour. What are both averages now?",
    "Miri, my astronomy group thinks Mercury is the hottest planet because it is closest to the sun. Is that true and why?",
    "Miri, how many Earth days does Venus take to rotate once and to orbit the sun?",
    "Miri, is a solar day on Venus also longer than its year? Explain the difference.",
    "Miri, my brother sold his guitar to pay for my railway ticket. I feel grateful and guilty. Please just listen.",
    "Miri, correction, he only lent it to a friend. He paid for my ticket with savings. I still feel bad.",
    "Miri, write him a short thank you that mentions the ticket and his savings without making him feel guilty.",
    "Miri, our debate team says Sydney is the capital of Australia. Can you verify that?",
    "Miri, what is the capital of Canada?",
    "Miri, does the fact that a city is the biggest in a country make it the capital? Explain with a counterexample.",
]
if __name__ == "__main__":
    import sys

    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root))
    import neural_voice

    target = root / "voice-test"
    target.mkdir(exist_ok=True)
    for i, q in enumerate(QUESTIONS):
        path = target / f"inphase4{i}.wav"
        if path.exists():
            continue
        path.write_bytes(neural_voice.synthesize(q, "af_bella", 1.0))
        print(i, path.stat().st_size, flush=True)
