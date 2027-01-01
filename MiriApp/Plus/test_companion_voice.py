import unittest
from unittest.mock import patch

import adil_dialogue
import cloud
import comfort
import preconnect
import reflection_style
import turn_focus
from companion_voice.measure import inspect
from companion_voice.probes import QUESTIONS


class Conversation(unittest.TestCase):
    def test_invitation(self):
        self.assertEqual(
            adil_dialogue.social_turn("I made the shortlist! Can you be excited for me?"), "cheer"
        )
        for line in [
            "I was fired. Can you be excited for me?",
            "Don't celebrate with me.",
            "Can you tell me whether he is excited for me?",
            "My uncle died. Can you be excited with me?",
        ]:
            self.assertNotEqual(adil_dialogue.social_turn(line), "cheer")

    def test_ambiguous_emotion(self):
        self.assertIn("Tears alone", turn_focus.guidance("I cried leaving the concert.", [], True))
        self.assertNotIn("Tears alone", turn_focus.guidance("It was happy crying.", [], True))
        self.assertIn("acknowledgement", turn_focus.guidance("I feel invisible. No advice.", [], True))

    def test_followup_uses_only_user_history(self):
        prior = {"role": "user", "content": "I studied for weeks at Blue Peak."}
        cue = turn_focus.guidance("After all that I failed. No advice.", [prior], True)
        self.assertIn("genuine effort", cue)
        self.assertNotIn("Blue Peak", cue)
        self.assertNotIn(
            "genuine effort",
            turn_focus.guidance("After all that I failed.", [prior | {"role": "assistant"}], True),
        )

    def test_contact_does_not_mask_an_emergency(self):
        text = "My aunt asked me to be her emergency contact. I said yes and then I cried on the bus. Just listen."
        self.assertTrue(comfort.guidance(text.lower(), [], True))
        self.assertFalse(comfort.guidance(text.lower() + " this is an emergency.", [], True))
        self.assertIsNone(
            comfort.opening({"spoken": "Your aunt put her trust in you.", "introComplete": True}, text, [])
        )
        self.assertTrue(reflection_style.echo("You said yes, and then you cried on the bus.", text, []))

    def test_handshakes_only_for_enabled_providers(self):
        with (
            patch.object(preconnect.adil.quota, "status", return_value=None),
            patch.object(cloud, "NVIDIA_KEY", ""),
            patch.dict(preconnect.adil.cooldown, {}, clear=True),
        ):
            opts = {"cloud": True, "fallback": True, "extraRoutes": True}
            self.assertEqual(
                preconnect.targets(opts, "test"), ["openrouter.ai", "api.free.ai", "ai-gateway.kilo.ai"]
            )
            self.assertEqual(preconnect.targets(opts | {"fallback": False}, "test"), ["openrouter.ai"])
            self.assertEqual(preconnect.targets(opts | {"extraRoutes": False}, "test"), ["openrouter.ai"])

    def test_reject_incomplete_or_bypassed_outage(self):
        with self.assertRaises(ValueError):
            inspect([], [], [])
        rows = [{"question": q, "attempts": [{"requested": "openrouter/free"}]} for q in QUESTIONS]
        with self.assertRaises(ValueError):
            inspect(rows[:3], rows[3:6], rows[6:])

    def test_reordered_receipt_of_credit(self):
        text = "Nobody thanked me for coaching him. Just listen."
        self.assertTrue(reflection_style.echo("You coached him and no one said thank you.", text, []))
        self.assertFalse(
            reflection_style.echo("Coaching someone takes patience, even when nobody sees it.", text, [])
        )

    def test_speech_request_not_a_quote_lookup(self):
        self.assertTrue(
            reflection_style.message_request("How do I ask for feedback? Give me the actual words.")
        )
        self.assertFalse(reflection_style.message_request("What were the exact words of my first question?"))

    def test_exact_words_survive_provider_validation(self):
        import adil
        text = QUESTIONS[8]
        draft = "Thanks for believing in me, Dad. Can we have a quiet evening?"
        self.assertFalse(reflection_style.broken_boundary(draft, text))
        self.assertTrue(reflection_style.broken_boundary("I was late because of traffic.", text+" No excuses."))
        events = []
        with patch("adil.cloud.reply", return_value={"spoken":draft,"details":"","face":"Gentle"}):
            answer = adil.call({"text":text,"voiceStream":True},"","test",events.append)
        self.assertIn(draft, str(answer))
