"""Small, stateless solvers. Reconstruct only contiguous, permitted user turns."""

import ast
import operator
import re
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction

import capacity_math
import decision_checks
import verification
from slot_math import numbers


def result(answer, work, kind="Calculation"):
    return {"answer": answer, "details": work, "kind": kind, "sources": [], "sessionReasoning": True}


def clean(text):
    return numbers(" ".join(text.casefold().replace("’", "'").split())).replace(" mins ", " minutes ")


def fmt(n):
    return format(n.normalize(), "f")


FORCE = re.compile(r"(?<![\d.,-])(\d{1,6}(?:\.\d{1,4})?)\s*(?:newtons?|n)\b")
VESSEL = re.compile(r"\b(tin|canoe|raft|boat|box|block|bottle|pontoon|hull|ship|barge|container|float)\b")
FREE = re.compile(r"\b(?:float(?:s|ing)?|afloat)\b")
PUSH = re.compile(r"\b(?:press|push|hold|pushing|pressing|held|force)\b")
RELEASE = re.compile(r"\b(?:let go|release(?:d)?|stop pushing|remove the (?:push|force))\b")
DISPLACED = re.compile(r"\b(?:buoyan\w*|displac\w*)\b")
LOAD = re.compile(r"\b(?:add|put|place|load|carry|carries|carrying|board|boards|contains|holding)\b")


@dataclass
class FloatState:
    subject: str
    weight: Decimal
    push: Decimal = Decimal(0)


def floating(lines):
    state = kind = None
    for s in lines:
        if state and kind == "release":
            state = None
        if re.search(
            r"\b(?:helium|air|oil|liquid|fluid|upwards?|tilt|angle|drag|current|net upward|increases?|decreases?|capacity|combined|separate|ignore|without|mercury|balloon|other|different|another|horizontal|pull\w*|leak\w*|sink\w*|flood\w*|rope|tether\w*|spring|friction|accelerat\w*|submerged|density|mass|kg|volume|liters?|speed|depth|pressure|area|code|poem|write|story|maximum|unless|hypothetical|instead|twice)\b|\d[,.]\d{3}\b",
            s,
        ):
            state = None
            continue
        if "bottom" in s and not re.search(r"(?:not touching|clear of|above|off) (?:the )?bottom", s):
            state = None
            continue
        force = [Decimal(m[1]) for m in FORCE.finditer(s)]
        if len(force) != len(re.findall(r"\d+(?:\.\d+)?", s)) or any(x <= 0 for x in force):
            state = None
            continue
        obj = VESSEL.search(s)
        if obj and FREE.search(s) and force and re.search(r"\b(?:weighs?|weighing)\b", s):
            state = None
            if (
                len(force) > 2
                or PUSH.search(s.replace("buoyant force", ""))
                or re.search(r"\b(?:less|more|remove|including|together|total|not|no longer)\b", s)
            ):
                continue
            if len(force) == 1 and LOAD.search(s):
                continue
            if len(VESSEL.findall(s)) > 1:
                continue
            if len(force) == 2 and (
                not LOAD.search(s)
                or not re.search(r"\b(?:still floats|remains? afloat|still floating|still afloat)\b", s)
            ):
                continue
            if not re.search(r"\b(?:weighs?|weighing)\s+(?:of\s+)?" + FORCE.pattern, s):
                continue
            state = FloatState(obj[1], sum(force))
            change = force[-1] if len(force) == 2 else None
            kind = "weight"
        elif (
            state
            and (not obj or obj[1] == state.subject)
            and len(force) == 1
            and PUSH.search(s)
            and re.search(r"\bdown(?:ward|wards)?\b", s)
            and re.search(r"\b(?:motionless|at rest|stationary|equilibrium|held still|hold it still)\b", s)
        ):
            if state.push or re.search(r"\b(?:also|another|extra|upward|net force)\b", s):
                state = None
                continue
            state.push = force[0]
            kind = "push"
        elif (
            state
            and not state.push
            and len(force) == 1
            and LOAD.search(s)
            and FREE.search(s)
            and not PUSH.search(s)
            and not re.search(r"\b(?:remove|not|no longer|instead)\b", s)
            and (not obj or obj[1] == state.subject)
        ):
            change = force[0]
            state.weight += change
            kind = "weight"
        elif (
            state
            and state.push
            and not force
            and (not obj or obj[1] == state.subject)
            and RELEASE.search(s)
            and re.search(r"\b(?:immediately|instant|instantly|before it (?:has )?move[sd]?)\b", s)
            and "net force" in s
        ):
            kind = "release"
        else:
            state = None
            continue
    if not state:
        return
    w, p = state.weight, state.push
    if kind == "release":
        return result(
            f"The net force is {fmt(p)} newtons upward.",
            f"At that instant the displaced volume is unchanged. Buoyancy still supplies {fmt(w + p)} N upward. "
            f"The push is gone, leaving {fmt(w)} N of weight. {fmt(w + p)} − {fmt(w)} = {fmt(p)} N upward.",
            "Force balance",
        )
    if re.search(r"\b(?:how much (?:more|less)|difference|change in)\b", s):
        return
    if not DISPLACED.search(s) and not re.search(r"\bwhat changes\b", s):
        return
    if kind == "push":
        return result(
            f"The displaced water weighs {fmt(w + p)} newtons.",
            f"At rest, the upward force balances both the loaded weight and your downward push. "
            f"{fmt(w)} + {fmt(p)} = {fmt(w + p)} N. The push changes the displacement, not the weight of the load.",
            "Force balance",
        )
    if change:
        return result(
            f"It now displaces water weighing {fmt(w)} newtons.",
            f"{fmt(w - change)} + {fmt(change)} = {fmt(w)} N. Once floating at rest, it sits lower and displaces an extra {fmt(change)} N of water.",
            "Force balance",
        )
    return result(
        f"The displaced water weighs {fmt(w)} newtons.",
        "For free flotation at rest, buoyancy balances the entire weight.",
        "Force balance",
    )


