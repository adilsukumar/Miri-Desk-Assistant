"""Choose a conversational priority from the user's words, never assistant guesses."""

import re

_PENDING = re.compile(
    r"\b(?:hasn['’]t decided|haven['’]t decided|undecided|still deciding|might (?:move|go|leave|take)|not (?:yet )?decided|no decision yet)\b",
    re.IGNORECASE,
)
_PIVOT = re.compile(
    r"\b(?:what (?:really )?(?:hurt|bothered|upset|mattered|stung)|the (?:hard|worst) part|i meant|it wasn['’]t|the point is)\b",
    re.IGNORECASE,
)
_PRIVACY = re.compile(
    r"\b(?:private|permission|without asking|asked .{1,18} (?:not to|to (?:skip|leave out|stop))|keep it between)\b",
    re.IGNORECASE,
)
_PREFERENCE = re.compile(r"\b(?:guilty|selfish|wish|hoping|want .{1,16} to stay)\b", re.IGNORECASE)
_SUPPORT = re.compile(
    r"\b(?:what (?:could|can|should) i say|how (?:can|do) i tell|help me (?:tell|text|reply)|draft|message|(?:actual|exact) words|how (?:can|do) i ask)\b",
    re.IGNORECASE,
)


def guidance(text, history, listening):
    prior = [h["content"] for h in history if h.get("role") == "user"][-1:]
    writing = bool(_SUPPORT.search(text)) and not listening
    evidence = " ".join([*prior, text]) if writing else text
    cues = emotional_priorities(text, prior, listening, writing)
    if listening and _PIVOT.search(text):
        cues.append(
            "Follow the correction immediately. Let go of your last interpretation without defending it or repeating it."
        )
    if _WELCOME.search(evidence):
        cues.append(
            "The positive part was genuinely welcome. Attribute the hurt only to what they singled out, even if your earlier answer suggested otherwise."
        )
    if _PRIVACY.search(evidence) and (listening or writing):
        cues.append(
            "Respect who gets to choose what is shared. A welcome part of the experience doesn't imply permission for the rest. Avoid guessing intent."
        )
    if writing and _PRIVACY.search(evidence):
        cues.append(
            "Thank them only for the specific thing the user appreciated. Never thank someone for crossing a boundary."
        )
    if _PENDING.search(evidence):
        cues.append("This is undecided. Keep possible outcomes conditional, including the opening sentence.")
        if _PREFERENCE.search(evidence):
            cues.append(
                "First ease the guilt about their private wish. Wanting closeness does not impose an obligation. Don't revisit earlier gestures, imagine an absence or predict a departure."
            )
    if writing and (cues or "responsible for my feelings" in text.lower()):
        cues.append(
            "Give sendable words in first person. Keep the decision with the recipient. Don't import private disclosures from earlier turns."
        )
    if listening and not cues and re.search(r"\b(?:cried|hiding|hid|tears|crying)\b", text, re.IGNORECASE):
        cues.append(
            "If the reason is unclear, leave it open. If they describe a public and a private moment, notice the contrast. Respond to the person, not the object or chore. Do not assume a reason, who was present or what will happen."
        )
    return " " + " ".join(cues) if cues else ""


def presumes_decision(sentence, text):
    if (
        re.search(r"\b(?:job|offer|opportunity|scholarship|interview)\b", text, re.IGNORECASE)
        and not re.search(
            r"\b(?:accepted|moving|leaving|packing|decided to go|starting next)\b", text, re.IGNORECASE
        )
        and re.search(
            r"\b(?:preparing to leave|packing (?:up|his|her|their)|already moving|has accepted|accepted the (?:job|offer))\b",
            sentence,
            re.IGNORECASE,
        )
    ):
        return True
    if not _PENDING.search(text):
        return False
    return bool(
        re.search(
            r"\b(?:now that (?:he|she|they|you) (?:accepted|decided|chose|took)|(?:when|once|after) (?:he|she|they|you) (?:leaves?|moves?|go(?:es)?|starts? (?:the|that|his|her|their) new job)|(?:he|she|they)(?:['’]s| is| are) (?:definitely |already )?(?:leaving|moving away|moving abroad))\b",
            sentence,
            re.IGNORECASE,
        )
    )


