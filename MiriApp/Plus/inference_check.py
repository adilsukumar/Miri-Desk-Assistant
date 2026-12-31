"""Conservative pre-speech checks for inferred motives, shared across providers."""

import re

_INFERENCE = re.compile(
    r"\b(?:prove[sd]?|must mean|does (?:it|that|this) mean|can (?:i|we) conclude|caused by|because of me)\b",
    re.IGNORECASE,
)
_PERSON = re.compile(r"\b(?:she|he|they|him|her|them|friend|partner|coworker|teammate)\b", re.IGNORECASE)
_SUSPICION = re.compile(
    r"\b(?:suspicious|red flag|fishy|shady|obviously (?:upset|angry|hurt)|definitely (?:upset|angry|hurt))\b",
    re.IGNORECASE,
)


def inferred_motive(text):
    return bool(
        _INFERENCE.search(text)
        and _PERSON.search(text)
        and not re.search(
            r"\b(?:translate|rewrite|write|draft|quote|fiction|roleplay)\b", text, re.IGNORECASE
        )
    )


def unsupported_claim(sentence, text):
    if inferred_motive(text) and _SUSPICION.search(sentence) and not _SUSPICION.search(text):
        return not re.search(
            r"\b(?:isn't|is not|nothing|not necessarily|doesn't make it|no reason to be) (?:a )?(?:suspicious|red flag|fishy|shady)\b",
            sentence,
            re.IGNORECASE,
        )
    return False


def clean(answer, text):
    """Keep the model's own explanation if a speculative lead has to be dropped."""
    phrases = []
    changed = False
    for field in ("spoken", "details"):
        for para in answer.get(field, "").split("\n\n"):
            keep = []
            for s in re.split(r"(?<=[.!?])\s+", para.strip()):
                if not s:
                    continue
                if unsupported_claim(s, text):
                    changed = True
                    rest = re.split(r",\s*but\s+", s, maxsplit=1, flags=re.IGNORECASE)
                    if (
                        len(rest) != 2
                        or not re.search(
                            r"\b(?:doesn't|does not|can't|cannot|isn't|is not)\b", rest[1], re.IGNORECASE
                        )
                        or _SUSPICION.search(rest[1])
                    ):
                        continue
                    s = rest[1][0].upper() + rest[1][1:]
                keep.append(s)
            if keep:
                phrases.append(" ".join(keep))
    if changed:
        if not phrases or not re.search(
            r"\b(?:doesn't|does not|can't|cannot|isn't|not enough|is not|no|unclear|unknown|can't tell|not necessarily)\b",
            phrases[0],
            re.IGNORECASE,
        ):
            return False
        answer.update(spoken=phrases[0], details="\n\n".join(phrases[1:]))
    return bool(answer.get("spoken"))


def unsupported_reassurance(sentence, evidence):
    """A reported worry is not evidence of disclosure, silence or exclusive causation."""
    line = sentence.casefold().replace("’", "'")
    source = evidence.casefold().replace("’", "'")
    if re.search(r"\b(?:if you|unless you|whether you|you might|you may|maybe you)\b", line):
        return False
    if re.search(
        r"\byou (?:kept (?:it|that|this|your worry) to yourself|never (?:told|said)|didn't (?:tell|say|act on)|stayed silent)\b",
        line,
    ):
        return not re.search(
            r"\bi (?:kept (?:it|that|this|my worry) to myself|never (?:told|said)|didn't (?:tell|say|act on)|stayed silent)\b",
            source,
        )
    if re.search(
        r"\b(?:he|she|they|your (?:friend|partner|classmate|colleague)) (?:left|quit|resigned|stopped|withdrew) because\b.*\bnot (?:because of |about )?(?:you|anything you|your)\b",
        line,
    ):
        return not re.search(r"\b(?:not because of me|nothing to do with me|not about me)\b", source)
    return False
