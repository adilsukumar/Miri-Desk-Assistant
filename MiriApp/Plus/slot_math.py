"""Check equal speaking slots using only the current provider's permitted user turns."""
import re

VALUES = {word: i for i,word in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split())}
VALUES.update(thirty=30,forty=40,fifty=50,sixty=60,ninety=90)


def numbers(text):
    text=re.sub(r"(?<=\w)-(?=\w)", " ",text.lower())
    text=re.sub(r"\b(?:"+"|".join(VALUES)+r")\b",lambda m:str(VALUES[m[0]]),text)
    return re.sub(r"\b([2-9]0) ([1-9])\b",lambda m:str(int(m[1])+int(m[2])),text)


def slots(text, history):
    current=numbers(text)
    prior=next((h['content'] for h in reversed(history) if h.get('role')=='user'),"")
    absent=re.search(r"\b(\d+) (?:people|members|students|speakers) (?:cannot|can't|can’t|won't|won’t|can no longer) (?:come|attend|make it)\b",current)
    if absent and (not re.search(r"\b(?:time|minutes|discussion)\b",current) or len(re.findall(r"\d+",current))!=1):
        return None
    source=numbers(prior) if absent else current
    if re.search(r"\b(?:except|break|breaks|extra|plus|reserve|reserved|instead|each group|per group)\b|\d[.,]\d",source):
        return None
    count=re.findall(r"\b(\d+) (?:people|members|speakers|students)\b",source)
    duration=re.findall(r"\b(?:each (?:person|member|student|speaker) (?:gets|has) )(\d+) minutes?\b|\b(\d+) minutes? (?:each|per person|per speaker)\b",source)
    total=re.findall(r"\b(\d+) minutes? (?:in total|total|altogether|in all)\b",source)
    if not len(count)==len(duration)==len(total)==1 or len(re.findall(r"\d+",source))!=3:
        return None
    n=int(count[0])-(int(absent[1]) if absent else 0)
    each=int(duration[0][0] or duration[0][1])
    budget=int(total[0])
    if n<0 or not each or not budget:
        return None
    return n,each,budget,budget-n*each


def guidance(text,history):
    result=slots(text,history)
    if not result:return ""
    n,each,budget,left=result
    return (f" Verified arithmetic for this turn: {n} speakers x {each} min = {n*each} min. "
            f"Budget {budget} min. Open with '{abs(left)} minutes "
            + ("left." if left>=0 else "short.") +
            "' State whether the speaking slots fit before discussing any optional logistics. "
            "Never subtract unstated tasks. Explain the calculation briefly.")


def matches(answer, result):
    if result is None:return True
    left=result[-1]
    intro=numbers(answer['spoken'])
    if left>=0 and re.match(r"^\s*no\b",intro):return False
    if left<0 and re.match(r"^\s*yes\b",intro):return False
    return bool(re.search(rf"\b{abs(left)}\s*(?:minutes?|mins?)\b",intro))


def calculate(text,history):
    """Return exact arithmetic only for a direct time-budget question."""
    if not re.search(r"\b(?:enough time|time (?:is )?left|how (?:many minutes|much time)|will (?:it|that|this) fit)\b",text,re.I):
        return None
    if re.search(r"\b(?:suggest|recommend|advice|draft|write|plan|what if|unless|also|propose)\b",text,re.I):
        return None
    result=slots(text,history)
    if result is None:return None
    n,each,total,left=result
    minutes=lambda value:f"{value} minute" + ("" if value==1 else "s")
    intro=(f"You have {minutes(left)} left." if left>0 else
           f"You're {minutes(-left)} short." if left<0 else "It fits exactly, with no time left over.")
    details=f"{n} × {minutes(each)} = {minutes(n*each)}. Your total is {minutes(total)}."
    return dict(spoken=intro,details=details,model="Local calculator",face="Calm",task="Timing",attempted=[])
