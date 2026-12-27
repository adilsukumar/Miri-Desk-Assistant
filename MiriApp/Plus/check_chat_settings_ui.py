"""Test the actual UI with a disposable configuration and no external providers."""
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from playwright.sync_api import sync_playwright
import chat_settings
import miri

with TemporaryDirectory() as tmp,sync_playwright() as pw:
    profile=Path(tmp)/"chat.json"
    flags=dict.fromkeys(chat_settings.FLAGS,True)
    flags.update(shareMemory=False,horde=False,cloudPreview=False,shortVoice=False)
    chat_settings.save(profile,flags)
    miri.vault=Path(tmp)/"test.miri"
    with miri.ThreadingHTTPServer(("127.0.0.1",0),miri.Handler) as server:
        server.chat_settings=profile
        server.api_key=""
        server.free_defaults=server.shared_defaults=True
        Thread(target=server.serve_forever,daemon=True).start()
        browser=pw.chromium.launch(channel="msedge",headless=True,args=["--mute-audio"])
        p=browser.new_page()
        errors=[]
        p.on("pageerror",lambda e:errors.append(str(e)))
        p.goto("http://127.0.0.1:"+str(server.server_port))
        p.wait_for_function("chatDefaults!==null")
        for k,v in flags.items():assert p.is_checked("#"+k)==v,k
        assert not p.is_checked("#consent")
        p.evaluate("lock(true)")
        assert p.is_checked("#cloudOn") and p.is_checked("#continuity")
        assert not p.is_checked("#consent")
        p.evaluate("document.getElementById('extraHistory').click()")
        p.evaluate("chatSaved")
        p.reload()
        p.wait_for_function("chatDefaults!==null")
        assert not p.is_checked("#extraHistory")
        assert p.is_checked("#blockHistory")
        p.evaluate("document.getElementById('cloudOn').click()")
        p.evaluate("chatSaved")
        p.reload()
        p.wait_for_function("chatDefaults!==null")
        assert not p.is_checked("#cloudOn")
        assert not errors,errors
        print("PASS launch, opt-out, history, reload and microphone consent")
        browser.close()
        server.shutdown()
