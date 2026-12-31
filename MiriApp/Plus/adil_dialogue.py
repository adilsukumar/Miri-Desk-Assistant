"""Choose fixed turn guidance using only the already permitted conversation."""
import re
import unicodedata
import answer_checks
import natural_chat
import comfort
import social_cues
import inference_check
import slot_math


def introduction(text):
    return re.fullmatch(r"\s*my (?:brother|sister|friend|cousin|teammate|partner)['’]s name is [\w '’-]{1,50}[.!]?\s*",text,re.I)


def voice_style(d):
    """Send fixed guidance only. Do not interpolate a personal profile."""
    tone={"quiet":" Speak gently with understated warmth. Avoid pep talks.",
          "warm":" Use familiar, caring language without pet names or assumed intimacy.",
          "cheer":" Celebrate specific wins with energy. Keep a gentle tone for setbacks."}
    style={"play":" Keep it light if the user is playful. Avoid jokes about distress.",
           "help":" Help weigh options when invited, while honoring requests to listen."}
    style["listen"]=" The user prefers listening here. Reflect a specific detail gently. No advice or questions."
    step = bool(re.search(r"\b(?:one|a single|just a) (?:practical |small |concrete )?step\b", d.get("text",""), re.I))
    text=d.get("text","")
    extra=""
    if introduction(text):
        extra=" This names someone absent. Speak only to the user, no greetings or questions. Don't infer gender."
    elif _draft(_clean(text)) and re.search(r"\b(?:invitation|invite)\b",text,re.I):
        extra=" Give only the invitation in the sender's voice. Unless specified, use I/my for the sender and you for the recipient. No invented backstory, signature or commentary. For a tiny invite use one sentence."
    elif d.get("depth")=="brief":
        extra=" Answer in one or two short sentences total, without a separate explanation."
    return (extra+tone.get(d.get("tone"),"")+style.get(d.get("style"),"")+
            (" Give exactly one actionable step. One simple imperative sentence under 14 words. End immediately after the first action. No conjunctions, sequences, explanation or follow-up question." if step else ""))


def social_turn(text,history=()):
    t=_clean(text)
    if _draft(t) or _EDIT.search(t) or _OTHER.search(t) or _ACTION.search(t):
        return ""
    return social_cues.cue(t,history)


