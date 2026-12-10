#!/usr/bin/env python3
"""Offline static audit for the public portfolio (Python 3, stdlib only)."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import xml.etree.ElementTree as ET
import sys

ROOT = Path(__file__).resolve().parents[1]
PAGES = ["index.html", "ar.html"] + [f"project-{i}.html" for i in range(1, 11)]
ORIGIN = "omarhossam67p-ctrl.github.io"

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = set()
        self.links = []
        self.errors = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            if a["id"] in self.ids:
                self.errors.append("duplicate id: " + a["id"])
            self.ids.add(a["id"])
        if tag == "img" and "alt" not in a:
            self.errors.append("image missing alt: " + str(a.get("src")))
        if a.get("srcset"):
            for entry in a["srcset"].split(","):
                candidate = entry.strip().split()
                if candidate:
                    self.links.append(candidate[0])
        if tag == "img" and (a.get("src") or "").startswith("assets/projects/"):
            if not (a.get("width", "").isdigit() and a.get("height", "").isdigit()):
                self.errors.append("image missing intrinsic dimensions: " + a["src"])
        if tag == "a" and a.get("target") == "_blank" and "noopener" not in a.get("rel", "").split():
            self.errors.append("external tab missing noopener: " + str(a.get("href")))
        for key in ("href", "src"):
            if a.get(key):
                self.links.append(a[key])

def main():
    errors = []
    pages = {}
    for name in PAGES:
        path = ROOT / name
        if not path.is_file():
            errors.append(f"missing page: {name}")
            continue
        page = Page()
        page.feed(path.read_text(encoding="utf-8"))
        pages[name] = page
        errors.extend(f"{name}: {e}" for e in page.errors)
    checked = 0
    for name, page in pages.items():
        for link in page.links:
            url = urlsplit(link)
            if url.scheme not in ("", "http", "https") or (url.netloc and url.netloc != ORIGIN):
                continue
            raw = unquote(url.path)
            dest = (ROOT / raw.lstrip("/") if raw.startswith("/") or url.netloc else ROOT / name).resolve()
            if raw and not raw.startswith("/") and not url.netloc:
                dest = (ROOT / name).parent.joinpath(raw).resolve()
            if not raw and not url.netloc:
                dest = ROOT / name
            if dest.is_dir():
                dest = dest / "index.html"
            checked += 1
            if not dest.is_file():
                errors.append(f"{name}: missing local target {link}")
                continue
            fragment = unquote(url.fragment)
            if fragment and dest.name in pages and fragment not in pages[dest.name].ids:
                errors.append(f"{name}: missing anchor {link}")
    try:
        xml = ET.parse(ROOT / "sitemap.xml")
        urls = {urlsplit(e.text or "").path for e in xml.findall(".//{*}loc")}
        for name in PAGES:
            expected = "/" if name == "index.html" else "/" + name
            if expected not in urls:
                errors.append("sitemap missing " + expected)
    except (OSError, ET.ParseError) as e:
        errors.append("sitemap: " + str(e))
    print(f"Audited {len(pages)} public HTML pages and {checked} local references.")
    for error in errors:
        print("FAIL:", error)
    print(f"{len(errors)} issue(s). External URLs and browser rendering are not tested.")
    return bool(errors)

if __name__ == "__main__":
    sys.exit(main())
