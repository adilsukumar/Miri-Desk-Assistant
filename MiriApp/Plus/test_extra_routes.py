"""Adil opt-in failover, privacy and partial speech tests. No live requests."""
import json
import unittest
from unittest.mock import patch, MagicMock
import adil
import blockrun
import cloud

FREE, KILO = "freeai:auto", cloud.KILO_SUPER


class BackupTests(unittest.TestCase):
    def setUp(self):
        self.d = dict(model=adil.AUTO, text="Tell me about my debate.", cloud=True,
                      fallback=True, extraRoutes=True, public=True)
        for target in (adil.cooldown, adil.public_requests, cloud.FREE_KEYS):
            ctx = patch.dict(target, {}, clear=True)
            ctx.start()
            self.addCleanup(ctx.stop)
        for ctx in [patch.object(cloud, "NVIDIA_KEY", ""), patch.object(adil.quota, "status", return_value={})]:
            ctx.start()
            self.addCleanup(ctx.stop)

    def test_independent_routes(self):
        with patch.object(adil, "ranking", return_value=["router"]), patch.object(cloud, "reply") as ask:
            ask.side_effect = [dict(problem="busy", scope="route") for _ in range(3)] + [dict(spoken="OK")]
            r = adil.reply(self.d, "fake")
            self.assertEqual(r["attempted"], ["router", FREE, KILO, cloud.PUBLIC[0]])
            self.assertEqual(r["spoken"], "OK")
            self.assertNotIn(FREE, adil.routes(self.d, "", "general"))

    def test_keyless_and_permissions(self):
        self.assertEqual(adil.routes(self.d, "", "general"), [FREE, KILO, *[m for m in cloud.EXTRA if m.startswith("kilo:")], *cloud.PUBLIC[:3]])
        for setting in ["fallback", "extraRoutes"]:
            d = dict(self.d, **{setting: False})
            self.assertNotIn(FREE, adil.routes(d, "", "general"))
            with self.assertRaises(ValueError):
                cloud.reply(dict(d, model=FREE), "secret")

    def test_no_second_voice(self):
        def interrupted(d, key, emit):
            emit(dict(partial=dict(spoken="Started")))
            return dict(problem="disconnect")
        with patch.object(cloud, "reply", side_effect=interrupted) as ask:
            result = adil.reply(dict(self.d, block=True), "", lambda event: None)
            self.assertTrue(result["partialSent"])
            self.assertEqual(result["attempted"], [FREE])
            self.assertEqual(ask.call_count, 1)

    def test_privacy(self):
        history = [dict(role="user", content=f"message{i}") for i in range(6)]
        for model in cloud.EXTRA:
            for share in (False, True):
                d = dict(self.d, model=model, context=True, extraHistory=share, history=history,
                         memory=True, facts=["vault-only"], _nim="private")
                conn = MagicMock()
                conn.getresponse.return_value.status = 503
                with patch.object(cloud, "checkout", return_value=conn) as connect:
                    cloud.reply(d, "private")
                method, path, body, headers = conn.request.call_args.args
                self.assertEqual((connect.call_args.args[0], path), cloud.EXTRA[model])
                self.assertNotIn("Authorization", headers)
                self.assertNotIn("vault-only", body)
                self.assertNotIn("message0", body)
                self.assertEqual("message5" in body, share)
                self.assertEqual(json.loads(body)["messages"][-1]["content"], self.d["text"])
                self.assertTrue("private" not in body)

    def test_outage_without_script(self):
        with patch.object(cloud, "reply", return_value=dict(problem="busy")):
            answer = adil.reply(dict(self.d, block=True), "")
            for name in ("Free.ai", "Kilo", "BlockRun", "OVHcloud"):
                self.assertIn(name, answer["problem"])
            self.assertNotIn("spoken", answer)

    def test_redaction(self):
        with patch.object(cloud, "checkout") as connect:
            answer = cloud.reply(dict(self.d, model=FREE, text="Bearer secret"), "")
            self.assertIn("problem", answer)
            connect.assert_not_called()

    def test_distinct_free_accounts_and_history(self):
        from test_blockrun import packets
        for model,(host,path,_) in cloud.FREE_ACCOUNTS.items():
            self.assertNotIn(model,adil.routes(self.d, "", "general"))
            cloud.FREE_KEYS[model]="provider-only"
            self.assertIn(model,adil.routes(self.d, "", "general"))
            self.assertNotIn(model,adil.routes(dict(self.d,extraRoutes=False),"","general"))
            request=dict(self.d,model=model,context=True,extraHistory=False,
                         history=[dict(role="user",content="private history")],facts=["vault text"])
            with patch.object(cloud,"checkout") as connect:
                conn=connect.return_value
                res=conn.getresponse.return_value
                res.status=200
                res.__iter__.return_value=packets("You can do this.",None)
                result=cloud.reply(request,"router-only")
                self.assertIn("spoken",result)
                self.assertEqual(connect.call_args.args[0],host)
                _,url,body,headers=conn.request.call_args.args
                self.assertEqual(url,path)
                self.assertEqual(headers["Authorization"],"Bearer provider-only")
                self.assertEqual(json.loads(body)["model"],model.split(":",1)[1])
                for secret in ("private history","vault text","router-only","provider-only"):
                    self.assertNotIn(secret,body)
            cloud.FREE_KEYS.clear()

    def test_exhausted_router_and_model_limits(self):
        account,other=cloud.FREE_ACCOUNTS
        cloud.FREE_KEYS.update({account:"one",other:"two"})
        with patch.object(adil.quota,"status",return_value={"problem":"limited"}), patch.object(cloud,"reply") as ask:
            ask.side_effect=lambda d,key,emit: (dict(spoken="Answered.") if d["model"]==cloud.PUBLIC[1]
                                                else dict(problem="rate limited",scope="route"))
            result=adil.reply(self.d,"limited-key")
            self.assertEqual(result["spoken"],"Answered.")
            for model in (FREE,KILO,account,other,cloud.PUBLIC[0]):
                self.assertIn(model,result["attempted"])
                self.assertNotIn(model,adil.routes(self.d,"limited-key","general"))

    def test_invitation_has_no_assistant_signature(self):
        req=dict(self.d,text="Could you write a short invitation to Lee?")
        events=[]
        with patch.object(cloud,"reply",return_value=dict(spoken="Hi Lee!",details="Join me?\n\nMiri")):
            out=adil.call(req,"",KILO,events.append)
        self.assertEqual(out["details"],"Join me?")
        self.assertEqual(events[0]["partial"]["details"],"Join me?")

    def test_unsupported_details_try_another_provider_before_speech(self):
        for text,bad in [("My brother's name is Vikram.","Vikram's lucky to have a sister who made him something."),
                         ("My favorite drink is iced coffee.","I love iced coffee too. It's my go-to after work.")]:
            events=[]
            with patch.dict(adil.cooldown,{},clear=True),patch.object(cloud,"reply") as ask:
                ask.side_effect=[dict(spoken=bad),dict(spoken="Thanks for telling me.")]
                out=adil.reply(dict(self.d,text=text),"",events.append)
                self.assertEqual(ask.call_count,2)
                self.assertNotIn(bad,str(events))
                self.assertEqual(out["spoken"],"Thanks for telling me.")

    def test_model_outage_keeps_context_capable_alternative(self):
        backup=next(m for m in cloud.EXTRA if m.startswith("kilo:"))
        with patch.object(cloud,"reply") as ask:
            ask.side_effect=[dict(problem="limited",scope="route"),dict(problem="model unavailable"),dict(spoken="OK")]
            result=adil.reply(self.d,"")
            self.assertEqual(result["attempted"],[FREE,KILO,backup])

    def test_recording_invitation_retries_without_false_completion(self):
        request=dict(self.d,text="Write an invitation for Lee to see a recording later.")
        events=[]
        with patch.object(cloud,"reply") as ask:
            ask.side_effect=[dict(spoken="I recorded the demo already."),
                             dict(spoken="Hey Lee!",details="Want to see a recording later?\n\nLove,\nMiri")]
            result=adil.reply(request,"",events.append)
            self.assertEqual(result["details"],"Want to see a recording later?")
            self.assertEqual(len(events),1)
            self.assertNotIn("already",str(events))
