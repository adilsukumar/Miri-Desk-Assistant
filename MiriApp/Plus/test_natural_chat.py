"""Synthetic conversational behavior on primary and backup routes."""
import unittest
import adil_dialogue, blockrun, cloud, natural_chat


class Conversation(unittest.TestCase):
    def test_sparse_vs_complete(self):
        for q in ("Should I quit?", "Miri, what do I do?", "kya karu?"):
            self.assertIn("one short",adil_dialogue.attune(q))
        for q in ("What is gravity?", "Hi", "12 squared?", "Should I quit my job to tour?"):
            self.assertNotIn("one short",adil_dialogue.attune(q))

    def test_one_question_then_help(self):
        history=[dict(role="user",content="Should I quit?"),
                 dict(role="assistant",content="What are you thinking of leaving?")]
        self.assertIn("already asked",adil_dialogue.attune("Our band.",history))
        for q in ("Just listen.", "I'd rather not say.", "No more questions."):
            self.assertIn("No follow-up",adil_dialogue.attune(q,history))
        self.assertIn("invited",adil_dialogue.attune("Quiz me on geography",history))

    def test_same_guidance(self):
        d=dict(text="Should I quit?",cloud=True,model=cloud.MODELS[1])
        system=cloud.payload(d)["messages"][0]["content"]
        backup=blockrun.payload(dict(d,model=blockrun.MODELS[0],fallback=True,block=True))["messages"][0]["content"]
        for prompt in (system,backup):
            self.assertIn(natural_chat.VOICE,prompt)
            self.assertIn("one short",prompt)
            self.assertNotIn("twelve words",prompt)

    def test_spoken_guard(self):
        first=dict(spoken="What are you choosing between?",details="What's your budget?")
        self.assertTrue(natural_chat.check_questions(first,1))
        self.assertEqual(first['details'],"")
        self.assertFalse(natural_chat.check_questions(dict(spoken="Definitely go."),1))
        reply=dict(spoken="I would ask to leave practice early.",details="Could you try that?")
        self.assertTrue(natural_chat.check_questions(reply,0))
        self.assertNotIn("?",str(reply))
        self.assertFalse(natural_chat.check_questions(dict(spoken="What else?"),0))
        history=[dict(role="assistant",content="What's going on?")]
        self.assertIsNone(natural_chat.question_limit("Write a question for the class",history))

    def test_numbers_in_personal_stories(self):
        rules=adil_dialogue.attune("I spent 2 hours on the commute. I feel tired.")
        self.assertNotIn("Calculate before speaking",rules)
        self.assertIn("Never assume each way",rules)
        self.assertIn("Calculate before speaking",adil_dialogue.attune("What is 12 + 7?"))

    def test_listening_and_dedication(self):
        self.assertIn("specific detail",adil_dialogue.attune("I finished the race but my brother wasn't there. Just listen."))
        self.assertIn("writer's side",adil_dialogue.attune("Write a dedication for my book."))
        self.assertIn("recording",adil_dialogue.attune("എന്റെ റെക്കോർഡിങ് കേൾക്കാമോ എന്ന് ചോദിച്ച് ഒരു സന്ദേശം എഴുതൂ"))

    def test_personal_detail(self):
        q="I heard our old song this evening and I miss her. Just listen."
        self.assertFalse(natural_chat.specific(dict(spoken="I'm here.",details="I'm listening."),q,True,False))
        self.assertTrue(natural_chat.specific(dict(spoken="I can see why that song caught you off guard."),q,True,False))
        self.assertFalse(natural_chat.specific(dict(spoken="For Dad, who always loved my singing."),"Write a dedication",False,True))
        draft=dict(spoken="Here's one:",details="For Dad, I still sing for you.")
        self.assertTrue(natural_chat.specific(draft,"Write a dedication",False,True))
        self.assertEqual(draft["spoken"],"For Dad, I still sing for you.")

    def test_short_draft_scope(self):
        long="Write a detailed eulogy in three paragraphs."
        self.assertEqual(natural_chat.conversation_input(long),long)
        self.assertIn("Only change pronouns",natural_chat.conversation_input("I used to sing for her. Write a short dedication."))
        self.assertFalse(natural_chat.specific(dict(spoken="I won't say anything.",details="I'm here."),"I have just received some difficult news about my sister. Just listen.",True,False))

    def test_dedication_does_not_add_scenery(self):
        q="I used to write poems for him. Write a short dedication."
        self.assertFalse(natural_chat.specific(dict(spoken="I wrote sonnets for you under the oak."),q,False,True))
        self.assertTrue(natural_chat.specific(dict(spoken="I used to write poems for you."),q,False,True))

    def test_declarative_opening_precedes_long_followup(self):
        import adil
        from unittest.mock import patch
        events=[]
        d=dict(text="A local music class. The first lesson is free.", context=True,
               history=[dict(role="assistant",content="What are you considering?")])
        def reply(request,key,emit):
            self.assertFalse(request["_hold"])
            self.assertIs(emit(dict(partial=dict(spoken="Try the"))),False)
            self.assertEqual(events,[])
            emit(dict(partial=dict(spoken="Try the free class.",introComplete=True)))
            self.assertEqual(events[0]["partial"]["spoken"],"Try the free class.")
            return dict(spoken="Try the free class.",details="You can judge the teaching before committing. Can you go tomorrow?")
        with patch.object(adil.cloud,"reply",reply):
            out=adil.call(d,"",cloud.KILO_SUPER,events.append)
        self.assertNotIn("?",str(events))
        self.assertIn("teaching",out['details'])

    def test_no_second_question_leaks(self):
        import adil
        from unittest.mock import patch
        events=[]
        d=dict(text="The club.",context=True,history=[dict(role="assistant",content="Which one?")])
        def reply(request,key,emit):
            emit(dict(partial=dict(spoken="Why?",introComplete=True)))
            return dict(spoken="Why?",details="")
        with patch.object(adil.cloud,"reply",reply):
            out=adil.call(d,"",cloud.KILO_SUPER,events.append)
        self.assertIn("problem",out)
        self.assertEqual(events,[])