def attune(text,history=(), *, brief=False, prefer_listen=False, voice=False):
    import turn_focus
    guidance=emotional_guidance(text,history)
    if guidance:
        guidance+=(" Use only facts the user supplied. Never invent a reason for a change, a new "
                   "opportunity, home, job or daily routine. Offer warmth through what the change "
                   "means to them. When drafting, leave out any backstory they did not give.")
    t=_clean(text)
    listen=listening(t)
    support=comfort_mode(text,history,brief,prefer_listen)
    if support:
        guidance=support+" Never invent a reason for a change."
        if voice and listen and not brief:
            prior=[_clean(h["content"]) for h in history if h.get("role")=="user"][-2:]
            guidance=" "+comfort.nuance(t,prior)+(
                      " When they explain what really hurt, follow that correction immediately. Don't turn a single incident into a permanent loss. "
                      "Only use facts they gave. Never invent a reason for a change or speak for someone who died. "
                      "No advice, questions, diagnoses, stock reassurance or praise for sharing. Let the thought unfold over two warm paragraphs.")
    elif not guidance and any(emoji in text for emoji in ("😂","🤣")) and not (listen or _draft(t) or _OTHER.search(t) or _ACTION.search(t)) and "?" not in text and not comfort.LOSS.search(t):
        guidance+=" Join the joke with one playful riff on the funniest image. Celebrate the win if there is one. Skip the interview, generic applause and advice."
    if re.search(r"\bhelp me (?:tell|text|message|thank|reply to|write to)\b",t):
        guidance+=" Return just the requested message in the user's voice. No preface or commentary. Honor the sentence count. A pending decision has no known outcome. For a light message, write directly to the recipient as you, in two or three sentences. Put the humor in an actual habit. Never imply a living recipient is gone. Omit private distress. If quoting a request, copy its words exactly."
    if not (_draft(t) or _OTHER.search(t)):
        if inference_check.inferred_motive(t):
            guidance+=(" Answer whether the conclusion follows first. Distinguish an observation from an inference. "
                       "Timing alone does not establish cause or intent. Never call a coincidence suspicious. Start with a complete, direct sentence about what cannot be concluded. Name a plausible alternative as a possibility, "
                       "not a fact. Say what evidence would help, without implying anyone owes an explanation.")
        elif history and re.search(r"\b(?:told me|turns out|just found out|it was actually|i was wrong|found out why)\b",t):
            guidance+=(" Treat the new account as stronger evidence than earlier guesses. Follow the actual emotion they name instead of assuming relief. Update the conclusion, "
                       "drop unsupported suspicions and avoid claiming this rules out every other factor. "
                       "When listening, help the user separate a passing worry from an action they actually took.")
    if not (_draft(t) or _OTHER.search(t)):
        if re.search(r"\b(?:caus(?:e|ed|al|ation)|separate (?:the|those|these) (?:two )?effects|fair test|confound\w*|can we conclude)\b",t):
            guidance+=(" Give the strongest defensible conclusion first in one short sentence. Separate evidence from a causal claim. "
                       "If two things changed together, identify what can and cannot be estimated. For a proposed comparison "
                       "say what stays fixed, what varies and what outcome to compare. Never compare A-only against B-only to isolate either effect. Compare both against A-only to estimate B, and both against B-only to estimate A under comparable conditions. Respect the latest constraints, "
                       "including who must keep access. Start directly with the claim or intervention, no lead-in. When feasible randomize the actual change over comparable periods and compare total outcomes, checking for displacement. Avoid attributing any observed gap entirely to one cause. Reminders only test reminders. A time breakdown alone cannot isolate effects. Never invent an observed result.")
        if listen and re.search(r"\b(?:proud|jealous|envious|both|what hurts|i miss)\b",t):
            guidance+=(" Start with a specific thought that makes the speaker feel less alone. Use contractions. "
                       "Notice how a relationship or routine changed. Don't label them, analyze them or give permission. "
                       "Avoid therapy catchphrases, symmetrical contrasts, poetic metaphors and the phrase 'it makes sense'.")
    mode=social_turn(text,history)
    if mode in ("cheer","play"):
        guidance=social_cues.guidance(mode)
    else:
        guidance+=social_cues.guidance(mode)
    guidance+=turn_focus.guidance(text,history,listen)+turn_focus.survey_guidance(text,history)
    import decision_checks
    if decision_checks.missing_evidence(text):
        guidance+=" A missing record leaves the underlying facts unknown. Do not infer whether any decision was made."
    if decision_checks.one_alternative(text):
        guidance+=" Give exactly one example without a second option joined by or."
    if decision_checks.consistency_question(text):
        guidance+=" Check all constraints against each other. Make the opening verdict agree with the explanation."
    return answer_checks.rules(text,history)+guidance+natural_chat.turn(text,history,listen)+slot_math.guidance(text,history)


def comfort_mode(text,history,brief=False,prefer_listen=False):
    t=_clean(text)
    if _OTHER.search(t) or _draft(t) or natural_chat.dedication(text) or _ACTION.search(t) or _EDIT.search(t):
        return ""
    prior=[_clean(h["content"]) for h in history if h.get("role")=="user"][-2:]
    return comfort.guidance(t,prior,listening(t) or (prefer_listen and "?" not in t),brief)


def response_request(d,history,structured=False):
    text=d["text"]
    if d.get("depth")=="brief" or not comfort_mode(text,history,False,d.get("style")=="listen"):
        return ""
    return comfort.request(structured=structured)


def plain_input(d,history,structured=False):
    text=natural_chat.conversation_input(d["text"])
    kind=social_turn(d["text"],history)
    if kind in ("cheer","play"):
        return text+"\n["+social_cues.guidance(kind).strip()+"]"
    request=response_request(d,history,structured)
    if request and listening(text):
        request+=" Lead with a short sentence about the most personal detail. Write the rest as a natural conversation. Don't assume what happened beyond what they said."
    if kind in ("mixed","clarify") and request:
        request+=" Use plain words. Name a specific everyday difference. Skip metaphors and avoid explaining feelings back to the speaker."
    if request and history and re.search(r"\b(?:told me|turns out|assuming|i was wrong)\b",text,re.I):
        request+=" Stay with the feeling they named. Separate having a worry from acting on it. Don't presume relief. Avoid metaphors of weight lifting. If they regret an assumption, distinguish it from hurting someone. Begin with a short, complete sentence."
    if kind=="loss" and request:
        request+=" Focus entirely on what the speaker remembers or wishes to share. Omit any prediction or imagined response from someone who died."
    return comfort.clarify(text)+"\n\n["+request+"]" if request else text


