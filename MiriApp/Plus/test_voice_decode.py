"""Verify speculative English transcription routing without microphone access."""
import unittest
from types import SimpleNamespace
from unittest.mock import Mock,patch
import acoustic


class Decode(unittest.TestCase):
    def sample(self, language, confidence, seconds=2):
        model=Mock()
        def result(_samples,**kw):
            p=confidence if kw["beam_size"]==1 else -.17
            return [SimpleNamespace(text="Miri, hello.",avg_logprob=p,no_speech_prob=.01)], SimpleNamespace(language=language)
        model.transcribe.side_effect=result
        with patch.object(acoustic,"stt",model):
            acoustic.room(bytes([0,32])*16000*seconds,language,"/room-pcm")
        return [c.kwargs["beam_size"] for c in model.transcribe.call_args_list]

    def test_confidence(self):
        self.assertEqual(self.sample("en",-.1),[1])
        self.assertEqual(self.sample("en",-.6),[1,3])
        self.assertEqual(self.sample("en",-.1,11),[3])
        for hint in ("auto","hi","ml"):
            self.assertEqual(self.sample(hint,-.1),[3])
