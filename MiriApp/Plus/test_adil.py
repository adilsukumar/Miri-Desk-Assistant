import unittest
from unittest.mock import patch
import adil
import cloud
import json

class Adil(unittest.TestCase):
    def test_followup_changes(self):
        for text in ["7 fewer minutes", "Ab 5 kam hain", "अब ३ अधिक हैं"]:
            data = dict(text=text, context=True, history=[dict(role="user",content="I have 32.")])
            self.assertFalse(adil.direct_answer(data, adil.task_for(data)))
            self.assertTrue(adil.direct_answer(dict(data,context=False), "general"))

    @patch("adil.quota.status",return_value={})
    def test_schema_before_unproven_speed(self,_):
        normal,plain=cloud.MODELS[1],cloud.PLAIN[1]
        with patch("adil.ranking", return_value=[plain,normal]), patch.dict(adil.first_words,{},clear=True), patch.dict(adil.observations,{},clear=True):
            adil.first_words["general",normal]=1.8
            self.assertEqual(adil.routes({"_quick":True},"key","general")[0],normal)
            adil.first_words["general",plain]=0.6
            adil.observations["general",plain]=1.1
            self.assertEqual(adil.routes({"_quick":True},"key","general")[0],plain)

    def test_direct(self):
        self.assertTrue(adil.direct_answer(dict(text="Why does the Moon have phases?"),"learning"))
        for extra in [dict(depth="deep"),dict(text="Calculate 2 plus 3"),dict(context=True,history=[dict(role="user",content="Prove a theorem")])]:
            self.assertFalse(adil.direct_answer({"text":"Explain that again",**extra},"learning"))

    @patch('adil.call')
    def test_stream_backup(self,ask):
        def send(d,key,model,push):
            if model=="busy":return dict(problem="busy")
            push(dict(partial=dict(spoken="Eight minutes.")))
            return dict(spoken="Eight minutes.")
        ask.side_effect=send
        events=[]
        with patch.dict(adil.first_words,{}):
            result=adil.live_answer({},'dummy',events.append,'planning',['busy','ok'])
        self.assertEqual(result['attempted'],['busy','ok'])
        self.assertEqual([x['partial']['spoken'] for x in events],[result['spoken']])

    @patch('adil.cloud.reply')
    def test_capacity(self,ask):
        import tempfile,quota,time
        from pathlib import Path
        with tempfile.TemporaryDirectory() as temp, patch.object(quota,'ROOT',Path(temp)), patch.dict(quota.cache,{},clear=True), patch.object(cloud,'NVIDIA_KEY',''):
            expiry=int(time.time())+900
            ask.return_value=dict(problem='limit',scope='account',reset=expiry,daily=50,remaining=0)
            d=dict(cloud=True,text='A question',model=adil.AUTO,fallback=True)
            self.assertEqual(adil.reply(d,'dummy')['reset'],expiry)
            quota.cache.clear()
            self.assertEqual(adil.reply(d,'dummy')['daily'],50)
            self.assertEqual(ask.call_count,1)
            ask.return_value={'spoken':'yes'}
            self.assertEqual(adil.reply(dict(d,_nim='secret'),'dummy')['spoken'],'yes')
            self.assertTrue(ask.call_args.args[0]['model'].startswith('nim:'))
            self.assertEqual(adil.reply(dict(d,_nim='secret',fallback=False),'dummy')['attempted'],[])
            with patch('quota.time.time',return_value=expiry+1):
                self.assertFalse(quota.status('dummy'))

    @patch('adil.cloud.reply')
    def test_model_limit(self,ask):
        with patch.dict(adil.cooldown,{},clear=True),patch.dict(adil.first_words,{},clear=True):
            ask.side_effect=[dict(problem='limited',scope='route'),dict(spoken='ok')]
            r=adil.reply(dict(text='Hi',cloud=True,model=adil.AUTO,fallback=True),'test',lambda event:None)
            self.assertEqual(r['spoken'],'ok')
            self.assertNotEqual(*[m.split('/')[0] for m in r['attempted']])

    @patch('adil.cloud.reply')
    def test_keyless(self,ask):
        with patch.dict(adil.public_requests,{},clear=True),patch.dict(adil.cooldown,{},clear=True),patch.object(cloud,'NVIDIA_KEY',''):
            d=dict(text='Explain motion',cloud=True,model=adil.AUTO,fallback=True)
            self.assertIn('problem',adil.reply(d,''))
            ask.assert_not_called()
            ask.return_value={'spoken':'Done'}
            for _ in range(3):self.assertEqual(adil.reply(dict(d,public=True),'')['spoken'],'Done')
            self.assertEqual([c.args[0]['model'] for c in ask.call_args_list],[cloud.PUBLIC[0],cloud.PUBLIC[0],cloud.PUBLIC[1]])

    def test_header(self):
        import quota
        from unittest.mock import Mock
        r=Mock()
        r.getheader.side_effect={'X-RateLimit-Reset':'1797638400000','X-RateLimit-Limit':'50'}.get
        r.read.return_value=b'{"error":{"message":"Rate limit exceeded: free-models-per-day"}}'
        with patch('quota.time.time',return_value=1797630000):
            self.assertEqual(quota.limited(r)['reset'],1797638400)
            self.assertEqual(quota.limited(r,True)['scope'],'route')

    def test_catalog(self):
        import catalog
        for row in catalog.rows:
            if row['route']=='reference':
                with self.assertRaises(ValueError):
                    cloud.payload(dict(text='Hello',cloud=True,model=row['id']))
        self.assertEqual(adil.task_for(dict(text='fix this Python code')),'code')
        self.assertEqual(adil.task_for(dict(text='explain a theorem')),'reasoning')
        self.assertEqual(adil.task_for(dict(text='make it shorter',context=True,history=[
            dict(role='user',content='write a story')])),'writing')
        self.assertFalse(catalog.free('a/b:free',dict(prompt='0',completion='0',request='.001')))
        self.assertEqual(adil.task_for(dict(text='I feel nervous and anxious')),'support')
    def test_partial(self):
        message=dict(spoken='Hey! "Good" 😊',details='Hindi\nनमस्ते',face='Proud')
        raw=json.dumps(message)
        for i in range(len(raw)+1):
            partial=cloud.partial(raw[:i])
            for field in partial:self.assertTrue(message[field].startswith(partial[field]))
        self.assertEqual(cloud.partial(raw)['details'],message['details'])

    def test_stream(self):
        out=[]
        packets=[dict(choices=[dict(delta={'reasoning':'private'})]),
                 dict(choices=[dict(delta={'content':'{"spoken":"Hi there!"'},finish_reason=None)]),
                 dict(choices=[dict(delta={'content':',"details":"","face":"Calm"}'},finish_reason='stop')])]
        result=cloud.streamed([b'data: '+json.dumps(x).encode() for x in packets],out.append,'test')
        self.assertNotIn('private',str(out))
        self.assertEqual(result['choices'][0]['finish_reason'],'stop')
        self.assertEqual(out[0]['partial']['spoken'],'Hi there!')

    @patch('adil.cloud.reply')
    def test_routing(self,ask):
        d=dict(cloud=True,text='split 25 minutes',model=adil.AUTO,fallback=True)
        ok=dict(spoken='Yes',details='',face='Calm')
        ask.side_effect=[dict(problem='busy'),ok]
        self.assertEqual(adil.reply(d,'dummy')['task'],'planning')
        self.assertEqual(ask.call_count,2)
        adil.cooldown.clear()
        ask.side_effect=[ok,dict(ok,spoken='A different suggestion.'),ok]
        result=adil.reply(dict(d,model=adil.COMPARE),'dummy')
        self.assertTrue(result['compared'])
        self.assertEqual(len(ask.call_args.args[0]['review']),2)

if __name__=='__main__':unittest.main()
