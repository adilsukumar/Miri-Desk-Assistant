import unittest
from empathy import respond


class Listening(unittest.TestCase):
    def test_reflection(self):
        for text, words in [
            ("I'm proud but scared. Just listen.", ("proud", "scared")),
            ("Main khush hoon aur mujhe darr lag raha hai. Bas suno.", ("happy", "scared")),
            ("मैं खुश हूँ और मुझे डर लग रहा है। सिर्फ सुनो।", ("happy", "scared")),
            ("I got a new job. I'm nervous and excited. No advice.", ("nervous", "excited")),
        ]:
            result = respond(text)
            self.assertEqual(result["sources"], [])
            for word in words:
                self.assertIn(word, result["answer"])
            self.assertNotIn("?", result["answer"])

    def test_followup(self):
        prior = "I finished the marathon. I'm relieved and tired. Just listen."
        for text in ["Can you reflect that back?", "Tell me what I said I felt.", "Dono feelings batao.", "दोनों भावनाएँ बताओ।"]:
            self.assertEqual(respond(text, prior)["sources"], [prior])
            self.assertIsNone(respond(text, ""))
        for text in ["Give me one small step.", "Write a note for my coach.", "Tell me a joke."]:
            self.assertIsNone(respond(text, prior))

    def test_defer(self):
        for text in ["I'm proud and scared.", "My friend is happy and sad. Just listen.",
                     "I'm not happy but sad. Just listen.", "I'm sad but she is happy. Just listen.",
                     "I feel sad and lonely and unsafe. Just listen.",
                     "I feel worried and proud. Just listen. What now?",
                     "I'm scared and excited. Don't just listen.", "I felt excited yesterday but I am sad. Just listen.", "Just listen."]:
            self.assertIsNone(respond(text), text)


if __name__ == "__main__":
    unittest.main()