@dataclass
class Agenda:
    total: int
    count: int
    each: int
    intro: int
    pause: int = 0

    def answer(self, lead="", summary=False):
        used = self.count * self.each + self.intro + self.pause
        left = self.total - used
        balance = f"{abs(left)} minute{'s' if abs(left) != 1 else ''} " + ("left" if left >= 0 else "short")
        if summary:
            return result(
                f"With {self.intro} minutes of introduction, {self.count} teams at {self.each} minutes each and a {self.pause}-minute break, that’s {used} minutes used and {balance}.",
                "",
            )
        work = (
            f"{self.intro} + {self.count} × {self.each} + {self.pause} = {used} minutes out of {self.total}."
        )
        return result(lead + balance.capitalize() + ".", work)


def agenda(lines):
    a = None
    for s in lines:
        reply = None
        if re.search(
            r"\d[.,]\d|-\d|\b(?:unless|except|parallel|simultaneous|overlap|per team break|between|after each|before each|per team reset|before every|after every|every other|seconds?|hours?|write|draft)\b",
            s,
        ):
            a = None
            continue
        s = s.replace("1 sentence", "one sentence")
        values = re.findall(r"\d+", s)
        if any(len(x) > 5 for x in values):
            a = None
            continue
        total = re.search(
            r"\b(\d+) minutes? (?:for (?:a |the )?(?:workshop|event|session|contest|competition|showcase)|in total|total|altogether|including)\b",
            s,
        )
        teams = re.search(r"\b(\d+) teams?\b", s)
        each = re.search(
            r"(?:\beach (?:need|needs|get|gets|has|have|take|takes) |teams? (?:need|get|take|have) )(\d+) minutes?\b|\b(\d+) minutes? (?:each|per team)\b",
            s,
        )
        intro = re.search(r"\b(\d+) minutes? (?:intro(?:duction)?|opening|setup)\b", s)
        pause = re.search(r"\b(\d+) minutes? (?:reset|break|pause|interval)\b", s)
        if total and teams and each:
            a = None
            if len(values) != 3 + bool(intro) + bool(pause) or re.search(
                r"\b(?:extra|merged|instead|at least|at most|up to|excluding|not including)\b", s
            ):
                continue
            if ("break" in s or "reset" in s) and not pause:
                continue
            a = Agenda(
                int(total[1]),
                int(teams[1]),
                int(each[1] or each[2]),
                int(intro[1]) if intro else 0,
                int(pause[1]) if pause else 0,
            )
            if not min(a.total, a.count, a.each):
                a = None
                continue
            if re.search(r"\b(?:left|spare|remaining|fit|enough|overrun|short)\b", s):
                reply = a.answer()
            continue
        if not a:
            continue
        if re.search(
            r"\b(?:cancel|skip|different|new workshop|new session|other event|remove|double|halve|not|no longer|excluding)\b",
            s,
        ):
            a = None
            continue
        merge = re.search(r"\b(\d+) teams? (?:have )?(?:merged|merge|combined|combine) into (\d+)\b", s)
        extra = re.search(r"\b(\d+) (?:extra|additional|more) minutes?\b", s)
        adjust = re.search(
            r"\b(?:intro(?:duction)?|setup|opening) (?:to|is now|is|takes) (\d+) minutes?\b", s
        )
        if merge and len(values) == 2 and 0 < int(merge[2]) < int(merge[1]) <= a.count:
            delta = int(merge[1]) - int(merge[2])
            a.count -= delta
            reply = a.answer(f"That leaves {a.count} teams, freeing {delta * a.each} minutes. ")
        elif (
            (pause or extra)
            and len(values) == bool(pause) + bool(extra)
            and not (pause and a.pause)
            and not re.search(r"\b(?:not|skip|cancel|remove|only|instead)\b", s)
        ):
            if pause:
                a.pause = int(pause[1])
            if extra:
                if not re.search(r"\b(?:each|every|per team)\b", s):
                    a = None
                    continue
                a.each += int(extra[1])
            fits = a.intro + a.count * a.each + a.pause <= a.total
            reply = a.answer(("Yes. " if fits else "No. ") if extra and "can " in s else "")
        elif adjust and len(values) == 1:
            a.intro = int(adjust[1])
            reply = a.answer()
        elif (
            teams
            and len(values) == 1
            and re.search(r"\b(?:is that right|is that correct|is that true|is that accurate|really)\b", s)
        ):
            ok = int(teams[1]) == a.count
            reply = result(
                ("Yes" if ok else "No") + f", the changes you described leave {a.count} teams.",
                f"That gives {a.count} × {a.each} = {a.count * a.each} minutes of team time. A different count would need another change.",
            )
        elif not values and re.search(
            r"(?:run sheet|summari[sz]e (?:our|the) schedule|how much time is left)", s
        ):
            reply = a.answer(summary="summari" in s)
        else:
            a = None
    return reply