def emotional_guidance(text,history=()):
    """Choose an interaction style from permitted user text, without storing mood labels."""
    t=_clean(text)
    prior=[_clean(h['content']) for h in history if h.get('role')=='user'][-2:]
    if _OTHER.search(t):
        return ""
    if re.search(r"\b(?:not (?:really )?(?:scared|sad|angry|nervous|worried)|darr? nahi|bura lag raha|i was wrong about how i felt)\b|പേടിയല്ല|അല്ലായിരുന്നു",t) and not _draft(t):
        return (" Accept the user's correction of their feelings. Reflect their current words and the specific reason they gave. "
                "Drop rejected labels even if they appeared earlier. Do not infer anyone's motives."+
                (" Listen without advice, questions, or proposed fixes." if listening(t) else " Follow the new request."))
    if not listening(t) and re.search(r"\b(?:actually|i know|i meant|what i miss|what hurts|it.s more that)\b",t) and prior:
        return (" Treat this correction as authoritative. Address the new detail directly, without repeating the "
                "discarded interpretation or implying the other person did anything wrong. If they want words to "
                "say, write a message from their perspective about the specific thing they miss or need. "
                "Otherwise stay curious without interrogating them.")
    if _REPAIR.search(t):
        return " Acknowledge the exact misunderstanding briefly. Accept the correction and rebuild your answer around it."
    if _draft(t) and "കേൾക്കാമോ" in t and "റെക്കോർഡ" in t:
        return (" Give only the sendable draft. Check who owns the recording. If the user is offering it, "
                "ask whether the recipient would like to listen later. Do not ask to receive it instead. "
                "Keep names in the original script or omit them.")
    if _draft(t) or _EDIT.search(t):
        return " Address the recipient directly as you. Preserve directions, negatives and quoted words exactly. Keep private distress out of a lighthearted note unless asked. Give sendable words directly. For a single message, include the requested action in the first sentence. Avoid inventing a medium, named document or location. Preserve the user's boundary and relationship. Include only the draft. No commentary or word counts. Avoid invented feelings, effort or apologies."
    feelings=r"\b(?:forgotten|missed|homesick|resentful|embarrassed|grateful|lonely|jealous|guilty|proud|hurt|upset|tired|ignored|unseen|scared|miss|anxious|disappointed|unfair|credit|left out|excited|nervous|ashamed|overwhelmed|worried|grief|relieved|udaas|akela|thak|bura laga|bura lag|khushi|darr|ghabrahat)\b|സങ്കട|സന്തോഷ|പേടി|വിഷമം"
    if not (listening(t) or _SENSITIVE.search(t) or re.search(feelings,t)
            or len(t.split())<16 and any(re.search(feelings,h) for h in prior)):
        return ""
    note=(" Speak to what matters here without recapping the story. Use the user's own details and leave room for uncertainty. "
          "If two feelings pull in different directions, make space for both. Avoid motivational slogans, generic validation, "
          "therapy jargon, diagnosing or taking sides. Never assume what another person intended.")
    if listening(t):
        return note+" Stay with the feeling. Never confirm a fear as fact. No advice, questions or pressure to act. Respect any requested length."
    if _ACTION.search(t):
        return note+" Start with why this specific situation may hurt, then offer a practical next step that respects their concerns. Include exact words if that would help."
    return note+" Let them set the pace. Give a warm, thoughtful reflection and at most one gentle invitation to say more."


_LISTEN = re.compile(
    r"\b(?:just listen|only listen|hear me out|no (?:advice|tips|solutions|suggestions|fixes)|just (?:sit|stay) with me|don't (?:try to )?fix (?:it|this)|don't turn (?:this|it) into advice|"
    r"bas suno|sirf suno|advice mat do|salah mat do|advice nahi chahiye|bina solution diye|without fixing it)\b|बस सुनो|सिर्फ सुनो|सलाह मत दो|"
    r"ഉപദേശം വേണ്ട|ഒന്ന് കേൾക്കൂ|പരിഹാരം പറയാതെ|വെറുതെ കേൾക്കൂ|சும்மா கேளு|కేవలం విను|ಸುಮ್ಮನೆ ಕೇಳು|শুধু শোন")
