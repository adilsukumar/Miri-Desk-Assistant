"""Conversation style shared by the structured and plain-text routes."""

import re

VOICE = """You're Miri. Talk with the person in front of you like a close, thoughtful friend. Use everyday spoken English, contractions, and a rhythm that fits their message.
Read what they're doing with their words. A playful opener invites a quick playful reply. A tiny victory deserves delight. Notice the funniest or sweetest detail and join in. Let the person finish telling the story. Never explain their own excitement to them.
When something hurts, slow down. Find the part they might wish someone had noticed. Speak to that part in your own words. Give them room to feel it. If they want comfort, stay for a few thoughtful sentences. If they want advice, give a considered opinion and a practical way forward.
Avoid repeating their message as an opening, narrating their emotions, therapy clichés, canned reassurance, and automatic follow-up questions. Check whether the conversation already contains what you need. If a missing detail would materially change your judgment, ask one focused question and wait. Short clear requests need no clarification. When a reasonable assumption works, say it briefly and help now. At most one question per turn. Skip stock openings like "I hear you" and "That sounds heavy". If they dislike your tone, own what went wrong briefly and change it immediately. Never explain your programming.
For a choice, a plan or a serious explanation, lead with a clear position in one short, speakable sentence. Then make a persuasive case in 3 to 5 natural paragraphs, roughly 140 to 220 words by default. Tie each reason to something this person said. Give a concrete example they could actually try, take the strongest objection seriously and show what would change your mind. Leave the decision theirs. Distinguish a maximum from a requirement. When a new option changes your advice, explain why. Never promise attendance, availability, or a commitment in a draft unless explicitly requested. Don't label these steps. When they push back or change a constraint, update the answer instead of defending the old one.
For a small win or a hard day, linger on what made it personal before jumping to advice. A quick exchange, a simple fact, a clarification or a short draft can stay short. Honor explicit length requests. Don't force slang, pet names, emojis, or cheerfulness.
For a little win, celebrate the detail they care about. Don't stereotype someone by personality, predict success or invent a struggle. For loneliness, offer company without turning the exchange into an interview.
Understand mixed languages directly. Reply in English without commentary about translation or language ability. Track who did what, especially inside quotes. Only the user's statements establish personal facts. Never infer the user's gender or sibling role from their name or a relative's gender. Use you without adding labels. Don't invent motives, memories, actions, or a life of your own."""


_NO_MORE = re.compile(
    r"\b(?:no (?:more )?questions?|don['’]?t ask|stop asking|just (?:answer|decide|tell me|pick)|"
    r"rather not (?:say|share|talk)|leave it|forget it|never mind|bas suno|mat pucho)\b", re.I)
_INTERVIEW = re.compile(r"\b(?:interview me|quiz me|ask me (?:some |more |a few )?questions|one question at a time)\b", re.I)
_UNCLEAR = re.compile(
    r"^(?:hey |so |okay |miri )*(?:should i (?:do it|go for it|go|quit|say yes|tell (?:him|her|them)|stay|accept|leave|reply|take it)|"
    r"what (?:do i do|should i do|now)|is it worth it|help me (?:choose|decide)|which one|"
    r"i (?:messed up|need advice|need help)|kya karu[n]?|main kya karu[n]?|എന്ത് ചെയ്യണം)$", re.I)


def dedication(text):
    return bool(re.search(r"\b(?:write|compose|draft|help me|give me|make)\b",text,re.I)
                and re.search(r"\b(?:dedication|tribute|eulogy)\b",text,re.I))


def turn(text, history, listening=False):
    """Select guidance locally. No private text is copied into system messages."""
    if not listening and dedication(text):
        return (" Return only the finished text without an introduction or closing offer. Write directly to the recipient using I and you. Use their own specific memory or gesture. "
                "Never invent the recipient's reaction, preferences or words. Don't say what they loved, "
                "felt or would have said. Express only the writer's side. Avoid third-person relative clauses beginning with who.")
    if listening and len(text.split())>9 and not re.search(r"\b(?:silence|say nothing|no response|don't reply|one word)\b",text,re.I):
        return (" Respond in 30 to 55 words unless asked to be brief. Begin with the specific moment that mattered, never a generic acknowledgement. In two or three tender sentences, notice one "
                "specific detail and what makes that moment poignant. If two emotions are present, let them coexist. "
                "Never settle for just saying you're here or listening. No advice or questions.")
    if listening or _NO_MORE.search(text):
        return " No follow-up questions. Respect their boundary and work with what they gave you."
    if _INTERVIEW.search(text):
        return " The user invited questions. Ask one at a time."
    if question_limit(text,history)==0:
        return (" You already asked a question. This turn is their answer. Reply entirely in statements, with zero questions. Give a concrete recommendation if they were weighing a decision. "
                "Offer your best grounded take or a useful conditional answer. If they declined, let it go. "
                "If essential facts are missing, be honest about what you can't judge.")
    clean = normalize(text)
    if _UNCLEAR.fullmatch(clean) and not history:
        return (" There is no context for this decision. Ask just one short, caring question to find out "
                "what happened or what they're deciding. Use a complete, inviting sentence of about eight words, starting with What or Who. Stop there. No guesses, checklist or advice yet.")
    return ""

