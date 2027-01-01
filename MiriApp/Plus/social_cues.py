"""Turn-local social cues. No saved mood labels or user text in instructions."""

import re

from comfort import LOSS

_RULES = {
    "cheer": (
        "Join their excitement immediately. If they explained what made them happy, celebrate that meaning over the surface event. Happy tears are a cue for joy. Use a spontaneous, specific first line a friend might say out loud. No generic congratulations. "
        "Lead with what makes the milestone special. Swapping pronouns and adding an exclamation mark is not a reaction. Sound delighted, not like a judge scoring an achievement. "
        "Do not discuss how celebration works or grant permission. No advice or follow-up question."
    ),
    "play": (
        "They invited you into a joke. Play along straight away with one funny, obviously imaginary consequence "
        "of the premise. Keep the joke affectionate and short. No explanation of the joke, disclaimer, advice or questions."
    ),
    "loss": (
        "Set aside any earlier joke or celebration. Respond to the person they wish could share this moment. "
        "Let the specific everyday connection matter. Avoid invented scenes or saying what the absent person would think. "
        "Be tender without making a speech or drawing a lesson. No advice or questions."
    ),
    "mixed": (
        "Do not match the crowd's reaction. Follow the feeling the speaker actually names. "
        "Notice a specific contrast without declaring its cause. Do not diagnose, force a bright side, or list feelings. "
        "Use everyday language, no coaching or questions. Skip poetic metaphors and stock validation."
    ),
    "clarify": (
        "They just told you what they miss. Focus on the particular connection or routine that mattered. "
        "Notice what made it easy or special, without inventing a scene. Use words a friend could say out loud, no metaphors or grand conclusions. Drop the earlier interpretation. "
        "No advice or questions."
    ),
}


def cue(text, history=()):
    t = text.casefold().replace("’", "'")
    if re.search(
        r"\b(?:emergency|unsafe|abuse|suicid\w*|hurt myself|kill|danger|violence|self.harm|overdose|passed out|i need help|what should|how do|give me advice|explain|translate|write|draft|compose|help me text|remind me)\b",
        t,
    ):
        return ""
    listening = bool(re.search(r"\b(?:just listen|hear me out|no advice|just stay with me)\b", t))
    invited = bool(
        re.search(
            r"\b(?:can|could|will|would) you (?:please )?(?:be (?:excited|happy|proud) (?:with|for|of) me|celebrate (?:this )?with me|cheer (?:with me|me on))[.!? ]*$",
            t,
        )
    )
    if (
        "?" in t
        and not invited
        and not listening
        and not re.search(r"\b(?:guess what|celebrate with me|play along)\?", t)
    ):
        return ""
    if LOSS.search(t) or re.search(r"\b(?:jokes? aside|seriously though|stop joking)\b", t):
        return "loss" if listening and LOSS.search(t) else ""
    if re.search(
        r"\b(?:don't|do not|can't|not|never|stop|no)\s+(?:want to |feel like |really )?(?:jok\w*|celebrat\w*|excit\w*|play along|happy|cheer\w*)\b",
        t,
    ):
        return ""
    if re.search(
        r"\b(?:i feel|i'm|i am|i felt|feeling) (?:oddly |strangely |so |really |still )?(?:empty|numb|sad|lonely|torn|hurt|scared|guilty|anxious|overwhelmed)\b",
        t,
    ):
        return "mixed" if listening else ""
    if listening and re.search(r"\b(?:i just miss|what i miss|i actually|i meant)\b", t) and "miss" in t:
        return "clarify"
    if not listening and re.search(r"\b(?:play along|joke with me|humou?r me|keep the joke going)\b", t):
        return "play"
    if re.search(
        r"\b(?:i lost|lost my|rejected|failed|funeral|killed|passed away|broke up|fired|laid off|lost the|lost a|got hurt|sick|terrible|sarcasm|just kidding|dreading)\b",
        t,
    ):
        return ""
    if invited and not re.search(
        r"\b(?:don't|do not|can't|never|stop|pretend|sarcastic|grieving|devastated)\b", t
    ):
        return "cheer"
    if re.search(
        r"\b(?:celebrate (?:with me|this with me|the choice|my \w+ with me)|be happy for me|hype me up|khushi manao)\b",
        t,
    ):
        return "cheer"
    if re.search(r"\b(?:but|except|sad|waiting|worried|nervous|miss|afraid|not sure|bittersweet)\b", t):
        return ""
    if re.search(
        r"\b(?:not|didn't|haven't|never|would|could|might|if|wish|want to|hoping|whenever|almost|hadn't|thought i|dreamed|dreamt)\b",
        t,
    ):
        return ""
    if re.search(
        r"\b(?:guess what|i finally|we finally|my (?:very )?first|i did it|we did it|i won|we won)\b", t
    ) and re.search(
        r"\b(?:sold|won|passed|got in|made it|bought|accepted|finished|promoted|did it|nailed it|published|qualified)\b",
        t,
    ):
        return "cheer"
    prior = [r.get("content", "") for r in history if r.get("role") == "user"]
    if (
        prior
        and re.fullmatch(r"(?:and )?(?:it happened|i did it|we did it)[! .]*", t)
        and not re.search(r"\b(?:fear|afraid|failed|dread|lost|rejected|worried)\b", prior[-1], re.IGNORECASE)
        and re.search(r"\b(?:audition|finals?|exam|interview|tryout|contest)\b", prior[-1], re.IGNORECASE)
    ):
        return "cheer"
    return ""


def guidance(kind):
    if not kind:
        return ""
    return (
        " "
        + _RULES[kind]
        + " Keep earlier assistant guesses out of the facts. Never invent a shared experience. Avoid opening with a summary."
    )


def face(kind):
    return {
        "cheer": "Delighted",
        "play": "Delighted",
        "loss": "Gentle",
        "mixed": "Gentle",
        "clarify": "Gentle",
    }.get(kind)
