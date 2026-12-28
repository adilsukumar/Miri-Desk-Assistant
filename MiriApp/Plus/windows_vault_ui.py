"""Run directly on Windows. Temporary DPAPI, two servers, no cloud traffic."""
import tempfile
import threading
from pathlib import Path
from unittest.mock import patch
from contextlib import ExitStack
from playwright.sync_api import sync_playwright
import miri
import organizer
from windows_vault import Account


def run():
    with tempfile.TemporaryDirectory() as temp, sync_playwright() as pw:
        folder = Path(temp)
        miri.vault = folder / 'sample.miri'
        organizer.STORE = folder / 'tasks.dpapi'
        miri.save_memory_settings(dict.fromkeys(miri.MEMORY_DEFAULTS,True))
        Account(miri.vault, folder).provision(miri.encrypt)
        browser = pw.chromium.launch(channel='msedge',headless=True,args=['--mute-audio'])
        errors = []
        seen = []

        def reply(data,key,emit=None):
            seen.append(data)
            return dict(spoken='Take your time.',details='',face='Gentle')

        def wait(expression):
            for _ in range(200):
                if page.evaluate(expression):
                    return
                page.wait_for_timeout(50)
            raise AssertionError((expression, errors, page.inner_text('#notice')))

        def send(question):
            page.fill('#message',question)
            page.click('#go')
            page.evaluate('memoryReady')
            page.wait_for_timeout(80)
            wait('request===null')
            return page.locator('#feed .bubble').last.inner_text()

        with patch('preconnect.start'), patch.object(miri.adil,'reply',reply):
            for stage in (1,2):
                with miri.ThreadingHTTPServer(('127.0.0.1',0),miri.Handler) as server, ExitStack() as cleanup:
                    server.api_key='mock'
                    server.vault_account=Account(miri.vault,folder)
                    threading.Thread(target=server.serve_forever,daemon=True).start()
                    cleanup.callback(server.shutdown)
                    page=browser.new_page()
                    page.set_default_timeout(12000)
                    page.on('pageerror',lambda exc:errors.append(str(exc)))
                    page.goto('http://127.0.0.1:'+str(server.server_port))
                    page.evaluate('setVolume(0)')
                    page.click('[data-tab=chat]')
                    if stage==1:
                        send('My violin is called Juniper.')
                        send('When I am overwhelmed, just listen.')
                        assert page.evaluate("cards.some(c=>c.type==='Feedback')")
                    else:
                        count=len(seen)
                        assert 'Juniper' in send('What is my violin called?')
                        assert len(seen)==count
                        send('I feel overwhelmed today.')
                        assert seen[-1]['style']=='listen'
                        assert not seen[-1]['facts']
                        page.click('[data-tab=vault]')
                        with page.expect_response('**/windows-lock'):
                            page.click('#lock')
                        page.reload()
                        page.evaluate('memoryReady')
                        assert page.evaluate('!password && !cards.length')
                        page.click('[data-tab=vault]')
                        page.click('#resumeWindows')
                        wait('!!password')
                        assert page.evaluate("cards.some(c=>c.text.includes('Juniper'))")
                    assert page.evaluate("typeof password==='object' && memorySwitches.every(id=>$(id).checked)")
                    assert not errors,errors
                    page.close()

        browser.close()
        print('PASS automatic Windows unlock, first turn, learning across server restart, lock and resume')


if __name__=='__main__':
    run()