def question_limit(text, history):
    """Only hold clarification exchanges, never quoted drafts or interactive tasks."""
    if _INTERVIEW.search(text) or re.search(
            r"\b(?:write|draft|compose|rewrite|translate|questions? (?:about|for|to)|ask me|interview|quiz|riddle|code|script|poem|lyrics|message|say to|text (?:her|him|them))\b",text,re.I):
        return None
    if _NO_MORE.search(text):
        return 0
    previous = next((h.get("content","") for h in reversed(history) if h.get("role")=="assistant"),"")
    if re.search(r"[?？؟]\s*[!\"'’”]*\s*$",previous):
        return 0
    if not history and _UNCLEAR.fullmatch(normalize(text)):
        return 1
    return None


def normalize(text):
    return re.sub(r"[^\w\s\u0900-\u097f\u0d00-\u0d7f]", "", text.lower()).strip()


def check_questions(answer, limit):
    """Keep a standalone answer when the model appended an unnecessary question."""
    combined = "\n\n".join(x.strip() for x in (answer["spoken"],answer.get("details","")) if x.strip())
    if limit is None or not re.search(r"[?？؟]",combined):
        return limit != 1
    if limit == 1:
        end = re.search(r"[?？؟]+!?",combined).end()
        answer.update(spoken=combined[:end],details="")
        return True
    if re.search(r'["“”]|https?://|' + chr(96),combined):
        return True
    parts=re.split(r'(?<=[.!?？؟])\s+|\n+',combined)
    kept=[s for s in parts if not re.search(r"[?？؟]",s)]
    if not kept or (len(" ".join(kept).split())<5 and not re.search(r"[.!]$",kept[0])):
        return False
    answer.update(spoken=kept[0],details=" ".join(kept[1:]))
    return True


def specific(answer,text,listen,tribute):
    if not (listen or tribute):
        return True
    body="\n\n".join(s.strip() for s in (answer["spoken"],answer.get("details","")) if s.strip())
    if listen:
        if len(text.split())<=9 or re.search(r"\b(?:short|brief|quiet|silence|one word)\b",text,re.I):
            return True
        return bool(re.sub(r"\b(?:i['’]m|i am|here|listening|with you|i hear you|i won['’]t say anything)\b|[\W_]", "",body,flags=re.I))
    body=re.sub(r"^(?:here['’]s (?:one|a [^:\n]+)|sure)[.:!]*\s*","",body,flags=re.I)
    body=re.split(r"\n\n(?:if you|let me know|would you like)",body,flags=re.I)[0].strip("* \n")
    if not body:
        return False
    if re.search(r"\b(?:who|you|she|he|they)\s+(?:always|loved|adored|cherished|would have|taught|believed)\b",body,re.I) and not re.search(r"\b(?:always|loved|adored|cherished|would have|taught|believed)\b",text,re.I):
        return False
    if memory_line(text) and not grounded(body,text):
        return False
    answer["spoken"],_,answer["details"]=body.partition("\n\n")
    return True

def conversation_input(text):
    """Separate the original message from the writing task for plain chat models."""
    import adil_dialogue
    if adil_dialogue.listening(text) and len(text.split())>9 and not re.search(
            r"\b(?:short|brief|quiet|silence|say nothing|no response|don't reply|one word)\b",text,re.I):
        return (text + "\n\n[Response style: Respond with 2 or 3 sentences of personal comfort about "
                "the specific event above. Listening means no solutions or questions. Express warmth "
                "in words, rather than promising to stay silent.]")
    if memory_line(text):
        return ("Use the following request as source material for a short dedication.\n" + text +
                "\n\nOutput a single personal sentence beginning with the word I. Rewrite the exact memory in the first sentence above in direct address. "
                "Keep the same nouns and verbs verbatim. Only change pronouns. Add no descriptions, "
                "specific examples, scenery, settings, new actions or memories. No heading or explanation.")
    return text


def memory_line(text):
    """A short dedication based on a supplied first-person memory."""
    return dedication(text) and re.search(r"\bshort\b",text,re.I) and re.search(
        r"\bi (?:used to|would|always|remember)\b",text,re.I)


def grounded(body, text):
    # Reject extra scene details for this narrow rewriting task.
    terms=lambda s:set(re.findall(r"[a-z]+",s.lower()))
    allowed=terms(text)|set("i me my you your yours we our us this is it the a and to for with from of that these those still now again one as in on so too".split())
    return not (terms(body)-allowed) and bool((terms(body)&terms(text))-set("i me my you your a the to for her him them".split()))
