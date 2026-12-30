"""Voice onset and emotional grounding regressions, with no network calls."""

import unittest
from unittest.mock import patch

import adil
import adil_dialogue
import cloud
import comfort


class Listening(unittest.TestCase):
    def setUp(self):
        self.text = "My friend kept my drawing for ten years. I feel overwhelmed. Just listen."
        self.sentence = "That drawing mattered enough to keep for years."
        self.request = {"text": self.text, "voiceStream": True, "model": cloud.MODELS[1], "cloud": True}

    def test_role_and_corrections(self):
        self.assertTrue(comfort.misplaced("I keep catching myself reaching for my phone.", self.text))
        self.assertTrue(comfort.misplaced("You're jealous of her.", "I'm not jealous."))
        self.assertTrue(comfort.misplaced("She knows you won.", "She is still waiting."))
        self.assertTrue(comfort.misplaced("She got rejected.", "She's waiting."))
        self.assertFalse(comfort.misplaced("You miss how easy it was.", "I'm not ashamed."))

    def test_high_risk_or_generic_openings_stay_buffered(self):
        for line in [
            "Okay, I'm listening.",
            "I remember your drawing very well.",
            "She knows your drawing changed everything.",
            "Try drawing another one tomorrow.",
            "Have you shown the drawing to her?",
            "That must feel very heavy.",
            "Your drawing",
        ]:
            self.assertIsNone(comfort.opening({"spoken": line, "introComplete": True}, self.text, []), line)
        self.assertIsNone(
            comfort.opening(
                {"spoken": self.sentence, "introComplete": True}, self.text + " I feel unsafe.", []
            )
        )
        self.assertIsNone(comfort.opening({"spoken": self.sentence}, self.text, []))

    @patch("adil.cloud.reply")
    def test_checked_opening_is_early(self, provider):
        events = []

        def stream(d, key, emit):
            emit({"partial": {"spoken": "That drawing"}})
            self.assertFalse(events)
            emit({"partial": {"spoken": self.sentence, "introComplete": True}})
            self.assertEqual(events[0]["partial"]["spoken"], self.sentence)
            emit({"partial": {"spoken": self.sentence, "introComplete": True, "details": "unfinished"}})
            self.assertEqual(len(events), 1)
            return {
                "spoken": self.sentence,
                "details": "Ten years is a long time to keep something so personal.",
            }

        provider.side_effect = stream
        final = adil.call(self.request, "", "test", events.append)
        self.assertIn("Ten years", final["details"])
        self.assertNotIn("unfinished", str(events))

    @patch("adil.cloud.reply")
    def test_timeout_does_not_start_second_voice(self, provider):
        events = []

        def stream(d, key, emit):
            emit({"partial": {"spoken": self.sentence, "introComplete": True}})
            return {"problem": "Timed out", "timeout": True}

        provider.side_effect = stream
        with patch("adil.quota.status", return_value={}):
            reply = adil.live_answer(self.request, "test", events.append, "support", ["one", "two"])
        self.assertEqual(provider.call_count, 1)
        self.assertEqual(reply["spoken"], self.sentence)
        self.assertTrue(reply["shortened"])

    @patch("adil.cloud.reply")
    def test_direction(self, provider):
        req = dict(
            self.request,
            text="Help me text my sister about the stereo.",
            context=True,
            history=[{"role": "user", "content": "She asked me to turn it down."}],
        )
        provider.return_value = {"spoken": "Thanks for asking me to turn it up.", "details": ""}
        events = []
        reply = adil.call(req, "", "test", events.append)
        self.assertIn("reversed", reply["problem"])
        self.assertFalse(events)

    @patch("adil.cloud.reply")
    def test_unchecked_tail_does_not_replace_opening(self, provider):
        def stream(d, key, emit):
            emit({"partial": {"spoken": self.sentence, "introComplete": True}})
            return {"problem": "connection closed"}

        provider.side_effect = stream
        with patch("adil.quota.status", return_value={}):
            reply = adil.live_answer(self.request, "test", lambda event: None, "support", ["one", "two"])
        self.assertEqual(reply["spoken"], self.sentence)
        self.assertTrue(reply["shortened"])
        self.assertEqual(provider.call_count, 1)

    def test_generic_closer_removed_without_replacing_the_specific_detail(self):
        reply = {
            "spoken": self.sentence,
            "details": "Ten years is a long time to keep a drawing from a friend. Both things can stand beside each other.",
        }
        self.assertTrue(comfort.grounded_reflection(reply, self.text, []))
        self.assertNotIn("Both things", reply["details"])
        self.assertIn("Ten years", reply["details"])

    def test_expectations_are_not_facts(self):
        text = "I expected Grandpa to call from the garden. Just listen."
        self.assertIsNone(
            comfort.opening(
                {"spoken": "Grandpa called out from the garden.", "introComplete": True}, text, []
            )
        )
        self.assertFalse(comfort.invented_event("You almost thought Grandpa called from the garden.", text))
        self.assertTrue(comfort.invented_event("You held a second ticket.", "I held one ticket."))
        self.assertTrue(
            comfort.assumed_outcome("We can celebrate yours when it arrives.", "He is still waiting.")
        )
        self.assertFalse(comfort.assumed_outcome("I hope you get in.", "She is still waiting."))

    @patch("adil.cloud.reply")
    def test_draft_metadata_is_silent(self, provider):
        provider.return_value = {
            "spoken": 'Hey Dad, thanks for fixing it. {"reaction": "none"}',
            "details": "",
        }
        req = dict(self.request, text="Help me text Dad about the repair.")
        reply = adil.call(req, "", "test", lambda event: None)
        self.assertEqual(reply["spoken"], "Hey Dad, thanks for fixing it.")

    def test_prompt_boundaries(self):
        msg = cloud.payload(self.request)["messages"][0]["content"]
        self.assertNotIn("drawing", msg)
        self.assertIn("listener", msg)
        self.assertIn("pending", comfort.nuance("she's still waiting", []))
        self.assertIn("humor", comfort.nuance("i laughed", ["my uncle died"]))
        self.assertFalse(
            adil_dialogue.response_request(
                {"text": "Help me text Dad about it."}, [{"role": "user", "content": self.text}]
            )
        )
