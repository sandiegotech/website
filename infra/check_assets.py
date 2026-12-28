#!/usr/bin/env python3
"""Fail the deploy if a page points at a graphic the site will not serve.

Two ways an image, stylesheet or script reference breaks here, and neither
shows up as a missing page:

  1. The file is not in the tree, so the bucket has nothing to send.
  2. The path sits under /lectio/ but outside the edge function's KEEP list,
     so CloudFront answers 301 to books.sandiegotech.org. The redirect works
     for a link; for an <img> the browser then refuses the other host under
     the site's own `img-src 'self'` policy and the picture silently
     vanishes. That took the Lectio covers off the homepage, Apply and
     Projects on 2026-12-26.

The KEEP list is read out of template.yaml rather than copied, so the check
and the edge function cannot drift apart.

    python3 infra/check_assets.py        # exits 1 and lists every bad reference
"""
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", ".github", ".claude", "backstage", "infra", "node_modules"}

# Attributes that make the browser fetch a subresource (as opposed to <a href>,
# which only navigates and so survives a redirect to another host).
TAG = re.compile(r"<(img|source|script|link|video|audio|image|use|iframe|embed|object)\b[^>]*>", re.I | re.S)
ATTR = re.compile(r"""\b(src|srcset|href|xlink:href|poster|data)\s*=\s*("([^"]*)"|'([^']*)')""", re.I)
CSS_URL = re.compile(r"""url\(\s*(['"]?)([^'")]+)\1\s*\)""", re.I)
# <link> only loads a file for these rel values; canonical/alternate are just URLs.
LINK_RELS = {"stylesheet", "icon", "apple-touch-icon", "preload", "modulepreload", "manifest", "mask-icon"}


def keep_list():
    text = (ROOT / "infra" / "template.yaml").read_text(encoding="utf-8")
    m = re.search(r"var KEEP = \[(.*?)\];", text, re.S)
    if not m:
        sys.exit("check_assets: could not find the KEEP list in infra/template.yaml")
    return set(re.findall(r"'([^']*)'", m.group(1)))


def site_files():
    for path in ROOT.rglob("*"):
        if path.is_file() and not (set(path.relative_to(ROOT).parts[:-1]) & SKIP_DIRS):
            yield path


def references(path):
    """Yield every subresource URL a file asks the browser to fetch."""
    text = path.read_text(encoding="utf-8", errors="replace")
    if path.suffix == ".css":
        for m in CSS_URL.finditer(text):
            yield m.group(2)
        return
    for tag in TAG.finditer(text):
        name = tag.group(1).lower()
        attrs = {a.group(1).lower(): (a.group(3) if a.group(3) is not None else a.group(4))
                 for a in ATTR.finditer(tag.group(0))}
        if name == "link":
            rel = re.search(r"""\brel\s*=\s*["']([^"']*)["']""", tag.group(0), re.I)
            if not rel or not (set(rel.group(1).lower().split()) & LINK_RELS):
                continue
        for key, value in attrs.items():
            if key == "srcset":
                for part in value.split(","):
                    if part.strip():
                        yield part.split()[0]
            else:
                yield value
    for m in re.finditer(r"""style\s*=\s*"([^"]*)\"""", text, re.I):
        for u in CSS_URL.finditer(m.group(1)):
            yield u.group(2)
    for block in re.finditer(r"<style\b[^>]*>(.*?)</style>", text, re.I | re.S):
        for u in CSS_URL.finditer(block.group(1)):
            yield u.group(2)


def main():
    keep = keep_list()
    problems = []
    for path in site_files():
        if path.suffix not in (".html", ".css"):
            continue
        rel = path.relative_to(ROOT)
        for ref in references(path):
            ref = ref.strip()
            parts = urlsplit(ref)
            if parts.scheme or parts.netloc or ref.startswith(("#", "data:", "mailto:")) or not parts.path:
                continue
            url_path = unquote(parts.path)
            target = (ROOT / url_path.lstrip("/")) if url_path.startswith("/") else (path.parent / url_path)
            target = target.resolve()
            try:
                site_path = "/" + target.relative_to(ROOT).as_posix()
            except ValueError:
                problems.append((rel, ref, "points outside the site"))
                continue
            if site_path.startswith("/lectio/"):
                first = site_path[len("/lectio/"):].split("/")[0]
                if first not in keep:
                    problems.append((rel, ref, "redirects to books.sandiegotech.org, which the image policy blocks"
                                               " (covers live at /lectio/covers/<slug>.jpg)"))
                    continue
            if target.is_dir():
                target = target / "index.html"
            if not target.is_file():
                problems.append((rel, ref, "no such file"))

    if problems:
        print(f"check_assets: {len(problems)} broken reference(s):", file=sys.stderr)
        for rel, ref, why in problems:
            print(f"  {rel}: {ref}  ({why})", file=sys.stderr)
        return 1
    print("check_assets: every image, stylesheet and script reference resolves")
    return 0


if __name__ == "__main__":
    sys.exit(main())
