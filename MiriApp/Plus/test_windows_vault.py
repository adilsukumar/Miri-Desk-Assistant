"""Windows-only integration tests, isolated from the installed key and vault."""
import base64
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import miri
from windows_vault import Account


@unittest.skipUnless(os.name == 'nt', 'Windows DPAPI')
class WindowsVault(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        override = patch.object(miri, 'vault', self.folder / 'sample.miri')
        override.start()
        self.addCleanup(override.stop)
        self.account = Account(miri.vault, self.folder)

    def call(self, op, **params):
        return miri.memory(op, params, self.account)

    def test_restart_lock_recovery(self):
        self.account.provision(miri.encrypt)
        with self.assertRaises(FileExistsError):
            self.account.provision(miri.encrypt)
        result = self.call('windows-open')
        self.assertNotIn(self.account.unlock(False), json.dumps(result))
        old = result['handle']
        card = dict(id='x', type='You', enabled=True, date='today', text='Fictional Juniper')
        self.call('append', password=old, rows=[card], count=0, head=None)
        self.assertNotIn(b'Juniper', miri.vault.read_bytes())
        self.account = Account(miri.vault, self.folder)
        with self.assertRaises(PermissionError):
            self.call('backup', password=old, backupPassword='demo password')
        opened = self.call('windows-open')
        self.assertEqual(opened['cards'], [card])
        current = opened['handle']
        backup = self.call('backup', password=current, backupPassword='demo password')
        self.assertEqual(miri.decrypt('demo password', base64.b64decode(backup['data'])), [card])
        self.call('windows-lock', password=current)
        with self.assertRaises(PermissionError):
            self.call('windows-open')
        new = self.call('windows-open', manual=True)['handle']
        with self.assertRaises(PermissionError):
            self.call('erase', password=current)
        self.call('change', password=new, next='new sample secret')
        self.assertFalse(self.account.path.exists())
        self.assertEqual(self.call('open',password='new sample secret')['cards'],[card])

    def test_passphrase_enrollment_and_corrupt_key(self):
        import pywintypes
        secret='a disposable passphrase'
        self.call('create',password=secret)
        original=miri.vault.read_bytes()
        self.call('windows-enable',password=secret)
        self.assertNotIn(secret.encode(),self.account.path.read_bytes())
        self.account.path.write_bytes(b'broken')
        with self.assertRaises(pywintypes.error):
            self.call('windows-open')
        self.assertEqual(miri.vault.read_bytes(), original)
        self.call('erase',password=secret)
        self.assertFalse(self.account.path.exists())
