"""Exercise the offline comparison in a temporary browser without touching the clipboard."""

import json
from pathlib import Path

from playwright.sync_api import sync_playwright


def test_page():
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="msedge", headless=True)
        p = b.new_page(viewport={"width": 390, "height": 844})
        p.set_default_timeout(5000)
        errors = []
        p.on("pageerror", lambda e: errors.append(str(e)))
        p.add_init_script(
            "Object.defineProperty(navigator,'clipboard',{value:{writeText:async x=>window.copied=x}})"
        )
        p.goto((Path(__file__).resolve().parent / "runs/compare.html").as_uri())
        assert p.locator("article").count() == 2 and p.locator("#next").is_disabled()
        assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
        p.click('[data-vote="A"]')
        p.fill("#note", "warm")
        p.click("#next")
        p.reload()
        assert "2 of 3" in p.inner_text("#count")
        p.click("#neither")
        p.click("#next")
        p.click("#tie")
        p.click("#next")
        assert "warm" in p.inner_text("#summary")
        with p.expect_download() as dl:
            p.click("#save")
        assert len(json.loads(Path(dl.value.path()).read_text(encoding="utf8"))["choices"]) == 3
        p.click("#copy")
        assert "warm" in p.evaluate("window.copied")
        p.click("#edit")
        assert p.input_value("#note") == "warm"
        assert not errors, errors
        b.close()
    print("Voting, reload, layout, export and edit passed")


if __name__ == "__main__":
    test_page()
