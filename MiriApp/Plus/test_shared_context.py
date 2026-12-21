import json
import unittest
from unittest.mock import MagicMock, patch
import blockrun, cloud, shared_context


class SharedHistory(unittest.TestCase):
    def setUp(self):
        self.rows = []
        for i in range(8):
            self.rows.extend([dict(role='user', content=f'event {i}'),
                              dict(role='assistant',content=f'answer {i}')])
        self.rows[0]['content']='My story is called മഴവില്ല്.'
        self.rows[2]['content']='Correction, Thursday at six.'
        self.d = dict(text='Tell me the title and corrected day.', cloud=True, block=True,
                      extraRoutes=True, fallback=True, context=True, continuity=True,
                      history=self.rows, blockHistory=True, extraHistory=True,
                      facts=['vault-only'], memory=True,public=True)

    def sent(self, model, **kw):
        conn=MagicMock()
        conn.getresponse.return_value.status=503
        with patch.object(cloud,'checkout',return_value=conn):
            cloud.reply(dict(self.d,model=model,**kw),'never-send-this')
        args=conn.request.call_args.args
        self.assertNotIn('Authorization',args[-1])
        return json.loads(args[2])['messages']

    def test_across_providers(self):
        for m in [*cloud.EXTRA,cloud.KILO_SUPER,blockrun.MODELS[0]]:
            with self.subTest(model=m):
                messages=self.sent(m)
                self.assertEqual(messages[1:-1],self.rows)
                self.assertNotIn('vault-only',str(messages))
                for kw in [dict(context=False),dict(continuity=False),
                           dict(blockHistory=False,extraHistory=False)]:
                    self.assertNotIn('മഴവില്ല്',str(self.sent(m,**kw)))
        self.assertNotIn('മഴവില്ല്',str(self.sent(cloud.PUBLIC[0])))

    def test_bounds_and_reset(self):
        self.d['history']=self.rows*3
        self.assertEqual(len(shared_context.shared(self.d,'blockHistory',6)),24)
        self.d['history']=[]
        self.assertEqual(shared_context.shared(self.d,'blockHistory',6),[])

    def test_do_not_cross_sensitive_or_oversize_boundary(self):
        for value in ['Bearer example', 'x'*17000]:
            self.rows[4]['content']=value
            selected=shared_context.shared(self.d,'blockHistory',6)
            self.assertEqual(selected,self.rows[6:])
