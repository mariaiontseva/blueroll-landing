"""One breadcrumb component for every page of blueroll.app.

unify(html) takes a finished page, finds the breadcrumb that page carries (whatever older markup it uses),
and replaces it with the shared strip right under the header:

    <div id="br-crumbs" class="br-crumbs" role="navigation" aria-label="Breadcrumb"><ol><li><a href="/">Blueroll</a></li>...<li aria-current="page">Page</li></ol></div>

The strip's look lives in site-header-v3.css (#br-crumbs). Run as a script to convert the pages already on disk:

    python3 _build/crumbs.py            # convert in place
    python3 _build/crumbs.py --check    # list pages that still have an old breadcrumb
"""
import html as _html
import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEP = re.compile(r"^[\s›»>/|·•›»]*$")
CLASS_RE = re.compile(r'<(div|nav|ol|ul|p|span)\b[^>]*\bclass="[^"]*\b(?:seo-breadcrumb|breadcrumbs?|sp-breadcrumb|crumbs)\b[^"]*"[^>]*>', re.I)
# older builder pages: an unclassed div that starts with a link to the home page and a separator
INLINE_RE = re.compile(r'<div\b[^>]*>\s*<a href="/"[^>]*>\s*Blueroll\s*</a>\s*(?:<span[^>]*>\s*›\s*</span>|›)', re.I)


def _end_of_element(s, start, tag):
    """End offset (exclusive) of the element that opens at `start` with tag name `tag`."""
    depth = 0
    for m in re.finditer(r"<(/?)" + tag + r"\b[^>]*>", s[start:], re.I):
        if m.group(1):
            depth -= 1
            if depth == 0:
                return start + m.end()
        elif not m.group(0).endswith("/>"):
            depth += 1
    raise ValueError("unbalanced <%s> at %d" % (tag, start))


class _Reader(HTMLParser):
    """Collects (text, href) in reading order; text inside a link belongs to that link."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.items, self._href, self._buf = [], None, []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self._href, self._buf = dict(attrs).get("href") or "", []

    def handle_endtag(self, tag):
        if tag == "a" and self._href is not None:
            t = " ".join("".join(self._buf).split())
            if t and not SEP.match(t):
                self.items.append((t, self._href))
            self._href = None

    def handle_data(self, data):
        if self._href is not None:
            self._buf.append(data)
            return
        t = " ".join(data.split())
        if t and not SEP.match(t):
            # drop a separator that shares the text node with the name
            t = re.sub(r"^[\s›»>/|·•]+|[\s›»>/|·•]+$", "", t).strip()
            if t:
                self.items.append((t, None))


def _items(fragment):
    """[(text, href or None)] in reading order, separators dropped. Standard library only: the weekly GitHub build has no extras."""
    r = _Reader()
    r.feed(fragment)
    r.close()
    return r.items


def _strip_markup(items):
    lis = []
    for i, (text, href) in enumerate(items):
        esc = _html.escape(text, quote=False)
        last = i == len(items) - 1
        if href and not last:
            lis.append('<li><a href="%s">%s</a></li>' % (href, esc))
        elif last:
            lis.append('<li aria-current="page">%s</li>' % esc)
        else:
            lis.append("<li>%s</li>" % esc)
    # a div, not a <nav>: older pages carry bare `nav { ... }` rules that would restyle it
    return '<div id="br-crumbs" class="br-crumbs" role="navigation" aria-label="Breadcrumb"><ol>%s</ol></div>' % "".join(lis)


def _skip_ranges(s):
    """Parts of the page where a crumb-looking element is not the page's breadcrumb."""
    out = []
    for pat in (r'<header id="br-site-header"', r'<div\b[^>]*\bid="mobile-menu"', r"<footer\b", r"<script\b", r"<style\b", r"<!--"):
        for m in re.finditer(pat, s):
            tag = re.match(r"<(\w+)", m.group(0))
            if m.group(0) == "<!--":
                e = s.find("-->", m.end())
                out.append((m.start(), e + 3 if e > 0 else len(s)))
            else:
                try:
                    out.append((m.start(), _end_of_element(s, m.start(), tag.group(1))))
                except ValueError:
                    pass
    return out


def _find_all(s):
    skips = _skip_ranges(s)
    inside = lambda p: any(a <= p < b for a, b in skips)
    found = []
    for rx in (CLASS_RE, INLINE_RE):
        for m in rx.finditer(s):
            if inside(m.start()) or any(a <= m.start() < b for a, b, _ in found):
                continue
            tag = re.match(r"<(\w+)", m.group(0)).group(1)
            try:
                end = _end_of_element(s, m.start(), tag)
            except ValueError:
                continue
            frag = s[m.start():end]
            if 'id="br-crumbs"' in frag:
                continue
            items = _items(frag)
            # a breadcrumb starts with the home link and is short
            if len(items) >= 2 and items[0][1] in ("/", "https://blueroll.app/", "https://blueroll.app", "../", "./") and len(frag) < 4000:
                found.append((m.start(), end, items))
    return sorted(found)


def unify(s):
    """The page with its breadcrumb replaced by the shared strip under the header. Pages without one are returned unchanged."""
    if 'id="br-crumbs"' in s:
        # already converted: only drop any older duplicates
        dups = _find_all(s)
        for a, b, _ in reversed(dups):
            s = _cut(s, a, b)
        return s
    found = _find_all(s)
    if not found or 'id="br-site-header"' not in s:
        return s
    items = max((f[2] for f in found), key=lambda it: (it[0][0].lower() == "blueroll", len(it)))
    for a, b, _ in reversed(found):
        s = _cut(s, a, b)
    strip = _strip_markup(items)
    anchor = re.search(r'<div\b[^>]*\bid="mobile-menu"', s)
    if anchor:
        pos = _end_of_element(s, anchor.start(), "div")
    else:
        h = s.find('<header id="br-site-header"')
        pos = _end_of_element(s, h, "header")
    return s[:pos] + "\n" + strip + "\n" + s[pos:]


def _cut(s, a, b):
    """Remove s[a:b] and the blank line it leaves behind."""
    ls = s.rfind("\n", 0, a) + 1
    le = s.find("\n", b)
    if s[ls:a].strip() == "" and (le < 0 or s[b:le].strip() == ""):
        return s[:ls] + s[le + 1 if le >= 0 else len(s):]
    return s[:a] + s[b:]


def _files():
    out = subprocess.check_output(["git", "ls-files", "*.html"], cwd=ROOT, text=True).split()
    return [f for f in out if not re.match(r"^(_build|docs|node_modules)/", f)]


def main():
    check = "--check" in sys.argv
    changed = 0
    for f in _files():
        p = ROOT / f
        s = p.read_text(encoding="utf-8")
        if check:
            left = _find_all(s)
            if left:
                print(f, [it for _, _, it in left])
            continue
        n = unify(s)
        if n != s:
            p.write_text(n, encoding="utf-8")
            changed += 1
    if not check:
        print("converted", changed)


if __name__ == "__main__":
    main()
