"""Exercise real vault encryption using a disposable directory and a mock provider."""
from pathlib import Path
import tempfile
import threading
import json
from playwright.sync_api import sync_playwright
import miri
import organizer

def run(live=False):
    original=miri.adil.reply
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        miri.vault=Path(tmp)/'private.miri'
        organizer.STORE=Path(tmp)/'tasks.dpapi'
        seen=[]
        def reply(d,key,emit=None):
            seen.append(d)
            if live:
                result=original(d,key,emit)
                print('Context interpretation:',d.get('adapt',False),result.get('reaction','none'),flush=True)
                return result
            if d.get('adapt') and 'shoulder' in d['text']:
                return dict(spoken='You wanted to be heard.',details='',face='Gentle',reaction='listen')
            return dict(spoken='I hear you.',details='',face='Gentle')
        miri.adil.reply=reply
        server=miri.ThreadingHTTPServer(('127.0.0.1',0),miri.Handler)
        server.api_key=miri.load_secret() if live else 'mock'
        assert server.api_key
        threading.Thread(target=server.serve_forever,daemon=True).start()
        browser=None
        try:
            browser=pw.chromium.launch(channel='msedge',headless=True,args=['--mute-audio'])
            page=browser.new_page()
            page.set_default_timeout(7000)
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            url='http://127.0.0.1:'+str(server.server_port)
            def tab(t):page.click('[data-tab='+t+']')
            def wait(expr):
                for _ in range(2400 if live else 150):
                    if page.evaluate(expr):return
                    if errors:raise AssertionError(errors)
                    page.wait_for_timeout(50)
                raise AssertionError((expr,page.inner_text('#notice')))
            def unlock(create=False, persist=True):
                page.goto(url)
                wait('ready && tasksReady')
                page.evaluate('setVolume(0)')
                tab('vault')
                page.fill('#password','fictional sample')
                if create:page.fill('#again','fictional sample')
                page.click('#openVault')
                wait('!!password')
                assert page.is_checked('#persistLearning') == persist
                tab('chat')
            def send(text):
                count=len(seen)
                page.fill('#message',text)
                page.click('#go')
                wait('request===null')
                assert len(seen)>count,(text,page.inner_text('#notice'))
                if live:print(text,seen[-1]['style'],page.evaluate('historyTurns.at(-1).content')[:450],flush=True)
                assert page.evaluate("historyTurns.at(-1).role==='assistant'"),page.inner_text('#notice')
                return seen[-1]
            unlock(True)
            if '--long-memory' in __import__('sys').argv:
                assert not live
                tab('vault')
                assert not page.is_checked('#journal') and not page.is_checked('#auto')
                page.check('#journal')
                page.check('#auto')
                page.evaluate('settingsSaved')
                tab('chat')
                send('My violin is called Juniper.')
                send('When I am overwhelmed, just listen.')
                assert b'Juniper' not in miri.vault.read_bytes()
                unlock()
                assert page.is_checked('#journal') and page.is_checked('#auto')
                assert not page.is_checked('#shareMemory')
                def ask():
                    before=len(seen)
                    page.fill('#message','What is my violin called?')
                    page.click('#go')
                    wait('request===null')
                    assert len(seen)==before
                    return page.locator('#feed .bubble').last.inner_text()
                assert 'Juniper' in ask()
                assert send('I feel overwhelmed today.')['style']=='listen'
                page.evaluate("cards.find(c=>c.text.includes('Juniper')).enabled=false")
                assert 'Juniper' not in ask()
                tab('vault')
                page.uncheck('#journal')
                page.uncheck('#auto')
                page.uncheck('#persistLearning')
                page.uncheck('#adaptReplies')
                page.evaluate('settingsSaved')
                before=miri.vault.read_bytes()
                unlock(persist=False)
                assert not page.evaluate('memorySwitches.some(id=>$(id).checked)')
                send('My piano is called Iris.')
                assert miri.vault.read_bytes()==before
                tab('vault')
                for switch in ['adaptReplies','persistLearning','journal','auto']:
                    page.check('#'+switch)
                page.evaluate('settingsSaved')
                page.click('#lock')
                assert page.evaluate("!password && !cards.length && !$('journal').checked && !$('auto').checked")
                unlock()
                assert page.evaluate('memorySwitches.every(id=>$(id).checked)')
                assert not errors,errors
                print('PASS encrypted archive, restart, automatic preference, local evidence and disabled memory')
                return
            if '--grounded' in __import__('sys').argv:
                from mirilm.bench import CASES
                from mirilm.v2_data import EXTRA
                def local(text,expected):
                    count=len(seen)
                    page.fill('#message',text)
                    page.click('#go')
                    wait('request===null')
                    reply=page.locator('#feed .bubble').last.inner_text()
                    assert len(seen)==count and expected in reply,(text,reply,page.inner_text('#notice'))
                    assert "LOCAL /" in reply,reply
                tab('vault')
                page.check('#journal')
                page.check('#auto')
                tab('chat')
                assert not page.is_checked('#shareLocal')
                local("I'm excited but anxious. Just listen.", "anxious")
                assert not page.evaluate("historyTurns.some(h=>h.shared)")
                page.evaluate("document.querySelector('#shareLocal').click()")
                assert page.is_checked('#shareLocal')
                for (_,pair),expected in zip(CASES+EXTRA,[('9 minutes','7 minutes'),('Pebble','blue'),
                        ('proud',None),('630.00','7.50'),('Tuesday','Room 12'),('thrilled',None),('180.00','165.00')]):
                    for text,word in zip(pair,expected):
                        if word:
                            local(text,word)
                        else:
                            data=send(text)
                            assert data['history'][-2]['content']==pair[0],data
                            assert not any('bicycle' in h['content'] or 'pottery' in h['content'] for h in data['history'])
                page.evaluate("document.querySelector('#shareLocal').click()")
                assert not page.evaluate("historyTurns.some(h=>h.shared)")
                unlock()
                tab('vault')
                page.check('#auto')
                tab('chat')
                local("What colour is my bicycle?", "blue")
                assert page.locator('#feed .bubble').last.locator('details').count()
                tab('vault')
                page.uncheck('#auto')
                tab('chat')
                send("What colour is my bicycle?")
                assert not errors,errors
                print('PASS local tools, consent, persisted evidence, provider handoff')
                return
            if '--mirilm' in __import__('sys').argv:
                tab('vault')
                page.check('#journal')
                tab('chat')
                send('What is the first step when calibrating the fictional Teal Finch sensor?')
                send('Correction: Put the Teal Finch sensor on a flat surface before calibration.')
                send('How do I calculate the mean of 4 and 8?')
                send('That worked!')
                unlock()
                tab('vault')
                page.click('#lmReview summary')
                entries=page.locator('#lmRows .task')
                assert entries.count()==2,page.inner_text('#lmCount')
                fixed=entries.filter(has_text='Correction')
                assert 'flat surface' in fixed.locator('textarea').last.input_value()
                assert entries.filter(has_text='Positive reaction').count()==1
                fixed.locator('input').check()
                with page.expect_download() as download:
                    page.click('#lmExport')
                row=json.loads(download.value.path().read_text(encoding='utf8'))
                assert row['approved'] and 'flat surface' in row['answer'] and 'Finch' in row['question']
                page.check('#auto')
                tab('chat')
                before=len(seen)
                page.fill('#message','What is the first step when calibrating the fictional Teal Finch sensor?')
                page.click('#go')
                wait('request===null')
                assert len(seen)==before and 'flat surface' in page.locator('#feed').last.inner_text()
                tab('vault')
                page.uncheck('#adaptReplies')
                assert not entries.count()
                page.evaluate('lock();true')
                assert not page.inner_text('#lmRows') and not errors,errors
                print('PASS MiriLM automatic pairing, correction, reload, selective export and privacy')
                return
            assert send('I feel nervous about presenting my project tomorrow. Any ideas?')['style']=='auto'
            assert send('Honestly, I needed a shoulder, not a checklist.')['adapt']
            assert page.evaluate("cards.map(c=>c.text)")==['Support · Just listen · pressure · automatic']
            assert b'Just listen' not in miri.vault.read_bytes()
            unlock()
            d=send('I feel overwhelmed about my exam tomorrow.')
            assert d['style']=='listen' and not d['facts'] and not d['history']
            assert send('Explain why soap makes bubbles.')['style']=='auto'
            assert send('That was too long.')['depth']=='brief'
            unlock()
            assert send('Explain how rainbows form.')['depth']=='brief'
            assert page.evaluate('cards.length')==2
            print('PASS automatic preferences after reload, no manual teaching')
            if live:return
            tab('vault')
            for _ in range(2):
                page.locator('#lessons').get_by_text('Forget',exact=True).first.click()
                wait('!writingLesson')
            unlock()
            tab('vault')
            page.uncheck('#adaptReplies')
            tab('chat')
            send('I feel nervous today')
            send('That was too long.')
            assert page.evaluate('!cards.length&&!temporaryLessons.length')
            tab('vault')
            page.check('#adaptReplies')
            page.uncheck('#persistLearning')
            tab('chat')
            send('Explain the tides')
            send('Too long.')
            assert page.evaluate('!cards.length&&temporaryLessons.length===1')
            page.click('#clear')
            assert page.evaluate('!temporaryLessons.length')
            tab('vault')
            page.check('#persistLearning')
            tab('chat')
            assert send('I feel sad today')['style']=='auto'
            menu=page.locator('#feed details').last
            menu.locator('summary').click()
            menu.locator('[aria-label="Reply preference"]').select_option(label='Just listen')
            menu.get_by_text('Apply',exact=True).click()
            wait('cards.length===1&&!writingLesson')
            assert b'Just listen' not in miri.vault.read_bytes()
            unlock()
            d=send('I am tired today')
            assert d['style']=='listen' and not d['facts'] and 'Just listen' not in json.dumps(d)
            assert send('Explain gravity')['style']=='auto'
            tab('vault')
            page.locator('#lessons select').first.select_option(label='Give practical steps')
            page.locator('#lessons').get_by_text('Update',exact=True).click()
            wait('!writingLesson')
            tab('chat')
            assert send('I am nervous')['style']=='help'
            tab('vault')
            page.locator('#lessons').get_by_text('Forget',exact=True).click()
            wait('!writingLesson&&cards.length===0')
            unlock()
            assert send('I feel sad today')['style']=='auto'
            page.evaluate("""()=>{
             historyTurns=[1,2,3].map(days=>{
               const d=new Date();d.setDate(d.getDate()-days);
               return {role:'user',content:'I am studying',date:d.toISOString(),id:String(days)}
             })
            }""")
            tab('vault')
            page.check('#habitHints')
            page.click('#patternPanel summary')
            wait("$('patterns').textContent.includes('recurring')")
            assert 'recurring' in page.inner_text('#patterns')
            tab('chat')
            assert page.is_visible('#habitHint')
            page.click('#clear')
            assert not page.locator('#habitHint').count()
            page.evaluate('lock();true')
            assert not page.evaluate('password||temporaryLessons.length||cards.length')
            assert not page.inner_text('#patterns')
            assert not errors,errors
            print('PASS encrypted feedback, reload, relevance, privacy, edit, delete and lock')
        finally:
            server.shutdown()
            server.server_close()
            if browser:browser.close()

if __name__=='__main__':
    import sys
    run('--live' in sys.argv)
