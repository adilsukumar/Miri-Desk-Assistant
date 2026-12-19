"""Synthetic V2 dialogues. No filesystem or personal memory inputs."""
import random

EXTRA = [
    ("updates", ["My pottery class is on Friday in room 12. The teacher moved it to Tuesday. Which day is it now?",
                 "Which room was it in, and what's the teacher's name?"]),
    ("feelings", ["I got a scholarship but my closest friend didn't. I'm thrilled and feel guilty. Just listen, please.",
                  "Write one sentence I could text my friend, without mentioning the scholarship."]),
    ("budget", ["I have 900 rupees. I spend 180 on travel and split the rest equally across four days. What's my daily budget?",
                "अब यात्रा पर 60 रुपये और खर्च हुए। Same four days. What's the new daily amount in English?"]),
]


def generate():
    rng = random.Random(240)
    rows = {}
    def add(group, q, a, follow, reply):
        rows.setdefault(q, (group, q, a, follow, reply))

    def pick(items):
        return rng.choice(items.split('|'))

    while len(rows) < 384:
        item = pick("notebook|backpack|mug|scarf|helmet|camera|jacket|pencil case|sketchbook|wallet|umbrella|lunchbox")
        color = pick("green|red|purple|orange|black|yellow|white|silver|pink|brown")
        old, new = rng.sample(["the cabinet","my desk drawer","the lounge","the locker","the kitchen","my car","the studio","the attic"], 2)
        q = pick("I left my {c} {i} in {p}. Where is it?|Where did I put my {i}? I wrote down '{c} {i} in {p}'.")
        add("objects", q.format(c=color,i=item,p=old), f"Your {color} {item} is in {old}.",
            pick("I've moved it to {p}. What colour was it and where is it now?|It's in {p} now. Remind me of the location and color.").format(p=new),
            f"It's {color} and now it's in {new}.")
    while len(rows) < 768:
        who = pick("Ravi|Sana|Isha|Priya|Zara|Max|Kiran|Neha|Aman|Dev|Diya|Ali")
        thing = pick("drums|piano|tennis|chess|painting|dance|singing|volleyball|cricket|yoga")
        day, changed = rng.sample("Monday Wednesday Thursday Saturday Sunday".split(), 2)
        q = f"{who} has {thing} practice on {day}. Wait, it's {changed} instead. When is practice?"
        missing = pick("start time|address|duration|fee")
        follow = pick("Which activity and what's the {m}?|Kaunsi activity thi? Do you know the {m} too?|कौन सा अभ्यास था? And the {m}?")
        add("unknown", q, f"{who}'s practice is on {changed}.", follow.format(m=missing),
            f"It's {thing} practice. You haven't mentioned the {missing}.")
    scenes = [
        ("I finished my project", "relieved", "empty", "finishing something important", "put your work away for tonight"),
        ("I got a new job", "excited", "nervous", "starting a new job", "write down one question for your first day"),
        ("I moved out", "free", "lonely", "leaving home", "send someone you miss a voice note"),
        ("I won a competition", "happy", "overwhelmed", "winning", "take a quiet minute away from notifications"),
        ("I passed my exam", "proud", "drained", "getting through an exam", "take a short break from your notes"),
        ("I set a boundary", "relieved", "guilty", "setting a boundary", "write down why you needed that boundary"),
        ("I shared my art", "excited", "exposed", "sharing your art", "mute notifications for a little while"),
        ("I made the team", "delighted", "anxious", "joining the team", "pack one thing for practice"),
        ("I gave a talk", "proud", "embarrassed", "speaking in public", "jot down one moment that went well"),
        ("I left a group chat", "calmer", "left out", "leaving the chat", "check in privately with a friend"),
        ("I sent the application", "hopeful", "scared", "sending the application", "close the application tab for now"),
        ("I graduated", "happy", "lost", "graduating", "choose one small thing to look forward to tomorrow"),
    ]
    while len(rows) < 1408:
        event, a, b, topic, idea = rng.choice(scenes)
        when = pick("today|this morning|yesterday|last night|this week|recently|on Friday")
        mood = pick("I'm {a} but also {b}.|I feel {b} and {a} at once.|Somehow I'm both {a} and {b}.")
        request = pick("Just listen.|No advice please.|Bas suno, no tips.|सिर्फ सुनो।|Please don't ask questions.")
        q = f"{event} {when}. " + mood.format(a=a,b=b) + " " + request
        answer = pick("I hear you. Feeling {a} and {b} about {topic} makes sense.|There's room for both. You can feel {b} and still be {a} about {topic}.|That sounds like a lot to hold at once, both {a} and {b}. I'm listening.")
        if rng.randrange(2):
            follow = pick("One tiny next step now?|Ab ek suggestion do.|I'm ready for one idea.|एक छोटा सुझाव दो।")
            reply = pick("You could {i}.|Maybe {i}.|If it feels right, {i}.").format(i=idea)
        else:
            follow = pick("Did you catch both feelings?|Can you reflect that back?|What did I say I felt?")
            reply = f"You said you felt both {a} and {b}."
        add("support",q,answer.format(a=a,b=b,topic=topic),follow,reply)
    while len(rows) < 1792:
        people, share, fixed = rng.randint(2,9),rng.randint(12,95),rng.randint(7,70)
        delta = rng.randint(1,9) * people
        total = people * share + fixed
        noun = pick("stickers|pens|beads|cards|tickets|pencils|tokens")
        add("sharing",f"Of {total} {noun}, I keep {fixed} and give the rest equally to {people} friends. How many each?",
            f"({total} − {fixed}) ÷ {people} = {share} {noun} each.",
            pick("Actually I have {d} fewer in total. Same rules. How many each?|Total mein {d} kam hain. Same rules. How many each?|कुल {d} कम हैं। Keep the same amount aside. How many each?").format(d=delta),
            f"The total drops to {total-delta}. ({total-delta} − {fixed}) ÷ {people} = {share-delta//people} each.")
    while len(rows) < 2112:
        n, rate, extra = rng.randrange(10,150)*20, rng.choice([5,10,15,20,25,30]), rng.randrange(1,16)*20
        fee = n*rate//100
        add("percent",f"A service fee of {rate}% applies to a bill of {n}. How much is the fee?",
            f"{n} × {rate}/100 = {fee}.",f"The bill goes up by {extra}. What is the new fee and how much did it increase?",
            f"The fee is now {n+extra} × {rate}/100 = {fee+extra*rate//100}, an increase of {extra*rate//100}.")
    data = list(rows.values())
    rng.shuffle(data)
    valid = {q for _,q,*_ in data[:64]}
    return ([r for r in data if r[1] not in valid], [r for r in data if r[1] in valid])
