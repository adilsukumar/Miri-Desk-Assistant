import json
import unittest
from unittest.mock import patch, MagicMock
import adil
import blockrun
import cloud


def packets(*parts):
    for text in parts:
        yield b"data: " + json.dumps(dict(model="nvidia/served", choices=[dict(
            delta=dict(content=text, reasoning="never relay this"),
            finish_reason="stop" if text is None else None)])).encode()


class BlockRun(unittest.TestCase):
    def setUp(self):
        self.d = dict(model=blockrun.MODELS[0], cloud=True, block=True, fallback=True,
                      text="Why does mist form?", context=True, facts=["from-vault"], memory=True,
                      history=[dict(role="user", content="prior"+str(i)) for i in range(8)])

    def test_permissions(self):
        for setting in ("block", "cloud", "fallback"):
            with self.assertRaises(ValueError):
                blockrun.payload(dict(self.d, **{setting: False}))
        for invalid in (dict(text="sk-free-token"), dict(model="block:paid"), dict(text="Bearer abc")):
            with self.assertRaises(ValueError):
                blockrun.payload(dict(self.d, **invalid))

    def test_only_authorized_data(self):
        self.assertNotIn("prior0", str(blockrun.payload(self.d)))
        self.assertNotIn("prior7", str(blockrun.payload(self.d)))
        conn = MagicMock()
        conn.getresponse.return_value.status = 503
        with patch.object(cloud, "checkout", return_value=conn):
            cloud.reply(dict(self.d, blockHistory=True), "secret-key")
        method, path, body, headers = conn.request.call_args.args
        self.assertEqual(path, "/api/v1/chat/completions")
        self.assertNotIn("Authorization", headers)
        for forbidden in ("prior1", "from-vault", "secret-key"):
            self.assertNotIn(forbidden, body)
        self.assertIn("prior2", body)
        self.assertIn("prior7", body)

    def test_greeting_includes_substance(self):
        events=[]
        r=blockrun.read(packets("Hey!", "\n\n", "Thanks for stepping up.", " More.", None),
                        events.append,self.d["model"])
        self.assertEqual(r["spoken"].split(), "Hey! Thanks for stepping up.".split())
        self.assertEqual(r["details"],"More.")
        self.assertTrue(all("stepping up" in e["partial"]["spoken"] for e in events))

    def test_stream(self):
        emitted = []
        r = blockrun.read(packets("It is 1.", "5 degrees.", " The air cools.", None),
                          emitted.append, self.d["model"])
        self.assertEqual(r["model"], "block:nvidia/served")
        self.assertEqual(r["spoken"], "It is 1.5 degrees.")
        self.assertEqual(r["details"], "The air cools.")
        self.assertEqual(len(emitted), 1)
        self.assertNotIn("never relay", str(emitted))
        for args in [("unfinished",), ("<think>internal. ",None), ('{"answer": "Hi."}',None)]:
            with self.assertRaises(ValueError):
                blockrun.read(packets(*args), self.fail, self.d["model"])

    def test_cap(self):
        with patch.object(adil.quota, "status", return_value={"problem":"cap"}), \
             patch.object(cloud, "NVIDIA_KEY", ""), patch.dict(adil.cooldown, {}, clear=True), \
             patch.dict(adil.public_requests, {}, clear=True), \
             patch.object(cloud, "reply", return_value={"spoken":"example"}) as ask:
            result = adil.reply(dict(self.d, model=adil.AUTO), "key")
            self.assertIn(result["attempted"][0], blockrun.MODELS)
            self.assertEqual(ask.call_count, 1)

    def test_freeai_stream_never_sends_keys_or_hidden_tokens(self):
        conn = MagicMock()
        response = conn.getresponse.return_value
        response.status = 200
        response.__iter__.return_value = packets("Warmer air rises.", " The surrounding air is denser.", None)
        data = dict(self.d, model="freeai:auto", extraRoutes=True,
                    extraHistory=True, _nim="private-nim", block=False)
        emitted = []
        with patch.object(cloud, "checkout", return_value=conn):
            r = cloud.reply(data, "private-key", emitted.append)
        _, _, body, headers = conn.request.call_args.args
        self.assertNotIn("Authorization", headers)
        for value in ("prior3", "private-nim", "private-key", "from-vault"):
            self.assertNotIn(value, body)
        self.assertIn("prior4", body)
        self.assertTrue(json.loads(body)["stream"])
        self.assertEqual(r["model"], "freeai:nvidia/served")
        self.assertEqual(emitted[0]["partial"]["spoken"], "Warmer air rises.")
        self.assertEqual(r["details"], "The surrounding air is denser.")

    def test_preserve_context_over_speed(self):
        d = dict(self.d, model=adil.AUTO, extraRoutes=True, blockHistory=True, extraHistory=False)
        with patch.dict(adil.cooldown, {}, clear=True), patch.dict(adil.public_requests, {}, clear=True), \
             patch.object(cloud, "NVIDIA_KEY", ""):
            self.assertIn(adil.routes(d, "", "general")[0], blockrun.MODELS)
            d.update(blockHistory=False, extraHistory=True)
            self.assertIn(adil.routes(d, "", "general")[0], cloud.EXTRA)