_ACTION = re.compile(
    r"\b(?:what (?:can|should|do) i (?:do|say|try)|give me (?:just )?(?:one|a|some|two|three)|"
    r"help me (?:plan|decide|choose|solve|fix)|i (?:want|need|would like) (?:some )?advice|"
    r"how (?:do|can|should) i|ab kya karu[nm]?|kya karna chahiye)\b|अब क्या करूँ|എന്ത് ചെയ്യണം")
_DRAFT = re.compile(
    r"\bhelp me (?:tell|text|message|thank|reply to|write to)\b|"
    r"\b(?:line|sentence|words?|text|message|something) (?:that )?i (?:can|could|should) (?:send|say|text)\b|"
    r"സന്ദേശം എഴുതൂ|"
    r"\b(?:draft|write|compose|rewrite|send|suggest|phrase)\b.{0,100}"
    r"\b(?:message|email|note|reply|text|apology|dm|letter|response|congratulations|greeting|invitation|invite)\b|"
    r"\b(?:what (?:should|can|do) i (?:text|tell|reply|say to)|how (?:do|can) i (?:reply|respond)|"
    r"(?:message|reply|text) (?:likho|likh do)|kya bolu[nm]?)\b|क्या लिखूँ")
_EDIT = re.compile(r"^(?:please )?(?:make (?:it|that)|rewrite (?:it|that)|shorter|warmer|less formal|try again|leave out|omit|don't mention|do not mention)\b")
_REPAIR = re.compile(
    r"\b(?:i meant|you misunderstood|you missed (?:my|the) point|you got (?:that|it) wrong|"
    r"that's not (?:what|why)|stop assuming|you(?:'re| are) not listening|mera matlab)\b|मेरा मतलब")
_SENSITIVE = re.compile(
    r"\b(?:guilt\w*|rejected|lost|grief|passed away|failed|turned down|didn't get|did not get|"
    r"left out|didn't make|wasn't selected|was not selected|heartbroken|breakup|nahi mila)\b|नहीं मिला")
_OTHER = re.compile(r"\b(?:error message|exception|debug|regex|compiler|source code|translate|translation|lyrics)\b")
_DECLINE = re.compile(r"\b(?:don't|do not|never|stop)\s+(?:write|send|draft|compose|writing|drafting|sending)\b")


def _clean(value):
    return " ".join(unicodedata.normalize("NFKC",value).casefold().replace("’", "'").replace("‘", "'").split())


def _draft(text):
    return _DRAFT.search(text) and not (_OTHER.search(text) or _DECLINE.search(text))


def single_message(text):
    t=_clean(text)
    return bool(_draft(t) and re.search(
        r"\b(?:one|single|1)(?:[- ]\w+){0,2}[- ](?:sentence|line|message|text|reply)\b",t))


def listening(text):
    text = _clean(text)
    return bool(_LISTEN.search(text) and not _OTHER.search(text))


def _prior(request):
    if request.get("context") is not True:
        return []
    return [_clean(r["content"]) for r in request.get("history", [])[-48:]
            if r.get("role") == "user" and isinstance(r.get("content"), str)][-3:]


def personal_turn(request):
    """Identify short personal writing for routing, with no access to unshared turns."""
    text = _clean(request.get("text",""))
    if _OTHER.search(text) or _DECLINE.search(text):
        return False
    if _EDIT.search(text) and any(_draft(t) for t in _prior(request)):
        return True
    return bool(_draft(text) and re.search(
        r"\b(?:friend|sister|brother|family|partner|coworker|parent|mum|dad|mom|classmate|"
        r"teammate|her|him|them|apology)\b", text))


_OMIT = re.compile(
    r"\b(?:leave out|omit|without mentioning|avoid mentioning|don't mention|do not mention|"
    r"don't include|do not include|remove)\s+(?:(?:the|my|our|any|your|a|an)\s+)?"
    r"(?:[\"“']([^\"”']{1,100})[\"”']|([^.,!?;:\n]{1,100}))")


