"""Layout, typography and viewer regression checks."""
import pytest
from tests.conftest import PAGES
from playwright.sync_api import expect

EQL = 'blog/2019/10/how-to-integrate-eql-into-your-tooling.html'
KQL = 'blog/2019/12/kql-cheat-sheet.html'


def header(page, url):
    page.goto(url)
    for w in (320, 390, 761, 768, 951, 1280):
        page.set_viewport_size(dict(width=w, height=800))
        for size in (16, 24, 32):
            page.evaluate("s => document.documentElement.style.fontSize=s+'px'", size)
            page.evaluate('document.fonts.ready')
            sizes = page.locator('header .logo, #theme').evaluate_all(
                'els=>els.map(e=>[e.offsetWidth,e.offsetHeight])')
            assert sizes[0][0] >= 140 and sizes[0][1] >= 44 and sizes[1] == [44,44], (w,size,sizes)
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            if w >= 761:
                assert page.locator('header nav a').evaluate_all(
                    'els=>new Set(els.map(e=>e.getBoundingClientRect().top)).size===1'), (w,size)


def wide(page, url):
    page.goto(url+EQL)
    widths = []
    for w in (1440,1920,3840,5120,6016):
        page.set_viewport_size(dict(width=w,height=810))
        widths.append(page.locator('main').evaluate('e=>e.offsetWidth'))
        article = page.locator('.blog-post-content').bounding_box()
        assert article['width']==864 and abs(article['x']*2+864-page.evaluate('document.documentElement.clientWidth'))<=1, (w, article)
    assert len(set(widths))==1, widths


def line_numbers(page, url):
    page.set_viewport_size(dict(width=390,height=810))
    page.goto(url+EQL)
    page.evaluate('document.fonts.ready')
    for size in (16,24,32,16):
        page.evaluate("s=>document.documentElement.style.fontSize=s+'px'",size)
        page.wait_for_function("""()=>[...document.querySelectorAll('pre code')].every(code=>{
            const rows=code.querySelector('.line-numbers-rows')
            return rows && Math.abs(rows.offsetHeight-code.offsetHeight)<=1
        })""",timeout=2500)


def pagination(page, url):
    for n, route in enumerate(['blog/', 'blog/page/2/'],1):
        page.goto(url+route)
        expect(page.locator('.blog-pagination [aria-current=page]')).to_have_text(str(n),timeout=1000)


def palette(page, url):
    page.goto(url)
    names=page.evaluate("""()=>Array.from(document.styleSheets[0].cssRules)
        .filter(rule=>rule.selectorText===':root')
        .flatMap(rule=>Array.from(rule.style).filter(k=>rule.style.getPropertyValue(k).includes('light-dark(')))""")
    read = """names=>names.map(k=>{const el=document.createElement('span');el.style.color='var('+k+')'
          document.body.append(el);const color=getComputedStyle(el).color;el.remove();return color})"""
    expected = []
    for _ in range(2):
        expected.append(page.evaluate(read,names))
        page.locator('#theme').click()
    assert len(expected[0])==13 and expected[0]!=expected[1]
    # Exercise the fallback branch even on browsers with light-dark() support.
    def fallback(route):
        css = route.fetch().text()
        route.fulfill(content_type='text/css',body=css.replace(
            '@supports not (color:light-dark(white,black))','@supports (color:white)'))
    page.route('**/style.css',fallback)
    try:
        page.reload()
        for colors in expected:
            assert page.evaluate("""keys=>keys.every(key=>
                getComputedStyle(document.documentElement).getPropertyValue(key).trim().startsWith('#'))""",names)
            assert page.evaluate(read,names)==colors
            page.locator('#theme').click()
    finally:
        page.unroute('**/style.css',fallback)


def open_image(page,url):
    page.goto(url+KQL)
    trigger=page.locator('a.glightbox').first
    trigger.evaluate("e=>e.scrollIntoView({block:'center'})")
    trigger.focus()
    position=page.evaluate('scrollY')
    page.keyboard.press('Enter')
    page.locator('.gslide.current img').wait_for()
    return trigger,position


