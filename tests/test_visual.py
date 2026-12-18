"""Compare the release to local screenshots of the approved Peil design."""
from pathlib import Path
from io import BytesIO

import pytest
from PIL import Image, ImageChops
from tests.conftest import PAGES

BASE = Path(__file__).parent / "snapshots" / "peil-svg"


def capture(page, origin, route, width, theme):
    page.set_viewport_size({"width": width, "height": 810})
    page.goto(origin + route)
    if page.locator("#theme").get_attribute("aria-pressed") != str(theme == "dark").lower():
        page.locator("#theme").click()
    page.evaluate("""async () => {
        await document.fonts.ready;
        await Promise.all([...document.images].map(img => {
            img.loading = 'eager';
            return img.decode();
        }));
        await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    }""")
    return page.screenshot(full_page=True, animations="disabled")


def reference(route, width, theme):
    return BASE / f"{route.strip('/').replace('/', '-')}-{width}-{theme}.png"


@pytest.mark.parametrize("route", PAGES)
@pytest.mark.parametrize("width", (375, 1280))
@pytest.mark.parametrize("theme", ("light", "dark"))
def test_visual(page, local_server, route, width, theme):
    path = reference(route, width, theme)
    assert path.exists(), f"Missing approved reference {path}"
    actual = Image.open(BytesIO(capture(page, local_server, route, width, theme))).convert("RGB")
    expected = Image.open(path).convert("RGB")
    assert actual.size == expected.size
    delta = ImageChops.difference(actual, expected)
    if delta.getbbox():
        actual.save(path.with_suffix(".actual.png"))
        pytest.fail(f"{path.name} differs in {delta.getbbox()}")
