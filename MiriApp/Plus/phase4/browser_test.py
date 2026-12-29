"""Isolated Edge integration. A disposable vault, no external requests or microphone."""

import json
import sys
import tempfile
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import miri


class Isolated(miri.Handler):
    def do_POST(self):
        if self.path not in {"/status", "/ground", "/quota", "/health"}:
            return self.send({}, status=403)
        super().do_POST()


def test():
    with tempfile.TemporaryDirectory() as folder, sync_playwright() as pw:
        miri.vault = Path(folder) / "fiction.miri"
        miri.KEYFILE = Path(folder) / "no-key"
        miri.cloud.NVIDIA_KEY = ""
        browser = pw.chromium.launch(channel="msedge", headless=True)

        def start():
            server = miri.ThreadingHTTPServer(("127.0.0.1", 0), Isolated)
            server.api_key = ""
            threading.Thread(target=server.serve_forever, daemon=True).start()
            page = browser.new_page()
            page.set_default_timeout(9000)
            page.on("pageerror", lambda e: print("JS error", e, flush=True))
            url = f"http://127.0.0.1:{server.server_port}"
            page.route(
                "**/*",
                lambda route: route.continue_() if route.request.url.startswith(url + "/") else route.abort(),
            )
            page.goto(url)
            page.click("[data-tab=vault]")
            page.wait_for_function("document.querySelector('#passNote').textContent.length > 0")
            return server, page

        def stop():
            page.close()
            server.shutdown()
            server.server_close()

        def send(text, expected):
            page.fill("#message", text)
            page.click("#go")
            try:
                page.locator("#feed .bubble:not(.mine)").last.filter(has_text=expected).wait_for()
            except Exception:
                print(page.inner_text("#feed")[-600:], page.inner_text("#notice"), flush=True)
                raise
            page.wait_for_function("!document.querySelector('#go').disabled")
            print("Passed", text[:45], flush=True)

        server, page = start()
        try:
            page.evaluate("document.querySelector('#recent').checked=true")
            page.click("[data-tab=chat]")
            safe = page.evaluate(
                "validateReply('I remember your brother. You can appreciate his help and still feel uneasy about the cost.')"
            )
            assert safe == "You can appreciate his help and still feel uneasy about the cost.", safe
            assert "verify" in page.evaluate("validateReply('I saved that for you.')")
            send(
                "A floating raft weighs 23 newtons. I add a 4 newton crate. It still floats. What changes?",
                "27 newtons",
            )
            send(
                "I push it down with 6 newtons. It is stationary. What does the displaced water weigh?",
                "33 newtons",
            )
            send("I release it. Immediately what is the net force?", "6 newtons upward")
            send(
                "We have 72 minutes for a showcase including an 8 minute opening. Nine teams each get six minutes. What is left?",
                "10 minutes left",
            )
            send("Three teams merge into one. Recalculate.", "7 teams")
            send("Add a 5 minute break. Can each team have two more minutes?", "3 minutes left")
            send("Is 19 × (7 + 4) = 199 correct?", "209")
            send(
                "I have 94 minutes starting at 11:35 pm. Three 25-minute study blocks, a 7-minute break between blocks, and review. Give exact times.",
                "1:09 am next day",
            )
            send(
                "The start is delayed by 11 minutes. The finish is fixed. How much review?", "6 minutes short"
            )
            send("What is the capital of Canada?", "Ottawa")
            assert page.locator("#feed a").last.get_attribute("href").startswith("https://api.worldbank.org/")
            send("How long is a solar day on Mercury?", "176 Earth days")
            assert page.locator("#feed a").last.get_attribute("href").startswith("https://science.nasa.gov/")
            assert page.evaluate("historyTurns.every(h=>!h.shared)")
            # Explicitly simulate an attempted request with no assistant reply.
            # Only the permitted correction should survive into the next prompt.
            requests = []

            def simulated(route):
                requests.append(route.request.post_data_json)
                final = (
                    {"problem": "Simulated provider timeout", "attempted": ["test"]}
                    if len(requests) == 1
                    else {"spoken": "Test reply", "details": "", "face": "Calm", "model": "fixture"}
                )
                route.fulfill(content_type="application/x-ndjson", body=json.dumps({"final": final}) + "\n")

            page.route("**/stream", simulated)
            page.evaluate("""()=>{clearChat();for(const id of ['cloudOn','freeFallback','extraRoutes','extraHistory','shareHistory','recent'])$(id).checked=true;
                $('cloudPreview').checked=false;syncCloud()}""")
            correction = "Correction, the venue is Silver Court."
            send(correction, "Simulated provider timeout")
            send("Draft the invitation to the event.", "Test reply")
            assert requests[1]["history"] == [{"role": "user", "content": correction}], requests
        finally:
            stop()
            browser.close()


if __name__ == "__main__":
    test()
