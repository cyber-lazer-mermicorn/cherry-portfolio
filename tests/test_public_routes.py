"""Regression checks for the publicly verified Mermicorn navigation routes."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
from xml.etree import ElementTree
import unittest

ROOT = Path(__file__).resolve().parents[1]
PORTFOLIO = "https://cherry-portfolio-steel.vercel.app"
DESTINATIONS = {
    "Travel Deal Lab": "https://ai-deal-finder.vercel.app",
    "Ravewear Studio": "https://cherry-ravewear-studio.vercel.app",
    "Auto Matchmaker": "https://cherry-auto-matchmaker.vercel.app",
    "Numismatic Lab": "https://cherry-numismatic-auction-lab.vercel.app",
    "Rift Lab": "https://cherry-rift-lab.vercel.app",
    "Chance Game Lab": "https://cherry-chance-game-lab.vercel.app",
    "Operator Apprenticeship": "https://cherry-operator-apprenticeship.vercel.app",
}


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.pads = []
        self.urls = []
        self.canonical = []
        self.social_url = []
        self.anchor = None
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        for key in ("href", "src", "content"):
            value = attrs.get(key, "")
            if value.startswith(("https://", "http://")):
                self.urls.append(value)
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonical.append(attrs.get("href"))
        if tag == "meta" and attrs.get("property") == "og:url":
            self.social_url.append(attrs.get("content"))
        if tag == "a" and "lilypad" in attrs.get("class", "").split():
            self.anchor = [attrs["href"], ""]

    def handle_data(self, data):
        if self.anchor is not None:
            self.anchor[1] += data

    def handle_endtag(self, tag):
        if tag == "a" and self.anchor is not None:
            self.pads.append(self.anchor)
            self.anchor = None


class PublicRoutes(unittest.TestCase):
    def setUp(self):
        self.page = Page((ROOT / "index.html").read_text(encoding="utf-8"))

    def test_all_seven_reachable_product_cards(self):
        for title, url in DESTINATIONS.items():
            with self.subTest(title=title):
                self.assertEqual([href for href, label in self.page.pads if title in label], [url])

    def test_commerce_does_not_send_visitors_to_broken_service(self):
        cards = [(href, label) for href, label in self.page.pads if "Commerce AI" in label]
        self.assertEqual(len(cards), 1)
        self.assertEqual(cards[0][0], "https://github.com/cyber-lazer-mermicorn/mermicorn-commerce-ai")
        self.assertIn("Unavailable", cards[0][1])

    def test_no_unregistered_domain_urls(self):
        stale = [url for url in self.page.urls if (urlparse(url).hostname or "").endswith("lazermermicorn.com")]
        self.assertEqual(stale, [])

    def test_self_identity_and_crawler_routes(self):
        self.assertEqual(self.page.canonical, [PORTFOLIO + "/"])
        self.assertEqual(self.page.social_url, [PORTFOLIO])
        root = ElementTree.parse(ROOT / "sitemap.xml")
        self.assertEqual([node.text for node in root.findall(".//{*}loc")], [PORTFOLIO + "/"])
        self.assertIn("Sitemap: " + PORTFOLIO + "/sitemap.xml", (ROOT / "robots.txt").read_text())


if __name__ == "__main__":
    unittest.main()
