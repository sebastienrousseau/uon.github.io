#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Finish the site that `ssg build` wrote, using the values in ssg.toml.

- Gives og:description and twitter:description the page's own meta
  description (ssg fills them with the first words of the page text).
- Points og:url and the hreflang alternate at each page's own canonical
  URL (the layout's shared head cannot know it; ssg sets the canonical).
- Replaces the dev-server origin ssg leaves in some links with base_url.
- Writes one sitemap.xml for the whole site, dated by the last commit,
  so a rebuild of the same commit produces the same file.
- Writes llms.txt, and copies robots.txt, security.txt, .well-known/,
  static/ (site files such as a logo) and 404.html into the output.
- Fails the build unless ssg's own 10-pillar quality gate passed 10/10.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

CONFIG = tomllib.loads(Path("ssg.toml").read_text(encoding="utf-8"))
BASE = CONFIG["base_url"].rstrip("/")
OUT = Path(CONFIG["output_dir"])
SKIP_IN_SITEMAP = {"404", "offline", "thanks"}
CANONICAL = re.compile(r'<link rel="canonical" href="([^"]+)"\s*/?>')
DESCRIPTION = re.compile(r'<meta name="description" content="([^"]*)"')
SOCIAL_DESCRIPTION = re.compile(
    r'(<meta (?:property="og|name="twitter):description" content=")[^"]*(")'
)


def social_description(text: str) -> str:
    """Copy the meta description into the Open Graph and Twitter tags."""
    m = DESCRIPTION.search(text)
    if not m:
        return text
    return SOCIAL_DESCRIPTION.sub(lambda s: s.group(1) + m.group(1) + s.group(2), text)


def last_commit_date() -> str:
    date = os.environ.get("SITE_DATE")
    if date:
        return date
    out = subprocess.run(
        ["git", "log", "-1", "--format=%cs"],
        capture_output=True,
        text=True,
        check=False,
    )
    return out.stdout.strip() or "1970-01-01"


def source_date(page: Path) -> str:
    """Last commit date of the Markdown file a built page comes from."""
    rel = page.parent.relative_to(OUT)
    src = Path(CONFIG["content_dir"]) / (f"{rel}.md" if str(rel) != "." else "index.md")
    out = subprocess.run(
        ["git", "log", "-1", "--format=%cs", "--", str(src)],
        capture_output=True,
        text=True,
        check=False,
    )
    return out.stdout.strip() or last_commit_date()


def fix_page(page: Path) -> str | None:
    text = page.read_text(encoding="utf-8")
    for dev in ("http://127.0.0.1:8000", "http://localhost:8000"):
        text = text.replace(dev, BASE)
    text = social_description(text)
    m = CANONICAL.search(text)
    url = m.group(1) if m else None
    if url:
        text = re.sub(
            r'(<meta property="og:url" content=")[^"]*(")', rf"\g<1>{url}\g<2>", text
        )
        text = re.sub(
            r'(<link rel="alternate" href=")[^"]*(" hreflang=)',
            rf"\g<1>{url}\g<2>",
            text,
        )
    # dateModified: the last commit to the page's source, next to the
    # datePublished the layout prints, so freshness is machine-readable.
    # Skipped when present, so a second run leaves the page unchanged.
    text = re.sub(
        r'("datePublished": "[^"]*")(?!,\s*"dateModified")',
        rf'\1,\n            "dateModified": "{source_date(page)}"',
        text,
        count=1,
    )
    page.write_text(text, encoding="utf-8")
    return url


def title_of(page: Path) -> str:
    m = re.search(
        r"<title>(.*?)</title>", page.read_text(encoding="utf-8"), flags=re.DOTALL
    )
    return m.group(1).strip() if m else page.parent.name


def sri_mismatch(page: Path, tag: str, integrity: str) -> str | None:
    """The problem with one <script>/<link> integrity hash, or None."""
    import base64
    import hashlib

    ref = re.search(r'\b(?:src|href)="(/[^"]+)"', tag)
    if not ref:
        return None
    algo, _, want = integrity.partition("-")
    asset = OUT / ref.group(1).lstrip("/")
    if not asset.is_file():
        return f"{page.relative_to(OUT)}: {ref.group(1)} (missing)"
    got = base64.b64encode(hashlib.new(algo, asset.read_bytes()).digest()).decode()
    return (
        None
        if got == want
        else f"{page.relative_to(OUT)}: {ref.group(1)} (hash differs)"
    )


def check_sri() -> list[str]:
    """Each local <script>/<link> with integrity= must match its file."""
    tag = re.compile(r'<(?:script|link)\b[^>]*\bintegrity="([^"]+)"[^>]*>')
    bad = []
    for page in sorted(OUT.rglob("*.html")):
        for m in tag.finditer(page.read_text(encoding="utf-8")):
            problem = sri_mismatch(page, m.group(0), m.group(1))
            if problem:
                bad.append(problem)
    return bad


def check_fragments() -> list[str]:
    """Every link to /page/#id on this site must land on an existing id."""
    ids = {}
    for page in OUT.rglob("index.html"):
        url = "/" + str(page.parent.relative_to(OUT)).replace(".", "") + "/"
        ids[url.replace("//", "/")] = set(
            re.findall(r'\bid="([^"]+)"', page.read_text(encoding="utf-8"))
        )
    bad = []
    for page in sorted(OUT.rglob("*.html")):
        for path, frag in re.findall(
            r'href="(/[^"#?]*)#([^"]+)"', page.read_text(encoding="utf-8")
        ):
            target = path if path.endswith("/") else path + "/"
            if frag not in ids.get(target, set()):
                bad.append(f"{page.relative_to(OUT)}: {path}#{frag}")
    return sorted(set(bad))


def write_sitemap(date: str) -> list[tuple[str, str]]:
    """Fix every page and write sitemap.xml; return (url, title) pairs."""
    entries = []
    for page in sorted(OUT.rglob("*.html")):
        url = fix_page(page)
        top = Path(page.relative_to(OUT).parts[0]).stem  # 404/ or 404.html
        if url and top not in SKIP_IN_SITEMAP:
            entries.append((url, title_of(page)))
    urls = "".join(
        f"  <url>\n    <loc>{u}</loc>\n    <lastmod>{date}</lastmod>\n  </url>\n"
        for u, _ in entries
    )
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n',
        encoding="utf-8",
    )
    return entries


