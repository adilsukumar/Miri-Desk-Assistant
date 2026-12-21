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


# Ratios are measured in seconds, millimetres, milligrams or millilitres.
UNITS = {
    "time": {"second":1, "minute":60, "hour":3600, "day":86400, "week":604800},
    "distance": {"millimeter":1, "centimeter":10, "meter":1000, "kilometer":1000000},
    "mass": {"milligram":1, "gram":1000, "kilogram":1000000},
    "capacity": {"milliliter":1, "liter":1000},
}


ALIASES = {"km":"kilometers", "m":"meters", "mm":"millimeters", "cm":"centimeters",
           "kg":"kilograms", "g":"grams", "mg":"milligrams", "ml":"milliliters",
           "hr":"hours", "hrs":"hours", "min":"minutes", "mins":"minutes",
           "sec":"seconds", "secs":"seconds"}


def expand_units(q):
    q=q.replace("km/h","kilometers per hour").replace("m/s","meters per second")
    q=re.sub(r"(?<=\d)(?=[a-z])"," ",q)
    return re.sub(r"\b[a-z]+\b",lambda m:ALIASES.get(m[0],m[0]),q)


def convert(q):
    q=q.replace("metre","meter").replace("litre","liter")
    m=re.fullmatch(r"how many ([a-z]+?)(?:s)? (?:are |are there )?in (a|an|\d{1,9}(?:\.\d{1,5})?) ([a-z]+?)s?",q)
    if m:
        dest,amount,unit=m.groups()
    else:
        m=re.fullmatch(r"(?:convert )?(\d{1,9}(?:\.\d{1,5})?) ([a-z]+?)s? (?:in|to|into) ([a-z]+?)s?",q)
        if not m:
            return None
        amount,unit,dest=m.groups()
    for group in UNITS.values():
        if unit in group and dest in group:
            n=Decimal(1 if amount in ("a","an") else amount)
            value=n*group[unit]/group[dest]
            shown=value.quantize(Decimal("0.000001"),rounding=ROUND_HALF_UP)
            if value and not shown:
                return None
            approx="About " if shown!=value else ""
            result=format(shown.normalize(),"f")
            label=dest if shown==1 else dest+"s"
            return calculation(f"{approx}{result} {label}.",
                               f"{n} × {group[unit]} ÷ {group[dest]} {'≈' if approx else '='} {result}")


def compare_mass(q):
    part=r"(a|an|\d{1,9}(?:\.\d{1,5})?) (kilogram|gram|milligram)s?(?: of [a-z]{1,30})?"
    m=re.fullmatch(r"(?:which|what) (?:is heavier|weighs more)[,.]? "+part+r",? or "+part,q)
    if not m:
        return None
    def grams(n,unit):
        return Decimal(1 if n in ("a","an") else n)*UNITS["mass"][unit]/1000
    left,right=grams(m[1],m[2]),grams(m[3],m[4])
    if left==right:
        answer="They have the same mass."
    else:
        answer="The first is heavier." if left>right else "The second is heavier."
    return calculation(answer,f"First mass {left} g. Second mass {right} g.")


def average_speed(q):
    q=q.replace("metre","meter").replace("km/h","kilometers per hour")
    m=re.fullmatch(
        r"(?:if )?(?:(?:a|the) (?:train|bus|cyclist|car|runner) (?:travels|covers)|i (?:travel|walk|run|drive)) "
        r"(\d{1,8}(?:\.\d{1,4})?) (kilometer|meter)s? in (\d{1,7}(?:\.\d{1,3})?) (hour|minute|second)s?"
        r"[,.?]? what(?:'s| is) (?:its|my|the) (?:average )?speed in (kilometer|meter)s per (hour|second)",q)
    if not m:
        return None
    distance,unit,duration,period,target,interval=m.groups()
    if not Decimal(duration):
        return None
    length=Decimal(distance)*UNITS["distance"][unit]/UNITS["distance"][target]
    seconds=Decimal(duration)*UNITS["time"][period]
    scale=UNITS["time"][interval]
    value=length*scale/seconds
    rounded=value.quantize(Decimal("0.001"),rounding=ROUND_HALF_UP)
    if value and not rounded:
        return None
    result=format(rounded.normalize(),"f")
    phrase="About " if rounded!=value else ""
    return calculation(f"{phrase}{result} {target}{'' if rounded==1 else 's'} per {interval}.",
                       f"{length} × {scale} ÷ {seconds} {'≈' if phrase else '='} {result}")


_RATE = r"(\d{1,6}(?:\.\d{1,3})?)"
_KPH = r"(?:kmph|km/h|kph|(?:km|kilomet(?:er|re)s) per hour)"
_HALVES = re.compile(
    rf"(?:(?:a|the) (?:train|bus|car|cyclist|runner) (?:covers|travels|goes)|i (?:travel|drive|run|cycle)) "
    rf"(?:the )?first half of (?:a |the |my )?(route|trip|journey|distance|time) at {_RATE} ?{_KPH},? "
    rf"(?:and )?(?:the )?(?:second|other|remaining) half at {_RATE}(?: ?{_KPH})?"
    r"[,.?]? (?:what(?:'s| is) (?:the |my |its )?average speed|find the average speed)(?: and why)?")
_EQUAL = re.compile(
    rf"(?:what(?:'s| is) (?:the |my )?average speed (?:for|if i spend) )?"
    rf"equal (time|distance)s? at {_RATE} ?{_KPH} and {_RATE}(?: ?{_KPH})?(?: and why)?")
_SWITCH = re.compile(
    r"what if (?:it spends|i spend|it covers|i cover|we spend|we cover) equal (time|distance)s? at each speed"
    r"(?: instead| in stead| and stead| and stat)?(?:[?.] explain why(?: the answer changes)?)?")


def split_speed(q, prev, previous):
    """Two constant-speed segments only. Never infer a missing unit or a stop."""
    switch = _SWITCH.fullmatch(q)
    source = previous if switch else None
    prompt = prev if switch else q
    match = _HALVES.fullmatch(prompt) or _EQUAL.fullmatch(prompt)
    if not match:
        return None
    a, b = map(Decimal, match.groups()[1:])
    if not a or not b:
        return None
    if (switch or match)[1] == "time":
        speed = (a+b)/2
        work = f"Each speed lasts just as long. ({a} + {b}) ÷ 2"
    else:
        speed = 2*a*b/(a+b)
        work = f"Equal distances give the slower speed more time. 2 × {a} × {b} ÷ ({a} + {b})"
    rounded = speed.quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)
    value = format(rounded.normalize(), "f")
    about = "About " if speed != rounded else ""
    return calculation(f"{about}{value} kilometers per hour.",
                       f"{work} {'≈' if about else '='} {value} km/h.", source)


def calculate(text, previous=""):
    q, prev = normalize_time(clean(text)), normalize_time(clean(previous))
    expanded=expand_units(q)
    converted=split_speed(q,prev,previous) or convert(expanded) or average_speed(expanded) or compare_mass(expanded)
    if converted:
        return converted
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
