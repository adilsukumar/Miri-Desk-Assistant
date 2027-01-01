"""Independent checks for multi-step reasoning, ambiguity and provider agreement."""

import random
import unittest
from fractions import Fraction
from unittest.mock import patch

import adil
import decision_checks as checks
import reasoning
import verification


class Arithmetic(unittest.TestCase):
    def test_random_compounding(self):
        rng = random.Random(514)
        for _ in range(150):
            start, p, q, extra, divisor = [rng.randint(1, 90) for _ in range(5)]
            expected = Fraction(start * (100 + p) * (100 - q) + extra * 10000, 10000 * divisor)
            question = f"Begin with {start}, increase by {p}%, then decrease by {q} percent, add {extra} and divide by {divisor}. Show the steps."
            answer = reasoning.resolve(question)
            self.assertEqual(answer["answer"], f"The result is {expected}.")
            self.assertEqual(len(answer["details"].splitlines()), 4)

    def test_exact_and_invalid(self):
        self.assertIn("1/3", checks.calculate("Take 0.1, multiply by 10, divide by 3")[0])
        self.assertIn("undefined", checks.calculate("Start with 5 and divide by 0")[0])
        for text in (
            "Take 10, add 5 then guess",
            "Take 10, divide by 0, then explain the history of zero",
            "Take 10, add 10% of salary",
            "Take 5, divide by 0.5%",
            "Take 10, add 5" * 40,
            "Take 5, add 3. Now write a poem.",
        ):
            self.assertIsNone(checks.calculate(text))

    @patch("adil.cloud.reply", side_effect=AssertionError)
    def test_clarify_without_cloud(self, ask):
        d = {"model": adil.AUTO, "cloud": True, "text": "Split 500 rupees equally."}
        self.assertEqual(adil.reply(d, "")["task"], "Clarification")
        self.assertIsNone(
            reasoning.resolve(d["text"], [{"role": "user", "content": "There are four of us."}])
        )
        follow = reasoning.resolve("Four people.", [{"role": "user", "content": d["text"]}])
        self.assertEqual(follow["answer"], "Each share is 125 rupees.")
        self.assertFalse(checks.missing_split("Split 500 rupees equally among 5 people."))


class Checks(unittest.TestCase):
    def test_labels(self):
        self.assertTrue(checks.inconsistent({"spoken": "Total: ₹15", "details": "The total is 16 rupees."}))
        self.assertFalse(checks.inconsistent({"spoken": "Total: 15 minutes", "details": "Total: 16 hours"}))
        self.assertFalse(checks.disagreement({"spoken": "Total: 3.50"}, {"spoken": "Total: 3.5"}))

    def test_polarity(self):
        self.assertTrue(
            checks.contradictory_verdict(
                "Are both statements consistent?", {"spoken": "Yes.", "details": "They cannot all be true."}
            )
        )
        self.assertFalse(
            checks.contradictory_verdict(
                "Are both statements inconsistent?", {"spoken": "Yes.", "details": "They cannot all be true."}
            )
        )
        self.assertFalse(checks.consistency_question("Are they consistent or contradictory?"))
        self.assertTrue(
            checks.contradictory_verdict(
                "Are these claims compatible? Explain.", {"spoken": "No. There is no contradiction."}
            )
        )

    @patch("adil.cloud.reply")
    def test_wrong_verdict_never_spoken(self, ask):
        def wrong(d, k, send):
            partial = {"spoken": "Yes.", "details": "", "introComplete": True}
            send({"partial": partial})
            return {"spoken": "Yes.", "details": "This contradicts the second claim."}

        ask.side_effect = wrong
        events = []
        with patch.dict(adil.answer_quality._scores, {}, clear=True):
            r = adil.call(
                {"text": "Are the results consistent?", "voiceStream": True}, "", "test", events.append
            )
        self.assertIn("problem", r)
        self.assertFalse(events)

    @patch("adil.routes", return_value=["alpha", "beta"])
    @patch("adil.call")
    def test_avoid_redundant_review(self, ask, routes):
        d = {"cloud": True, "model": adil.COMPARE, "text": "Compare the estimates."}
        ask.side_effect = [{"spoken": "Total: 27"}, {"spoken": "Total: 27"}]
        self.assertTrue(adil.reply(d, "demo")["compared"])
        self.assertEqual(ask.call_count, 2)
        ask.reset_mock()
        ask.side_effect = [{"spoken": "Total: 27"}, {"spoken": "Total: 35"}]
        self.assertEqual(adil.reply(d, "demo")["task"], "Unverified")
        self.assertEqual(ask.call_count, 2)

    @patch("free_reference.lookup")
    def test_question_and_privacy(self, lookup):
        self.assertEqual(
            verification.reference("Verify: Is my account a secret?", True)["task"], "Unverified"
        )
        self.assertEqual(verification.reference("Verify: Is Europa a moon?", False)["task"], "Unverified")
        lookup.assert_not_called()
        lookup.return_value = {
            "spoken": "Europa is the fourth moon of a fictional planet.",
            "source": "https://en.wikipedia.org/wiki/Europa",
        }
        self.assertEqual(verification.reference("Verify: Is Europa a moon?", True)["task"], "Reference check")
        lookup.assert_called_once_with("What is Europa")
        self.assertEqual(verification.reference("Verify: Is Europa a planet?", True)["task"], "Unverified")

    def test_missing_evidence_keeps_decision_unknown(self):
        q = "There is no booking on record. Does that establish the date?"
        a = {"spoken": "It just means they haven't decided."}
        self.assertTrue(checks.unsupported_status(a, q, []))
        self.assertFalse(checks.unsupported_status({"spoken": "The date is unclear."}, q, []))
        self.assertFalse(
            checks.unsupported_status(a, q, [{"role": "user", "content": "They haven't decided."}])
        )
        self.assertTrue(checks.missing_evidence("There is no price on record."))

    def test_single_alternative_guidance(self):
        import adil_dialogue

        self.assertIn("exactly one example", adil_dialogue.attune("Offer one alternative explanation."))

    def test_abandoned_arithmetic_and_extra_options(self):
        self.assertTrue(reasoning.quantitative("We counted 9 and 15. What is the minimum?"))
        self.assertTrue(
            reasoning.invalid_math({"spoken": "I got 9. Wait, I forgot the tax. Let me redo that."})
        )
        self.assertFalse(reasoning.invalid_math({"spoken": "There is a 10-minute wait."}))
        q = "Give exactly one other possibility."
        self.assertTrue(checks.excess_options(q, {"spoken": "One possibility is a strike or a delay."}))
        self.assertFalse(checks.excess_options(q, {"spoken": "It might be a delay."}))
        self.assertFalse(
            checks.excess_options("Give me a few ideas.", {"spoken": "It could be a strike or a delay."})
        )
