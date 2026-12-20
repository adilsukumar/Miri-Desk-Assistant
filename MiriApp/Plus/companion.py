"""Bounded local conversation support. No network, persistence or inferred diagnoses."""
import re

TOPICS = [
    (r"\b(?:left out|excluded|without me|didn't invite me|ignored me|not invited)\b",
     "Being left out can really sting.",
     "Part of what hurts can be the moment you start wondering whether you matter as much to them as they do to you. You can want to be included without having to defend why it matters. And you don't have to decide what anyone meant while it still hurts.",
     "If you want to talk to someone involved, you could start with what happened and how it felt, and leave space for their side.",
     "Hey, I felt a bit left out, and I’ve been unsure how to bring it up. I care about us and I’d like to understand what happened."),
    (r"\b(?:exam|test|paper|grades?|marks|interview|audition|application)\b.{0,120}\b(?:bad|poor|low|awful|rejected|failed|went wrong|terrible|didn't go|disappoint\w*)\b|\b(?:failed|messed up|didn't pass|flunked|rejected|blew)\b.{0,70}\b(?:exam|test|paper|interview|audition|application)\b",
     "That result can hurt without deciding what you're capable of.",
     "It's hard when the outcome you wanted feels far away from the effort you put in. You get to be disappointed. You don't have to turn this into a lesson tonight, and you don't have to make an argument for why you deserve a little kindness.",
     "When you're ready, pick one part that went differently from what you expected. Looking at one concrete moment is a gentler starting point than judging your whole ability.",
     None),
    (r"\b(?:overwhelmed|burnt out|burned out|exhausted|so tired|drained|too much work|thak gaya|thak gayi|bahut thak)\b",
     "You sound worn out. That deserves some care.",
     "When you're running low on energy, even deciding what to do next can feel like another job. You can care deeply about what you're working toward and still need a break. You don't have to reach the end of the list to deserve one.",
     "Try separating the one thing that truly needs attention today from the things that can wait. If even that feels like too much, a few quiet minutes away from the work can be the whole next step.",
     None),
    (r"\b(?:lonely|feel alone|feeling alone|(?:miss|missing) my (?:mom|mum|mother|dad|father|family|friends?|home|sister|brother|partner|dog|cat)|homesick|akela|akeli|no one cares)\b",
     "It can be hard to say out loud how much you miss feeling connected.",
     "There’s a particular ache in wanting someone to notice the small things about your day. Wanting that closeness makes sense. You don't have to pretend it's easy just because you can manage things on your own.",
     "If there's someone you'd like to hear from, a short message is enough. You can ask for a little company without explaining everything first.",
     "Hey, I could use a little company today. Would you have time for a call when you're free?"),
    (r"\b(?:worried|scared|anxious|nervous|afraid|ghabrahat|dar lag)\b",
     "It sounds like there's a lot of uncertainty weighing on you.",
     "Sometimes your mind gets busy playing out what might happen because the outcome matters so much. The worry is real, even while the outcome is still open. You can be nervous and still have choices about what happens next.",
     "One way to make the next few minutes more manageable is to separate what you know from what you fear. Pick just one thing you can influence and leave the rest for later.",
     None),
    (r"\b(?:sad|feeling down|feel down|disappointed|hurt my feelings|rough day|bad day|difficult day|upset|heartbroken|udaas|comfort me|need a hug)\b",
     "I'm sorry it's been hard. You can tell me as much or as little as you want.",
     "It can be tiring to carry the feeling and also feel responsible for making it sound reasonable to someone else. You don't need a polished explanation here. Even if part of you thinks it shouldn't hurt this much, the part that hurts still deserves some care.",
     "If you feel like talking, you could start with the part that keeps coming back to you. It doesn't have to come out in order.",
     None),
    (r"\b(?:finally (?:did it|made it|finished|passed|won|got it working)|proud of myself|so happy|i won|i passed|i did it|i got selected|i finished|i managed to)\b",
     "That sounds like a moment worth celebrating!",
     "There's a lovely pause between finishing something and moving on to the next thing. You get to enjoy that pause. Even the parts nobody else saw count, especially the little decisions that got you here.",
     "What part would you want to remember when you look back on today?",
     None),
]

