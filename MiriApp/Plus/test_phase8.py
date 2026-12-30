"""Phase 8 isolated routing and reasoning checks."""

import time
import unittest
from threading import Event
from unittest.mock import patch

import adil
import adil_dialogue
import cloud
import reasoning
import voice_race


class Planning(unittest.TestCase):
    def setUp(self):
        self.first = "We have 22 players and 3 teachers. Each bus seats 12 people. How many buses do we need?"
        self.history = [
            {"role": "user", "content": self.first},
            {"role": "assistant", "content": "Use 99 buses."},
        ]

    def test_ceil_and_correction(self):
        self.assertIn("3 buses", reasoning.resolve(self.first)["answer"])
        update = "Correction, only 21 players. How many spare seats?"
        self.assertIn("0 empty seats", reasoning.resolve(update, self.history)["answer"])
        self.history.append({"role": "user", "content": update})
        self.assertIn("12 without", reasoning.resolve("Why can't we take 1 bus?", self.history)["answer"])

    def test_uncertain_inputs_defer(self):
        for t in [
            "How many buses?",
            self.first.replace("22 players", "22 players including 2 drivers"),
            self.first.replace("12 people", "12 people and 2 bags"),
            self.first.replace("22 players", "22.5 players"),
        ]:
            self.assertIsNone(reasoning.resolve(t), t)
        self.assertIsNone(
            reasoning.resolve(
                "How many empty seats?", self.history + [{"role": "user", "content": "New topic."}]
            )
        )

    def test_reasoning_uses_no_cloud(self):
        with patch("adil.cloud.reply", side_effect=AssertionError):
            r = adil.reply({"text": self.first, "cloud": True, "model": adil.AUTO}, "")
        self.assertEqual(r["attempted"], [])
        self.assertIn("25 people", r["spoken"])

    def test_inference(self):
        self.assertIn("inference", adil_dialogue.attune("Does that prove she dislikes me?"))
        self.assertIn("stronger evidence", adil_dialogue.attune("Turns out he was busy.", self.history))