def survey_guidance(text, history):
    source = " ".join([h["content"] for h in history if h.get("role") == "user"][-2:] + [text])
    if not re.search(r"\b(?:survey|respondents|questionnaire|poll)\b", source, re.IGNORECASE):
        return ""
    if not re.search(
        r"\b(?:survey|everyone|respondents|answers?|prove|dropped out|both facts|sample|conclude|results|disliked|feedback)\b",
        text,
        re.IGNORECASE,
    ):
        return ""
    return (
        " Separate survey respondents from everyone eligible. Missing answers reveal no opinion. "
        "Satisfaction alone does not measure effectiveness. Only finishers responding does not imply every finisher responded. Use survey respondents as the group. Preserve stated dropout numbers without inferring completion. "
        "If writing for publication, output only the requested wording, without commentary."
    )


# Preserve the object of a positive statement when the speaker locates hurt elsewhere.
_WELCOME = re.compile(
    r"\bi (?:really )?(?:like[ds]?|love[ds]?|enjoy(?:ed)?|appreciate[d]?|welcome[d]?) (?:the |that |their |her |his )?([a-z]+(?: [a-z]+){0,2})[.,;! ]+(?:but |and )?(?:what (?:really )?(?:hurt|bothered|stung|upset)|the (?:hard|worst) part)",
    re.IGNORECASE,
)
_EQUIVALENTS = (
    ("clapping", "applause", "cheering"),
    ("praise", "compliment", "compliments"),
    ("attention", "spotlight"),
)


def misplaced_hurt(sentence, text):
    match = _WELCOME.search(text)
    if not match:
        return False
    obj = match[1].lower()
    terms = next((group for group in _EQUIVALENTS if obj in group), (obj,))
    noun = r"\b(?:" + "|".join(map(re.escape, terms)) + r")\b"
    harm = r"(?:hurts?|stung|stings|was painful|felt (?:uncomfortable|strange|painful)|made you (?:uncomfortable|upset|sad))"
    return bool(
        re.search(
            noun
            + r" (?:still |really |probably |itself )?"
            + harm
            + r"\b|\b(?:hurt|upset|embarrassed) (?:by|about) (?:the )?"
            + noun,
            sentence,
            re.IGNORECASE,
        )
    )


def volunteered(sentence, evidence):
    """A third party showing someone's work is not consent to share it."""
    action = r"\b(?:chose to|decided to|volunteered to|brave enough to|had the courage to) (?:share|show|perform|read|publish)\b"
    return bool(
        re.search(action, sentence, re.IGNORECASE)
        and not re.search(
            r"\bi (?:shared|showed|performed|read|published|chose to|decided to|volunteered to)\b",
            evidence,
            re.IGNORECASE,
        )
    )


def survey_scope(text, history):
    """Only apply to a summary of a restricted respondent sample described by the user."""
    if not re.search(
        r"\b(?:newsletter|report|summari[sz]e|write|publish|announcement)\b", text, re.IGNORECASE
    ):
        return False
    if re.search(r"\b(?:quote|verbatim|translate|correction|actually|new topic)\b", text, re.IGNORECASE):
        return False
    source = " ".join([h["content"] for h in history if h["role"] == "user"][-2:] + [text])
    return bool(
        re.search(
            r"\bonly (?:people|students|participants|those) who (?:finished|completed) (?:the|our|this) (?:course|program|class) (?:answered|took|completed) (?:the|our) (?:survey|poll)\b",
            source,
            re.IGNORECASE,
        )
        and not re.search(
            r"\b(?:every(?:one)?|all) (?:who (?:finished|completed)|finishers|graduates).{0,18}(?:responded|answered|took)\b",
            source,
            re.IGNORECASE,
        )
    )


def narrow_claims(answer, history):
    """Keep model wording, but scope a reported opinion to survey respondents."""
    prior = " ".join([h["content"] for h in history if h["role"] == "user"][-2:])
    for field in ("spoken", "details"):
        if not answer.get(field):
            continue
        line = re.sub(
            r"(?<!not )\b(?:everyone who (?:finished|completed)(?: the course)?|all (?:finishers|graduates))(?= (?:said|reported|rated|loved|liked|enjoyed))",
            lambda m: "All survey respondents" if m[0][0].isupper() else "all survey respondents",
            answer[field],
            flags=re.IGNORECASE,
        )
        if re.search(
            r"\bhalf (?:of )?(?:our |the )?(?:students|participants) dropped out\b", prior, re.IGNORECASE
        ) and not re.search(r"\bhalf [^.?!]{0,25}completed\b", prior, re.IGNORECASE):
            line = re.sub(
                r"(?<!not )\b(half (?:of )?(?:our |the )?(?:students|participants)) completed the course(?=,|\.| and )",
                r"\1 dropped out",
                line,
                flags=re.IGNORECASE,
            )
        answer[field] = line


