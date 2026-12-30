"""Public navigation and contact flows in the static Peil site."""
import pytest
from playwright.sync_api import expect
from tests.conftest import PAGES, BLOG_POSTS


@pytest.mark.parametrize("route", PAGES)
def test_page(page, local_server, route):
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
    page.goto(local_server + route)
    expect(page.locator("main h1")).to_be_visible()
    expect(page.locator("header nav a")).to_have_text(["About", "Services", "Contact", "Blog"])
    if route != "/index.html":
        active = "Blog" if route.startswith("/blog/") else "Services"
        expect(page.locator("header nav [aria-current=page]")).to_have_text(active)
    if route in BLOG_POSTS:
        expect(page.locator("article h1")).to_be_visible()
    if route in ("/blog/index.html", "/blog/page/2/index.html"):
        assert page.locator(".blog-card").count() == (6 if route == "/blog/index.html" else 5)
    assert page.locator("body > footer div a").evaluate_all("aa=>aa.map(a=>a.href)") == [
        "https://www.linkedin.com/in/marcusbakker", "https://github.com/marcusbakker",
        "https://x.com/Bakk3rM"]
    social = page.locator('body > footer a[href^="https:"]')
    expect(social).to_have_text(["LinkedIn", "GitHub", "X"])
    for link in social.all():
        expect(link.locator('svg[aria-hidden="true"] path')).to_be_visible()
    for logo in page.locator("header .logo, footer .logo").all():
        expect(logo).to_be_visible()
        assert "logo.png" in logo.evaluate("el=>getComputedStyle(el,'::before').maskImage")
    page.locator("header .logo").click()
    expect(page).to_have_url(local_server + "/")
    assert not errors


@pytest.mark.parametrize("width", [320, 390, 768, 1280])
def test_navigation(page, local_server, width):
    page.set_viewport_size(dict(width=width, height=800))
    page.goto(local_server + "/")
    page.keyboard.press("Tab")
    expect(page.locator(".skip")).to_be_focused()
    page.keyboard.press("Enter")
    expect(page).to_have_url(local_server + "/#main")
    page.locator(".hero .alt").click()
    expect(page).to_have_url(local_server + "/services/")
    page.locator(".cta a").click()
    expect(page.locator("#contact")).to_be_in_viewport()
    expect(page.locator("#contact .btn")).to_have_attribute("href", "mailto:marcus@mbsecure.nl")
    expect(page.locator(".details a")).to_have_text(["marcus@mbsecure.nl", "+31 6 41 54 50 71"])
    expect(page.locator(".details a").last).to_have_attribute("href", "tel:+31641545071")
    for label, path in [("Services", "/services/"), ("Blog", "/blog/"),
                        ("About", "/#about"), ("Contact", "/#contact")]:
        page.locator("header nav").get_by_text(label, exact=True).click()
        expect(page).to_have_url(local_server + path)
        expect(page.locator("header nav [aria-current]")).to_have_text(label)
        if "#" in path:
            expect(page.locator(path[1:])).to_be_in_viewport()
    page.locator(".hero .btn").first.click()
    expect(page.locator("#contact .btn")).to_be_in_viewport()


@pytest.mark.parametrize("route", ["/about/", "/contact/", *BLOG_POSTS])
def test_legacy_links(page, local_server, route):
    alias = route.replace(".html", "/")
    target = route if route.endswith(".html") else "/#" + route.strip("/")
    page.goto(local_server + alias)
    expect(page).to_have_url(local_server + target)


def test_remember_theme(page, local_server):
    page.emulate_media(color_scheme="dark")
    page.goto(local_server + "/")
    for theme in ("light", "dark", "light"):
        expect(page.locator("html")).to_have_css("color-scheme", theme)
        expect(page.locator("#theme")).to_have_attribute("aria-pressed", str(theme == "dark").lower())
        page.locator("#theme").click()
        page.goto(local_server + "/services/")
        page.reload()