def motion(page,url):
    page.emulate_media(reduced_motion='reduce')
    open_image(page,url)
    assert page.evaluate("""()=>document.getAnimations().every(a=>a.effect.getTiming().duration===0)""")
    page.keyboard.press('ArrowRight')
    page.locator('.current img[src*="_2.webp"]').wait_for()
    assert page.evaluate("""()=>document.getAnimations().every(a=>a.effect.getTiming().duration===0)""")
    page.keyboard.press('Escape')
    page.locator('.glightbox-container').wait_for(state='detached')


def controls(page,url):
    open_image(page,url)
    for w in (1280,390):
        page.set_viewport_size(dict(width=w,height=800))
        sizes=page.locator('.gbtn').evaluate_all('els=>els.map(e=>[e.offsetWidth,e.offsetHeight])')
        assert len(sizes)==3 and all(min(s)>=44 for s in sizes),sizes


def alternatives(page,url):
    open_image(page,url)
    for n in range(2):
        if n: page.keyboard.press('ArrowRight')
        alt=page.locator('a.glightbox img').nth(n).get_attribute('alt')
        expect(page.locator('.gslide.current img')).to_have_attribute('alt',alt,timeout=2000)


def focus(page,url):
    for action in ['Escape','close','backdrop']:
        trigger,position=open_image(page,url)
        expect(page.locator('.gclose')).to_be_focused(timeout=1500)
        for key in ['Tab','Tab','Shift+Tab','Shift+Tab']:
            page.keyboard.press(key)
            assert page.evaluate("document.activeElement.matches('.glightbox-container .gbtn:not(.disabled)')")
        page.keyboard.press('ArrowRight')
        page.locator('.current img[src*="_2.webp"]').wait_for()
        if action=='Escape': page.keyboard.press(action)
        elif action=='close': page.locator('.gclose').click()
        else: page.mouse.click(5,5)
        page.locator('.glightbox-container').wait_for(state='detached')
        expect(trigger).to_be_focused(timeout=1500)
        assert abs(page.evaluate('scrollY')-position)<=1


checks=(header,wide,line_numbers,pagination,palette,motion,controls,alternatives,focus)


@pytest.mark.parametrize("check", checks)
def test_peil(page, local_server, check):
    page.set_default_timeout(5000)
    check(page, local_server + "/")


@pytest.mark.parametrize("route", PAGES)
def test_resize(page, local_server, route):
    page.goto(local_server + route)
    page.evaluate("document.fonts.ready")
    for width in (1440, 1024, 768, 390, 320, 1280):
        page.set_viewport_size(dict(width=width, height=810))
        assert page.evaluate("""() => document.documentElement.scrollWidth <= innerWidth &&
            [...document.querySelectorAll('header nav a, .btn, main img, .signal-field')].every(el=>{
                const r=el.getBoundingClientRect()
                return r.left>=0 && r.right<=innerWidth+1 && r.width>0
            })"""), (route, width)
        if route == "/services/index.html":
            assert page.locator(".service .signal-field").count() == 3
            assert page.locator(".signal-field").evaluate_all("""els=>els.every(el=>{
                const r=el.getBoundingClientRect(), h=el.nextElementSibling.getBoundingClientRect()
                return el.querySelector('desc') && r.width>=175 &&
                  (innerWidth>950?r.right<=h.left:r.bottom<=h.top)
            })""")
        if route == "/index.html":
            assert page.locator(".portrait img").evaluate("el=>el.currentSrc.endsWith('.webp')")
        if page.locator(".blog-post-content").count():
            assert page.locator(".blog-post-content").bounding_box()["width"] <= 864
            assert page.locator("pre").evaluate_all("els=>els.every(e=>e.scrollWidth<=e.clientWidth+1)")