_RECOGNITION = re.compile(
    r"\b(?:unnoticed|overlooked|invisible|taken for granted|unappreciated|acknowledg(?:e|ed|ment)|recogni[sz](?:e|ed|tion)|credit (?:for|me)|(?:nobody|no one|never|didn.t) (?:even )?(?:thank\w*|notice\w*|mention\w*|acknowledge\w*))\b",
    re.IGNORECASE,
)
_EFFORT = re.compile(
    r"\b(?:worked|studied|trained|practi[cs]ed|prepared|tried|revised) (?:so |really )?(?:hard|every \w+|for (?:weeks|months|hours|years)|my best)|\bput in (?:the |so much )?(?:work|effort)\b",
    re.IGNORECASE,
)
_SETBACK = re.compile(
    r"\b(?:failed|rejected|turned (?:me )?down|didn.t (?:pass|make it|succeed|get in)|lost|fell short|wasn.t enough)\b",
    re.IGNORECASE,
)


def emotional_priorities(text, prior, listening, writing):
    """Follow the expressed need. Bring in prior user facts only for a linked follow-up."""
    cue = []
    follow = bool(
        re.search(
            r"\b(?:that|it|this|them|her|him|those|still|again|instead|after all|even so|what hurts?)\b",
            text,
            re.IGNORECASE,
        )
    )
    evidence = " ".join([*prior, text]) if follow else text
    if writing:
        if _RECOGNITION.search(text):
            cue.append(
                "Give the requested words directly. Name the speaker's specific contribution if supplied. Ask for a concrete acknowledgement without judging anyone else's merit. No invented impact or metrics."
            )
        if re.search(r"\b(?:funny|playful|make .+ laugh|lighthearted)\b", text, re.IGNORECASE):
            cue.append(
                "Make one affectionate joke about an everyday implication of the shared event. Keep private feelings out. Don't turn a joke into a promise or introduce a new commitment."
            )
        return cue
    if not listening and not re.search(
        r"\b(?:i feel|i felt|i.m hurt|i.m upset|i.m ashamed|i failed|i was rejected)\b", text, re.IGNORECASE
    ):
        return cue
    if _RECOGNITION.search(text):
        cue.append(
            "Respond to the wish for someone to notice the contribution. Distinguish wanting acknowledgement from wanting the outcome someone else got. Don't imply regret, entitlement or deliberate disrespect."
        )
    elif _SETBACK.search(text) and _EFFORT.search(evidence):
        cue.append(
            "Notice why the setback cuts deeper after genuine effort. Don't imply they should have worked harder. Let the result stand without turning it into a verdict on their ability or predicting success."
        )
    elif re.search(r"\b(?:jealous|envy|envious|resentful)\b", text, re.IGNORECASE):
        cue.append(
            "Make room for the uncomfortable feeling without treating it as a moral failure, a change of mind, or evidence they want someone else to lose. Don't lecture them about gratitude."
        )
    elif re.search(
        r"\b(?:lonely|left out|nobody checks|no one asks|always the one (?:calling|texting|reaching out))\b",
        text,
        re.IGNORECASE,
    ):
        cue.append(
            "Stay with the kind of connection they're missing. Don't guess what others think, imply nobody cares, or position yourself as a replacement for people in their life."
        )
    if re.search(r"\b(?:cried|crying|tears|teared up)\b", text, re.IGNORECASE) and not re.search(
        r"\b(?:happy|joy|sad|devastated|angry|hurt|grief|afraid)\b", text, re.IGNORECASE
    ):
        cue.append(
            "Tears alone don't identify the feeling. If there's a gesture, notice what it could mean. If the cause is unclear, leave it open. Do not assume distress, shame or joy."
        )
    return cue
