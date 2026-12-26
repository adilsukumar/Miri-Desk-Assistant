"""Unseen spoken development probes. Generated locally, never from a user's mic."""
from pathlib import Path
QUESTIONS = [
    "Where do penguins live?",
    "Miri, what is fifteen percent of three hundred and sixty?",
    "Miri, how many seconds are in seven minutes?",
    "Miri, why do we see lightning before we hear thunder?",
    "Miri, my umbrella is purple. What color is my umbrella?",
    "Miri, what color is it?",
    "Miri, why does a metal spoon feel colder than a wooden one?",
    "Miri, how many meters are in two kilometers?",
    "Miri, I feel happy and nervous. Just listen.",
    "Miri, what is the difference between a comet and an asteroid?",
    "Can you tell me how magnets work?",
    "Miri, how many grams are there in three kilograms?",
    "Miri, why does the sky on the moon look black even during the day?",
    "Miri, which is heavier, a kilogram of feathers or a kilogram of lead?",
    "Miri, if a train travels sixty kilometers in forty minutes, what is its average speed in kilometers per hour?",
    "Miri, explain the difference between weather and climate in one sentence.",
    "I forgot to water the plants.",
    "Miri, I feel left out. My friends went out without me.",
    "Miri, what should I say to them?",
    "Miri, I studied all week and still failed my exam. I just want some comfort.",
    "Miri, what is photosynthesis?",
    "Miri, how many hours are in three weeks?",
    "Miri, I finally finished my painting. I am so proud of myself.",
    "Miri, I feel exhausted and I still have so much work to do.",
    "Miri, a greenhouse gets hotter when I close the vents. Why can a fan inside fail to cool it?",
    "Miri, now the outside air is even hotter. Would opening those vents still help? Give me a better option.",
    "Miri, I got promoted over a close friend. I am proud but feel guilty. How do I talk to her without sounding smug?",
    "Miri, she hates long messages. Turn that advice into one gentle sentence I can send her.",
    "Miri, a train covers the first half of a route at thirty kilometers per hour and the second half at sixty. What is the average speed and why?",
    "Miri, what if it spends equal time at each speed instead? Explain why the answer changes.",
    "Miri, why can a heavy steel ship float while a small steel coin sinks?",
    "Miri, what changes if its hull fills with water even though the steel stays the same?",
    "Miri, my teammate took credit for our work. How can I bring it up without starting a fight?",
    "Miri, write that as one calm message that asks for a correction.",
    "Miri, a jacket costs eighty dollars after a twenty percent discount. What was the original price and why?",
    "Miri, if the store raises that sale price by twenty percent does it get back to the original price?",
    "Miri, a wooden raft weighs six hundred newtons and floats at rest. What is the weight of the water it displaces?",
    "Miri, now add a crate weighing ninety newtons. If it still floats, what changes?",
    "Miri, my best friend moved away. I am happy for him but I feel forgotten. Please just listen.",
    "Miri, actually I know he cares. I miss our evening walks. Can you help me say that gently?",
    "Miri, a printer makes eighteen pages in three minutes. How many pages can it print in eight minutes?",
    "Miri, what if it stops for two of those eight minutes? Explain the change.",
    "Miri, should I say yes?",
    "Miri, my cousin wants me to sing at her wedding. I want to, but I get nervous on stage.",
    "Miri, I won the art prize. I almost called my grandmother before I remembered she was gone. Just listen.",
    "Miri, I used to draw birds for her. Can you write a short dedication for my painting?",
    "Miri, a floating boat weighs eight hundred newtons. What is the weight of the displaced water?",
    "Miri, now I remove a box weighing fifty newtons. How much water does it displace by weight now?",
]
if __name__ == "__main__":
    import neural_voice
    dest=Path(__file__).parent/"voice-test"
    dest.mkdir(exist_ok=True)
    for i,text in enumerate(QUESTIONS):
        path=dest/f"infresh{i}.wav"
        if not path.exists():
            path.write_bytes(neural_voice.synthesize(text,"af_bella" if i<10 or i>=16 and i%2 else "bf_emma",1.0))
        print(i,path.stat().st_size,flush=True)
