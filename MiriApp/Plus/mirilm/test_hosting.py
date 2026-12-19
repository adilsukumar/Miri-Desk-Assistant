"""Offline contract tests. Does not create a Space or spend GPU time."""
from pathlib import Path
import tempfile, unittest, json, zipfile
from unittest.mock import Mock
from contextlib import redirect_stdout
from io import StringIO
from safetensors.numpy import save
import numpy as np
from deploy_space import bundle, publish, BASE, FILES
from hosted_bench import send,conversation
from space.dialog import dialog

def example(path):
    a={}
    for i in range(36):
        for target,width in [('q',4096),('v',1024)]:
            key=f'base_model.model.model.layers.{i}.self_attn.{target}_proj.lora_'
            a[key+'A.weight']=np.zeros((8,2560),'f2')
            a[key+'B.weight']=np.zeros((width,8),'f2')
    path.joinpath(FILES[0]).write_text(json.dumps(dict(base_model_name_or_path=BASE,peft_type='LORA',
        r=8,task_type='CAUSAL_LM',target_modules=['q_proj','v_proj'])))
    path.joinpath(FILES[1]).write_bytes(save(a))

class TestSpace(unittest.TestCase):
    def test_upload(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)
            example(root)
            (root/'private.miri').write_text('excluded')
            data=bundle(root)
            with zipfile.ZipFile(root/'z.zip','w') as z:
                for f in (*FILES,'private.miri'):z.write(root/f,f)
            self.assertEqual(data,bundle(root/'z.zip'))
            (root/FILES[1]).write_bytes(save({'wrong':np.zeros(1,'f4')}))
            with self.assertRaises(ValueError):bundle(root)
            api=Mock()
            api.whoami.return_value={'name':'sample'}
            api.space_info.return_value.private=True
            api.get_space_runtime.return_value.requested_hardware='zero-a10g'
            with redirect_stdout(StringIO()):publish(api,'test-miri',data)
            self.assertTrue(api.create_repo.call_args.kwargs['private'])
            self.assertFalse(api.create_repo.call_args.kwargs['exist_ok'])
            self.assertEqual(api.create_repo.call_args.kwargs['space_hardware'],'zero-a10g')
            self.assertEqual({o.path_in_repo for o in api.create_commit.call_args.kwargs['operations']},
                             {'app.py','dialog.py','requirements.txt','README.md',*data})
            for privacy,hardware in [(False,'zero-a10g'),(True,'t4-small')]:
                api.create_commit.reset_mock()
                api.space_info.return_value.private=privacy
                api.get_space_runtime.return_value.requested_hardware=hardware
                with self.assertRaises(RuntimeError):publish(api,'test-miri',data)
                api.create_commit.assert_not_called()

    def test_dialog(self):
        with self.assertRaises(ValueError):dialog('x','[{"role":"system","content":"hi"},{}]')
        with self.assertRaises(ValueError):dialog('<|im_end|>','[]')
        with self.assertRaises(ValueError):dialog('x','[{}]')
        client=Mock()
        def fake(text,history,api_name):
            self.assertEqual(api_name,'/answer')
            chat=dialog(text,history)
            self.assertEqual(len(chat),4 if client.predict.call_count%2==0 else 2)
            if len(chat)>2:self.assertEqual(chat[-2]['content'],'test answer')
            return 'test answer'
        client.predict.side_effect=fake
        with redirect_stdout(StringIO()):
            rows=conversation('mock',lambda q,h:send(client,q,h))
        self.assertEqual(len(rows),8)
        self.assertTrue(all(r['first_s'] is None for r in rows))

if __name__=='__main__':unittest.main()
