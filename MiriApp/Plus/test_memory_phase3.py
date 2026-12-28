"""Synthetic cross-session tests for the cloud sharing boundary."""
import json
import unittest
import cloud
import blockrun

class MemoryBoundary(unittest.TestCase):
    def test_emotional_context_is_conditional(self):
        data=dict(model=cloud.MODELS[1],cloud=True,text="I'm nervous about the Opal relay again.",
                  history=[],facts=["I was worried about the Opal relay. I promised Nivi we'd cross together."])
        for allowed in (True,False):
            payload=cloud.payload(dict(data,memory=allowed))
            system,message=[e['content'] for e in payload['messages']]
            self.assertNotIn("Nivi",system)
            self.assertEqual("Nivi" in message,allowed)
            self.assertEqual("earlier note clearly" in system,allowed)
        backup=blockrun.payload(dict(data,memory=True,model=blockrun.MODELS[0],block=True,fallback=True))
        self.assertNotIn("Nivi",json.dumps(backup))

    def test_no_automatic_reference_for_unrelated_task(self):
        body=cloud.payload(dict(cloud=True,model=cloud.MODELS[1],text="Explain recursion.",memory=True,facts=["old note"]))
        self.assertNotIn("earlier note clearly",body['messages'][0]['content'])
