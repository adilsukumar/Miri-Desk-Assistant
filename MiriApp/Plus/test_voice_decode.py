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
        with patch.object(acoustic,"stt",model), patch.object(acoustic,"load_indic",return_value=None):
            acoustic.room(bytes([0,32])*16000*seconds,language,"/room-pcm")
        return [c.kwargs["beam_size"] for c in model.transcribe.call_args_list]

    def test_confidence(self):
        self.assertEqual(self.sample("en",-.1),[1])
        self.assertEqual(self.sample("en",-.6),[1,3])
        self.assertEqual(self.sample("en",-.1,11),[3])
        for hint in ("auto","hi","ml"):
            self.assertEqual(self.sample(hint,-.1),[3])

    def test_indic_routing(self):
        model=Mock()
        model.detect_language.return_value=("ml",.97,[])
        def segment(text,score=-.25):
            return [SimpleNamespace(text=text,avg_logprob=score,no_speech_prob=.01)],None
        data=bytes([0,32])*32000
        with patch.object(acoustic,"stt",Mock()),patch.object(acoustic,"indic",model):
            model.transcribe.side_effect=[segment("Meery, I am scared.")]
            result=acoustic.room(data,"auto","/room-pcm")
            self.assertEqual(result,dict(text="Miri, I am scared.",language="ml",translated=True))
            self.assertEqual(model.transcribe.call_args.kwargs["task"],"translate")
            model.transcribe.side_effect=[segment("Write a message."),segment("Miri, ab")]
            self.assertEqual(acoustic.room(data,"hi","/room-pcm")["text"],"Miri, Write a message.")
            model.transcribe.side_effect=[segment("Write a message."),segment("Ab"),segment("Ab ek")]
            self.assertEqual(acoustic.room(data,"hi","/room-pcm")["text"],"Write a message.")
            model.transcribe.side_effect=[segment("Miri, hello.",-1.5)]
            self.assertEqual(acoustic.room(data,"ml","/room-pcm")["text"],"")
