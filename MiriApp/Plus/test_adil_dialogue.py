"""Offline checks for Adil's turn-specific instructions and routing."""
import json
import unittest
from unittest.mock import patch

import adil
import adil_dialogue
import cloud


class Dialogue(unittest.TestCase):
    def prompt(self, text, **options):
        request = dict(model=cloud.MODELS[1], text=text, cloud=True, **options)
        system, user = cloud.payload(request)["messages"]
        return system["content"], json.loads(user["content"])

    def test_sensitive_follow_up_uses_only_permitted_user_history(self):
        line = "My sister was rejected. canary-111"
        for allowed, role in ((True,"user"), (False,"user"), (True,"assistant")):
            system, user = self.prompt("Write her a message.", context=allowed,
                                       history=[dict(role=role,content=line)])
            self.assertEqual("avoid congratulations" in system, allowed and role=="user")
            self.assertNotIn("canary-111",system)
            self.assertEqual("history" in user,allowed)

    def test_switch_to_draft_and_edit(self):
        old = [dict(role="user",content="My friend lost her job. Just listen."),
               dict(role="user",content="Write a short note to her.")]
        for q in ("Write her a message.", "Make it warmer."):
            system,_ = self.prompt(q,style="listen",context=True,history=old)
            self.assertIn("ready-to-send",system)
            self.assertIn("avoid congratulations",system)
            self.assertNotIn("Listen in this turn",system)
        self.assertNotIn("ready-to-send",self.prompt("Make it warmer.",context=False,history=old)[0])

    def test_spoken_draft_request(self):
        for q in ("Turn that into one gentle sentence I can send her.",
                  "Give me a line I could say to my manager."):
            self.assertIn("ready-to-send",self.prompt(q)[0])

    def test_avoid_false_drafting(self):
        for q in ("Don't write a message. Just listen.", "Write code for an error message.",
                  "Translate ‘just listen’ to French.", "How many words are in this text?"):
            self.assertNotIn("ready-to-send",self.prompt(q)[0])
        self.assertNotIn("Listen in this turn",self.prompt("Translate ‘just listen’ to French.")[0])

    def test_boundary_and_change_of_mind(self):
        for cue in ("bas suno", "बस सुनो", "വെറുതെ കേൾക്കൂ", "சும்மா கேளு", "শুধু শোন"):
            self.assertIn("Listen in this turn", self.prompt(cue)[0])
            self.assertEqual(adil.task_for(dict(text="I was nervous the entire time. "+cue)),"support")
        for q in ("What can I do now?", "Ab kya karun?"):
            self.assertIn("practical help now",self.prompt(q,style="listen")[0])
        self.assertIn("clarification",self.prompt("Mera matlab, I missed thanking them.")[0])

    def test_fast_personal_writing_only(self):
        with patch.object(adil,"ranking",return_value=[cloud.MODELS[0],cloud.MODELS[1]]), \
                patch.object(adil.quota,"status",return_value=None):
            def first(q):
                return adil.routes(dict(text=q,_quick=True),"dummy","writing")[0]
            self.assertEqual(first("Write a note to my sister."),cloud.MODELS[1])
            self.assertEqual(first("Write a short story."),cloud.MODELS[0])
        self.assertFalse(adil_dialogue.personal_turn(dict(text="Make it warmer.", context=False,
            history=[dict(role="user",content="Write a note to my sister.")])))

    def test_explicit_exclusions(self):
        terms=adil_dialogue.exclusions("Make it warmer and leave out the internship and my grade.")
        self.assertEqual(terms,("internship","grade"))
        self.assertTrue(adil_dialogue.violates(dict(spoken="An INTERNSHIP!",details=""),terms))
        self.assertFalse(adil_dialogue.violates(dict(spoken="An upgrade",details=""),terms))
        self.assertEqual(adil_dialogue.exclusions("Write a note without mentioning ‘New York’."),("new york",))
        self.assertFalse(adil_dialogue.exclusions("Explain how to remove a wheel."))

    def test_excluded_material_does_not_prime_a_redraft(self):
        history=[dict(role="user",content="I got an internship."),
                 dict(role="user",content="Write a short message to my sister."),
                 dict(role="assistant",content="An older draft.")]
        _,body=self.prompt("Leave out the internship.",context=True,history=history,
                           memory=True,facts=["My internship", "Prefer warm wording."])
        self.assertEqual(body["history"],[history[1]])
        self.assertEqual(body["notes"],["Prefer warm wording."])
        self.assertEqual(len(history),3)

    def test_follow_up_respects_scope(self):
        history=[dict(role="user",content="Write a note without mentioning rent.")]
        req=dict(text="Make it shorter.",context=True,history=history)
        self.assertEqual(adil_dialogue.draft_limits(req),("rent",))
        self.assertFalse(adil_dialogue.draft_limits(dict(req,context=False)))
        self.assertFalse(adil_dialogue.draft_limits(dict(req,text="Explain rent.")))
        history.append(dict(role="user",content="Explain the tides."))
        self.assertFalse(adil_dialogue.draft_limits(req))

    @patch("adil.cloud.reply")
    def test_no_leak_to_partial_or_final(self, provider):
        events=[]
        def send(d,key,emit):
            emit({"partial":{"spoken":"The internship"}})
            return dict(spoken="Hi!",details="You deserved the internship.",face="Calm")
        provider.side_effect=send
        req=dict(text="Make it warmer and omit the internship.")
        result=adil.call(req,"dummy","example",events.append)
        self.assertIn("problem",result)
        self.assertNotIn("internship",str(result))
        self.assertEqual(events,[])
        provider.side_effect=None
        provider.return_value=dict(spoken="Thinking of you.",details="",face="Calm")
        with patch.dict(adil.observations,{}):
            result=adil.call(req,"dummy","example",events.append)
        self.assertEqual(len(events),1)
        self.assertEqual(events[0]["partial"]["spoken"],result["spoken"])

if __name__=="__main__":
    unittest.main()
