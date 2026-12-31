"""Extract explicit conversational contrasts without assigning the speaker a mood."""

import re

_DENIED = re.compile(
    r"\bi (?:don['’]t|do not|didn['’]t|did not) miss (?:the |my |our )?([\w-]+)[.,;! ]+(?:but )?i (?:really )?miss\b",
    re.IGNORECASE,
)
_UNSAID = re.compile(
    r"\bi (?:never|didn['’]t|did not) (?:actually )?(?:accused?|confront(?:ed)?|blamed?|tell|told|say|said)\b",
    re.IGNORECASE,
)


def guidance(text):
    if _DENIED.search(text):
        return (
            " The speaker explicitly corrected what they miss. Start with the part they still care about. "
            "Notice what the routine quietly made possible. Leave the rejected interpretation behind."
        )
    if _UNSAID.search(text):
        return (
            " Distinguish a private thought from something said out loud. Never imply they caused harm, "
            "owe an apology or were forgiven. Speak to the worry beneath that distinction."
        )
    if re.search(r"\b(?:but|yet|even though)\b", text, re.IGNORECASE):
        return (
            " Look for what the speaker valued about that moment. Give a new thought in everyday words. "
            "Skip the two-sides formula and don't narrate their story back to them."
        )
    return ""


def contradicts(sentence, text):
    if re.search(r"\b(?:was|were) \w+, not ignored\b", sentence, re.IGNORECASE) and not re.search(
        r"\bignor\w+", text, re.IGNORECASE
    ):
        return True
    denied = _DENIED.search(text)
    if denied and re.search(
        r"\byou (?:really |still |clearly )?(?:miss|missed|are missing) (?:the |your |that |our )?"
        + re.escape(denied[1])
        + r"\b(?! (?:ride|trip|journey|with|because))",
        sentence,
        re.IGNORECASE,
    ):
        return True
    return bool(
        _UNSAID.search(text)
        and re.search(
            r"\b(?:when|after|because|since) you (?:accused|blamed|confronted) (?:him|her|them)\b|\byour (?:accusation|confrontation) (?:was|hurt|made)\b",
            sentence,
            re.IGNORECASE,
        )
    )


def ungrounded_preference(sentence, evidence):
    """Disliking a drawback does not imply wanting to lose the whole thing."""
    desire = r"\b(?:want(?:ed|ing)?|wish(?:ed|ing)? for) (?:it|(?:the|your|that|my) [\w-]+) (?:gone|sold|removed|out of (?:my|your) life)\b"
    return bool(re.search(desire, sentence, re.IGNORECASE) and not re.search(desire, evidence, re.IGNORECASE))


def unsupported_comparison(sentence, evidence):
    """A frequent problem gives no measured duration or comparison."""
    pattern = r"\b(?:spent|spends?|took|takes?) (?:far )?more time [^.!?]{1,60} than\b"
    return bool(re.search(pattern, sentence, re.IGNORECASE) and not re.search(pattern, evidence, re.IGNORECASE))


def empty_opening(sentence):
    return bool(
        re.fullmatch(
            r"(?:(?:[\w'’\-]+ ){1,7}(?:meant|means?) something (?:real|special|deep)|"
            r"(?:that|this) distinction matters|you can hold both things at once|"
            r"i hear how (?:hard|heavy|difficult) (?:that|those|these|the) [\\w -]{1,32} felt|"
            r"both (?:things|feelings) are true,? and neither cancels the other out|"
            r"(?:the |those |that |your )?[\w-]+(?: [\w-]+)? (?:still mean[s]? something(?: today)?|changes everything)|both (?:things|feelings) can (?:be true|coexist)(?: at (?:once|the same time))?|"
            r"(?:it['’]s|that['’]s) (?:completely |perfectly )?(?:valid|understandable|okay) to feel (?:that way|both(?: things)?)|"
            r"(?:that|it) makes (?:perfect |total |complete )?sense(?: to me)?|"
            r"(?:wow,? )?that['’]s (?:a lot|so much) to (?:carry|process|take in))[.! ]*",
            sentence.strip(),
            re.IGNORECASE,
        )
    )


def clean_blocks(answer):
    """Drop generated metadata and repeated paragraphs from a held reflection."""
    seen = set()
    for field in ("spoken", "details"):
        kept = []
        for paragraph in re.split(r"\n\s*\n", answer.get(field, "")):
            paragraph = re.sub(
                r"(?im)^\s*(?:\*\*)?face(?:\*\*)?\s*:\s*[a-z ,_-]{1,48}$", "", paragraph
            ).strip()
            key = " ".join(paragraph.casefold().split())
            if not key or key in seen:
                continue
            kept.append(paragraph)
            seen.add(key)
        answer[field] = "\n\n".join(kept)