def resolve(text, history=(), *, voice=False):
    if not isinstance(text, str) or not 0 < len(text) <= 1200:
        return
    history = history if isinstance(history, (list, tuple)) else []
    lines = [h.get("content") for h in history[-24:] if isinstance(h, dict) and h.get("role") == "user"][
        -8:
    ] + [text]
    lines = [clean(s) if isinstance(s, str) and len(s) <= 1200 else "" for s in lines]
    if re.search(
        r"\b(?:translate|rewrite|proofread|paraphrase|fiction|riddle|quiz me|do not solve|don\'t solve)\b",
        lines[-1],
    ):
        return
    steps = decision_checks.calculate(text)
    if steps:
        return result(*steps)
    if len(lines) > 1 and not re.search(r"[-−]", text):
        split = decision_checks.split_followup(lines[-2], lines[-1])
        if split:
            return result(*split)
    if not history and decision_checks.missing_split(text):
        return result("How many equal shares do you need?", "I need the number of shares to divide the total.", "Clarification")
    if "win rate" in lines[-1]:
        import rate_check

        rates = rate_check.compare(lines)
        if not rates and voice:
            rates = rate_check.spoken_comparison(lines)
        if rates:
            return result(*rates, kind="Win rate comparison")
    city = verification.capital(text)
    if city:
        answer, work, link = city
        return dict(result(answer, work, "World Bank reference"), source=link)
    entry = verification.astronomy(text)
    if entry:
        answer, work, path = entry
        return dict(result(answer, work, "NASA reference"), source=verification.NASA + path)
    if verification.live_question(text):
        return result(
            "I can't confirm that without a live source.",
            "If you paste the latest reading or report here, I can help interpret it.",
            "Unverified",
        )
    capacity = capacity_math.plan(lines)
    if capacity:
        return result(*capacity, kind="Capacity")
    return (
        equality(text)
        or travel(lines)
        or floating(lines)
        or agenda(lines)
        or study(lines)
        or flotation_question(lines)
    )


