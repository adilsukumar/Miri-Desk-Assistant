import unittest
from pathlib import Path
import tempfile
import chat_settings
import slot_math


class Checks(unittest.TestCase):
    def test_settings(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"chat.json"
            flags=dict.fromkeys(chat_settings.FLAGS,True)
            flags["horde"]=False
            chat_settings.save(path,flags)
            self.assertEqual(chat_settings.load(path),flags)
            for bad in [dict(flags,secret="ignored"),dict(flags,horde=1),{}]:
                with self.assertRaises(ValueError):chat_settings.save(path,bad)
            path.write_text("{")
            self.assertFalse(any(chat_settings.load(path).values()))
            self.assertIsNone(chat_settings.load(None))

    def test_schedule(self):
        q="12 members. Each person gets three minutes to speak. We have 40 minutes in total. Is there enough time?"
        self.assertEqual(slot_math.slots(q,[]),(12,3,40,4))
        previous=[dict(role="user",content=q),dict(role="assistant",content="Fourteen minutes.")]
        new="Two people cannot come. How much time is left?"
        result=slot_math.slots(new,previous)
        self.assertEqual(result,(10,3,40,10))
        self.assertFalse(slot_math.matches(dict(spoken="Fourteen minutes."),result))
        self.assertTrue(slot_math.matches(dict(spoken="Ten minutes left."),result))
        self.assertIsNone(slot_math.slots(new,[]))
        self.assertIsNone(slot_math.slots(q+" Plus a break.",[]))
        self.assertEqual(slot_math.slots("17 speakers, 4 minutes each, sixty minutes in total.",[]), (17,4,60,-8))
