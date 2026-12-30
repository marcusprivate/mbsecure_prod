"""Keep search and sharing metadata consistent with the published pages."""
import json
from xml.etree import ElementTree

from bs4 import BeautifulSoup
from PIL import Image

from tests.conftest import BLOG_POSTS, WEBSITE_DIR


def test_sitemap_and_canonical_urls():
    origin = "https://" + (WEBSITE_DIR / "CNAME").read_text().strip()
    pages = ["/", "/services/", "/blog/", "/blog/page/2/", *BLOG_POSTS]
    sitemap = ElementTree.parse(WEBSITE_DIR / "sitemap.xml")
    urls = [node.text for node in sitemap.findall("{*}url/{*}loc")]
    assert sorted(urls) == sorted(origin + path for path in pages)
    assert f"Sitemap: {origin}/sitemap.xml" in (WEBSITE_DIR / "robots.txt").read_text()
    for path in pages:
        file = WEBSITE_DIR / path.lstrip("/")
        if file.is_dir():
            file = file / "index.html"
        page = BeautifulSoup(file.read_text(), "html.parser")
        assert page.select_one('link[rel="canonical"]')["href"] == origin + path
        assert page.select_one('meta[property="og:url"]')["content"] == origin + path


def test_consultancy_metadata():
    for path in ("index.html", "services/index.html"):
        page = BeautifulSoup((WEBSITE_DIR / path).read_text(), "html.parser")
        description = page.select_one('meta[name="description"]')["content"]
        assert page.select_one('meta[property="og:title"]')["content"] == page.title.text
        assert page.select_one('meta[property="og:description"]')["content"] == description
        image = page.select_one('meta[property="og:image"]')["content"]
        assert image == "https://www.mbsecure.nl/images/mbsecure-social.jpg"
        with Image.open(WEBSITE_DIR / "images/mbsecure-social.jpg") as card:
            assert card.size == (1200, 630)
        if path == "index.html":
            organization = json.loads(page.select_one('script[type="application/ld+json"]').string)
            assert organization["description"] == description
            config = [a["href"] for a in page.select("footer a[href]")]
            for profile in organization["founder"]["sameAs"]:
                assert profile in config
