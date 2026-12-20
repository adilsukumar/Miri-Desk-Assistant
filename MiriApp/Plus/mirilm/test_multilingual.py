import unittest
from empathy import respond
from recall_tools import recall


class Multilingual(unittest.TestCase):
    def test_cross_script(self):
        for fact, query, answer in [
            ("എന്റെ ബാഗ് നീലയാണ്.", "मेरे बैग का रंग क्या है?", "blue"),
            ("मेरा बैग हरा है।", "എന്റെ ബാഗിന്റെ നിറം എന്താണ്?", "green"),
            ("என் பை சிவப்பு.", "আমার ব্যাগের রং কী?", "red"),
            ("నా బ్యాగ్ నీలం.", "ನನ್ನ ಬ್ಯಾಗ್ ಬಣ್ಣ ಯಾವುದು?", "blue"),
            ("আমার ব্যাগ সাদা।", "என் பையின் நிறம் என்ன?", "white"),
            ("ನನ್ನ ಬ್ಯಾಗ್ ಕಪ್ಪು.", "నా బ్యాగ్ రంగు ఏమిటి?", "black"),
            ("Mera bag peela hai.", "What colour is my bag?", "yellow"),
            ("I call my guitar Luna.", "मेरे गिटार का नाम क्या है?", "Luna"),
        ]:
            with self.subTest(fact=fact):
                result = recall(query, "", ["My laptop is purple.", fact])
                self.assertEqual(result["sources"], [fact])
                self.assertIn(answer, result["answer"])

    def test_uncertain(self):
        query = "मेरे बैग का रंग क्या है?"
        for fact in ["उसका बैग हरा है।", "मेरा बैग हरा नहीं है।", "मेरा बैग हरा है?", "If my bag is green."]:
            self.assertIsNone(recall(query, "", [fact]))
        notes = ["मेरा बैग हरा है।", "My bag is blue."]
        self.assertIn("conflicting", recall(query, "", notes)["answer"])
        fix = "Correction: मेरा बैग हरा है।"
        self.assertEqual(recall(query, "", [fix, *notes])["sources"], [fix])

    def test_subject_boundaries(self):
        notes = ["My cycle is red.", "My bike is blue."]
        self.assertIn("red", recall("मेरी साइकिल का रंग क्या है?", "", notes)["answer"])
        self.assertIsNone(recall("What colour is Maya's bike?", "", notes))
        self.assertIsNone(recall("Where can I buy my bike?", "", notes))
        self.assertIn("don't know", recall("Where did I buy my bike?", "", notes)["answer"])

    def test_followup(self):
        first = "I renamed my green ukulele from Lime to Clover. What do I call it now?"
        self.assertIn("Clover", recall(first, "", [])["answer"])
        query = "Which colour is it, and where did I buy it? Don't guess."
        second = recall(query, first, [])
        self.assertIn("green", second["answer"])
        self.assertIn("don't know the purchase location", second["answer"])
        rows = ["I bought my ukulele in Kochi.", "I bought my ukulele on June 2."]
        result = recall("When and where did I buy my ukulele?", "", rows)
        self.assertIn("Kochi", result["answer"])
        self.assertIn("June 2", result["answer"])

    def test_listen(self):
        for text in [
            "എനിക്ക് സന്തോഷവും പേടിയുമുണ്ട്. വെറുതെ കേൾക്കൂ.",
            "ನನಗೆ ಖುಷಿ ಮತ್ತು ಭಯ ಇದೆ. ಸುಮ್ಮನೆ ಕೇಳು.",
            "எனக்கு சந்தோஷம் ஆனால் பயம் இருக்கு. சும்மா கேளு.",
            "నాకు సంతోషం కానీ భయం ఉంది. కేవలం విను.",
            "আমি খুশি কিন্তু ভয় লাগছে। শুধু শোনো।",
            "मला आनंद आणि भीती आहे. फक्त ऐक.",
            "મને આનંદ અને ડર છે. માત્ર સાંભળ.",
            "Enikku santhosham pakshe pedi undu. Veruthe kelkku.",
        ]:
            with self.subTest(text=text):
                result = respond(text)
                self.assertIn("happy and scared", result["answer"])
                self.assertEqual(respond("രണ്ടും പറയൂ", text)["sources"], [text])
        self.assertIn("tired", respond("എനിക്ക് ക്ഷീണമുണ്ട്. ഒന്ന് കേൾക്കൂ.")["answer"])

    def test_single(self):
        for text in ["I feel scared. Just listen.", "मुझे डर लग रहा है। बस सुनो।",
                     "Mujhe dar lag raha hai. Bas suno."]:
            self.assertIn("scared", respond(text)["answer"])

    def test_defer(self):
        for text in ["അവന് പേടിയുണ്ട്. വെറുതെ കേൾക്കൂ.", "എനിക്ക് പേടി ഇല്ല. വെറുതെ കേൾക്കൂ.",
                     "எனக்கு பயம் இல்லை. சும்மா கேளு.", "I am tired, my coworker is excited. Just listen.",
                     "I'm excited and nervous. Just listen. I feel unsafe."]:
            self.assertIsNone(respond(text))
