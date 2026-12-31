import time
import unittest

import adil_dialogue
import cloud
import reflection_style
import voice_race
from phase9.measure import timing
from phase9.probes import QUESTIONS


class VoiceTiming(unittest.TestCase):
    def test_budget(self):
        for bad in (None, True, {}, -50, float("nan"), 30001):
            self.assertEqual(voice_race.backup_delay(bad, False), 0.48)
            self.assertEqual(voice_race.backup_delay(bad, True), 0.24)
        self.assertAlmostEqual(voice_race.backup_delay(550, False), 0.15)
        self.assertEqual(voice_race.backup_delay(950, True), 0.06)

    def test_wait_for_boundary(self):
        self.assertFalse(voice_race.ready({"spoken": "What a relief that things are finally"}))
        self.assertFalse(voice_race.ready({"spoken": "", "introComplete": True}))
        self.assertTrue(voice_race.ready({"spoken": "I bet that stung.", "introComplete": True}))
        self.assertTrue(voice_race.ready({"spoken": "Keep the price fixed, then change"}))

    def test_prefix_cannot_lock_out_backup(self):
        published = []

        def call(model, progress, stop):
            if model == "primary":
                progress({"partial": {"spoken": "This is still only a partial"}})
                stop.wait(1)
                return {"problem": "cancelled"}
            progress({"partial": {"spoken": "Start with equal groups.", "introComplete": True}})
            return {"spoken": "Start with equal groups."}

        result, attempted = voice_race.race(
            ["primary", "backup"], call, lambda m, e: published.append(m), time.monotonic() + 2, delay=0.01
        )
        self.assertEqual(published, ["backup"])
        self.assertEqual(attempted, ["primary", "backup"])
        self.assertEqual(result["spoken"], "Start with equal groups.")

    def test_no_unnecessary_second_request(self):
        result, tried = voice_race.race(
            ["first", "second"],
            lambda *_: {"spoken": "Keep both groups equal."},
            self.fail,
            time.monotonic() + 2,
        )
        self.assertEqual(tried, ["first"])
        self.assertTrue(result)

    def test_never_score_filler_or_missing_cloud(self):
        row = {
            "events": [["cloud", 620, None], ["tts", 1700, "Compare both totals."], ["audio", 2000, None]],
            "reply": ["Compare both totals."],
            "attempts": [{"model": "test"}],
        }
        self.assertTrue(timing(row)["within_target"])
        for change in (
            {"shortened": True},
            {"attempts": []},
            {"events": []},
            {"reply": []},
            {"attempts": [{"model": "test", "problem": "timeout"}]},
        ):
            self.assertFalse(timing(row | change)["within_target"])
        for opening in ("Here's a practical test:", "Okay!", "Give me a moment."):
            row["events"][1][2] = opening
            self.assertFalse(timing(row)["within_target"])


class Conversation(unittest.TestCase):
    def test_voice_listening(self):
        body = cloud.payload(
            {
                "model": cloud.MODELS[0],
                "cloud": True,
                "text": QUESTIONS[1],
                "voiceStream": True,
                "history": [{"role": "user", "content": "excluded secret"}],
            }
        )
        self.assertIn("concrete noun", str(body))
        self.assertNotIn("excluded secret", str(body))
        self.assertIn("follow that correction", str(body))
        self.assertTrue(
            reflection_style.echo("It means a lot that you can name both feelings at once.", QUESTIONS[0], [])
        )

    def test_causal_guidance(self):
        for question in QUESTIONS[3:]:
            self.assertIn("what stays fixed", adil_dialogue.attune(question))
        self.assertNotIn("what stays fixed", adil_dialogue.attune(QUESTIONS[1]))
        self.assertIn("timing is unknown", reflection_style.wording_rules(QUESTIONS[2]))

    def test_no_assumed_source(self):
        import comfort

        text = "She kept the news quiet. Just listen."
        line = "Hearing the news secondhand can sting."
        self.assertIsNone(comfort.opening({"spoken": line, "introComplete": True}, text, []))
        self.assertFalse(comfort.unsupported_source(line, "I heard the news secondhand."))
        answer = {
            "spoken": "I hear every part of what you said.",
            "details": line + " That quiet can leave a gap. It hurts to be left out of the celebration.",
        }
        self.assertTrue(comfort.grounded_reflection(answer, text, []))
        self.assertEqual(answer["spoken"], "That quiet can leave a gap.")

    def test_draft_timing_uses_user_evidence(self):
        import verification

        text = "Help me text him and ask about his first rehearsal."
        question = "How was your first rehearsal?"
        for role in ("assistant", "user"):
            response = {"spoken": "Congratulations!", "details": question}
            history = [{"role": role, "content": "He had his first rehearsal yesterday."}]
            verification.clean_held(response, text, history, True, False)
            self.assertEqual(response["details"] == question, role == "user")
            self.assertIn("first rehearsal?", response["details"])

    def test_no_invented_delivery_method_or_synonym_recap(self):
        import comfort

        self.assertTrue(reflection_style.echo("She kept the news quiet to protect you.", QUESTIONS[1], []))
        self.assertFalse(
            reflection_style.echo("Keeping quiet can cost you a moment of closeness.", QUESTIONS[1], [])
        )
        self.assertFalse(comfort.invented_event("That offer letter arrived.", "My letter arrived."))
        answer = {
            "spoken": "That offer letter arrived. The details:",
            "details": "It's hard to see a friend get something you wanted so badly for yourself.",
        }
        self.assertTrue(comfort.grounded_reflection(answer, "My friend got a job. Just listen.", []))
        self.assertTrue(answer["spoken"].startswith("It's hard"))
