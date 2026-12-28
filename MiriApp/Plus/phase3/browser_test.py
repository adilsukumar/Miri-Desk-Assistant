"""Isolated Edge integration. A disposable vault, no external requests or microphone."""
import sys, threading, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import miri

class Isolated(miri.Handler):
    def do_POST(self):
        if self.path not in {'/status','/memory-settings','/open','/create','/save','/append','/ground','/quota','/health'}:
            return self.send({},status=403)
        super().do_POST()

def test():
    with tempfile.TemporaryDirectory() as folder, sync_playwright() as pw:
        miri.vault=Path(folder)/'fiction.miri'
        miri.KEYFILE=Path(folder)/'no-key'
        miri.cloud.NVIDIA_KEY=''
        browser=pw.chromium.launch(channel='msedge',headless=True)
        def start():
            server=miri.ThreadingHTTPServer(('127.0.0.1',0),Isolated)
            server.api_key=''
            threading.Thread(target=server.serve_forever,daemon=True).start()
            page=browser.new_page()
            page.set_default_timeout(9000)
            page.on('pageerror',lambda e:print('JS error',e,flush=True))
            url=f'http://127.0.0.1:{server.server_port}'
            page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(url+'/') else route.abort())
            page.goto(url)
            page.click('[data-tab=vault]')
            page.wait_for_function("document.querySelector('#passNote').textContent.length > 0")
            page.fill('#password','disposable-test-pass')
            if not miri.vault.exists():page.fill('#again','disposable-test-pass')
            page.click('#openVault')
            page.wait_for_selector('#inside')
            return server,page
        def stop():
            page.close()
            server.shutdown()
            server.server_close()
        def send(text,expected):
            page.fill('#message',text)
            page.click('#go')
            try:
                page.locator('#feed .bubble:not(.mine)').last.filter(has_text=expected).wait_for()
            except Exception:
                print(page.inner_text('#feed')[-600:],page.inner_text('#notice'),flush=True)
                raise
            page.wait_for_function("!document.querySelector('#go').disabled")
            print('Passed',text[:45],flush=True)
        server,page=start()
        page.check('#journal')
        page.check('#auto')
        page.click('[data-tab=chat]')
        send('Remember that my ceramics tutor is Lina. My studio number is 418.','Lina')
        send('Remember that I was nervous about the Aurora kiln because my first bowl cracked.','Aurora kiln')
        send('Correction: my ceramics tutor is Farah.','excluded 1')
        stop()
        server,page=start()
        assert page.is_checked('#auto') and page.is_checked('#journal')
        page.click('[data-tab=chat]')
        send('Who is my ceramics tutor?','Farah')
        assert 'Lina' not in page.inner_text('#feed')
        send('What is my studio number?', '418')
        send('I finally used the Aurora kiln again!','An earlier moment')
        page.get_by_text('An earlier moment',exact=False).last.click()
        assert 'first bowl cracked' in page.inner_text('#feed')
        send('Show me everything about Aurora kiln','earlier entries')
        assert 'first bowl cracked' in page.inner_text('#feed')
        page.fill('#message','Forget my ceramics tutor')
        page.click('#go')
        page.wait_for_selector('#memoryReview[open]')
        assert 'Farah' in page.inner_text('#memoryReview') and 'Lina' in page.inner_text('#memoryReview')
        page.click('#memoryReview button:first-of-type')
        page.wait_for_selector('#memoryReview',state='hidden')
        send('Who is my ceramics tutor?','Farah')
        page.fill('#message','Forget my ceramics tutor')
        page.click('#go')
        page.click('#memoryReview button:last-child')
        page.get_by_text('selected records from this vault',exact=False).wait_for()
        stop()
        server,page=start()
        data=miri.memory('open',{'password':'disposable-test-pass'})['cards']
        assert not any(any(s in r['text'] for s in ['Farah','Lina','Forget my ceramics']) for r in data)
        assert any('first bowl cracked' in r['text'] for r in data)
        page.click('[data-tab=chat]')
        send('Who is my ceramics tutor?','verify')
        send('What do you remember about Lina?', 'couldn’t find that topic')
        send('What is my studio number?', '418')
        stop()
        browser.close()
        print('PASS three independent servers and vault reopens')

if __name__=='__main__':test()
