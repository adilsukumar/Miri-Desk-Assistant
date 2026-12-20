"""Narrow, full-sentence memory grammar. Return no match for other speech."""
import re
import unicodedata


def clean(s):
    return unicodedata.normalize("NFC", s).casefold().strip(" ।?.!？")


def vocabulary(rows):
    return {clean(alias): key for key, aliases in rows.items()
            for alias in [key, *aliases.split()]}


OBJECT = vocabulary({
    "bicycle": "cycle साइकिल साइकल സൈക്കിൾ சைக்கிள் సైకిల్ ಸೈಕಲ್ সাইকেল",
    "bike": "",
    "bag": "बैग ബാഗ് பை బ్యాగ్ ಬ್ಯಾಗ್ ব্যাগ",
    "phone": "फोन फ़ोन ഫോൺ போன் ఫోన్ ಫೋನ್ ফোন",
    "camera": "कैमरा कैमरे ക്യാമറ கேமரா కెమెరా ಕ್ಯಾಮೆರಾ ক্যামেরা",
    "guitar": "गिटार ഗിറ്റാർ கிதார் గిటార్ ಗಿಟಾರ್ গিটার",
    "laptop": "लैपटॉप ലാപ്ടോപ്പ് ലാപ്‌ടോപ്പ് லேப்டாப் ల్యాప్‌టాప్ ಲ್ಯಾಪ್‌ಟಾಪ್ ল্যাপটপ",
    "ukulele": "उकुलेले യുകുലേലെ",
})
COLOUR = vocabulary({
    "blue": "neela neeli nila nili नीला नीली നീല நீலம் నీలం ನೀಲಿ নীল",
    "green": "hara hari हरा हरी പച്ച பச்சை ఆకుపచ్చ ಹಸಿರು সবুজ",
    "red": "laal lal लाल ചുവപ്പ് சிவப்பு ఎరుపు ಕೆಂಪು লাল",
    "white": "safed सफेद सफ़ेद വെള്ള வெள்ளை తెలుపు ಬಿಳಿ সাদা",
    "black": "kala kali काला काली കറുപ്പ് கருப்பு నలుపు ಕಪ್ಪು কালো",
    "yellow": "peela peeli पीला पीली മഞ്ഞ மஞ்சள் పసుపు ಹಳದಿ হলুদ",
})
POSSESSIVE = {
    "സൈക്കിളിന്റെ":"bicycle", "ഫോണിന്റെ":"phone", "ബാഗിന്റെ":"bag",
    "ലാപ്ടോപ്പിന്റെ":"laptop", "கேமராவின்":"camera", "பையின்":"bag",
    "சைக்கிளின்":"bicycle", "ফোনের":"phone", "ব্যাগের":"bag", "সাইকেলের":"bicycle",
}
OWNER = r"(?:mera|meri|मेरी|मेरा|मेरे|എന്റെ|என்|నా|ನನ್ನ|আমার)"


def assertion(s):
    # Match a possessive statement, never a mention of someone else's object.
    if "?" in s or "？" in s:
        return None
    m = re.fullmatch(OWNER+r" (\S+) (?:का रंग |ka rang |का कलर |നിറം |நிறம் |రంగు |ಬಣ್ಣ |রং )?(\S+?)(?: hai| है| ആണ്|യാണ്|ആണ്)?", clean(s))
    if m:
        obj = OBJECT.get(m[1]) or POSSESSIVE.get(m[1])
        colour = COLOUR.get(m[2])
        if obj and colour:
            return obj, {"colour":colour}, set()


def question(s):
    q = clean(s)
    # One optional possessive suffix for inflected names.
    for field, pattern in (
        ("colour", r"(?:ka (?:rang|colou?r) kya hai|kis rang (?:ki|ka) hai|का रंग क्या है|किस रंग (?:की|का) है|നിറം എന്താണ്|എന്ത് നിറമാണ്|நிறம் என்ன|என்ன நிறம்|రంగు ఏమిటి|ఏ రంగు|ಬಣ್ಣ ಯಾವುದು|ಯಾವ ಬಣ್ಣ|রং কি|রং কী)"),
        ("name", r"(?:ka naam kya hai|का नाम क्या है|പേര് എന്താണ്|பெயர் என்ன|పేరు ఏమిటి|ಹೆಸರು ಏನು|নাম কী)"),
    ):
        m = re.fullmatch(OWNER+r" (\S+) "+pattern, q)
        if m:
            obj = OBJECT.get(m[1]) or POSSESSIVE.get(m[1])
            if obj:
                return f"what is the {field} of my {obj}"
    if re.fullmatch(r"(?:uska rang kya hai|उसका रंग क्या है|അതിന്റെ നിറം എന്താണ്|அதன் நிறம் என்ன|దాని రంగు ఏమిటి|ಅದರ ಬಣ್ಣ ಯಾವುದು|ওটার রং কী)", q):
        return "what colour is it"
    return s
