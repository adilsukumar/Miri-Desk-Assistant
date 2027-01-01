"""Detect recycled openings in personal reflections, never in requested quotes or drafts."""

import re
import conversation_focus

_SKIP = {
    "i",
    "me",
    "my",
    "mine",
    "he",
    "she",
    "they",
    "you",
    "your",
    "yours",
    "we",
    "our",
    "us",
    "it",
    "its",
    "a",
    "an",
    "the",
    "am",
    "are",
    "is",
    "was",
    "were",
    "to",
    "of",
    "at",
    "for",
    "that",
    "this",
    "and",
    "just",
    "in",
    "on",
    "really",
}


def words(line):
    return [w for w in re.findall(r"[^\W_]+", line.casefold()) if w not in _SKIP]


def echo(line, text, history):
    if conversation_focus.empty_opening(line):
        return True
    if re.fullmatch(
        r"(?:it means a lot that you can name (?:both|those) feelings(?: at once)?|i hear (?:every part of what you said|.{1,60} loud and clear)|i(?:'m| am) (?:here|listening)(?: with you)?|that sounds (?:really )?(?:hard|tough|heavy))[.! ]*",
        line,
        re.IGNORECASE,
    ):
        return True
    # A validation formula can repeat a stated emotion even when the
    # surface words change (relieved -> relief, angry -> anger).
    if re.fullmatch(
        r"(?:it makes sense that |it's understandable that )?(?:\w+ is what you(?:'re| are) feeling|you(?:'re| are) feeling \w+|you feel \w+)(?: right now)?[.! ]*",
        line.casefold().replace("’", "'"),
    ) and re.search(r"\b(?:feel|feeling|felt|i'm|i am)\b", text, re.IGNORECASE):
        return True
    if re.search(
        r"\b(?:must mean something real to you|says something about what you value)[.! ]*$",
        line,
        re.IGNORECASE,
    ):
        return True
    # Collapse equivalent descriptions of withholding news only for echo comparison.
    def comparison_words(sentence):
        sentence = re.sub(r"\bkept ((?:the|that|this|her|his|their) \w+) (?:quiet|secret|hidden)\b", r"hid \1", sentence, flags=re.I)
        return words(sentence)

    target = comparison_words(line)
    if len(target) < 2:
        return False
    # A recap can reorder two clauses or replace "nobody" with "no one".
    # Only suppress it when every substantive term is already in the turn.
    def content_terms(fragment):
        folded=re.sub(r"\bno one\b","nobody",fragment.casefold())
        folded=re.sub(r"\b(?:said|says?) (?:a )?thank you\b","thanked",folded)
        return {re.sub(r"(?<=[a-z]{4})(?:ing|ed)$","",w) for w in comparison_words(folded)
                if w not in {"then","so","did","do","does"}}

    terms=content_terms(line)
    if len(terms)>=3 and terms <= content_terms(text):
        return True
    # Compare clauses independently. A user often gives two facts followed by a request.
    normalized = " " + " ".join(target) + " "
    sources = [text] + [h["content"] for h in history[-4:] if h.get("role") == "assistant"]
    for source in sources:
        for clause in re.split(r"[.!?;,\n]+", source):
            tokens = comparison_words(clause)
            if normalized in " " + " ".join(tokens) + " ":
                return True
            if len(target) >= 4 and len(set(target) - set(tokens)) == 0 and len(tokens) >= len(target) - 1:
                return True
    return False


def advance(answer, text, history):
    """Move a substantive sentence to the front when the first one is an echo."""
    parts = []
    for block in (answer["spoken"], answer.get("details", "")):
        parts.extend(p.strip() for p in block.split("\n\n") if p.strip())
    seen = False
    while parts:
        split = re.split(r"(?<=[.!?])\s+", parts[0], maxsplit=1)
        if not echo(split[0], text, history):
            if seen:
                answer.update(spoken=split[0], details="\n\n".join(split[1:] + parts[1:]))
            return True
        seen = True
        parts = split[1:] + parts[1:]
    return False


