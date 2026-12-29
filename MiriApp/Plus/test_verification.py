import unittest
from unittest.mock import patch

import adil
import comfort
import reasoning
import verification
from phase4.probes import QUESTIONS


def user(s):
    return {"role": "user", "content": s}


class Checks(unittest.TestCase):
    def test_new_speed_pairs(self):
        for first, second in [(17, 51), (12, 36), (9, 24), (100, 20)]:
            q = f"Equal distances at {first} and {second} km/h. What is the average speed?"
            answer = reasoning.resolve(q)
            self.assertIn(
                f"{2 * first * second / (first + second):.2f}".rstrip("0").rstrip("."), answer["answer"]
            )
            turn = "What if we spend equal time instead?"
            self.assertIn(
                f"{(first + second) / 2:g} kilometers", reasoning.resolve(turn, [user(q)])["answer"]
            )
            self.assertIsNone(reasoning.resolve(turn, [user(q), user("")]))
            self.assertIsNone(reasoning.resolve(q + " Plus an extra stop of 15 minutes."))
            self.assertEqual(
                reasoning.resolve(q.replace("Equal distances", "Travel"))["kind"], "Clarification"
            )

    def test_changed_speed(self):
        result = reasoning.resolve(QUESTIONS[2], list(map(user, QUESTIONS[:2])))
        for value in ("26.67", "30 kilometers"):
            self.assertIn(value, result["answer"])
        self.assertIsNone(reasoning.resolve(QUESTIONS[2], [user(QUESTIONS[1])]))

    def test_reference_provenance(self):
        for question, number in zip(QUESTIONS[3:6], ("Venus", "243", "117")):
            source = reasoning.resolve(question)
            self.assertIn(number, source["answer"])
            self.assertTrue(source["source"].startswith("https://science.nasa.gov/"))
        self.assertIn("176", reasoning.resolve("How long is a solar day on Mercury?")["answer"])
        for q in (
            "Why does Mercury orbit the Sun?",
            "Write a story about a solar day on Venus.",
            "Is Venus the hottest planet in the universe?",
        ):
            self.assertIsNone(reasoning.resolve(q))

    def test_offline_directory(self):
        for place, city in (
            ("Kenya", "Nairobi"),
            ("France", "Paris"),
            ("India", "New Delhi"),
            ("Canada", "Ottawa"),
        ):
            result = reasoning.resolve(f"Is Rome the capital of {place}?")
            self.assertIn(city, result["answer"])
            self.assertIn("api.worldbank.org", result["source"])
        for q in (
            "What was the capital of India in 1800?",
            "What is the capital of Atlantis?",
            "What is the capital of India and Nepal?",
        ):
            self.assertIsNone(reasoning.resolve(q))

    @patch("free_reference.lookup")
    def test_lookup_limits(self, lookup):
        for text in (
            "Look up my password",
            "Verify our address",
            "Look up private data",
            "Verify my sister's name",
        ):
            self.assertEqual(verification.reference(text, True)["task"], "Unverified")
        self.assertEqual(verification.reference("Look up momentum", False)["task"], "Unverified")
        lookup.assert_not_called()
        lookup.return_value = None
        answer = adil.reply(
            {
                "text": "Look up momentum",
                "cloud": True,
                "model": adil.AUTO,
                "reference": True,
                "fallback": True,
                "context": True,
                "history": [user("My code is 1234.")],
            },
            "",
        )
        lookup.assert_called_once_with("What is momentum")
        self.assertEqual(answer["task"], "Unverified")

    def test_changing_values(self):
        self.assertEqual(reasoning.resolve("What is today's exchange rate?")["kind"], "Unverified")
        self.assertIsNone(reasoning.resolve("Explain how the exchange rate affects local prices today."))

    @patch("adil.quota.status", return_value={})
    @patch("adil.cloud.reply")
    def test_long_history_retry(self, reply, status):
        history = [user("The venue is Birch Park.")] + [user("We can bring a snack.") for _ in range(8)]
        history += [
            user("Correction, the venue is Silver Court."),
            {"role": "assistant", "content": "No, the venue is Birch Park."},
        ]
        events = []
        answers = iter(["It is at Birch Park.", "It is at Silver Court."])

        def stream(d, key, emit):
            result = {"spoken": next(answers), "details": ""}
            emit({"partial": result})
            return result

        reply.side_effect = stream
        answer = adil.live_answer(
            {"text": "Where are we meeting?", "context": True, "history": history},
            "test",
            events.append,
            "test",
            ["a", "b"],
        )
        self.assertIn("Silver Court", answer["spoken"])
        self.assertNotIn("Birch Park", str(events))
        self.assertEqual(
            verification.revisions(history, "Correction, the venue is Birch Park."),
            [("venue", "silver court", "birch park")],
        )

    def test_unsupported_story(self):
        history = list(map(user, QUESTIONS[6:8]))
        draft = {"spoken": "Thank you for my ticket. See you soon.", "details": "no extra detail needed"}
        verification.clean_held(draft, QUESTIONS[8], history, True, False)
        self.assertEqual(draft, {"spoken": "Thank you for my ticket.", "details": ""})
        self.assertTrue(
            verification.unsupported_return(
                {"spoken": "Glad you got the camera back."},
                "Write a note.",
                [user("She lent the camera to Sam.")],
            )
        )
        answer = {
            "spoken": "Both feelings can be real at once, especially when someone you care about made that choice.",
            "details": "The goodbye must have been the hardest part.",
        }
        self.assertTrue(comfort.grounded_reflection(answer, QUESTIONS[6], []))
        self.assertEqual(answer["details"], "")

    @patch("free_reference.lookup")
    def test_subject_only_and_no_partial_matches(self, lookup):
        lookup.return_value = {
            "spoken": "Japan is an island country in East Asia.",
            "details": "",
            "source": "https://en.wikipedia.org/wiki/Japan",
        }
        for claim, task in [
            ("an island country", "Reference check"),
            ("an island", "Unverified"),
            ("a continent", "Unverified"),
        ]:
            answer = verification.reference(f"Verify that Japan is {claim}.", True)
            self.assertEqual(answer["task"], task)
            lookup.assert_called_with("What is Japan")
        lookup.return_value["spoken"] = "Japan is not a continent."
        self.assertEqual(
            verification.reference("Verify that Japan is a continent.", True)["task"], "Unverified"
        )

    def test_draft_focus_and_listening(self):
        draft = {
            "spoken": "Thanks for the ticket. Your savings mean a lot. I hope he returns it.",
            "details": "",
        }
        verification.clean_held(draft, QUESTIONS[8], [], True, False)
        self.assertNotIn("returns", draft["spoken"])
        response = {
            "spoken": "Oh, okay. You still feel bad about the cost.",
            "details": "He has the loan coming back. It makes sense to have two feelings about one act of kindness.",
        }
        verification.clean_held(response, QUESTIONS[7], [], False, True)
        self.assertTrue(comfort.grounded_reflection(response, QUESTIONS[7], []))
        self.assertNotIn("coming back", str(response))
        self.assertTrue(response["spoken"].startswith("You still"))

    def test_reserve_fallback_time_after_timeout(self):
        health = adil.route_health
        model = adil.cloud.MODELS[1]
        with patch.dict(health._data, {}, clear=True):
            health.finish(model, health.start(model), {"timeout": True, "problem": "timed out"})
            self.assertTrue(health.recently_timed_out(model))
            windows = []

            def capture(request, key, route, emit):
                windows.append(request["_firstDeadline"] - adil.time.monotonic())
                return {"problem": "timeout"} if route == model else {"spoken": "It worked.", "details": ""}

            with patch("adil.call", side_effect=capture), patch("adil.quota.status", return_value={}):
                result = adil.live_answer(
                    {"text": "Draft a message", "answerBudgetMs": 8500},
                    "test",
                    lambda _: None,
                    "writing",
                    [model, "freeai:auto"],
                )
            self.assertLessEqual(windows[0], 3.2)
            self.assertEqual(result["spoken"], "It worked.")
            health.finish(model, health.start(model), {"spoken": "Recovered"})
            self.assertFalse(health.recently_timed_out(model))

    @patch("adil.cloud.reply")
    def test_complete_listening_sentences_only_on_timeout(self, reply):
        events = []
        intro = "You feel grateful for the ticket and guilty about what your brother gave up."
        more = "Those feelings can sit side by side. You can be glad he was there for you and still wish it had been easier for him."

        def partial(d, key, emit):
            emit({"partial": {"introComplete": True, "spoken": intro, "details": more + " I wonder if"}})
            self.assertFalse(events)
            return {"timeout": True, "problem": "Provider did not answer in time."}

        reply.side_effect = partial
        data = {"text": QUESTIONS[6]}
        answer = adil.call(data, "", "test", events.append)
        self.assertTrue(answer["shortened"])
        self.assertEqual(answer["details"], more)
        self.assertNotIn("wonder", str(events))
        events.clear()
        reply.side_effect = None
        reply.return_value = {"problem": "Incomplete answer. Try a narrower question."}
        self.assertIn("problem", adil.call(data, "", "test", events.append))
        self.assertEqual(events, [])
        self.assertIsNone(comfort.complete_reflection({"spoken": intro, "details": more}, data["text"], []))
        self.assertIsNone(
            comfort.complete_reflection(
                {"introComplete": True, "spoken": intro, "details": more},
                data["text"] + " I need medical advice.",
                [],
            )
        )

    def test_all_directory_labels_round_trip(self):
        index = verification.directory()["entries"]
        self.assertGreater(len(index), 175)
        for code, (country, city) in index.items():
            with self.subTest(country=country):
                answer = verification.capital(f"What is the capital of {country}?")
                self.assertIn(city, answer[0])
                self.assertIn("/" + code + "?", answer[2])
        self.assertIsNone(verification.capital("What is the capital of Congo?"))
        self.assertIsNone(verification.capital("What is the capital of France, Germany and Peru?"))
        self.assertIn("Canberra", verification.capital(QUESTIONS[9])[0])

    def test_payment_is_not_repayment(self):
        reply = {"spoken": "She lent it to her friend, then paid you back with her savings."}
        verification.clean_held(reply, "Correction. She paid for my fare with savings.", [], False, True)
        self.assertIn("paid for your fare", reply["spoken"])
        for text in (
            "She paid for my fare with savings. She also repaid me.",
            "He paid for my fare with savings.",
        ):
            original = "She paid you back."
            reply = {"spoken": original}
            verification.clean_held(reply, text, [], False, True)
            self.assertEqual(original, reply["spoken"])
