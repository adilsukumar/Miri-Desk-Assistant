"""Offline regression checks for comfort selection and pre-speech grounding."""
import json
import unittest
from unittest.mock import patch
import adil, adil_dialogue, blockrun, cloud, comfort


class ComfortTests(unittest.TestCase):
    text="My uncle died in May. I found his bookmark. Just listen."

    def test_length_on_primary_and_backup(self):
        d=dict(text=self.text,cloud=True,model=cloud.MODELS[1])
        primary=cloud.payload(d)["messages"]
        other=blockrun.payload(dict(d,model=blockrun.MODELS[0],block=True,fallback=True))["messages"]
        self.assertIn("details",json.loads(primary[-1]["content"])["response_style"])
        for rows in [primary,other]:
            self.assertIn("130 words",rows[-1]["content"])
            self.assertNotIn("30 to 55",str(rows))
            self.assertNotIn("bookmark",rows[0]["content"])

    def test_short_or_specific_tasks(self):
        for text in ["One sentence please. I'm anxious.", "I'm nervous. Give me one line to say.",
                     "I feel lonely. Can you recommend a film?", "My phone died.",
                     "Translate 'just listen' to French.", "Now write an apology.",
                     "Did I tell you when my uncle died?", "My first proper dosa 😂",
                     "I'm anxious and in danger."]:
            self.assertFalse(adil_dialogue.response_request(dict(text=text),[]),text)
        self.assertFalse(adil_dialogue.response_request(dict(text=self.text,depth="brief"),[]))

    def test_followup_uses_only_permitted_user_history(self):
        d=dict(cloud=True,text="Can we stay with that a bit longer?",model=cloud.MODELS[1],
               history=[dict(role="user",content=self.text)])
        def sent():
            return json.loads(cloud.payload(d)["messages"][-1]["content"])
        self.assertNotIn("response_style",sent())
        d["context"]=True
        self.assertIn("response_style",sent())
        d["history"][0]["role"]="assistant"
        self.assertNotIn("response_style",sent())

    def test_corrections_and_switch_to_draft(self):
        t="I'm scared our friendship will change. No suggestions."
        self.assertTrue(adil_dialogue.listening(t))
        self.assertIn("conditional",adil_dialogue.attune(t))
        d=dict(text="Now write a one-sentence apology.",style="listen")
        self.assertEqual(adil_dialogue.plain_input(d,[dict(role="user",content=t)]),d["text"])

    def test_idiom_is_scoped(self):
        d=dict(text="I'm nervous about my recital. They keep saying I'll crush it.")
        self.assertIn("do really well",adil_dialogue.plain_input(d,[]))
        self.assertIn("crush it",d["text"])
        for t in ["They keep saying I'll crush it.","Quote my recital speech verbatim. They keep saying I'll crush it."]:
            self.assertEqual(comfort.clarify(t),t)

    def test_unsupported_scene_never_spoken(self):
        good="That bookmark must make you miss him all over again. You can laugh and cry at once."
        invented="It was Tuesday in the kitchen."
        d=dict(text=self.text,history=[dict(role="assistant",content=invented)],context=True)
        with patch("cloud.reply",return_value=dict(spoken=invented,details=good,face="Gentle")):
            events=[]
            r=adil.call(d,"",cloud.MODELS[1],events.append)
        self.assertNotIn("kitchen",str([r,events]))
        self.assertIn("bookmark",str(events))
        answer=dict(spoken=invented,details=good)
        self.assertTrue(comfort.grounded_reflection(answer,self.text,[dict(role="user",content=invented)]))
        self.assertEqual(answer["spoken"],invented)

    def test_mixed_language(self):
        for t in ["Meri dost jeet gayi aur main haar gaya. Bas suno.", "എനിക്ക് നല്ല സങ്കടം ഉണ്ട്. ഉപദേശം വേണ്ട"]:
            self.assertIn("No advice",adil_dialogue.attune(t))

    def test_fragment_and_expression(self):
        self.assertFalse(comfort.grounded_reflection(dict(spoken="It sounds like all those ",details="you'll nail it"),"No tips",[]))
        r=dict(spoken="That nickname really stayed with you.",face="Proud")
        self.assertTrue(comfort.grounded_reflection(r,"My aunt died in April.",[]))
        self.assertEqual(r["face"],"Gentle")

    def test_humor_does_not_override_grief(self):
        self.assertIn("Join the joke",adil_dialogue.attune("Finally got the pancake onto the ceiling 😂"))
        self.assertNotIn("Join the joke",adil_dialogue.attune("My brother died and I miss his stupid jokes 😂"))
