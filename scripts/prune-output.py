#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Reduce the built site to what the host should serve.

- ssg writes sitemap.xml, rss.xml, news-sitemap.xml, robots.txt and
  manifest.json into every page directory as well as the root; pages
  link only the root copies, so the nested ones are removed, and the
  news sitemap (which lists every page, the 404 page included, as news)
  is removed everywhere. So is the empty CNAME ssg writes, a file
  only GitHub Pages read.
- Removes the build's own bookkeeping (.meta/, .ssg/, .ssg-cache/,
  .ssg-plugin-cache.json) and the generated _headers, whose CSP would
  contradict the page's own (WEBSITE-STANDARD.md: the zone sets the
  response headers).
- The 404 page is published only as the root 404.html, marked noindex,
  so /404/ is not a 200 page that search engines report as a soft 404,
  and its item is dropped from the RSS, Atom and JSON feeds. Its hreflang
  alternate is removed too: it would name /404/, which no longer exists.
- uon.me publishes no articles, so a feed left with no entries is
  removed, with the alternate links ssg adds for it, rather than
  advertising an empty feed.
- Writes the IndexNow key file that scripts/indexnow.py submits with.

Usage: prune-output.py <output-dir>
"""

from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

NESTED_COPIES = (
    "sitemap.xml",
    "rss.xml",
    "news-sitemap.xml",
    "robots.txt",
    "manifest.json",
)
DROPPED = ("news-sitemap.xml", "CNAME", "_headers", ".ssg-plugin-cache.json")
DROPPED_DIRS = (".meta", ".ssg", ".ssg-cache")
NOT_FOUND = "404"
INDEXNOW_KEY = "dd98332625c1f182f667179766040a5a"
ROBOTS_META = re.compile(r'<meta name="robots" content="[^"]*">')
HREFLANG_LINK = re.compile(
    r'\s*<link rel="alternate" href="[^"]*" hreflang="[^"]*"\s*/?>'
)


def drop_nested_copies(out: Path) -> int:
    removed = 0
    for page in out.rglob("index.html"):
        if page.parent == out:
            continue
        for name in NESTED_COPIES:
            copy = page.parent / name
            if copy.is_file():
                copy.unlink()
                removed += 1
    for name in DROPPED:
        (out / name).unlink(missing_ok=True)
    for name in DROPPED_DIRS:
        shutil.rmtree(out / name, ignore_errors=True)
    return removed


def publish_not_found(out: Path) -> None:
    page = out / "404.html"
    text = page.read_text(encoding="utf-8")
    text, count = ROBOTS_META.subn(
        '<meta name="robots" content="noindex, follow">', text
    )
    if count != 1:
        sys.exit(f"prune-output: expected one robots meta in {page}, found {count}")
    text = HREFLANG_LINK.sub("", text)
    page.write_text(text, encoding="utf-8")
    shutil.rmtree(out / NOT_FOUND, ignore_errors=True)


def _is_not_found(url: str) -> bool:
    return url.rstrip("/").endswith("/" + NOT_FOUND)


def prune_feeds(out: Path) -> None:
    for name, tag, link in (
        ("rss.xml", "item", r"<link>([^<]+)</link>"),
        ("atom.xml", "entry", r'<link href="([^"]+)"'),
    ):
        path = out / name
        if not path.is_file():
            continue

        def keep(match: re.Match[str], link: str = link) -> str:
            found = re.search(link, match.group(0))
            return "" if found and _is_not_found(found.group(1)) else match.group(0)

        text = re.sub(
            rf"\s*<{tag}>.*?</{tag}>",
            keep,
            path.read_text(encoding="utf-8"),
            flags=re.DOTALL,
        )
        path.write_text(text, encoding="utf-8")
    feed_path = out / "feed.json"
    if feed_path.is_file():
        feed = json.loads(feed_path.read_text(encoding="utf-8"))
        feed["items"] = [
            i for i in feed.get("items", []) if not _is_not_found(i.get("url", ""))
        ]
        feed_path.write_text(
            json.dumps(feed, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )


FEED_ENTRY = {"rss.xml": "<item>", "atom.xml": "<entry>", "feed.json": '"url"'}


def drop_empty_feeds(out: Path) -> list[str]:
    """Remove each feed with no entries and every page link to it."""
    empty = [
        n
        for n, mark in FEED_ENTRY.items()
        if (out / n).is_file() and mark not in (out / n).read_text(encoding="utf-8")
    ]
    if not empty:
        return []
    links = re.compile(
        r'\s*<link rel="alternate"[^>]*href="[^"]*/(?:'
        + "|".join(map(re.escape, empty))
        + r')"[^>]*>'
    )
    for page in out.rglob("*.html"):
        text = page.read_text(encoding="utf-8")
        page.write_text(links.sub("", text), encoding="utf-8")
    for name in empty:
        (out / name).unlink()
    return empty


def main(argv: list[str]) -> None:
    if len(argv) != 2:
        sys.exit(__doc__.strip().splitlines()[-1])
    out = Path(argv[1])
    removed = drop_nested_copies(out)
    publish_not_found(out)
    prune_feeds(out)
    empty = drop_empty_feeds(out)
    (out / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY, encoding="utf-8")
    print(
        f"prune-output: removed {removed} nested copies; 404 published as 404.html only"
    )
    if empty:
        print(f"prune-output: removed empty feeds {', '.join(empty)}")


if __name__ == "__main__":
    main(sys.argv)