def clean(s):
    return " ".join(s.lower().replace("’","'").split())

def topic(s):
    if not re.search(r"\b(?:i|i'm|i've|my|me|main|mujhe|mera|meri)\b",s):
        return
    if re.search(r"\b(?:pretend|translate|lyrics|story|quote|code|debug|if i|my friend is|she is|he is|they are|not (?:feeling |so )?(?:sad|tired|lonely|happy|nervous|proud|anxious|worried|exhausted|left out)|no longer|not invited to my|my (?:tests?|code|build) failed|i finished (?:my )?(?:medication|treatment))\b",s):
        return
    for pattern,*reply in TOPICS:
        if re.search(pattern,s):
            return reply

def support(text,previous="",name="",depth="adaptive",style="auto",tone="warm"):
    if not isinstance(text,str) or len(text)>1800:
        return
    s=clean(text)
    before=clean(previous) if isinstance(previous,str) and len(previous)<=1800 else ""
    if re.search(r"\b(?:suicid\w*|self.harm|kill|die|dying|emergency|overdose|unsafe|abuse|medical|violence|danger)\b",s+" "+before):
        return
    follow=bool(re.fullmatch(r"(?:and |so |but )?(?:what (?:should|can|do) i (?:say|write|text)(?: to (?:them|him|her))?|what (?:should|can|do) i do(?: now)?|any advice|can you say more|tell me more|please go on|just listen|ab kya karu)[?!. ]*",s))
    base=before if follow else s
    match=topic(base)
    if not match:
        return
    intro,reflection,idea,draft=match
    if follow and re.search(r"\b(?:say|write|text)\b",s) and "more" not in s:
        if not draft:
            return
        return dict(answer=draft,details="",kind="Draft",sources=[previous])
    if not follow and re.search(r"\b(?:what is|how many|how much|why does|write|explain|calculate|summarize|find|send|remind me|recommend|list|compose|help me with)\b",s):
        return
    listen=bool(re.search(r"\b(?:just listen|only listen|no advice|no tips|just want (?:some )?comfort|bas suno|sirf suno)\b",s))
    advice=bool(re.search(r"\b(?:what (?:should|can|do) i do|any advice|help me plan|one step|ab kya karu)\b",s))
    short=depth=="brief" or re.search(r"\b(?:briefly|one sentence|keep it short)\b",s)
    if not follow:
        if re.search(r"\b(?:studied|revised|prepared|worked hard)\b",base) and "result can hurt" in intro:
            intro="It hurts to put in that work and still get a result like this."
            reflection="The time you spent preparing still counts. A disappointing result can't tell you what you learned along the way, or how much it took to keep showing up. It makes sense if you need a little time before you can even think about trying again."
        elif "celebrating" in intro:
            win=re.search(r"\b(?:finished|completed) my (painting|song|project|drawing|first race|presentation|book|assignment)\b",base)
            if win:
                intro=f"You finished your {win[1]}! What a lovely moment to get to share."
        elif "left out" in intro and "friends" in base:
            intro="Being left out by friends can really sting."
    if follow and advice:
        intro,reflection=idea,reflection
    if name and isinstance(name,str) and re.fullmatch(r"[^\W\d_][^\W\d_'-]{0,24}",name) and tone!="quiet":
        intro=name+", "+(intro[0].lower() if not intro.startswith(("I ", "I’", "I'")) else "I")+intro[1:]
    if follow and "more" in s:
        intro="You don’t have to find the perfect words for it."
        reflection="One part of you might be ready to move forward while another part still wants someone to understand what happened. Those two needs can sit beside each other. You can take your time with both."
    details=[reflection]
    if not listen and (advice or style!="listen") and not (follow and advice):
        details.append(idea)
    elif not advice:
        details.append("There’s room for the messy parts, too. I’m listening.")
    if short:
        details=[]
    return dict(answer=intro,details="\n\n".join(details),kind="Companion",sources=[previous] if follow else [])
