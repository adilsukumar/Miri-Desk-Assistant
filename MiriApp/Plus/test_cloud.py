import unittest
import json
from unittest.mock import patch
import cloud


class Cloud(unittest.TestCase):
    def setUp(self):
        self.d = dict(text='आज मेरा दिन अच्छा था', model=cloud.MODELS[0], cloud=True,
                      history=[dict(role='user',content='prior')], facts=['memory'],
                      password='excluded', room='ambient')

    @patch('cloud.http.client.HTTPSConnection')
    @patch('cloud.select.select')
    def test_reuse(self, ready, new):
        from unittest.mock import Mock
        with patch.dict(cloud._idle, {}, clear=True):
            c=Mock()
            c.sock.pending.return_value=0
            ready.return_value=([],[],[])
            cloud.recycle("example.test", c)
            self.assertIsNot(cloud.checkout("other.test", 10), c)
            self.assertIs(cloud.checkout("example.test", 18), c)
            c.sock.settimeout.assert_called_once_with(18)
            self.assertIsNot(cloud.checkout("example.test", 18), c)
            cloud.recycle("example.test", c)
            ready.return_value=([c.sock],[],[])
            self.assertIsNot(cloud.checkout("example.test", 18), c)
            c.close.assert_called_once()

    def test_drafting(self):
        data=dict(self.d,text="Write a note to my sister without mentioning the event.")
        self.assertIn("Do not invent shared events",cloud.payload(data)["messages"][0]["content"])
        self.assertNotIn("Do not invent shared events",cloud.payload(self.d)["messages"][0]["content"])

    def test_history_guidance(self):
        self.d['history'][0]['content']='history-canary-9042'
        def instruction(context):
            return cloud.payload(dict(self.d,context=context))["messages"][0]["content"]
        self.assertIn("Apply corrections",instruction(True))
        self.assertNotIn("Apply corrections",instruction(False))
        self.assertNotIn(self.d["history"][0]["content"],instruction(True))

    def test_permissions(self):
        with self.assertRaises(ValueError):
            cloud.payload(dict(self.d,cloud=False))
        with self.assertRaises(ValueError):
            cloud.payload(dict(self.d,model='unknown'))
        self.assertEqual(json.loads(cloud.payload(self.d)['messages'][1]['content']),{'text':self.d['text']})
        shared=json.loads(cloud.payload(dict(self.d,context=True,memory=True))['messages'][1]['content'])
        self.assertEqual(set(shared),{'text','notes','history'})

    @patch('cloud.http.client.HTTPSConnection')
    def test_anonymous_boundary(self,connection):
        response=connection.return_value.getresponse.return_value
        response.status=200
        data=dict(spoken='Hello',details='',face='Calm')
        response.read.return_value=json.dumps(dict(choices=[dict(finish_reason='stop',message=dict(content=json.dumps(data)))])).encode()
        d=dict(self.d,model=cloud.PUBLIC[0],context=True,memory=True,_nim='secret-developer',review=['other answer'])
        with self.assertRaises(ValueError):cloud.reply(d,'secret-router')
        connection.assert_not_called()
        result=cloud.reply(dict(d,public=True),'secret-router')
        self.assertEqual(result['model'],cloud.PUBLIC[0])
        self.assertEqual(connection.call_args.args[0],cloud.OVH_HOST)
        method,path,raw,headers=connection.return_value.request.call_args.args
        self.assertEqual(headers,{'Content-Type':'application/json'})
        self.assertEqual(json.loads(json.loads(raw)['messages'][1]['content']),{'text':d['text']})
        self.assertNotIn('secret-',raw)
        self.assertNotIn('provider',json.loads(raw))

    @patch("cloud.http.client.HTTPSConnection")
    def test_unvalidated_public_answer_stays_silent(self, connection):
        response=connection.return_value.getresponse.return_value
        response.status=200
        response.read.return_value=json.dumps(dict(choices=[dict(finish_reason='stop',
            message=dict(content='{"spoken":"a partial answer"}'))])).encode()
        events=[]
        result=cloud.reply(dict(self.d,model=cloud.PUBLIC[0],public=True),"",events.append)
        self.assertIn("problem",result)
        self.assertEqual(events,[])
        self.assertNotIn("stream",json.loads(connection.return_value.request.call_args.args[2]))

    def test_reaction_scope(self):
        d=dict(self.d,adapt=True,context=True,history=[dict(role='assistant',content='Try this')])
        def fields(data):
            return cloud.payload(data)['response_format']['json_schema']['schema']['required']
        self.assertIn('reaction',fields(d))
        self.assertNotIn('reaction',fields(dict(d,context=False)))
        self.assertNotIn('reaction',fields(dict(d,adapt=False)))
        self.assertNotIn('reaction',fields(dict(d,history=[])))
        self.assertNotIn('reaction',fields(self.d))

    @patch('cloud.http.client.HTTPSConnection')
    def test_request(self, connection):
        self.assertIn('problem',cloud.reply(self.d,''))
        connection.assert_not_called()
        response=connection.return_value.getresponse.return_value
        response.status=200
        answer=dict(spoken='That sounds nice.',details='More here.',face='Delighted')
        response.read.return_value=json.dumps(dict(choices=[
            dict(finish_reason='stop',message=dict(content=json.dumps(answer)))]))
        self.assertEqual(cloud.reply(self.d,'dummy'),dict(answer,model=cloud.MODELS[0]))
        args=connection.return_value.request.call_args.args
        self.assertEqual(args[:2],('POST','/api/v1/chat/completions'))
        self.assertNotIn('dummy',args[2])
        for model in cloud.MODELS:
            self.assertTrue(model.endswith(':free') or model=='openrouter/free')
            body=cloud.payload(dict(self.d,model=model))
            self.assertEqual(body['provider']['max_price'],dict(request=0,prompt=0,completion=0))
        with self.assertRaises(ValueError):
            cloud.payload(dict(self.d,model='gpt-5.4'))
        response.read.return_value='{"choices":[]}'
        self.assertIn('problem',cloud.reply(self.d,'dummy'))
        response.status=401
        self.assertIn('problem',cloud.reply(self.d,'dummy'))


if __name__=='__main__':
    unittest.main()
