"""Tests with a temporary file and fake Android endpoints. No real device commands."""
from pathlib import Path
import tempfile,unittest
from unittest.mock import patch,Mock
import time
import organizer as org

class Tasks(unittest.TestCase):
 def test_roundtrip(self):
  with tempfile.TemporaryDirectory() as root,patch.object(org,'STORE',Path(root)/'temp.dpapi'):
   rows=org.change(dict(op='add',name='Buy orange juice',group='Shopping'))['rows']
   self.assertNotIn(b'orange juice',org.STORE.read_bytes())
   item=rows[0]['id']
   self.assertEqual(rows,org.read())
   org.change(dict(op='reschedule',id=item,due=int(time.time()*1000)+5000))
   org.change(dict(op='snooze',id=item))
   self.assertGreater(org.read()[0]['due'],time.time()*1000+590000)
   org.change(dict(op='complete',id=item))
   self.assertTrue(org.read()[0]['done'])
   org.change(dict(op='delete',id=item))
   self.assertEqual(org.read(),[])
 def test_device_paths(self):
  ctrl=org.Control()
  try:
   with patch.object(org,'devices',return_value=[dict(id='demoA'),dict(id='demoB')]),patch.object(org,'adb',return_value='') as adb,patch.object(org.subprocess,'Popen') as launch:
    with self.assertRaises(ValueError):ctrl.handle(dict(op='run',session='wrong',target='laptop',action='calculator'))
    with self.assertRaises(ValueError):ctrl.handle(dict(op='enable',phone='demoA',tablet='demoA'))
    session=ctrl.handle(dict(op='enable',pc=True,phone='demoA',tablet='demoB'))['session']
    def send(target,action):ctrl.handle(dict(op='run',target=target,action=action,session=session))
    send('phone','louder')
    adb.assert_called_with('-s','demoA','shell','input','keyevent','24')
    send('tablet','home')
    adb.assert_called_with('-s','demoB','shell','input','keyevent','3')
    send('laptop','calculator');self.assertTrue(launch.call_args.args[0][0].endswith('calc.exe'))
    with self.assertRaises(KeyError):send('tablet','open shell')
    ctrl.handle(dict(op='off',session=session))
    with self.assertRaises(ValueError):send('laptop','calculator')
  finally:ctrl.shutdown()
if __name__=='__main__':unittest.main()
