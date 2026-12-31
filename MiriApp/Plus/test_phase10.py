import unittest
from unittest.mock import patch

import adil
import answer_quality
import cloud
import comfort
import conversation_focus
import reasoning
import reflection_style
from phase10.probes import QUESTIONS


class Rates(unittest.TestCase):
    def test_corrected_only_in_allowed_history(self):
        first, second = QUESTIONS[3:5]
        self.assertIn("Red", reasoning.resolve(first)["answer"])
        self.assertIsNone(reasoning.resolve(second))
        self.assertIsNone(reasoning.resolve(second, [{"role": "assistant", "content": first}]))
        history = [{"role": "user", "content": first}]
        with patch("adil.cloud.reply", side_effect=AssertionError):
            answer = adil.reply(
                {"model": adil.AUTO, "cloud": True, "context": True, "history": history, "text": second}, ""
            )
        self.assertIn("Blue", answer["spoken"])
        self.assertIn("83.33%", answer["details"])
        self.assertEqual(answer["attempted"], [])
        history.append({"role": "user", "content": "Different topic."})
        self.assertIsNone(reasoning.resolve(second, history))

    def test_limits_and_tie(self):
        text = "Team A won 3 of 5 matches and Team B won 6 of 10 matches. Who had the higher win rate?"
        self.assertIn("same", reasoning.resolve(text)["answer"])
        for change in ("7 of 5", "0 of 0", "about 3 of 5", "-3 of 5"):
            self.assertIsNone(reasoning.resolve(text.replace("3 of 5", change)))
        self.assertIsNone(reasoning.resolve(text + " Will they win again?"))


class Focus(unittest.TestCase):
    def test_contrast(self):
        text = "I don't miss the job. I miss seeing my friends. Just listen."
        self.assertTrue(conversation_focus.contradicts("You still miss the job.", text))
        self.assertFalse(conversation_focus.contradicts("You miss those friends.", text))
        self.assertIsNone(
            comfort.opening({"spoken": "You still miss the job.", "introComplete": True}, text, [])
        )
        self.assertTrue(reflection_style.echo("Both things can be true.", text, []))
        self.assertNotIn("job", conversation_focus.guidance(text))

    def test_private_worry(self):
        text = "I never actually accused him. Just listen."
        self.assertTrue(conversation_focus.contradicts("After you accused him, you worried.", text))
        self.assertFalse(conversation_focus.contradicts("You didn't say it to him.", text))


class Quality(unittest.TestCase):
    def test_task_expiry_and_recovery(self):
        with (
            patch.object(answer_quality, "_scores", {}),
            patch.object(answer_quality, "monotonic", return_value=2) as clock,
        ):
            answer_quality.record("support", "one", False)
            self.assertEqual(answer_quality.penalty("support", "one"), 2)
            self.assertEqual(answer_quality.penalty("code", "one"), 0)
            answer_quality.record("support", "one", True)
            self.assertEqual(answer_quality.penalty("support", "one"), 1)
            clock.return_value += 601
            self.assertEqual(answer_quality.penalty("support", "one"), 0)

    def test_quality_reranks_eligible_backups_only(self):
        d = {"model": adil.AUTO, "fallback": True, "extraRoutes": True, "text": "Just listen."}
        with (
            patch.object(answer_quality, "_scores", {}),
            patch.object(adil, "cooldown", {}),
            patch.object(adil, "first_words", {}),
            patch.object(adil, "ranking", return_value=[cloud.MODELS[1]]),
            patch.object(adil.quota, "status", return_value=None),
            patch.object(adil.route_health, "estimate", side_effect=lambda _, default: default),
        ):
            answer_quality.record("support", "freeai:auto", False)
            order = adil.routes(d, "test", "support")
            self.assertEqual(order[0], cloud.MODELS[1])
            self.assertLess(order.index(cloud.KILO_SUPER), order.index("freeai:auto"))
            self.assertNotIn("freeai:auto", adil.routes(d | {"extraRoutes": False}, "test", "support"))


