"""Phase 6 tests use fictional examples, with no cloud or vault."""

import unittest
from unittest.mock import patch

import adil
import comfort
import reflection_style as style


class PhaseSix(unittest.TestCase):
    text = "I kept his old blue scarf. Just listen."
    echo = "You kept his old blue scarf."
    insight = "That scarf feels like a small connection to him."

    def test_echo_and_recent_repeats(self):
        self.assertTrue(style.echo(self.echo, self.text, []))
        self.assertTrue(style.echo(self.insight, self.text, [{"role": "assistant", "content": self.insight}]))
        self.assertFalse(style.echo(self.insight, self.text, []))
        self.assertTrue(style.echo("I hear that frustration loud and clear.", self.text, []))

    def test_partial_matches_final(self):
        part = {"spoken": self.echo, "introComplete": True}
        self.assertIsNone(comfort.opening(part, self.text, []))
        part["details"] = self.insight[:-1]
        self.assertIsNone(comfort.opening(part, self.text, []))
        part["details"] = self.insight + " It matters that you picked this one."
        self.assertEqual(comfort.opening(part, self.text, []), self.insight)
        self.assertTrue(comfort.grounded_reflection(part, self.text, []))
        self.assertEqual(part["spoken"], self.insight)
        self.assertEqual(part["details"], "It matters that you picked this one.")

    def test_pronoun_change(self):
        self.assertTrue(style.echo("She saved you a spot.", "My friend saved me a spot.", []))

    def test_no_empty_substitute(self):
        self.assertFalse(comfort.grounded_reflection({"spoken": self.echo}, self.text, []))

    def test_roles(self):
        self.assertTrue(style.reversed_intent("She wanted you to dance.", "I wanted to watch her dance."))
        self.assertFalse(style.reversed_intent("She wanted you to dance.", "She wanted me to dance."))

    def test_reservations_only(self):
        self.assertIn("seat", style.spoken_seating("He saved me a seed at the concert."))
        for original in ["She saved a seed for her garden play.", "He saved me a seed at home."]:
            self.assertEqual(style.spoken_seating(original), original)

    def test_boundaries(self):
        self.assertTrue(style.broken_boundary("I'll be there.", "No promises."))
        self.assertTrue(style.broken_boundary("Sorry because I was tired.", "No excuses."))
        self.assertFalse(style.broken_boundary("I missed seeing you.", "No excuses or promises."))
        self.assertFalse(style.message_request("How can I tell if this is correct?"))
        self.assertFalse(style.message_request("How can I tell my plants apart?"))

    @patch("adil.cloud.reply")
    def test_only_new_thought_spoken(self, provider):
        events = []

        def stream(d, key, emit):
            part = {"spoken": self.echo, "introComplete": True}
            emit({"partial": part})
            self.assertFalse(events)
            part["details"] = self.insight + " You can miss someone without explaining it."
            emit({"partial": part})
            return part

        provider.side_effect = stream
        reply = adil.call({"text": self.text, "voiceStream": True, "cloud": True}, "", "test", events.append)
        self.assertEqual(reply["spoken"], self.insight)
        self.assertEqual(events[0]["partial"]["spoken"], self.insight)
        self.assertNotIn(self.echo, str(events))

    def test_plain_stream_echo_advances(self):
        import blockrun
        from test_blockrun import packets

        candidates = []

        def hold(event):
            first = comfort.opening(event["partial"], self.text, [])
            if first:
                candidates.append(first)

        reply = blockrun.read(
            packets(self.echo + " ", self.insight, " More later.", None), hold, "kilo:test", reflection=True
        )
        self.assertEqual(candidates, [self.insight])
        self.assertTrue(comfort.grounded_reflection(reply, self.text, []))
        self.assertEqual(reply["spoken"], self.insight)
        self.assertNotIn("never relay", str(reply))

    @patch("adil.cloud.reply")
    def test_exclusion_applies_to_details_too(self, provider):
        events = []
        provider.return_value = {"spoken": "I'm sorry I missed it.", "details": "It was because of traffic."}
        result = adil.call(
            {"text": "Help me text my coach. No excuses.", "cloud": True}, "", "test", events.append
        )
        self.assertIn("problem", result)
        self.assertFalse(events)

    @patch("adil.cloud.reply")
    def test_spontaneous_disclosure(self, provider):
        text = "I feel lonely after moving to the city."
        provider.return_value = {
            "spoken": "You feel lonely after moving to the city.",
            "details": "Making a city feel familiar can take a while.",
        }
        result = adil.call({"text": text, "cloud": True}, "", "test", lambda event: None)
        self.assertEqual(result["spoken"], "Making a city feel familiar can take a while.")

    def test_saving_an_object_is_not_a_memory_claim(self):
        t = "My neighbor saved me a chair. Just listen."
        line = "That chair she saved left a place for you."
        self.assertEqual(comfort.opening({"spoken": line, "introComplete": True}, t, []), line)
        self.assertIsNone(
            comfort.opening({"spoken": "I saved your chair in memory.", "introComplete": True}, t, [])
        )

    def test_followup_can_reference_user_context(self):
        earlier = {"role": "user", "content": "I missed the rehearsal yesterday."}
        t = "Actually, I wanted to show up for him. Just listen."
        line = "That rehearsal meant more than practice to you."
        self.assertEqual(comfort.opening({"spoken": line, "introComplete": True}, t, [earlier]), line)
        self.assertIsNone(
            comfort.opening({"spoken": line, "introComplete": True}, t, [dict(earlier, role="assistant")])
        )

    def test_writing_focus_does_not_copy_input_into_guidance(self):
        hints = style.wording_rules("Secret text here. No excuses and no promises. Keep my weekends free.")
        self.assertIn("weekend", hints)
        self.assertIn("no commitments", hints)
        self.assertNotIn("Secret text", hints)

    def test_validation_formula_is_not_an_insight(self):
        r = {
            "spoken": "It makes sense that joy is what you're feeling right now.",
            "details": "You chose a life with time for art. That's worth celebrating!",
        }
        self.assertTrue(style.advance(r, "I feel happy with my choice.", []))
        self.assertEqual(r["spoken"], "You chose a life with time for art.")
        self.assertEqual(r["details"], "That's worth celebrating!")
