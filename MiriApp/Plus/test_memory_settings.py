"""Exercise local settings without opening the real vault."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from cryptography.exceptions import InvalidTag
import miri


class MemorySettings(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "demo.miri"
        override = patch.object(miri, "vault", path)
        override.start()
        self.addCleanup(override.stop)
        self.auth = {"password": "random demo string"}
        self.on = dict.fromkeys(miri.MEMORY_DEFAULTS, True)

    def test_restore_and_erase(self):
        miri.save_memory_settings(self.on)
        self.assertEqual(miri.memory("create", self.auth)["settings"], self.on)
        before = miri.vault.read_bytes()
        flags = dict(self.on, journal=False, persistLearning=False)
        miri.memory("memory-settings", dict(self.auth, settings=flags))
        self.assertEqual(miri.vault.read_bytes(), before)
        self.assertEqual(json.loads(miri.memory_settings_file().read_text()), flags)
        self.assertEqual(miri.memory("open", self.auth)["settings"], flags)
        miri.memory("erase", self.auth)
        self.assertFalse(miri.memory_settings_file().exists())

    def test_no_silent_recording(self):
        self.assertFalse(miri.memory("create", self.auth)["settings"]["journal"])
        with self.assertRaises(InvalidTag):
            miri.memory("memory-settings", dict(password="incorrect password", settings=self.on))
        for value in [dict(self.on, auto=1), dict(self.on, secret="extra"), {}]:
            with self.assertRaises(ValueError):
                miri.memory("memory-settings", dict(self.auth, settings=value))
        self.assertFalse(miri.memory_settings_file().exists())
        miri.save_memory_settings(self.on)
        miri.memory_settings_file().write_text("{broken")
        self.assertFalse(any(miri.memory("open", self.auth)["settings"].values()))