def flotation_question(lines):
    s = lines[-1]
    if not VESSEL.search(s) or re.search(
        r"\d|\b(?:code|poem|write|rope|push|pull|tether|spring|bottom|submerged|translate|not|except)\b", s
    ):
        return
    if FREE.search(s) and DISPLACED.search(s) and "water" in s and "weigh" in s:
        if "at rest" in s and ("more or less" in s or "heavier or lighter" in s):
            return result(
                "They weigh exactly the same if only gravity and buoyancy act.",
                "Gravity pulls down with the object's weight. The water pushes up with the weight of the water displaced. If either force were larger, the object would accelerate.",
                "Force balance",
            )
        if re.search(r"\b(?:how many newtons|numerical weight|exactly how much)\b", s) and not any(
            FORCE.search(previous) for previous in lines[:-1]
        ):
            return result(
                "How much does it weigh, including anything on board?",
                "At rest with no other support, the displaced water weighs just as much as the loaded object.",
                "Clarification",
            )
    if (
        re.search(r"\bleak\w*\b", s)
        and "sink" in s
        and "immediately" in s
        and any(FREE.search(line) and VESSEL.search(s)[1] in line for line in lines[-5:])
    ):
        return result(
            "A leak alone doesn't mean it sinks immediately.",
            "As water enters, the object can settle lower and displace more water. It can stay afloat while that displaced water can support the whole load, including water taken on. The shape, trapped air and rate of flooding matter. Without those details we can't predict a sinking time.",
            "Force balance",
        )


# Parse only short, standalone equations. Avoid matching a fragment of a
# longer equation or treating a rounded approximation as a contradiction.
EQUATION = re.compile(r"([0-9 ().+*/÷×−-]{3,90})\s*=\s*(-?[0-9]{1,16}(?:\.[0-9]{1,12})?)")
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}