class VoiceRace(unittest.TestCase):
    def run_pair(self, call, delay=0.005):
        self.events = []
        return voice_race.race(
            ["first", "second"],
            call,
            lambda route, event: self.events.append((route, event)),
            time.monotonic() + 0.5,
            delay,
        )

    def test_no_backup_for_fast_primary(self):
        r, tried = self.run_pair(lambda m, p, s: {"spoken": "Yes."}, 0.2)
        self.assertEqual(tried, ["first"])
        self.assertEqual(r["spoken"], "Yes.")

    def test_slow_primary_loses_without_leaking_parts(self):
        done = Event()

        def call(model, emit, stop):
            if model == "first":
                emit({"partial": {"spoken": "A"}})
                stop.wait(0.2)
                emit({"partial": {"spoken": "This late answer must be ignored."}})
                done.set()
            else:
                emit({"partial": {"spoken": "Second.", "introComplete": True}})
            return {"spoken": model}

        r, tried = self.run_pair(call)
        self.assertEqual(r["spoken"], "second")
        self.assertTrue(done.wait(0.3))
        self.assertEqual([m for m, _ in self.events], ["second"])
        self.assertEqual(len(tried), 2)

    def test_checked_opening_survives_interruption(self):
        def call(model, emit, stop):
            emit({"partial": {"spoken": "An idea.", "introComplete": True}, "checkedOpening": True})
            return {"problem": "interrupted"}

        result, tried = self.run_pair(call, 0.2)
        self.assertTrue(result["shortened"])
        self.assertEqual(tried, ["first"])

    def test_both_unavailable(self):
        r, tried = self.run_pair(lambda m, p, s: {"problem": "limit"}, 0.2)
        self.assertIsNone(r)
        self.assertEqual(len(tried), 2)

    @patch("adil.quota.status", return_value={})
    @patch("adil.call", return_value={"spoken": "Yes."})
    def test_permissions(self, _call, _quota):
        d = {"model": adil.AUTO, "voiceStream": True, "fallback": True, "extraRoutes": True, "text": "Hello"}
        with patch("adil.voice_race.race", side_effect=AssertionError):
            for change in [
                {"facts": ["private"]},
                {"memory": True},
                {"fallback": False},
                {"extraRoutes": False},
                {"voiceStream": False},
            ]:
                adil.live_answer(
                    dict(d, **change), "test", lambda _: None, "test", [cloud.MODELS[1], "freeai:auto"]
                )
        with patch("adil.voice_race.race", wraps=voice_race.race) as race:
            adil.live_answer(d, "test", lambda _: None, "test", [cloud.MODELS[1], "freeai:auto"])
            race.assert_called_once()

    @patch("adil.quota.status", return_value={})
    @patch("adil.call")
    def test_third_provider_only_after_pair_fails(self, call, _quota):
        call.side_effect = [{"problem": "busy"}, {"problem": "busy"}, {"spoken": "Recovered."}]
        req = {
            "text": "Hello",
            "model": adil.AUTO,
            "extraRoutes": True,
            "fallback": True,
            "voiceStream": True,
        }
        routes = [cloud.MODELS[1], "freeai:auto", "third"]
        result = adil.live_answer(req, "key", lambda _: None, "test", routes)
        self.assertEqual(result["attempted"], routes)
        self.assertEqual(result["spoken"], "Recovered.")

    def test_budget_exhaustion_signals_workers(self):
        exited = Event()

        def blocked(model, publish, stop):
            if stop.wait(0.3):
                exited.set()
            return {"problem": "no answer"}

        result, attempted = voice_race.race(
            ["first", "second"], blocked, lambda *_: None, time.monotonic() + 0.06, 0.005
        )
        self.assertIsNone(result)
        self.assertTrue(exited.wait(0.3))
        self.assertIn("first", attempted)

    def test_nonchecked_failure_never_changes_voice(self):
        def send(model, publish, stop):
            publish({"partial": {"spoken": "Some unverified content.", "introComplete": True}})
            return {"problem": "network interrupted"}

        answer, tried = self.run_pair(send, 0.2)
        self.assertTrue(answer["partialSent"])
        self.assertEqual(tried, ["first"])


class EmotionalEvidence(unittest.TestCase):
    @patch("adil.cloud.reply")
    def test_motive_is_not_assumed(self, provider):
        events = []

        def stream(d, key, emit):
            line = "That timing is suspicious, but it doesn't prove she is angry."
            emit({"partial": {"spoken": line, "introComplete": True}})
            self.assertFalse(events)
            return {"spoken": line, "details": "Schedules can change."}

        provider.side_effect = stream
        req = {
            "text": "My friend resigned. Does that prove she is angry?",
            "voiceStream": True,
            "cloud": True,
        }
        result = adil.call(req, "", "test", events.append)
        self.assertEqual(result["spoken"], "It doesn't prove she is angry.")
        self.assertNotIn("suspicious", str(events))

    def test_feelings_follow_user(self):
        import comfort

        answer = {
            "spoken": "That news must be such a relief.",
            "details": "Thinking the worst for a moment is different from saying it to someone.",
        }
        self.assertTrue(comfort.grounded_reflection(answer, "I feel awful for assuming the worst.", []))
        self.assertNotIn("relief", answer["spoken"])
        self.assertEqual(
            comfort.opening(
                {"spoken": "That bus changed the whole picture.", "introComplete": True},
                "Her bus leaves at five.",
                [],
            ),
            "That bus changed the whole picture.",
        )

    def test_plain_fallback_with_recent_history(self):
        history = [{"role": "user", "content": "I think I upset a friend."}]
        turn = {"text": "She told me something else happened. I feel awful. Just listen."}
        self.assertIn("Don't presume relief", adil_dialogue.plain_input(turn, history))
        self.assertNotIn(history[0]["content"], adil_dialogue.plain_input(turn, history))


