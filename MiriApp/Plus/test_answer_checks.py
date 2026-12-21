import unittest
from unittest.mock import patch
import adil
import answer_checks as checks


class AnswerChecks(unittest.TestCase):
    def test_force_balance(self):
        self.assertTrue(checks.contradiction(dict(spoken="When the hull is full of air, the ship weighs less than the water it displaces.")))
        self.assertTrue(checks.contradiction(dict(spoken="At rest the buoyant force exceeds its weight.")))
        for sentence in ["A boat weighs less than the water it could displace.",
                         "The two weights are equal.", "It does not weigh less than displaced water."]:
            self.assertFalse(checks.contradiction(dict(spoken=sentence)))

    def test_units(self):
        self.assertEqual(checks.spoken_units("It weighs 385 nautons."),"It weighs 385 newtons.")
        self.assertEqual(checks.spoken_units("Read 3 Nautons."),"Read 3 Nautons.")

    def test_scope(self):
        self.assertTrue(checks.buoyancy("Now add a passenger.",[dict(role="user",content="The raft floats on water.")]))
        for query in ["How do I ship this package?", "Explain Python float types.", "I miss our boat trips."]:
            self.assertFalse(checks.buoyancy(query,[]))

    @patch("adil.quota.status",return_value={})
    @patch("adil.cloud.reply")
    def test_retry_before_speaking(self,reply,status):
        events=[]
        answers=iter(["It weighs less than the water it displaces.", "The weights are equal."])
        def respond(d,key,emit):
            result=dict(spoken=next(answers),details="")
            emit(dict(partial=result))
            return result
        reply.side_effect=respond
        result=adil.live_answer(dict(text="Why does a boat float on water?"),"test",events.append,"test",["one","two"])
        self.assertEqual(result["spoken"],"The weights are equal.")
        self.assertEqual([e["partial"]["spoken"] for e in events],[result["spoken"]])

    @patch("adil.cloud.reply",return_value=dict(spoken="You should talk to them.",details=""))
    def test_listening(self,reply):
        events=[]
        result=adil.call(dict(text="Please just listen, no advice."),"","test",events.append)
        self.assertIn("problem",result)
        self.assertFalse(events)

    @patch("adil.quota.status",return_value={})
    @patch("adil.call")
    def test_expired_budget(self,call,status):
        result=adil.live_answer(dict(text="Help",answerBudgetMs=0),"test",lambda e:None,"test",["one"])
        self.assertIn("problem",result)
        call.assert_not_called()

    @patch("cloud.checkout")
    def test_stalled_connection_closed(self,checkout):
        from threading import Event
        from time import monotonic
        closed=Event()
        conn=checkout.return_value
        conn.sock.shutdown.side_effect=lambda how:closed.set()
        def stalled():
            self.assertTrue(closed.wait(1))
            raise ConnectionResetError
        conn.getresponse.side_effect=stalled
        d=dict(text="Explain refraction.",model=adil.cloud.KILO_SUPER,
               cloud=True,fallback=True,extraRoutes=True,_firstDeadline=monotonic()+.04)
        result=adil.cloud.reply(d,"",lambda e:None)
        self.assertTrue(result["timeout"])
        conn.close.assert_called_once()

    def test_empathy_constraints(self):
        guidance=adil.adil_dialogue.attune("I miss my friend who moved away. Just listen.")
        self.assertIn("Never invent a reason",guidance)
        self.assertIn("No advice",guidance)