def copy_site_files() -> None:
    shutil.copy2("robots.txt", OUT / "robots.txt")
    shutil.copy2("security.txt", OUT / "security.txt")
    shutil.copytree(".well-known", OUT / ".well-known", dirs_exist_ok=True)
    if Path("static").is_dir():
        shutil.copytree("static", OUT, dirs_exist_ok=True)
    # The Worker serves /404.html for a missing page (not_found_handling
    # in wrangler.jsonc); every link in it is root-relative, so a copy of
    # the built 404 page works at any depth.
    if (OUT / "404" / "index.html").is_file():
        shutil.copy2(OUT / "404" / "index.html", OUT / "404.html")


def fail_on(problems: list[str], heading: str) -> None:
    if problems:
        print(f"{heading}:\n  " + "\n  ".join(problems), file=sys.stderr)
        sys.exit(1)


def check_quality_gate() -> None:
    report = json.loads((OUT / "quality-gate-report.json").read_text(encoding="utf-8"))
    # Every pillar must pass. ssg 0.0.69's SRI pillar misreads an
    # apostrophe in an HTML comment in <head> as an opening quote, so
    # base.html keeps its head comments free of them.
    issues = [
        f"{name}: {issue}"
        for name, p in report["pillars"].items()
        for issue in p["issues"]
    ]
    if not issues and report["passed_pillars"] != report["total_pillars"]:
        issues = [
            f"{report['passed_pillars']}/{report['total_pillars']} pillars passed"
        ]
    fail_on(issues, "quality gate failed")
    print(
        f"quality gate: {report['passed_pillars']}/{report['total_pillars']} pillars, 0 issues"
    )


def main() -> None:
    date = last_commit_date()
    entries = write_sitemap(date)
    copy_site_files()
    pages = "".join(f"- [{t}]({u})\n" for u, t in entries)
    (OUT / "llms.txt").write_text(
        f"# {CONFIG['site_name']}\n\n> {CONFIG['site_description']}\n\n## Pages\n\n{pages}",
        encoding="utf-8",
    )
    print(f"post-build: {len(entries)} pages in sitemap.xml, dated {date}")
    fail_on(check_fragments(), "broken #fragment links")
    fail_on(check_sri(), "SRI check failed")
    check_quality_gate()


if __name__ == "__main__":
    main()