def equation(line):
    match = EQUATION.fullmatch(line.strip().rstrip(".").strip())
    if not match:
        return
    raw, rhs = match.groups()
    source = raw.strip().translate(str.maketrans("÷×−", "/*-"))
    if "**" in source or "//" in source or not re.search(r"\d\s*[+*/-]", source):
        return

    def value(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return Fraction(ast.get_source_segment(source, node))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -value(node.operand)
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            return OPS[type(node.op)](value(node.left), value(node.right))
        raise ValueError

    try:
        actual = value(ast.parse(source, mode="eval").body)
        return raw.strip(), actual, Fraction(rhs)
    except (ValueError, SyntaxError, ZeroDivisionError):
        return


def equality(text):
    question = re.fullmatch(
        r"(?:miri,?\s+)?(?:is |check |verify )?([^?=]+=[^?=]+?)(?: (?:right|correct|true))?[?.]?",
        text.strip(),
        re.IGNORECASE,
    )
    if not question:
        return
    parsed = equation(question[1])
    if not parsed:
        return
    expr, actual, given = parsed
    if len(str(actual)) > 36:
        return
    return result(
        ("Yes" if actual == given else "No") + f", the exact result is {actual}.", f"{expr} = {actual}"
    )


def quantitative(text):
    return bool(
        re.search(
            r"\d\s*[+*/×÷−=]|\b(?:arithmetic|calculate|multiply|divide|subtract|equation|recalculate)\b",
            text,
            re.IGNORECASE,
        )
        or (
            len(re.findall(r"\d+(?:\.\d+)?", text)) >= 2
            and re.search(
                r"\b(?:total|cost|price|minutes?|each|left|altogether|per|sum|how many|how much|minimum|maximum|fewest|at least|at most|overlap)\b",
                text,
                re.IGNORECASE,
            )
        )
    )


def invalid_math(response):
    if decision_checks.inconsistent(response) or decision_checks.retracted_work(response):
        return True
    body = response["spoken"] + "\n" + response.get("details", "")
    if re.search(
        r"\b(?:wrong|incorrect|mistake|false|rounded|approx\w*|about|estimate|roughly)\b", body, re.IGNORECASE
    ):
        return False
    for line in body.splitlines():
        parsed = equation(line.strip().strip("*"))
        if parsed:
            _, actual, given = parsed
            if actual != given and actual.denominator == 1:
                return True
    return False


def clock(minutes):
    h, m = divmod(minutes, 60)
    return f"{h % 12 or 12}:{m:02d} {'pm' if h % 24 >= 12 else 'am'}" + (" next day" if h >= 24 else "")


@dataclass
class StudyPlan:
    start: int
    finish: int
    count: int
    length: int
    pause: int
    completed: bool = False

    def layout(self):
        cursor = self.start
        work = self.count * self.length
        breaks = (self.count - 1) * self.pause
        spare = self.finish - self.start - work - breaks
        if spare < 0:
            return result(
                f"There's no room for review. You're {-spare} minute{'s' if spare != -1 else ''} short.",
                f"From {clock(cursor)} to {clock(self.finish)} you have {self.finish - cursor} minutes. "
                f"Keeping {work} minutes of study and {breaks} minutes of breaks would take {work + breaks} minutes.",
            )
        slots = []
        for i in range(self.count):
            if i:
                slots.append(f"{clock(cursor)} – {clock(cursor + self.pause)} · Break")
                cursor += self.pause
            slots.append(f"{clock(cursor)} – {clock(cursor + self.length)} · Study {i + 1}")
            cursor += self.length
        if spare:
            slots.append(f"{clock(cursor)} – {clock(self.finish)} · Review")
        return result(
            f"From {clock(self.start)} to {clock(self.finish)}, you have {spare} minute{'s' if spare != 1 else ''} for review.",
            "\n".join(slots),
        )


def study(lines):
    plan = reply = None
    for s in lines:
        reply = None
        start = re.search(r"\b(\d{1,3}) minutes? start(?:ing)? at (\d{1,2}):(\d\d) ?([ap]m)\b", s)
        blocks = re.search(r"\b(\d+) (\d+) minutes? (?:study |focus |work )?blocks?\b", s)
        pause = re.search(r"\b(\d+) minutes? breaks? between\b", s)
        values = re.findall(r"\d+", s)
        if re.search(
            r"\b(?:except|skip|shorter|longer|cancel|instead|not|didn't|did not|only|unless|change|subtract|tomorrow|yesterday)\b|\d[.,]\d|-\d",
            s,
        ):
            plan = None
        elif start and blocks and pause and len(values) == 6 and "review" in s:
            plan = None
            total, h, m = map(int, start.groups()[:3])
            n, length = map(int, blocks.groups())
            if not (
                1 <= h <= 12
                and m < 60
                and total > 0
                and 2 <= n <= 8
                and 1 <= length <= 240
                and 0 < int(pause[1]) <= 120
            ):
                continue
            first = (h % 12 + 12 * (start[4] == "pm")) * 60 + m
            plan = StudyPlan(first, first + total, n, length, int(pause[1]))
            if re.search(r"\b(?:times|plan|schedule|review time|how much|how long|timeline)\b", s):
                reply = plan.layout()
        elif plan:
            delay = re.search(
                r"\bstart (?:has |is |was )?(?:slipped|delayed|pushed back) by (\d+) minutes?\b", s
            )
            if (
                delay
                and len(values) == 1
                and len(delay[1]) <= 3
                and re.search(r"(?:end|finish|deadline) (?:is |stays |remains )?fixed", s)
                and "review" in s
                and not plan.completed
            ):
                plan.start += int(delay[1])
                if plan.start >= plan.finish:
                    reply = result(
                        "There's no time left before the fixed finish.",
                        f"The original finish was {clock(plan.finish)}.",
                    )
                    plan = None
                else:
                    reply = plan.layout()
            elif (
                not values
                and re.search(r"\bi (?:actually )?(?:finished|completed) (both|all)(?: the)? blocks\b", s)
                and (plan.count == 2 or "both" not in s)
            ):
                plan.completed = True
            elif (
                not values
                and "first block" in s
                and "break" in s
                and "minutes" not in s
                and not plan.completed
            ):
                continue
            elif not values and all(word in s for word in ("start", "finish", "studied")):
                work = plan.count * plan.length
                answer = f"Start was set for {clock(plan.start)} and finish for {clock(plan.finish)}."
                if plan.completed:
                    answer += f" You reported finishing all {plan.count} blocks, so that's {work} minutes of study at the planned lengths."
                else:
                    answer += f" You planned {work} minutes of study. I don't know how much you finished."
                reply = result(
                    answer, f"{plan.count} × {plan.length} = {work} minutes, excluding breaks and review."
                )
            else:
                plan = None
    return reply


def travel(lines):
    """Two constant speeds. Keep the split explicit when weighting changes."""
    pair = mode = None
    unit = r"(?:km\s*/\s*h(?:r)?|kph|kilomet(?:er|re)s (?:an|per) hour)"
    for s in lines:
        s = re.sub(r"\b(?:two|2) speeds\b", "speeds", s)
        s = re.sub(r"\b(?:seventy|eighty)\b", lambda m: "70" if m[0] == "seventy" else "80", s)
        if re.search(
            r"[-−]\d|[.,]\d|\b(?:stops?|breaks?|pause|rest|wind|velocity|accelerat\w*|mph|miles?|not|unequal|except|third|traffic|rounding|minutes?|seconds?(?! speed))\b",
            s,
        ):
            pair = None
            continue
        distances = re.search(r"\b(?:equal|same|identical) distances?\b", s)
        times = re.search(r"\b(?:equal|same|identical) times?\b", s)
        vals = re.findall(r"\d+", s)
        match = re.search(r"\b(\d{1,4})\s*(?:" + unit + r")?\s*(?:and|&)\s*(\d{1,4})\s*" + unit + r"\b", s)
        if match and len(vals) == 2 and "average speed" in s:
            pair = list(map(int, match.groups()))
            mode = None
        elif pair and len(vals) == 1 and re.search(unit, s) and len(vals[0]) <= 4:
            edit = re.search(r"\b(first|second) speed (?:was|is|should be)\b", s)
            if not edit or "average" not in s:
                pair = None
                continue
            pair[int(edit[1] == "second")] = int(vals[0])
        elif not (
            pair
            and not vals
            and (times or distances)
            and re.search(r"\b(?:instead|speeds?|same|what if|average)\b", s)
        ):
            pair = None
            continue
        if not all(pair):
            pair = None
            continue
        if times or distances:
            mode = "both" if times and distances else "time" if times else "distance"
        if "both averages" in s:
            mode = "both"
    if not pair:
        return
    a, b = pair
    if not mode:
        return result(
            "Were the distances equal, or did you spend equal time at each speed?",
            "The total distance divided by total time depends on that split.",
            "Clarification",
        )

    def display(x):
        if x.denominator == 1:
            return str(x)
        return "about " + f"{float(x):.2f}".rstrip("0").rstrip(".")

    time = display(Fraction(a + b, 2))
    distance = display(Fraction(2 * a * b, a + b))
    first = f"With equal distances, the average speed is {distance} kilometers per hour."
    second = f"With equal time, the average speed is {time} kilometers per hour."
    dwork = f"For equal distances the slower leg takes more time. Divide total distance by total time, giving 2 × {a} × {b} ÷ ({a} + {b})."
    twork = f"For equal time each speed contributes equally, so use ({a} + {b}) ÷ 2."
    if mode == "both":
        return result(first + " " + second, dwork + " " + twork)
    return result(first, dwork) if mode == "distance" else result(second, twork)
