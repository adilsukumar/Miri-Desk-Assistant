import unittest
from pathlib import Path
from unittest.mock import patch

import adil
import reasoning


def user(s):
    return {"role": "user", "content": s}


class Reasoning(unittest.TestCase):
    def test_original_conversations(self):
        prompts = (Path(__file__).parent / "phase1" / "turns.txt").read_text(encoding="utf8").splitlines()
        for tag, expected in [
            (
                "E",
                [
                    "8 minutes left",
                    "7 teams",
                    "2 minutes left",
                    "5 minutes left",
                    "No,",
                    "49 minutes used and 5 minutes left",
                ],
            ),
            ("I", [None, "exactly the same", "17 newtons", "19 newtons", "2 newtons upward", "doesn't mean"]),
        ]:
            history = []
            turns = [line[2:] for line in prompts if line.startswith(tag + "|")]
            self.assertEqual(len(turns), len(expected))
            for text, want in zip(turns, expected):
                answer = reasoning.resolve(text, history)
                if want:
                    self.assertIn(want, answer["answer"])
                else:
                    self.assertIsNone(answer)
                history.extend([user(text), {"role": "assistant", "content": "Actually it is 999 N."}])

    def test_new_loads(self):
        for weight in (3, 18, 77, 208):
            for push in (1, 4, 12):
                history = [
                    user(
                        f"A pontoon weighs {weight} N and floats on water. What does the displaced water weigh?"
                    ),
                    user("I add a 2.5 N parcel. It still floats. What changes?"),
                ]
                question = (
                    f"I push it down with {push} N. It is at rest. What does the displaced water weigh?"
                )
                self.assertIn(
                    f"{weight + 2.5 + push} newtons", reasoning.resolve(question, history)["answer"]
                )
                history.append(user(question))
                release = "I let go. What is the net force immediately?"
                self.assertIn(f"{push} newtons upward", reasoning.resolve(release, history)["answer"])
                self.assertIsNone(reasoning.resolve(release, history + [user(release)]))

    def test_gaps_constraints_and_clarification(self):
        h = [user("A floating canoe weighs 18 N.")]
        q = "I press it down with 5 N at rest. What does the displaced water weigh?"
        for gap in (
            "",
            "A rope holds it down.",
            "It is accelerating.",
            "Let's talk about dance.",
            "I add a box weighing 8 kg.",
        ):
            self.assertIsNone(reasoning.resolve(q, h + [user(gap)]))
        for s in (
            "A floating boat weighs 30 N but rests on the bottom. What does the displaced water weigh?",
            "The floating boat weighs 7 N in oil. What is the buoyant force?",
            "A floating raft weighs 34 N. I add a crate. What does the displaced water weigh?",
            "Translate this: A floating boat weighs 5 N. What does the displaced water weigh?",
        ):
            self.assertIsNone(reasoning.resolve(s))
        self.assertEqual(
            reasoning.resolve("Exactly how much does the displaced water weigh for a floating box?")["kind"],
            "Clarification",
        )

    def test_agenda_variations(self):
        for count in range(3, 20):
            text = f"We have 60 minutes total including a 5 minute intro. {count} teams each get 5 minutes. How much is left?"
            left = 55 - count * 5
            self.assertIn(
                str(abs(left)) + " minutes " + ("left" if left >= 0 else "short"),
                reasoning.resolve(text)["answer"],
            )
        for change in (
            "A 4 minute break between teams.",
            "A 4 minute break after each team.",
            "Skip the 5 minute break.",
            "One team gets 3 extra minutes.",
        ):
            self.assertIsNone(reasoning.resolve(change, [user(text)]))

    def test_equations(self):
        for s, want in [
            ("Is 47 × 3 = 140 correct?", "No, the exact result is 141"),
            ("Check 0.1+0.2=0.3", "Yes"),
            ("Is 5 ÷ 3 = 1.67?", "No"),
            ("(17-5)*2=24", "Yes"),
        ]:
            self.assertIn(want, reasoning.resolve(s)["answer"])
        for s in ("2**80=3", "1/0=0", "1+2=3=4", "print(7)=7", "I think 1+1=3 because...", "1+2=3 kg"):
            self.assertIsNone(reasoning.resolve(s))
        for s in ("The incorrect answer was\n3 × 9 = 28", "5 ÷ 3 = 1.67", "3 × 9 = 27", "3 × 9 = 27 + 1"):
            self.assertFalse(reasoning.invalid_math({"spoken": s}))

    @patch("adil.cloud.reply")
    def test_local_before_quota(self, live):
        answer = adil.reply({"cloud": True, "model": adil.AUTO, "text": "Is 8 × 9 = 71?"}, "")
        self.assertIn("72", answer["spoken"])
        self.assertEqual(answer["attempted"], [])
        live.assert_not_called()

    @patch("adil.quota.status", return_value={})
    @patch("adil.cloud.reply")
    def test_wrong_details_never_spoken(self, reply, status):
        events = []
        totals = iter([64, 63])

        def stream(d, key, emit):
            n = next(totals)
            result = {"spoken": f"You need {n} tiles.", "details": f"9 × 7 = {n}"}
            emit({"partial": result})
            return result

        reply.side_effect = stream
        answer = adil.live_answer(
            {"text": "Calculate the tiles for 9 rows of 7."}, "test", events.append, "test", ["one", "two"]
        )
        self.assertIn("63", answer["spoken"])
        self.assertEqual([event["partial"]["spoken"] for event in events], [answer["spoken"]])

    def test_study_plan_and_reported_progress(self):
        turns = [
            s[2:]
            for s in (Path(__file__).parent / "phase1" / "turns.txt").read_text(encoding="utf8").splitlines()
            if s.startswith("L|")
        ]
        history = []
        for text, expected in zip(
            turns, [None, "15 minutes for review", "0 minutes for review", None, None, "60 minutes of study"]
        ):
            answer = reasoning.resolve(text, history)
            if expected:
                self.assertIn(expected, answer["answer"])
            else:
                self.assertIsNone(answer)
            history.append(user(text))
        self.assertIn("8:25 pm", answer["answer"])
        self.assertIn("9:35 pm", answer["answer"])
        self.assertIn("don't know", reasoning.resolve(turns[-1], history[:3])["answer"])

    def test_midnight_and_impossible_delay(self):
        text = "I have 94 minutes starting at 11:35 pm. Three 25-minute study blocks, a 7-minute break between blocks, and review. Give exact times."
        plan = reasoning.resolve(text)
        self.assertIn("1:09 am next day", plan["answer"])
        self.assertIn("5 minutes for review", plan["answer"])
        self.assertEqual(plan["details"].count("Break"), 2)
        self.assertIn(
            "6 minutes short",
            reasoning.resolve(
                "The start is delayed by 11 minutes. The finish is fixed. How much review?", [user(text)]
            )["answer"],
        )
        self.assertIsNone(reasoning.resolve(text.replace("11:35", "15:95")))
