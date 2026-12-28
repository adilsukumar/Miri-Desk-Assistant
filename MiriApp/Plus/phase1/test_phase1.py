import unittest
from unittest.mock import patch
import run
from suite import rounds,labels

class SuiteTests(unittest.TestCase):
    def test_questions(self):
        self.assertEqual(len(rounds),6)
        for q in rounds:
            self.assertEqual(list(run.parse(q)),list(labels))
        self.assertNotIn("Birch Room",rounds[0])
        self.assertIn("Birch Room",rounds[3])

    def test_missing_and_duplicate(self):
        self.assertEqual(run.parse("A|a\nB|b\nB|b again\nD|d"),{"A":"a","D":"d"})
        self.assertEqual(run.parse("A|line one\nline two"),{"A":"line one\nline two"})

    @patch("run.http.client.HTTPSConnection")
    def test_never_send_openrouter_key_elsewhere_or_to_paid_model(self,client):
        with self.assertRaises(ValueError):run.send("example.org","/","model:free",[],"fake")
        with self.assertRaises(ValueError):run.send("openrouter.ai","/","model",[],"fake")
        client.assert_not_called()
