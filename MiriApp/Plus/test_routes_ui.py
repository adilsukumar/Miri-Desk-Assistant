import sys,json,threading,time,tempfile
from pathlib import Path
from unittest.mock import patch
from playwright.sync_api import sync_playwright
import miri,adil,quota,cloud,blockrun
def run(live, extras=False):
    with tempfile.TemporaryDirectory() as tmp,patch.object(quota,'ROOT',Path(tmp)),sync_playwright() as pw:
        miri.vault=Path(tmp)/'test.miri'
        import organizer
        organizer.STORE=Path(tmp)/'test.dpapi'
        server=miri.ThreadingHTTPServer(('127.0.0.1',0),miri.Handler)
        server.api_key='' if live else 'sample'
        if not live:quota.remember('sample',dict(scope='account',daily=50,reset=int(time.time())+3600))
        threading.Thread(target=server.serve_forever,daemon=True).start()
        seen=[]
        original=cloud.reply
        def ask(d,k,emit=None):
            seen.append(d['model'])
            assert d['model'] in cloud.PUBLIC or (extras and (d['model']==cloud.KILO_SUPER or d['model'] in cloud.EXTRA or d['model'] in blockrun.MODELS))
            if live:return original(d,k,emit)
            if len(seen)==1:return dict(problem='busy',scope='route')
            return dict(spoken='Practice scales for three minutes.',details='Play a song for nine minutes.',face='Calm',model=d['model'])
        browser=pw.chromium.launch(channel='msedge',headless=True,args=['--mute-audio'])
        try:
            p=browser.new_page()
            errors=[]
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.goto('http://127.0.0.1:'+str(server.server_port))
            p.click('[data-tab=tools]')
            p.wait_for_timeout(500)
            if not live:assert '0 of 50' in p.inner_text('#quotaState')
            p.check('#publicRoute')
            if extras:
                p.check('#extraRoutes')
                assert not p.is_checked('#blockRoute') and not p.is_checked('#extraHistory')
                if live:p.check('#blockRoute')
                else:
                    p.check('#blockRoute')
                    p.check('#shareHistory')
                    for control in ('blockHistory','extraHistory','continuity'):
                        p.check('#'+control)
                    p.uncheck('#shareHistory')
                    for control in ('blockHistory','extraHistory','continuity'):
                        assert p.is_disabled('#'+control) and not p.is_checked('#'+control)
                    p.uncheck('#blockRoute')
            p.uncheck('#cloudPreview')
            p.click('[data-tab=chat]')
            p.evaluate('setVolume(0)')
            p.fill('#message','I am proud and scared. I just sang a duet in front of my class. Just listen.' if extras else 'I have 12 minutes to practice piano. How should I split them?')
            with patch.object(cloud,'reply',ask):
                p.click('#go')
                for i in range(750):
                    p.wait_for_timeout(100)
                    if p.evaluate('!request'):break
            result=p.locator('#feed .bubble').last.inner_text()
            print(seen,ascii(result[:320]),errors,flush=True)
            if extras:
                assert not errors and seen and any(prefix in result for prefix in ('freeai:', 'kilo:', 'block:', 'ovh:'))
                p.evaluate('lock();true')
                assert not p.is_checked('#extraRoutes') and not p.is_checked('#extraHistory')
                return
            assert not errors and seen and 'ovh:' in result
            if not live:assert len(seen)==2 and seen[0]!=seen[1]
            if not live:
                assert not p.is_checked('#shortVoice')
                p.evaluate("""()=>{ $('shareHistory').click();$('horde').click(); }""")
                assert not p.evaluate("factKey({text:'What is my address?'})")
                assert not p.evaluate("factKey({text:'What is gravity?',history:[{}]})")
                with patch.object(cloud,'reply',ask):
                    for _ in range(2):
                        p.fill('#message','What is gravity?')
                        p.click('#go')
                        p.wait_for_function('()=>!request')
                assert 'CACHED AI' in p.locator('#feed .bubble').last.inner_text()
                assert len(seen)==3
                p.evaluate("$('routeHealth').open=true")
                p.wait_for_function("()=>$('healthRows').textContent.includes('OVHcloud')")
                p.evaluate("$('forgetFacts').click()")
                assert p.evaluate("!factAnswers.size")
                p.evaluate("$('horde').click()")
                p.evaluate("""()=>{window.readBack=[];say=(text,force)=>{if(+$('volume').value)readBack.push(text)};}""")
                p.fill('#message','My friends went out without me. Just listen.')
                p.click('#go')
                p.wait_for_function("()=>!request && lastReadable.includes('left out')")
                assert p.evaluate("!readBack.length && lastReadable.length>300")
                p.keyboard.press("F8")
                assert p.evaluate("readBack.length===1 && readBack[0]===lastReadable")
                p.keyboard.press("F8")
                p.keyboard.press("F9")
                assert p.evaluate("!+$('volume').value && readBack.length===1")
                p.evaluate(r"""async()=>{
                    const stream=new ReadableStream({start(controller){window.serialTest=controller}});
                    Object.defineProperty(navigator,'serial',{value:{requestPort:async()=>({
                        open:async()=>{},readable:stream,close:async()=>{}
                    })}});
                    $('connectButtons').click();
                    for(const line of ['UNKNOWN\nMU','TE\r\nMUTE\n'])serialTest.enqueue(new TextEncoder().encode(line));
                }""")
                p.wait_for_function("()=>readBack.length===2")
                p.wait_for_timeout(260)
                p.evaluate("serialTest.enqueue(new TextEncoder().encode('READ\\n'))")
                p.wait_for_function("()=>readBack.length===3")
                assert p.evaluate("readBack.length===3")
                p.evaluate("$('reference').click()")
            p.evaluate('lock();true')
            assert not p.is_checked('#reference') and not p.evaluate("lastReadable")
            assert not errors, errors
            assert not p.is_checked('#publicRoute')
        finally:
            browser.close()
            server.shutdown()
            server.server_close()
if __name__=='__main__':run('--live' in sys.argv, '--extras' in sys.argv)
