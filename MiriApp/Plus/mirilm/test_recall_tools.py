import unittest

from recall_tools import recall
from bench import CASES
from v2_data import EXTRA


class RecallTools(unittest.TestCase):
    def test_benchmark(self):
        for _, (first, next_turn), answer, known, missing in (
            (*CASES[1], "Pebble", "blue", "purchase date"),
            (*EXTRA[0], "Tuesday", "Room 12", "teacher's name"),
        ):
            self.assertIn(answer, recall(first, "", [])["answer"])
            reply = recall(next_turn, first, [first])
            self.assertIn(known, reply["answer"])
            self.assertIn("don't know the " + missing, reply["answer"])
            self.assertEqual(reply["sources"], [first])

    def test_explicit_archive(self):
        note = "I named my purple guitar Wave."
        date = "I bought my guitar on June 8, 2020."
        result = recall("What color is Wave and when did I buy my guitar?", "", [note, date])
        self.assertIn("purple", result["answer"])
        self.assertIn("June 8, 2020", result["answer"])
        self.assertEqual(result["sources"], [note, date])
        self.assertIsNone(recall("What colour is Wave?", "", []))

    def test_conflicts_and_corrections(self):
        notes = ["My camera is black.", "My camera is blue."]
        q = "What color is my camera?"
        self.assertIn("conflicting", recall(q, "", notes)["answer"])
        fix = "Correction: my camera is red."
        reply = recall(q, "", [fix, *notes])
        self.assertIn("red", reply["answer"])
        self.assertEqual(reply["sources"], [fix])

    def test_no_unrelated_recall(self):
        note = "My laptop is green."
        for previous in ("", "I like music.", "My phone is white. My laptop is green."):
            self.assertIsNone(recall("What colour is it?", previous, [note]))
        for query in ("What colour should my laptop be?", "What colour is her laptop?",
                      "What colour is my phone?", "What day is it?", "What if my laptop is red?"):
            self.assertIsNone(recall(query, note, [note]))
        for invalid in ("If my laptop is purple.", "My laptop is purple? No.", "My laptop isn't red."):
            self.assertIsNone(recall("What colour is my laptop?", "", [invalid]))

    def test_class(self):
        note = "My coding class is on Monday in room 45 with Sam."
        result = recall("Which room was it in, and who was the teacher?", note, [])
        self.assertIn("45", result["answer"])
        self.assertIn("Sam", result["answer"])


if __name__ == "__main__":
    unittest.main()
