"""Check static output contract after build_site.py."""
from html.parser import HTMLParser
import json
from pathlib import Path
import xml.etree.ElementTree as ET

from png_info import png_dimensions

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "dist"
SHARED = json.loads((ROOT / "content/shared.json").read_text(encoding="utf-8"))
ORIGIN = SHARED["origin"]
LOCALES = {
    "en": "/", "it": "/it/", "es": "/es/", "pt-BR": "/pt-br/",
    "fr": "/fr/", "de": "/de/", "zh-Hans": "/zh-hans/",
}


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.lang = ""
        self.links = []
        self.meta = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "html":
            self.lang = attrs["lang"]
        elif tag in ("a", "link"):
            self.links.append(attrs)
        elif tag == "meta":
            self.meta.append(attrs)


def run():
    expected = {ORIGIN + route + suffix for route in LOCALES.values()
                for suffix in ("", "privacy/")}
    sitemap = ET.parse(OUTPUT / "sitemap.xml")
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    assert {node.text for node in sitemap.findall("s:url/s:loc", ns)} == expected
    for language, route in LOCALES.items():
        for suffix in ("", "privacy/"):
            path = route + suffix
            page = Page()
            page.feed((OUTPUT / path.lstrip("/") / "index.html").read_text(encoding="utf-8"))
            assert page.lang == language
            assert [link["href"] for link in page.links if link.get("rel") == "canonical"] == [ORIGIN + path]
            expected_alt = {lang: ORIGIN + target + suffix for lang, target in LOCALES.items()}
            expected_alt["x-default"] = ORIGIN + "/" + suffix
            assert {link["hreflang"]: link["href"] for link in page.links
                    if link.get("rel") == "alternate"} == expected_alt
            assert not any("noindex" in meta.get("content", "").lower() for meta in page.meta
                           if meta.get("name") == "robots")
            assert any(meta.get("property") == "og:image" and
                       meta.get("content") == ORIGIN + "/images/og-image.png" for meta in page.meta)
            if not suffix:
                assert any(link.get("href") == route + "privacy/" for link in page.links)
            for link in page.links:
                href = link.get("href", "")
                if href.startswith("/") and not href.startswith("//"):
                    target = OUTPUT / href.split("#", 1)[0].lstrip("/")
                    assert (target / "index.html").is_file() if target.is_dir() else target.is_file(), href
    assert png_dimensions(OUTPUT / "images/og-image.png") == (1200, 630)
    assert (OUTPUT / "images/og-image.png").read_bytes() == (ROOT / "images/og-image.png").read_bytes()
    for path in SHARED["downloads"].values():
        path = path.lstrip("/")
        assert (ROOT / path).read_bytes() == (OUTPUT / path).read_bytes()
    print("Validated 14 localized routes, sitemap, hreflang, links, indexability, image, and unchanged CVs")


if __name__ == "__main__":
    run()
