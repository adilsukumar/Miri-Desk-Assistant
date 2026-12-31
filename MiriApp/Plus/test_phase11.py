import unittest

import adil_dialogue
import comfort
import turn_focus
import voice_race
from phase11.measure import report


class Focus(unittest.TestCase):
    def test_correction_after_recognition(self):
        msg = "What hurt was a private note being shared without asking. Just listen."
        cues = adil_dialogue.attune(msg, voice=True)
        self.assertIn("permission", cues)
        self.assertIn("correction", cues)
        self.assertNotIn("private note", cues)

    def test_wish_stays_private(self):
        text = "My sister hasn't decided about Paris. I feel guilty for hoping she'll stay."
        cues = turn_focus.guidance("What can I say to her?", [{"role": "user", "content": text}], False)
        self.assertIn("private wish", cues)
        self.assertNotIn("Paris", cues)
        self.assertFalse(
            turn_focus.guidance("What can I say to her?", [{"role": "assistant", "content": text}], False)
        )

    def test_unsettled_choice_before_voice(self):
        text = "He hasn't decided whether to go to Paris. Just listen."
        self.assertFalse(turn_focus.presumes_decision("If he goes to Paris, you might miss him.", text))
        sentence = "When he goes to Paris, your routine will change."
        self.assertIsNone(comfort.opening({"spoken": sentence, "introComplete": True}, text, []))
        result = {
            "spoken": sentence,
            "details": "Waiting for an answer can make even an ordinary conversation feel a little different.",
        }
        self.assertTrue(comfort.grounded_reflection(result, text, []))
        self.assertNotIn("When he goes", result["spoken"])

    def test_survey_scope(self):
        prior = {"role": "user", "content": "The exit poll was optional."}
        self.assertIn("respondents", turn_focus.survey_guidance("Can we prove it?", [prior]))
        self.assertFalse(turn_focus.survey_guidance("Can we prove it?", [prior | {"role": "assistant"}]))
        self.assertFalse(turn_focus.survey_guidance("What should I cook?", [prior]))

    def test_unknown_cause(self):
        self.assertIn("leave it open", turn_focus.guidance("I cried on the stairs.", [], True))
        self.assertEqual(turn_focus.guidance("I cried on the stairs.", [], False), "")


class Voice(unittest.TestCase):
    def test_accelerate_existing_backup(self):
        self.assertEqual(voice_race.adjust_delay(0.15, 550, 1.4, 0), 0)
        self.assertEqual(voice_race.adjust_delay(0.15, 550, 0.4, 1), 0)
        self.assertEqual(voice_race.adjust_delay(0.06, 820, None, 0), 0)
        self.assertEqual(voice_race.adjust_delay(0.24, 200, 0.3, 0), 0.24)
        for invalid in (False, None, "5", -1, {}, float("inf")):
            self.assertEqual(voice_race.adjust_delay(0.48, invalid, 1.5, 2), 0.48)

    def test_missing_turn_does_not_pass(self):
        with self.assertRaises(ValueError):
            report([])


