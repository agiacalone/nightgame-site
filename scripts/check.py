#!/usr/bin/env python3
"""Check the built site, offline: links, accessibility basics and contrast.

    scripts/check.py [SITE_DIR]     # default: _site, after jekyll build

1. Links. Every internal href and src in every page leads to a file that
   was built, and every #fragment to an id on its page.
2. Accessibility basics, per page: a language, a title, one h1, headings
   that never skip a level, the landmarks (header, a labelled nav, main,
   footer) and a skip link to #main (except in records/, the game's own
   files), every image with alt text, every
   role="img" with a label, every aria-labelledby naming an id that is
   there, and every focusable scrolling screen labelled.
3. Contrast. The stylesheet's text colours against its grounds, worked
   out from _data/tokens.json and assets/css/site.css by WCAG 2.2's
   formula: body text must reach 4.5 to 1.

Prints what it checked and every failure; exits 1 if anything failed.
"""
import html.parser
import json
import os
import re
import sys
from urllib.parse import urlsplit, unquote

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)

failures = []


def fail(msg):
    failures.append(msg)


class Page(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = set()
        self.links = []          # (tag, attr, value)
        self.headings = []       # level
        self.tags = {}           # tag -> count
        self.lang = None
        self.title = ""
        self.in_title = False
        self.imgs_without_alt = 0
        self.unlabelled_img_roles = 0
        self.labelledby = []
        self.nav_unlabelled = 0
        self.focusable_unlabelled = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags[tag] = self.tags.get(tag, 0) + 1
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "title":
            self.in_title = True
        if re.fullmatch(r"h[1-6]", tag):
            self.headings.append(int(tag[1]))
        for attr in ("href", "src"):
            if attr in a:
                self.links.append((tag, attr, a[attr]))
        if tag == "img" and not a.get("alt") and a.get("alt") != "":
            self.imgs_without_alt += 1
        if a.get("role") == "img" and not (a.get("aria-label") or a.get("aria-labelledby")):
            self.unlabelled_img_roles += 1
        if "aria-labelledby" in a:
            self.labelledby.extend(a["aria-labelledby"].split())
        if tag == "nav" and not (a.get("aria-label") or a.get("aria-labelledby")):
            self.nav_unlabelled += 1
        if a.get("tabindex") == "0" and not (a.get("aria-label") or a.get("aria-labelledby")):
            self.focusable_unlabelled += 1

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data


def pages(root):
    for d, _, files in os.walk(root):
        for f in files:
            if f.endswith(".html"):
                yield os.path.join(d, f)


def target(root, page_path, url):
    """The built file a link points at, and its fragment."""
    parts = urlsplit(url)
    if parts.scheme or parts.netloc or url.startswith(("mailto:", "tel:", "data:")):
        return None, None
    path = unquote(parts.path)
    if path == "":
        f = page_path
    elif path.startswith("/"):
        f = os.path.join(root, path.lstrip("/"))
    else:
        f = os.path.normpath(os.path.join(os.path.dirname(page_path), path))
    if os.path.isdir(f):
        f = os.path.join(f, "index.html")
    return f, parts.fragment


def check_pages(root):
    parsed = {}
    for p in sorted(pages(root)):
        if os.path.basename(p) == "404.html":
            continue
        pg = Page()
        pg.feed(open(p, encoding="utf-8").read())
        parsed[p] = pg
    links = 0
    for p, pg in parsed.items():
        name = os.path.relpath(p, root)
        # Accessibility basics.
        if not pg.lang:
            fail(f"{name}: no lang on <html>")
        if not pg.title.strip():
            fail(f"{name}: no <title>")
        if pg.headings.count(1) != 1:
            fail(f"{name}: {pg.headings.count(1)} h1 elements, not one")
        prev = 0
        for level in pg.headings:
            if level > prev + 1:
                fail(f"{name}: a heading skips from h{prev} to h{level}")
            prev = level
        # The records are the game's own files, as it wrote them: no site
        # chrome, so no landmarks or skip link to look for.
        own = name.startswith("records" + os.sep)
        for tag in ("header", "nav", "main", "footer"):
            if not own and not pg.tags.get(tag):
                fail(f"{name}: no <{tag}> landmark")
        if pg.nav_unlabelled:
            fail(f"{name}: a <nav> has no label")
        if not own and "main" not in pg.ids:
            fail(f"{name}: the skip link has no #main to go to")
        if pg.imgs_without_alt:
            fail(f"{name}: {pg.imgs_without_alt} images without alt text")
        if pg.unlabelled_img_roles:
            fail(f"{name}: {pg.unlabelled_img_roles} role=img without a label")
        if pg.focusable_unlabelled:
            fail(f"{name}: {pg.focusable_unlabelled} focusable elements without a label")
        for i in pg.labelledby:
            if i not in pg.ids:
                fail(f"{name}: aria-labelledby names #{i}, which is not there")
        # Links.
        for tag, attr, url in pg.links:
            f, frag = target(root, p, url)
            if f is None:
                continue
            links += 1
            f = f.split("?")[0]
            if not os.path.exists(f):
                fail(f"{name}: {attr}={url} leads nowhere")
            elif frag and f.endswith(".html"):
                tp = parsed.get(f)
                if tp is None:
                    tp = Page()
                    tp.feed(open(f, encoding="utf-8").read())
                if frag not in tp.ids:
                    fail(f"{name}: {url}: no id #{frag} there")
    print(f"{len(parsed)} pages, {links} internal links and sources checked")
    return parsed


def luminance(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def ratio(a, b):
    la, lb = luminance(a), luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def mix(a, b, t):
    """color-mix(in srgb, a t, b)."""
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x * t + y * (1 - t)) for x, y in zip(ca, cb))


