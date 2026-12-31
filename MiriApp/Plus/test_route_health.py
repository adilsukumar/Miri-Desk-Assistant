"""Provider health, independent routing and user-facing correctness checks."""
from unittest.mock import patch, MagicMock
import unittest
import json
import time
import adil
import cloud
import blockrun
import route_health as health
import answer_quality
import adil_dialogue


class Tests(unittest.TestCase):
    def setUp(self):
        for target in (adil.cooldown, adil.first_words, adil.public_requests, health._data, answer_quality._scores):
            ctx=patch.dict(target,{},clear=True)
            ctx.start()
            self.addCleanup(ctx.stop)
        self.d=dict(cloud=True,model=adil.AUTO,text="A sensitive question",fallback=True,
                    extraRoutes=True,block=True)

    def test_primary_and_recovery(self):
        primary=cloud.MODELS[1]
        with patch.object(cloud,"NVIDIA_KEY",""),patch.object(adil.quota,"status",return_value={}) as status:
            for t in ["general","support","writing","code","reasoning"]:
                self.assertEqual(adil.routes(self.d,"demo",t)[:2],[primary,"freeai:auto"])
            status.return_value={"problem":"cap"}
            self.assertEqual(adil.routes(self.d,"demo","writing")[0],"freeai:auto")
            adil.cooldown["freeai:auto"]=time.monotonic()+20
            self.assertEqual(adil.routes(self.d,"demo","general")[0],cloud.KILO_SUPER)
            started=health.start(cloud.KILO_SUPER)
            self.assertIn(adil.routes(self.d,"demo","general")[0],blockrun.MODELS)
            health.finish(cloud.KILO_SUPER,started,{"spoken":"Done"})
            with patch("time.monotonic",return_value=time.monotonic()+30):
                self.assertEqual(adil.routes(self.d,"demo","general")[0],"freeai:auto")

    def test_busy_and_retry(self):
        model=blockrun.MODELS[0]
        started=health.start(model)
        self.assertGreater(health.penalty(blockrun.MODELS[1]),0)
        self.assertEqual(health.snapshot({},{})[0]["state"],"In progress")
        health.finish(model,started,{"problem":"secret error text"})
        state=health.snapshot({model:time.monotonic()+20},{})
        self.assertEqual(state[0]["state"],"Cooling down")
        self.assertNotIn("secret",str(state))
        self.assertEqual(health.snapshot({},{})[0]["state"],"Ready to retry")

    def test_horde_opt_in(self):
        conn=MagicMock()
        conn.getresponse.return_value.status=503
        d=dict(self.d,model=cloud.HORDE[0],context=True,extraHistory=True,history=[dict(role="user",content="secret")])
        with patch.object(cloud,'checkout',return_value=conn):
            with self.assertRaises(ValueError):cloud.reply(d,"secret")
            cloud.reply(dict(d,horde=True),"secret")
            self.assertNotIn("secret",str(conn.request.call_args))
        self.assertNotIn(cloud.HORDE[0],adil.routes(dict(self.d,horde=True,history=d["history"],context=True),"","general"))

    def test_schedule_guard(self):
        d=dict(self.d,text="I have 45 minutes. How much slack?")
        events=[]
        def answer(d,k,emit):
            r=dict(spoken="25 minutes short",details="You are 5 minutes short.")
            emit({"partial":r})
            return r
        with patch.object(cloud,"reply",side_effect=answer):
            self.assertIn("problem",adil.call(d,"","freeai:auto",events.append))
        self.assertFalse(events)

    def test_one_message(self):
        d=dict(self.d,text="Write one calm message that asks for a correction.")
        result=dict(spoken="Could we credit both contributors?<br><br>One sentence.",details="This wording helps.")
        events=[]
        with patch.object(cloud,"reply",return_value=result):
            answer=adil.call(d,"","freeai:auto",events.append)
        self.assertEqual(answer["spoken"],"Could we credit both contributors?")
        self.assertEqual(answer["details"],"")
        self.assertNotIn("This wording",str(events))
        with patch.object(cloud,"reply",return_value=dict(spoken="We worked together.",details="Could we add my name?")):
            answer=adil.call(d,"","freeai:auto",events.append)
        self.assertIn("add my name",answer["details"])

    def test_empathy(self):
        self.assertIn("No advice",adil_dialogue.attune("I feel guilty. Just listen."))
        self.assertIn("correction",adil_dialogue.attune("You missed the point."))
        self.assertIn("draft",adil_dialogue.attune("Draft a congratulations for her."))
        self.assertIn("jealousy",adil_dialogue.exclusions("Draft a congratulations for her. Leave my jealousy out."))
        self.assertFalse(adil_dialogue.attune("What is gravity?"))