class Generalization(unittest.TestCase):
    def test_proof_questions_are_not_interpersonal(self):
        self.assertNotIn("suspicious", adil_dialogue.attune("Can you prove this equation?"))

    def test_number_of_vehicles(self):
        import capacity_math

        for size in (2, 4, 7, 16, 45):
            for count in range(1, 101):
                question = f"{count} guests. each shuttle holds {size} people. how many shuttles do we need?"
                spoken, _ = capacity_math.plan([question])
                n = int(spoken.split()[2])
                self.assertLess((n - 1) * size, count)
                self.assertGreaterEqual(n * size, count)

    def test_ambiguous_or_unrelated_turns(self):
        import capacity_math

        q = "19 kids. each car seats 4 passengers. how many cars?"
        for problem in [
            q.replace("kids", "kids and adults"),
            q.replace("4", "0"),
            q.replace("seats", "seats at most"),
        ]:
            self.assertIsNone(capacity_math.plan([problem]))
        self.assertIsNone(capacity_math.plan([q, "i love cars.", "how many empty seats?"]))


class Timing(unittest.TestCase):
    def test_selected_voice_has_time_for_details(self):
        events = []
        start = time.monotonic()

        def stream(route, push, stop):
            push(
                {
                    "checkedOpening": True,
                    "partial": {"spoken": "No, that alone is not proof.", "introComplete": True},
                }
            )
            time.sleep(0.12)
            return {"spoken": "No, that alone is not proof.", "details": "Timing cannot establish a motive."}

        result, tried = voice_race.race(
            ["first", "backup"],
            stream,
            lambda m, e: events.append(m),
            start + 0.6,
            delay=0.3,
            selection_deadline=start + 0.08,
        )
        self.assertEqual(tried, ["first"])
        self.assertIn("Timing", result["details"])
        self.assertEqual(events, ["first"])

    def test_stalled_pair_yields_time_for_remaining_models(self):
        released = Event()

        def blocked(model, emit, stop):
            if stop.wait(0.4):
                released.set()
            return {"problem": "missed"}

        start = time.monotonic()
        result, tried = voice_race.race(
            ["a", "b"], blocked, lambda *_: None, start + 1, delay=0.01, selection_deadline=start + 0.09
        )
        self.assertIsNone(result)
        self.assertEqual(tried, ["a", "b"])
        self.assertTrue(released.wait(0.2))

    @patch("adil.cloud.reply")
    def test_completed_explanation_on_timeout(self, provider):
        text = "My friend quit. Does this prove she dislikes me?"

        def stream(d, key, emit):
            emit(
                {
                    "partial": {
                        "spoken": "Not necessarily.",
                        "introComplete": True,
                        "details": "A friend leaving a club can mean many different things. People change their plans for reasons that may have very little to do with the people around them. An unfinished",
                    }
                }
            )
            return {"problem": "timeout", "timeout": True}

        provider.side_effect = stream
        result = adil.call({"text": text, "cloud": True, "voiceStream": True}, "", "test", lambda _: None)
        self.assertIn("friend leaving", result["details"])
        self.assertNotIn("unfinished", str(result))
        self.assertTrue(result["shortened"])


class EvidenceLimits(unittest.TestCase):
    def test_silence_is_not_implied_by_worry(self):
        import inference_check as check

        line = "You kept it to yourself."
        self.assertTrue(check.unsupported_reassurance(line, "I was worried."))
        self.assertFalse(check.unsupported_reassurance(line, "I kept it to myself."))
        self.assertFalse(
            check.unsupported_reassurance("If you kept it to yourself, that is different.", "I was worried.")
        )
        self.assertTrue(
            check.unsupported_reassurance(
                "She quit because of timing, not because of you.", "She mentioned a clash."
            )
        )
