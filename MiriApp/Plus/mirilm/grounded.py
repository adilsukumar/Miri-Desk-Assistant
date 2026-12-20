"""Deterministic local tools. Never load secrets, keep state or call a provider."""
from decimal import Decimal, ROUND_HALF_UP
import re

NUMBERS = dict(zip("one two three four five six seven eight nine ten eleven twelve".split(),range(1,13)))
CENT = Decimal("0.01")
MONEY = r"(\d{1,9}(?:\.\d{1,2})?)"
RATE = r"(\d{1,3}(?:\.\d{1,2})?)\s*(?:percent|%)"
TIME = re.compile(
    r"(?:i|we) have (\d{1,5}) minutes?(?: for [a-z ]{1,42})?[.,] (?:setup|prep|preparation) takes (\d{1,5}) minutes?[.,] "
    r"(?:split|divide) the (?:rest|remaining time) into (\d{1,3}) equal (?:blocks|parts|sessions)"
    r"(?:[.?] (?:how long is each(?: one)?|how many minutes (?:each|per block)))?(?:[.?] (?:1 sentence|answer in english))?")
BUDGET = re.compile(
    rf"i have ₹?{MONEY}(?: rupees)?[.,] i (?:spend|spent) ₹?{MONEY} on ([a-z]+) and "
    r"(?:divide|split) the rest (?:equally )?(?:across|over|for) (\d{1,3}) days"
    r"(?:[.?] (?:what(?:'s| is) my daily budget|how much per day))?")
PRICE = re.compile(
    rf"(?:(?:a|the) (?:store|shop) takes |apply )?{RATE} off ₹?{MONEY},? (?:then |and )?(?:add|adds|apply) {RATE} tax"
    r"(?: on the (?:reduced|discounted) price)?(?:[.?] (?:give the final amount and a short calculation|what is the final price))?")


def clean(text):
    s = ' '.join(text.lower().replace('’', "'").split()).rstrip('.?!।')
    return re.sub(r'\b[a-z]+\b', lambda m: str(NUMBERS.get(m[0],m[0])), s)


def money(n):
    return str(n.quantize(CENT, rounding=ROUND_HALF_UP))


def calculation(answer, work, source=None):
    return dict(answer=answer, details=work, sources=[source] if source else [])


def split_time(m, change=0, source=None):
    total, setup, count = map(int, m.groups())
    total += change
    if count < 1 or total <= setup:
        return calculation("That leaves no usable split. Could you check the times and block count?", "", source)
    minutes, remainder = divmod((total-setup)*60, count*60)
    seconds, fraction = divmod(remainder, count)
    if fraction:
        return None
    duration = f"{minutes} minute" + ("" if minutes==1 else "s")
    if seconds:
        duration += f" {seconds} seconds"
    return calculation(f"Each block is {duration}.", f"({total} − {setup}) ÷ {count} = {duration}", source)


def split_budget(m, change=0, source=None):
    total, expense, _, days = m.groups()
    left = Decimal(total) - (Decimal(expense) + change)
    if int(days)<1 or left < 0:
        return None
    daily = (left / int(days)).quantize(CENT, rounding=ROUND_HALF_UP)
    approx = "about " if daily*int(days)!=left else ""
    return calculation(f"You have {approx}{daily} rupees per day.",
                       f"({total} − {Decimal(expense)+change}) ÷ {days} {'≈' if approx else '='} {daily}", source)


def discount(m, source=None):
    off, price, rate = map(Decimal, m.groups())
    if off > 100 or rate > 100:
        return None
    reduced = price * (100-off) / 100
    total = reduced * (100+rate) / 100
    if source:
        other = reduced + price*rate/100
        delta = Decimal(money(other)) - Decimal(money(total))
        return calculation(f"You'd pay {delta} more.",
                           f"{money(other)} − {money(total)} = {delta}. The discount still applies.", source)
    return calculation(f"The final amount is {money(total)}.",
                       f"{price} × {(100-off)/100} × {(100+rate)/100} = {money(total)}")


def normalize_time(s):
    m = re.fullmatch(r"(?:split|divide) (\d{1,5}) minutes into (\d{1,3})(?: equal)?(?: sessions| blocks| parts)? after (\d{1,5}) minutes of (?:setup|prep|preparation)",s)
    if m:
        return f"i have {m[1]} minutes. setup takes {m[3]} minutes. split the rest into {m[2]} equal blocks"
    return s


def calculate(text, previous=""):
    q, prev = normalize_time(clean(text)), normalize_time(clean(previous))
    for pattern, solve in [(TIME,split_time), (BUDGET,split_budget), (PRICE,discount)]:
        match = pattern.fullmatch(q)
        if match:
            return solve(match)
    timing = TIME.fullmatch(prev)
    if timing:
        m = re.fullmatch(r"(?:ab |now |i have )?(\d{1,5}) (?:minute[s]? (?:aur )?(kam|less|fewer|more)(?: hain)?|(fewer|more|less) minutes?)"
                         r"(?:[.,] same setup(?:, same number of blocks)?)?(?:[.?] how many minutes per block(?: now)?)?(?:[.?] answer in english)?", q)
        if m:
            delta = int(m[1]) * (1 if "more" in m.groups() else -1)
            return split_time(timing,delta,previous)
    budget = BUDGET.fullmatch(prev)
    if budget:
        m = re.fullmatch(rf"(?:now )?i (?:spent|spend) ₹?{MONEY} (?:rupees )?more on {budget[3]}(?:[.?] (?:what's left per day|same \d+ days))?",q)
        if budget[3]=="travel" and not m:
            m = re.fullmatch(rf"(?:अब )?यात्रा पर {MONEY} रुपये और खर्च हुए(?:। same \d+ days[.] what's the new daily amount in english)?",q)
        count = re.search(r"same (\d+) days",q)
        if m and (not count or int(count[1])==int(budget[4])):
            return split_budget(budget,Decimal(m[1]),previous)
    price = PRICE.fullmatch(prev)
    if price and re.fullmatch(r"if (?:the )?(?:same )?tax is (?:instead )?(?:charged |calculated )?on the original price,? how much more (?:would|do) i pay",q):
        return discount(price,previous)


def resolve(text, previous="", records=()):
    """Only use the explicitly supplied user evidence. No model output is evidence."""
    if not isinstance(text,str) or not 0 < len(text) <= 2000:
        return {}
    if not isinstance(previous,str) or len(previous)>2000:
        previous=""
    if not isinstance(records,(list,tuple)) or len(records)>100:
        raise ValueError("Invalid evidence list")
    evidence = [r for r in records if isinstance(r,str) and 0 < len(r)<=2000]
    from .recall_tools import recall
    from .empathy import respond
    for kind, tool in (("Calculation",lambda:calculate(text,previous)),
                       ("Memory",lambda:recall(text,previous,evidence)),
                       ("Listening",lambda:respond(text,previous))):
        result = tool()
        if result:
            if any(s not in evidence and s not in (previous,text) for s in result["sources"]):
                raise ValueError("Unverified source")
            return dict(result,kind=kind)
    return {}