def stance(text):
    t = text.casefold()
    if re.search(r"\b(?:celebrat\w*|proud|excited|thrilled|relieved|happy for me)\b", t) and not re.search(
        r"\b(?:not|don't|can't|isn't) (?:feel |feeling |so )?(?:proud|happy|relieved|excited|celebrat\w*)", t
    ):
        return "If they want someone to celebrate, join in with specific delight. Don't offer sympathy for a choice they're happy about."
    if re.search(r"\b(?:i meant|actually|what i wanted|i wanted|not worried|i'm not|i am not)\b", t):
        return "Notice the distinction they made. Respond to what matters now without revisiting the feeling they ruled out."
    return "Offer a kind interpretation of what matters to them without assuming anyone else's feelings."


def spoken_seating(text):
    """Resolve the seat/seed homophone only for a reservation at a performance."""
    if re.search(
        r"\b(?:play|concert|recital|concert hall|auditorium|theater|theatre|cinema|stadium|performance)\b",
        text,
        re.IGNORECASE,
    ) and not re.search(
        r"\b(?:plant\w*|garden\w*|flower\w*|sunflower\w*|grow\w*|fruit\w*|tree\w*|packet)\b",
        text,
        re.IGNORECASE,
    ):
        return re.sub(
            r"\b((?:saved|reserved|held) (?:me |us |you )?a )seed(?= (?:at|for|in|near|by) )",
            r"\1seat",
            text,
            flags=re.IGNORECASE,
        )
    return text


def reversed_intent(line, text):
    if re.search(r"\bi (?:wanted|hoped|wished|needed) to\b", text, re.IGNORECASE):
        return bool(
            re.search(r"\b(?:he|she|they) (?:wanted|hoped|wished|needed) you to\b", line, re.IGNORECASE)
            and not re.search(
                r"\b(?:he|she|they) (?:wanted|hoped|wished|needed) me to\b", text, re.IGNORECASE
            )
        )
    return False


def broken_boundary(message, text):
    if re.search(r"\bno excuses\b|without (?:making )?excuses", text, re.IGNORECASE) and re.search(
        r"\b(?:because|due to|the reason|wasn't my fault|couldn't help|broke down)\b", message, re.IGNORECASE
    ):
        return True
    return bool(
        re.search(r"\bno promises\b|without (?:making )?promises", text, re.IGNORECASE)
        and re.search(
            r"\b(?:i promise|i swear|i guarantee|i(?:'ll|’ll| will) (?:be|make|come|never|always))\b",
            message,
            re.IGNORECASE,
        )
    )


def message_request(text):
    """Distinguish requests for wording from questions like 'how can I tell if ...'."""
    return bool(
        re.search(r"\bhelp me (?:text|tell|thank)\b", text, re.IGNORECASE)
        or (
            re.search(r"\b(?:actual|exact) (?:words|wording)\b",text,re.I)
            and re.search(r"\b(?:how (?:do|can|should) i (?:ask|tell|say|respond|reply|explain)|what (?:can|could|should) i say)\b",text,re.I)
        )
        or (
            re.search(r"\bhow can i tell (?:my|him|her|them)\b", text, re.IGNORECASE)
            and re.search(r"\b(?:sentence|sentences|words|wording|message|line|lines)\b", text, re.IGNORECASE)
        )
    )


def wording_rules(text):
    hints = ["Only sendable words, no introduction or isolated greeting. Match the sentence count. If timing is unknown, ask neutrally without assuming an event already happened."]
    if re.search(r"\b(?:actual|exact) (?:words|wording)\b",text,re.I):
        hints.append("Write only what the sender can say directly. No follow-up coaching, assumed reactions or extra specifics about their contribution.")
    if re.search(r"\bno excuses\b", text, re.IGNORECASE):
        hints.append(
            "Leave out every reason for what happened, even if mentioned in history. Acknowledge it directly and follow the sender's requested focus."
        )
    if re.search(r"\bno promises\b", text, re.IGNORECASE):
        hints.append("Make no commitments about the future.")
    if re.search(r"\bweekends?\b", text, re.IGNORECASE):
        hints.append("Keep the word weekend or weekends. Naming one day can narrow this boundary.")
    return " ".join(hints)
