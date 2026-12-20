"""Conservative English reflections for explicit listening requests. No stored state."""
import re
import unicodedata

_LISTEN = re.compile(
    r"(?:^|[,.!;?।]\s*|\s)(?:just listen|only listen|hear me out|no advice|no tips|"
    r"don't give me advice|bas suno|sirf suno|salah mat do|बस सुनो|सिर्फ सुनो|सलाह मत दो|"
    r"വെറുതെ കേൾക്കൂ|ഒന്ന് കേൾക്കൂ|veruthe kelkku|onnu kelkku|சும்மா கேளு|summa kelu|"
    r"కేవలం విను|ಸುಮ್ಮನೆ ಕೇಳು|শুধু শোনো?|फक्त ऐक|માત્ર સાંભળ)"
    r"(?=$|[\s,.!;?।])"
)
# Leave sensitive situations, hypotheticals and indirect speech to the normal assistant.
_SKIP = re.compile(
    r"\b(?:suicid\w*|self[- ]?harm|kill|dying|die|hurt|unsafe|emergency|abuse\w*|"
    r"overdose|violence|danger|if|i was|felt|yesterday|earlier|pretend|translate|quote|said|told|story|lyrics)\b|"
    r"आत्महत्या|मरना|खतरा|ख़तरा|ആത്മഹത്യ|தற்கொலை|ఆత్మహత్య|ಆತ್ಮಹತ್ಯೆ|আত্মহত্যা|[“”\"]"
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
_OTHER = re.compile(r"\b(?:he|she|they|you|my friend|my brother|my sister|my teammate|my coworker|my colleague|but my|and my|woh)\b|वह|लेकिन मेरे")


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
    return " ".join(unicodedata.normalize("NFC",text).lower().replace("’", "'").split())


# Accept only complete first-person disclosures in these forms. Keep negated,
# quoted and third-party emotions on the normal conversational route.
_PHRASES = {
    "happy": "സന്തോഷം സന്തോഷവും സന്തോഷമുണ്ട് santhosham സന്തോഷമാണ് സന്തോഷവുമുണ്ട് மகிழ்ச்சி சந்தோஷம் sandhosham ಸಂತೋಷ ಖುಷಿ సంతోషం খুশি আনন্দ आनंद ખુશ આનંદ",
    "scared": "പേടി പേടിയും പേടിയുണ്ട് പേടിയാണ് പേടിയുമുണ്ട് pedi பயம் பயமாக bayam ಭಯ భయం ভয় भीती ડર",
    "sad": "വിഷമം വിഷമവും വിഷമമുണ്ട് വിഷമമാണ് vishamam சோகம் வருத்தம் ಬೇಸರ బాధ দুঃখ दुःख ઉદાસ",
    "proud": "അഭിമാനം അഭിമാനവും അഭിമാനമുണ്ട് பெருமை ಹೆಮ್ಮೆ గర్వం গর্ব अभिमान ગર્વ",
    "nervous": "ടെൻഷൻ ടെൻഷനുണ്ട് பதட்டம் ಆತಂಕ కంగారు চিন্তা टेन्शन ચિંતા",
    "tired": "ക്ഷീണം ക്ഷീണവും ക്ഷീണമുണ്ട് ക്ഷീണമാണ് சோர்வு ಸುಸ್ತು అలసట ক্লান্ত थकलो थकले થાક",
    "relieved": "ആശ്വാസം ആശ്വാസവും ആശ്വാസമുണ്ട് நிம்மதி ನೆಮ್ಮದಿ ఉపశమనం স্বস্তি दिलासा રાહત",
}
_LOCAL = {_clean(word):label for label,words in _PHRASES.items() for word in words.split()}
_LOCAL.update(_LABEL)
_START = re.compile(r"^(?:i'm|i am|i feel|i'm feeling|मैं|मुझे|main|mujhe|എനിക്ക്|എനിക്കു|ഞാൻ|enikku|enik|எனக்கு|நான்|enakku|ನನಗೆ|ನಾನು|నాకు|నేను|আমি|আমার|मला|मी|મને|હું) ")
_JOIN = set("hoon hu hai हूँ हूं है लग रहा रही और लेकिन aur lekin lag raha rahi very really so ഉണ്ട് ആണ് പക്ഷേ എന്നാൽ ഒരേസമയം ഉം pakshe um undu and but also aayittu aanu "
            "ஆனா ஆனால் மற்றும் இருக்கு இருக்கிறது aana irukku ಮತ್ತು ಆದರೆ ಇದೆ ಆಗಿದೆ "
            "కానీ ఉంది ఇంకా కూడా আর কিন্তু লাগছে হচ্ছে ও आणि पण आहे वाटतं અને પણ છે".split())


def _local_labels(current):
    phrase=_LISTEN.sub(" ",current).strip(" ,.!;।")
    if not _START.match(phrase):
        return []
    labels=[]
    for word in _START.sub("",phrase).replace(","," ").split():
        if word in _JOIN:
            continue
        label=_LOCAL.get(word)
        if not label:
            return []
        if label not in labels:
            labels.append(label)
    return labels if len(labels) in (1,2) else []


def _reflection(labels):
    if len(labels)==1:
        return {
            "happy":"You're happy. I’m glad you chose to share that with me.",
            "proud":"You feel proud. I’m glad you’re giving that feeling a moment.",
            "tired":"You’re tired. There’s no need to explain it all right now.",
            "scared":"You’re scared. I’m listening, and we can take this slowly.",
            "sad":"You're sad. You don’t have to make it sound smaller for me.",
        }.get(labels[0],f"You're feeling {labels[0]}. I'm listening.")
    a,b=labels
    pair={a,b}
    if pair & {"happy","excited","proud","thrilled"} and pair & {"nervous","scared","worried","anxious"}:
        return f"You're feeling {a} and {b} at once. One feeling doesn’t make the other any less real."
    if pair=={"relieved","tired"}:
        return "You’re relieved, and you’re still tired. The relief can come before your energy does."
    if "guilty" in pair:
        return f"You're feeling {a} and {b}. It can be hard to hold both at once. I’m listening."
    return f"You're feeling {a} and {b} at the same time. There's room for both feelings here."


def respond(text, previous=""):
    """Return a local answer only on a clear match. Otherwise defer to normal routing."""
    if not isinstance(text, str) or len(text) > 1800:
        return None
    current = _clean(text)
    if _LISTEN.search(current) and "?" not in current:
        if _SKIP.search(current) or _NEGATION.search(current.replace("don't give me advice", "")):
            return None
        local = _local_labels(current)
        feelings = local or _feelings(current)
        if (not local and len(feelings) != 2) or re.search(r"\b(?:write|draft|explain|suggest|advise|then|instead)\b", current):
            return None
        return dict(answer=_reflection(feelings), sources=[])

    # A request to switch to advice or drafting belongs to the conversational model.
    if not re.fullmatch(r"(?:can you |could you )?(?:reflect that back|repeat both feelings|"
                        r"tell me what i said i felt|dono feelings batao|दोनों भावनाएँ बताओ|"
                        r"ഞാൻ എന്താണ് പറഞ്ഞത്|രണ്ടും പറയൂ|இரண்டையும் சொல்லு|ಎರಡನ್ನೂ ಹೇಳು|రెండూ చెప్పు|দুটোই বলো)[.!?।]?", current):
        return None
    if not isinstance(previous, str) or not previous or len(previous) > 1800:
        return None
    prior = _clean(previous)
    if not _LISTEN.search(prior) or "?" in prior or _SKIP.search(prior) or _NEGATION.search(prior.replace("don't give me advice", "")):
        return None
    feelings = _local_labels(prior) or _feelings(prior)
    if len(feelings) != 2:
        return None
    return dict(answer=f"You said you felt both {feelings[0]} and {feelings[1]}.", sources=[previous])
