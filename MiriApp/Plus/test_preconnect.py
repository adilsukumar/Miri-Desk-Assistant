"""No live credentials, prompts or external requests required."""
import unittest
from unittest.mock import patch, MagicMock
import adil
import cloud
import preconnect


class Handshake(unittest.TestCase):
    def setUp(self):
        self.options = dict(cloud=True, fallback=True, extraRoutes=True, block=True, public=True)
        for state in (preconnect._recent, cloud._idle, adil.cooldown, adil.public_requests):
            ctx = patch.dict(state, {}, clear=True)
            ctx.start()
            self.addCleanup(ctx.stop)
        ctx = patch.object(cloud, 'NVIDIA_KEY', '')
        ctx.start()
        self.addCleanup(ctx.stop)

    def test_cloud_permission(self):
        self.assertEqual(preconnect.targets({}, 'secret'), [])
        self.assertEqual(preconnect.targets(dict(self.options, fallback=False), ''), [])
        self.assertEqual(preconnect.targets(dict(cloud=True, fallback=True, host='invalid'), ''), [])

    @patch.object(adil.quota, 'status', return_value={'problem':'limited'})
    def test_capped(self, status):
        self.assertEqual(preconnect.targets(self.options, 'test'), ['api.free.ai', 'ai-gateway.kilo.ai'])
        adil.cooldown['freeai:auto'] = float('inf')
        self.assertEqual(preconnect.targets(self.options, 'test'), ['ai-gateway.kilo.ai', 'blockrun.ai'])
        adil.cooldown[cloud.KILO_SUPER] = float('inf')
        self.assertEqual(preconnect.targets(self.options, 'test'), ['blockrun.ai', cloud.OVH_HOST])

    @patch.object(preconnect.http.client, 'HTTPSConnection')
    def test_no_http_request(self, factory):
        preconnect._open('api.free.ai')
        conn = factory.return_value
        conn.connect.assert_called_once()
        conn.request.assert_not_called()
        self.assertIs(cloud._idle['api.free.ai'][1], conn)

    @patch.object(preconnect.http.client, 'HTTPSConnection')
    def test_do_not_replace_active_connection(self, factory):
        real = MagicMock()
        cloud._idle['api.free.ai'] = (0, real)
        preconnect._open('api.free.ai')
        factory.return_value.close.assert_called_once()
        self.assertIs(cloud._idle['api.free.ai'][1], real)

    @patch.object(preconnect.threading, 'Thread')
    def test_repeated_previews(self, thread):
        for _ in range(10):
            preconnect.start(self.options, '')
        self.assertEqual(thread.call_count, 2)
