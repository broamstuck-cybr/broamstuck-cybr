# SPDX-License-Identifier: MIT
"""CPU-only browser smoke: BRAVE_BIN=/usr/bin/brave python3 tests/browser_weather.py."""
from collections import Counter
from os import environ
from pathlib import Path
from urllib.parse import urlsplit
import mimetypes

from playwright.sync_api import expect, sync_playwright

DOCS = Path(__file__).resolve().parents[1] / "docs"
SCENES = (
    "tideglass", "redwake", "bellstorm", "floating_lights", "foxsnow",
    "orchard", "sunbreak", "maple", "inkfall", "fireflies",
)

def main():
    files = Counter()
    remote = []
    bad_key = None

    def local(route):
        u = urlsplit(route.request.url)
        if u.hostname != "weather.test":
            remote.append(u.hostname)
            route.abort()
            return
        path = (DOCS / (u.path.lstrip("/") or "index.html")).resolve()
        if path.is_relative_to(DOCS) and path.is_file():
            files[u.path] += 1
            if bad_key and path.name == bad_key + ".svg":
                route.fulfill(status=404, body="Inert missing test file")
            else:
                route.fulfill(path=path, content_type=mimetypes.guess_type(path.name)[0] or "application/octet-stream")
        else:
            route.abort()

    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=environ.get("BRAVE_BIN", "/usr/bin/brave"),
            args=["--disable-gpu", "--disable-webgl", "--disable-background-networking"],
        )
        page = browser.new_page(viewport={"width": 930, "height": 790}, reduced_motion="reduce")
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.route("**/*", local)
        select = page.get_by_role("combobox", name="Weather prints")
        folio = page.get_by_role("group", name="Weather prints")
        plate = page.locator("#sky-print-image")
        matrix = page.locator("#matrix-inspector")
        note = page.locator("#sky-print-note")
        original = "Ten imaginary landscapes. Pick a print or leave the original sky."
        for w in (320, 375, 930):
            page.set_viewport_size({"width": w, "height": 790})
            before = files.copy()
            page.goto("https://weather.test/")
            expect(folio).to_be_visible()
            expect(matrix).not_to_be_empty()
            expect(select).to_have_value("")
            expect(note).to_have_text(original)
            assert not (files - before).keys() & {f"/assets/weather/{k}.svg" for k in SCENES}
            assert page.locator("#sky-print-image:not([src])").count() == 1
            assert page.locator("#sky-print-choice option").count() == 11
            # Native keyboard focus and keyboard selection.
            page.keyboard.press("Tab")
            expect(select).to_be_focused()
            page.keyboard.press("ArrowDown")
            expect(select).to_have_value("tideglass")
            expect(plate).to_be_visible()
            # The same single DOM image and no pointer interception for 10/10.
            for key in SCENES:
                select.select_option(key)
                expect(plate).to_be_visible()
                expect(plate).to_have_attribute("src", f"./assets/weather/{key}.svg")
                assert plate.evaluate("""img => {
                    const r = img.getBoundingClientRect();
                    return img.naturalWidth===1168 && img.naturalHeight===236 &&
                      document.elementFromPoint(r.left+r.width/2, r.top+75).id==="panorama-canvas" &&
                      img.getAnimations().length===0 && r.right<=innerWidth &&
                      document.documentElement.scrollWidth<=innerWidth;
                }"""), (w,key)
                assert folio.evaluate("""p => Array.from(p.querySelectorAll('select,button')).every(node => {
                  const r=node.getBoundingClientRect();
                  return r.height >= 44 && r.width >= 44 && r.right <= innerWidth;
                })"""), (w,key)
                preview = environ.get("WEATHER_PREVIEWS")
                if preview and key in ("redwake", "tideglass","orchard") and w in (375, 930):
                    page.locator(".sky-observatory").screenshot(path=f"{preview}/{key}-{w}.png",animations="disabled")
            assert not errors, errors
            assert not remote, remote
            # Existing native controls are still docked and functional with the print on.
            saved = matrix.inner_text()
            page.locator("#matrix-canvas").press("ArrowLeft")
            expect(matrix).not_to_have_text(saved)
            page.locator('[data-expand-3d="v3"]').click()
            expect(page.get_by_role("dialog")).to_be_visible()
            page.get_by_role("button", name="Wire", exact=True).click()
            expect(page.get_by_role("button", name="Solid", exact=True)).to_be_visible()
            page.get_by_role("button", name="Close", exact=True).click()
            expect(page.get_by_role("dialog")).to_be_hidden()
            page.get_by_role("button", name="Clear print").click()
            expect(plate).to_be_hidden()
            expect(select).to_have_value("")
            page.get_by_role("button", name="Surprise me").click()
            expect(plate).to_be_visible()
            assert select.input_value() in SCENES
            assert select.input_value() != SCENES[-1]
            print(f"{w}px: 10 prints, original/reveal, keyboard, 360°/wire, contribution keys; no eager art")
        # Pressing reset while another image is pending cannot restore stale art.
        page.goto("https://weather.test/")
        page.evaluate("""() => {
          const pick = document.querySelector('#sky-print-choice');
          pick.value = 'orchard';
          pick.dispatchEvent(new Event('change'));
          document.querySelector('#sky-print-action').click();
        }""")
        expect(plate).to_be_hidden()
        expect(note).to_have_text(original)
        # Simulated same-origin asset failure falls back without affecting controls.
        bad_key = "bellstorm"
        select.select_option(bad_key)
        expect(select).to_have_value("")
        expect(plate).to_be_hidden()
        expect(note).to_contain_text("couldn’t load")
        assert not errors, errors
        assert not remote, remote
        browser.close()
        print("Pending clear and missing asset fallback: PASS")


if __name__ == "__main__":
    main()