class VoiceGuardTests(unittest.TestCase):
    def test_fraction_requires_independent_evidence_and_existing_wake(self):
        from types import SimpleNamespace
        from unittest.mock import Mock, patch

        import acoustic

        original = "Miri, have the players completed training. What does that tell us?"
        part = SimpleNamespace(
            text="Mary, half the players completed training.", avg_logprob=-0.2, no_speech_prob=0.02
        )
        model = Mock()
        model.transcribe.return_value = ([part], None)
        with patch.object(acoustic, "load_indic", return_value=model):
            for text in (
                original[6:],
                original.replace("Miri", "Mary"),
                "Miri, have the players completed training?",
            ):
                self.assertEqual(acoustic.check_fraction(text, []), text)
            model.transcribe.assert_not_called()
            self.assertEqual(acoustic.check_fraction(original, []), original.replace("have", "half"))
            part.avg_logprob = -0.9
            self.assertEqual(acoustic.check_fraction(original, []), original)
            part.avg_logprob = -0.1
            part.text = "Meery, half the guests arrived."
            self.assertEqual(acoustic.check_fraction(original, []), original)

    def test_padding_restored_on_failure(self):
        from unittest.mock import Mock, patch

        import acoustic

        model = Mock()
        model.transcribe.side_effect = ValueError()
        with patch.object(acoustic, "stt", model), self.assertRaises(ValueError):
            acoustic.room(bytes([0, 32]) * 16000, "en", "/room-pcm")
        self.assertFalse(model.trim_padding)

    def test_positive_experience_is_not_the_grievance(self):
        text = "I enjoyed the compliments. What really hurt was the joke about me. No advice."
        self.assertTrue(turn_focus.misplaced_hurt("The praise still hurts.", text))
        self.assertFalse(turn_focus.misplaced_hurt("The joke hurt.", text))
        self.assertIsNone(
            comfort.opening({"spoken": "The compliments still hurt you.", "introComplete": True}, text, [])
        )
        self.assertFalse(turn_focus.misplaced_hurt("The praise hurt.", "I hated the praise."))

    def test_no_assumed_consent(self):
        sentence = "You were brave enough to share that poem."
        self.assertTrue(turn_focus.volunteered(sentence, "He read my poem to the class."))
        self.assertFalse(turn_focus.volunteered(sentence, "I shared my poem with a friend."))

    def test_ordinary_correction_is_not_pending(self):
        self.assertFalse(
            turn_focus.presumes_decision("When she moves, it will be hard.", "She decided to move.")
        )


class ScopeTests(unittest.TestCase):
    def test_claim_is_narrowed_before_speech(self):
        from unittest.mock import patch

        import adil

        history = [
            {
                "role": "user",
                "content": "Only participants who completed our program took the poll. All liked it.",
            },
            {"role": "user", "content": "Half our participants dropped out."},
        ]
        d = {
            "text": "Write a report on both facts.",
            "voiceStream": True,
            "context": True,
            "history": history,
        }
        raw = "Half our participants completed the course, and all graduates liked it."
        sent = []

        def provider(request, key, emit):
            self.assertTrue(request["_hold"])
            emit({"partial": {"spoken": raw, "introComplete": True}})
            self.assertFalse(sent)
            return {"spoken": raw, "details": "", "face": "Calm"}

        with patch("adil.cloud.reply", side_effect=provider):
            answer = adil.call(d, "", "test", sent.append)
        self.assertIn("respondents", answer["spoken"])
        self.assertIn("dropped out", answer["spoken"])
        self.assertEqual(sent[0]["partial"]["spoken"], answer["spoken"])

    def test_no_inference_from_assistant_or_quote(self):
        text = "Only students who finished our course answered the survey."
        self.assertFalse(
            turn_focus.survey_scope("Write a summary.", [{"role": "assistant", "content": text}])
        )
        self.assertFalse(turn_focus.survey_scope("Write this verbatim. " + text, []))
        self.assertFalse(
            turn_focus.survey_scope("Write a summary. " + text + " All finishers responded.", [])
        )

    def test_offer_is_not_an_acceptance(self):
        text = "My friend got an offer overseas. Just listen."
        self.assertTrue(turn_focus.presumes_decision("She's already preparing to leave.", text))
        self.assertFalse(turn_focus.presumes_decision("If she goes, you might miss her.", text))

    def test_repeated_recognition_retries_full_decode(self):
        from types import SimpleNamespace
        from unittest.mock import Mock, patch

        import acoustic

        model = Mock()

        def segment(text):
            return [SimpleNamespace(text=text, avg_logprob=-0.1, no_speech_prob=0.01)], SimpleNamespace(
                language="en"
            )

        repeated = segment("Miri, can we talk about yesterday? " * 4)
        clean = segment("Miri, can we talk about yesterday?")
        model.transcribe.side_effect = [repeated, clean, repeated, repeated]
        with patch.object(acoustic, "stt", model):
            result = acoustic.room(bytes([0, 32]) * 16000, "en", "/room-pcm")
            self.assertEqual(result["text"], clean[0][0].text)
            self.assertFalse(model.transcribe.call_args.kwargs["without_timestamps"])
            self.assertFalse(acoustic.room(bytes([0, 32]) * 16000, "en", "/room-pcm")["text"])