def check_contrast():
    tokens = json.load(open(os.path.join(SITE, "_data", "tokens.json"), encoding="utf-8"))["under-the-lights"]
    hexes = {k: v["$value"]["hex"] for k, v in tokens.items() if isinstance(v, dict) and "$value" in v}
    css = open(os.path.join(SITE, "assets", "css", "site.css"), encoding="utf-8").read()
    text = re.search(r"--text:\s*(#[0-9a-fA-F]{6})", css).group(1)
    # The site's own accent, where the stylesheet sets one in place of the token.
    own = re.search(r"--accent:\s*(#[0-9a-fA-F]{6})", css)
    if own:
        hexes["accent"] = own.group(1)
    bg = hexes["bg"]
    well = mix(hexes["frame"], bg, 0.40)
    stripe = mix(hexes["frame"], bg, 0.21)
    # (what, ink, ground, the least it must reach)
    pairs = [
        ("body text", text, bg, 4.5),
        ("links, strong and readings (value)", hexes["value"], bg, 4.5),
        ("labels: the nav, captions, the foot (label)", hexes["label"], bg, 4.5),
        ("keys and the notice (caution)", hexes["caution"], bg, 4.5),
        ("code in the papers (value on the well)", hexes["value"], well, 4.5),
        ("the screen-reader session (text on the well)", text, well, 4.5),
        ("table rows (text on a stripe)", text, stripe, 4.5),
        ("links under the cursor (caution)", hexes["caution"], bg, 4.5),
        ("window titles (accent)", hexes["accent"], bg, 4.5),
        ("bullets and link underlines (accent, decoration)", hexes["accent"], bg, 3.0),
        ("the focus ring (caution, non-text)", hexes["caution"], bg, 3.0),
    ]
    print("Contrast, WCAG 2.2, on Under the Lights' ground %s:" % bg)
    for what, ink, ground, need in pairs:
        r = ratio(ink, ground)
        ok = r >= need
        print(f"  {r:5.2f}:1  {ink} on {ground}  {what}" + ("" if ok else f"  FAILS {need}:1"))
        if not ok:
            fail(f"contrast: {what}: {r:.2f}:1, below {need}:1")


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else os.path.join(SITE, "_site")
    if not os.path.isdir(root):
        sys.exit(f"check.py: {root}: build the site first (jekyll build)")
    check_pages(root)
    check_contrast()
    if failures:
        print(f"\n{len(failures)} failures:")
        for f in failures:
            print("  " + f)
        sys.exit(1)
    print("\nAll checks pass.")


if __name__ == "__main__":
    main()
