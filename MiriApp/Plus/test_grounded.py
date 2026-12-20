"""Offline tools-only regression suite. No model calls or real vault."""
from unittest import TestCase
from mirilm.grounded import resolve
from mirilm.bench import CASES
from mirilm.v2_data import EXTRA


class Grounding(TestCase):
    def test_tool_coverage(self):
        for (_, (q, follow)), (a, b) in zip(CASES + EXTRA, [
                ("9 minutes", "7 minutes"), ("Pebble", "blue"),
                ("proud", None), ("630.00", "7.50"), ("Tuesday", "Room 12"),
                ("guilty", None), ("180.00", "165.00")]):
            self.assertIn(a, resolve(q)["answer"])
            result = resolve(follow, q)
            if b:
                self.assertIn(b, result["answer"])
                self.assertIn(q, result["sources"])
            else:
                self.assertFalse(result)

    def test_new_numbers(self):
        q="We have 60 minutes. Prep takes 10 minutes. Divide the rest into 4 equal sessions."
        self.assertIn("12 minutes 30 seconds", resolve(q)["answer"])
        self.assertIn("10 minutes", resolve("10 fewer minutes", q)["answer"])
        self.assertIn("15 minutes", resolve("10 more minutes", q)["answer"])
        self.assertFalse(resolve("10 more minutes", "Please give me advice"))
        self.assertFalse(resolve(q+" But the last session is shorter."))
        self.assertIn("71.40", resolve("Apply 15% off 80 and add 5% tax.")["answer"])
        self.assertFalse(resolve("Apply 150% off 80 and add 5% tax."))
        q="I have ₹500. I spent ₹50 on lunch and split the rest over 3 days."
        self.assertIn("150.00", resolve(q)["answer"])
        self.assertIn("145.00", resolve("I spent 15 more on lunch.",q)["answer"])
        self.assertFalse(resolve("I spent 15 more on clothes.",q))
        self.assertFalse(resolve("I spent 15 more on lunch. Same 2 days.",q))

    def test_user_sources(self):
        note="My wallet is green."
        self.assertEqual(resolve("What colour is my wallet?", records=[note])["sources"],[note])
        self.assertFalse(resolve("What colour is my wallet?"))
        self.assertFalse(resolve("What colour is it?", "How is your day?", [note]))
        self.assertFalse(resolve("Which laptop should I buy?", records=[note]))
        self.assertFalse(resolve("Please set a reminder for tomorrow."))

    def test_private_client(self):
        from mirilm.hosted_bench import with_tools
        from unittest.mock import Mock
        client=Mock()
        notes=["My laptop is silver."]
        answer=with_tools(client,"What color is my laptop?",[],notes)
        self.assertIn("silver",answer["answer"])
        client.predict.assert_not_called()
        client.predict.return_value="Example answer"
        reply=with_tools(client,"Explain a solar eclipse.",[],notes)
        self.assertEqual(reply["route"],"private model")
        client.predict.assert_called_once_with("Explain a solar eclipse.","[]",api_name="/answer")

    def test_additional_wording(self):
        for q, prior, answer in [
            ("What's my backpack's colour?", "My backpack is yellow.", "yellow"),
            ("What colour is my robot?", "My robot is teal.", "teal"),
            ("Who is the teacher for my music lesson?", "My music lesson is on Friday in room 8 with Tara.", "Tara"),
            ("When did I buy my phone?", "I bought my phone on 2025-10-23.", "2025-10-23"),
            ("I have 85 minutes. Preparation takes 7 minutes. Divide the remaining time into six equal sessions.", "", "13 minutes"),
            ("Split 90 minutes into 3 after 15 minutes of setup.", "", "25 minutes"),
            ("I spent 30 more on books.", "I have 630 rupees. I spent 100 on books and split the rest over 5 days.", "100.00"),
            ("Apply 17.5% off 120 and add 8% tax.", "", "106.92"),
            ("I'm feeling worried and lonely. No tips.", "", "worried and lonely"),
            ("Main khush hoon aur mujhe ghabrahat ho rahi hai. Bas suno.", "", "happy and nervous")]:
            self.assertIn(answer,resolve(q,prior)["answer"])
        self.assertFalse(resolve("She feels lonely and sad. Just listen."))
        self.assertFalse(resolve("Which room is my class in?", "I never said where it was."))