class VoiceErrors(unittest.TestCase):
    def test_spoken_homophones(self):
        first = "The Red Team 1-6 of 8 games. The Blue Team 1-8 out of 12 games. Which team had the higher win rate?"
        second = "Correction. The Blue Team 110 out of 12 games. Which team has the higher win rate now?"
        self.assertIsNone(reasoning.resolve(first))
        with patch("adil.cloud.reply", side_effect=AssertionError):
            d = {"model": adil.AUTO, "cloud": True, "voiceStream": True, "context": True}
            a = adil.reply(d | {"text": first}, "")
            b = adil.reply(d | {"text": second, "history": [{"role": "user", "content": first}]}, "")
        self.assertIn("Red Team has", a["spoken"])
        self.assertIn("if that was", a["spoken"])
        self.assertIn("6 of 8", a["spoken"])
        self.assertIn("Blue Team has", b["spoken"])
        self.assertIn("10 of 12", b["spoken"])
        self.assertNotIn("110", b["spoken"])

    def test_invalid_score_asks(self):
        for score in ("won 15 of 7", "1-15 of 7", "110 of 200", "won 8 of 0"):
            q = f"Team A {score} games and Team B won 6 of 10 games. Who has the higher win rate?"
            self.assertIn("?", reasoning.resolve(q, voice=True)["answer"])

    def test_disliking_a_drawback(self):
        sentence = "Wanting the boat gone and feeling sad aren't in conflict."
        self.assertTrue(conversation_focus.ungrounded_preference(sentence, "I hated the repairs."))
        self.assertFalse(conversation_focus.ungrounded_preference(sentence, "I wanted the boat gone."))
        self.assertTrue(conversation_focus.empty_opening("Those keys still mean something today."))
        self.assertTrue(conversation_focus.empty_opening("The stolen phone changes everything."))

    def test_count_success_and_source(self):
        from phase10.measure import measure

        row = {
            "reply": ["The answer."],
            "events": [["cloud", 750, None], ["tts", 801, "The answer."], ["audio", 1050, None]],
        }
        self.assertFalse(measure(row)[-1])
        self.assertEqual(measure(row | {"local_reasoning": True})[0], "local")
        self.assertTrue(measure(row | {"local_reasoning": True})[-1])
        remote = row | {"attempts": [{"model": "test"}]}
        self.assertEqual(measure(remote)[0], "cloud")
        self.assertFalse(measure(remote | {"shortened": True})[-1])

    def test_repeated_reflection_and_metadata(self):
        line = "A passing worry doesn't have to turn into an accusation."
        body = line + "\n\nface: gentle and kind"
        answer = {"spoken": body, "details": body}
        conversation_focus.clean_blocks(answer)
        self.assertEqual(answer, {"spoken": line, "details": ""})
        self.assertTrue(
            conversation_focus.unsupported_comparison(
                "They spent more time travelling than working.", "We travelled."
            )
        )
        self.assertTrue(conversation_focus.empty_opening("That distinction matters."))
        self.assertTrue(conversation_focus.empty_opening("Holding those old keys meant something real."))
        self.assertTrue(
            conversation_focus.contradicts("The message was delayed, not ignored.", "There was a delay.")
        )
        import inference_check

        self.assertTrue(
            inference_check.unsupported_reassurance(
                "Your friend left because she moved, not because of anything you said.", "She moved."
            )
        )

    def test_guard_failure_registers_with_quality(self):
        text = "I miss the garden. Just listen."
        with (
            patch.object(answer_quality, "_scores", {}),
            patch("adil.cloud.reply", return_value={"spoken": "Do you want advice?", "details": ""}),
        ):
            response = adil.call({"text": text}, "", "test")
            self.assertIn("problem", response)
            self.assertGreater(answer_quality.penalty(adil.task_for({"text": text}), "test"), 0)
