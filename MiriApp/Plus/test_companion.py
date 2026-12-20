"""Exercise fallbacks without spending quota or using real conversations."""
import unittest
from unittest.mock import patch
import adil
import cloud
import companion
import free_reference


class Companion(unittest.TestCase):
    def test_specific_comfort(self):
        answer = companion.support("I studied for hours and failed my exam. Just listen.", name="Asha")
        self.assertTrue(answer["answer"].startswith("Asha, it hurts"))
        self.assertIn("preparing", answer["details"])
        self.assertNotIn("pick one", answer["details"])
        self.assertFalse(companion.support("I'm so tired", depth="brief")["details"])
        self.assertIn("painting", companion.support("I finished my painting")["answer"])

    def test_no_guessing(self):
        for text in ("My test failed in Python", "I'm not worried", "I finally lost my keys",
                     "I miss my train", "I enjoy reading alone", "My friend is lonely",
                     "I'm sad, explain calculus", "What should I say to them?"):
            self.assertIsNone(companion.support(text), text)

    def test_draft(self):
        before = "My friends went out without me."
        answer = companion.support("What should I say to them?", before)
        self.assertEqual(answer["sources"], [before])
        self.assertIn("left out", answer["answer"])
        self.assertEqual(answer["kind"], "Draft")

    def test_topic(self):
        self.assertEqual(free_reference.topic("What is photosynthesis?"), "Photosynthesis")
        for text in ("What is my password?", "Explain our argument", "Define https://example.org",
                     "What is my name?", "Define sk-or-secret", "What is it?"):
            self.assertIsNone(free_reference.topic(text))

    @patch("adil.quota.status", return_value={"problem": "daily cap"})
    @patch("adil.free_reference.lookup", return_value={"spoken": "Plants."})
    def test_permissions(self, lookup, _):
        data = dict(text="What is photosynthesis?", model=adil.AUTO, cloud=True, fallback=True,
                    history=[dict(role="user", content="private")], facts=["private"])
        for changes in ({}, {"reference": True, "cloud": False}, {"reference": True, "fallback": False}):
            self.assertIn("problem", adil.reply({**data, **changes}, "sample"))
        lookup.assert_not_called()
        self.assertEqual(adil.reply(dict(data, reference=True), "")["spoken"], "Plants.")
        lookup.assert_called_once_with(data["text"])

    @patch("adil.call")
    def test_new_account_error_skips_more_router_calls(self, call):
        call.side_effect = [{"problem": "Check your OpenRouter key."}, {"spoken": "ok"}]
        routes = ["a/free", "b/free", cloud.PUBLIC[0]]
        result = adil.live_answer({"public": True}, "fake", None, "general", routes)
        self.assertEqual(result["attempted"], [routes[0], routes[2]])

    @patch("adil.free_reference.lookup")
    @patch("adil.call")
    def test_no_second_voice(self, call, lookup):
        def interrupted(d, key, model, emit):
            emit({"partial": {"spoken": "First words"}})
            return {"problem": "disconnected"}
        call.side_effect = interrupted
        data = dict(text="Define energy", fallback=True, reference=True)
        with patch.dict(adil.first_words, {}):
            result = adil.live_answer(data, "sample", lambda e: None, "general", ["a", "b"])
        self.assertTrue(result["partialSent"])
        lookup.assert_not_called()
        self.assertEqual(call.call_count, 1)
