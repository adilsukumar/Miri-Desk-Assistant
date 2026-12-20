"""Conservative English reflections for explicit listening requests. No stored state."""
import re

_LISTEN = re.compile(
    r"(?:^|[,.!;?।]\s*|\s)(?:just listen|only listen|hear me out|no advice|no tips|"
    r"don't give me advice|bas suno|sirf suno|salah mat do|बस सुनो|सिर्फ सुनो|सलाह मत दो)"
    r"(?=$|[\s,.!;?।])"
)
# Leave sensitive situations, hypotheticals and indirect speech to the normal assistant.
_SKIP = re.compile(
    r"\b(?:suicid\w*|self[- ]?harm|kill|dying|die|hurt|unsafe|emergency|abuse\w*|"
    r"overdose|violence|danger|if|i was|felt|yesterday|earlier|pretend|translate|quote|said|told|story|lyrics)\b|"
    r"आत्महत्या|मरना|खतरा|ख़तरा|[“”\"]"
)
_NEGATION = re.compile(r"\b(?:not|never|no longer|can't|don't|isn't|wasn't|nahi|nahin)\b|नहीं")
_WORDS = {
    "proud": "proud|garv|गर्व", "scared": "scared|afraid|dar|darr|डर",
    "thrilled": "thrilled", "guilty": "guilty|guilt|दोषी|अपराधबोध",
    "happy": "happy|khush|खुश|ख़ुश", "nervous": "nervous|ghabrahat|घबराहट",
    "excited": "excited|उत्साहित", "sad": "sad|udaas|udas|उदास",
    "relieved": "relieved", "worried": "worried|pareshan|परेशान",
    "anxious": "anxious|bechain|बेचैन", "lonely": "lonely|akela|akeli|अकेला|अकेली",
    "tired": "tired|exhausted|thaka|thaki|थका|थकी", "overwhelmed": "overwhelmed",
}
_LABEL = {term: label for label, terms in _WORDS.items() for term in terms.split("|")}
_FEELING = re.compile(r"(?<![\w\u0900-\u097f])(?:" + "|".join(_WORDS.values()) + r")(?![\w\u0900-\u097f])")
_SELF = re.compile(r"(?:\bi(?:'m| am| feel(?:ing)?| also feel)\b|\b(?:main|mujhe)\b|मैं|मुझे)\s+")
_OTHER = re.compile(r"\b(?:he|she|they|you|my friend|my brother|my sister|but my|and my|woh)\b|वह|लेकिन मेरे")


def _feelings(text):
    labels = []
    for part in re.split(r"[.!?;।]", text):
        start = _SELF.search(part)
        if not start:
            continue
        clause = _OTHER.split(part[start.end():], 1)[0]
        if _NEGATION.search(clause):
            return []
        for match in _FEELING.finditer(clause):
            label = _LABEL[match.group()]
            if label not in labels:
                labels.append(label)
    return labels


def _clean(text):
    return " ".join(text.lower().replace("’", "'").split())


def respond(text, previous=""):
    """Return a local answer only on a clear match. Otherwise defer to normal routing."""
    if not isinstance(text, str) or len(text) > 1800:
        return None
    current = _clean(text)
    if _LISTEN.search(current) and "?" not in current:
        if _SKIP.search(current) or _NEGATION.search(current.replace("don't give me advice", "")):
            return None
        feelings = _feelings(current)
        if len(feelings) != 2 or re.search(r"\b(?:write|draft|explain|suggest|advise|then|instead)\b", current):
            return None
        a, b = feelings
        answer = (f"I hear you. You're feeling {a} and {b} at the same time. "
                  "There's room for both feelings here.")
        return dict(answer=answer, sources=[])

    # A request to switch to advice or drafting belongs to the conversational model.
    if not re.fullmatch(r"(?:can you |could you )?(?:reflect that back|repeat both feelings|"
                        r"tell me what i said i felt|dono feelings batao|दोनों भावनाएँ बताओ)[.!?।]?", current):
        return None
    if not isinstance(previous, str) or not previous or len(previous) > 1800:
        return None
    prior = _clean(previous)
    if not _LISTEN.search(prior) or "?" in prior or _SKIP.search(prior) or _NEGATION.search(prior):
        return None
    feelings = _feelings(prior)
    if len(feelings) != 2:
        return None
    return dict(answer=f"You said you felt both {feelings[0]} and {feelings[1]}.", sources=[previous])