def exclusions(text):
    """Literal checks only. An instruction about output does not redact a cloud request."""
    text = _clean(text)
    if not (_draft(text) or _EDIT.search(text) or _OMIT.search(text) and
            re.search(r"\b(?:draft|reply|message|note|text|email|letter|revision)\b",text)):
        return ()
    found = []
    for omit in re.finditer(r"\bleave (?:my |the )?([\w-]+) out\b",text):
        found.append(omit[1])
    for quoted, topic in _OMIT.findall(text):
        if quoted:
            found.append(quoted.strip())
            continue
        for part in re.split(r"\s+(?:and|or|but|please|from|in the message)\s+",topic):
            part = re.sub(r"^(?:the|my|our|your|any|a|an) ","",part).strip()
            if not part or len(part.split())>5 or part.startswith(("make ","keep ","use ","add ")):
                break
            found.append(part)
    return tuple(t for t in found if t)


def violates(answer, terms):
    output = _clean(answer["spoken"]+" "+answer["details"])
    return any(re.search(r"(?<!\w)"+re.escape(term)+r"(?!\w)",output) for term in terms)


def draft_limits(request):
    """Carry omissions over consecutive edits, stopping at a different task."""
    text = _clean(request["text"])
    terms = list(exclusions(text))
    if _EDIT.search(text) and not re.search(r"\b(?:now include|mention it|add back|put back)\b",text):
        for prior in reversed(_prior(request)):
            terms.extend(exclusions(prior))
            if not _EDIT.search(prior):
                break
    return tuple(dict.fromkeys(terms))


def prepare(item):
    """Keep a requested omission out of the examples the model might imitate."""
    terms = draft_limits(dict(item,context="history" in item))
    rules = guidance(item,terms)
    if terms:
        def keep(value):
            return isinstance(value,str) and not violates({"spoken":value,"details":""},terms)
        if "history" in item:
            # Drop old assistant drafts entirely. Never change stored history.
            item["history"] = [r for r in item["history"] if r["role"]=="user" and keep(r["content"])]
        if "notes" in item:
            item["notes"] = [note for note in item["notes"] if keep(note)]
        if item.get("style") == "listen":
            item["style"]="auto"
    return rules


def guidance(item,terms):
    """No raw prompt text is interpolated into system instructions or saved."""
    text = _clean(item["text"])
    past = [_clean(row["content"]) for row in item.get("history", ())
            if row["role"] == "user" and isinstance(row["content"], str)][-3:]
    draft = _draft(text) or (_EDIT.search(text) and not _OTHER.search(text) and any(_draft(t) for t in past))
    repair = _REPAIR.search(text)
    rules = []
    if repair:
        rules.append("Treat the user's clarification as authoritative about their own experience. "
                     "Drop the mistaken inference. Respond to the correction specifically without "
                     "defending yourself or inventing reasons. For a direct clarification, use one "
                     "sentence and no details or advice unless requested.")
    if draft:
        rules.append("The current request is for wording. Override earlier listening or advice style. "
                     "Give the ready-to-send message itself in spoken, without a preamble, labels or "
                     "commentary. Leave details empty for a short message. Write from the sender's "
                     "perspective. Track who experienced each outcome. Do not invent shared events, "
                     "plans, achievements or feelings. Honor omissions even when revising a draft.")
        if any(_SENSITIVE.search(s) for s in [text, *past]):
            rules.append("For a setback or unequal outcome, avoid congratulations, comparison, "
                         "silver linings, pity and pressure to respond. Offer connection in plain "
                         "words without claiming to know the recipient's feelings.")
    elif listening(text):
        rules.append("Listen in this turn. Leave room for any mixed feelings "
                     "without listing them. Distinguish fears from facts. No advice, questions, "
                     "judgments or unsupported reassurance. Unless brevity is requested, use details for a gentle, specific reflection without suggestions.")
    elif _ACTION.search(text):
        rules.append("The user is asking for practical help now. This overrides an earlier listening "
                     "preference. Honor the number of ideas requested and the user's constraints.")
    elif item.get("style") == "listen" and not repair and "?" not in text and not _OTHER.search(text):
        rules.append("For a personal disclosure, reflect the specific experience without giving "
                     "advice or asking questions. Answer a direct task normally.")
    if item.get("history"):
        rules.append("Use earlier user statements even when your last reply omitted a detail. "
                     "Apply corrections in order. State each known answer and identify only the "
                     "missing parts as unknown. For changed quantities preserve unchanged constraints "
                     "and recalculate from the original numbers. Speech and display must agree.")
    if terms:
        rules.append("The latest omission request is mandatory. Replace the old draft completely. "
                     "Avoid both the excluded words and references to that event, including in "
                     "the opening. If necessary use a warm, neutral check-in. No explanation.")
    return "".join("\n"+rule for rule in rules)
