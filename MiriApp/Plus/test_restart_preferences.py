import unittest

import adil
import adil_dialogue


class RestartPreferences(unittest.TestCase):
    def test_one_support_action(self):
        for suffix in [", then pick one.", " and set the rest aside.", ". Next, choose a task."]:
            response=dict(spoken="Write down your worries"+suffix,details="Then pick one.")
            adil.first_action(response)
            self.assertEqual(response,dict(spoken="Write down your worries.",details=""))

    def test_preserve_qualifiers(self):
        response=dict(spoken="Take a short walk if comfortable, then rest.",details="Check first.")
        original=response.copy()
        adil.first_action(response)
        self.assertEqual(original,response)

    def test_relative_is_not_the_speaker(self):
        self.assertTrue(adil_dialogue.introduction("My cousin’s name is Sana."))
        self.assertFalse(adil_dialogue.introduction("My cousin’s name is Sana. What should I write?"))
        self.assertIn("sender",adil_dialogue.voice_style({"text":"Write a tiny invitation for Sana."}))
