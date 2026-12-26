import unittest
from unittest.mock import patch
import adil
from draft_guard import check_offer

PROMPT = "കഥയുടെ റെക്കോർഡിങ് പിന്നീട് കേൾക്കാമോ എന്ന് ചോദിക്കാൻ ഒരു ചെറിയ സന്ദേശം എഴുതൂ."


class DraftGuard(unittest.TestCase):
    def test_roles(self):
        for bad in ["Can I hear the recording?", "It's about Ram. Would you like to listen?",
                    "Please send me the recording.", "Will the recording be available afterwards?"]:
            self.assertFalse(check_offer(PROMPT, dict(spoken=bad)))
        self.assertTrue(check_offer("എനിക്ക് കേൾക്കാമോ എന്ന് ചോദിക്കാൻ റെക്കോർഡിങ്",dict(spoken="Can I hear it?")))
        answer=dict(spoken="Here's a message:",details='"Would you like to listen later?"\n\nNeed edits?')
        self.assertTrue(check_offer(PROMPT,answer))
        self.assertEqual(answer,dict(spoken="Would you like to listen later?",details=""))

    def test_signature(self):
        answer=dict(spoken="Hi,",details="Would you like to listen later?\n\nMiri")
        self.assertTrue(check_offer(PROMPT,answer))
        self.assertEqual(answer["details"],"Would you like to listen later?")

    @patch("adil.cloud.reply")
    def test_no_early_audio(self, reply):
        def generate(d,key,emit):
            emit({"partial":{"spoken":"Can I hear it?"}})
            return dict(spoken="Can I hear it?",details="")
        reply.side_effect=generate
        events=[]
        self.assertIn('problem',adil.call(dict(text=PROMPT),'','test',events.append))
        self.assertFalse(events)
