#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Check every colour-token pair against its WCAG floor.

Reads the three token blocks in ``_layouts/styles.css`` (light, the
``prefers-color-scheme: dark`` block and the ``[data-theme="dark"]``
toggle) and checks each declared pairing in both schemes:

  text     7:1  WCAG 1.4.6 Contrast (Enhanced), AAA
  non-text 3:1  WCAG 1.4.11 Non-text Contrast (focus ring, control borders)

It also fails when the two dark blocks disagree: they are hand-kept
copies, and a drift would make dark mode depend on how it was chosen.

Usage: python3 scripts/validate_contrast.py [path/to/styles.css]
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

CSS = Path(__file__).resolve().parent.parent / "_layouts" / "styles.css"

TEXT_PAIRS = (
    ("--ink", "--bg"),
    ("--ink", "--surface"),
    ("--ink-soft", "--bg"),
    ("--ink-soft", "--surface"),
    ("--ink-muted", "--bg"),
    ("--ink-muted", "--surface"),
    ("--accent", "--bg"),
    ("--accent", "--surface"),
    ("--accent-hover", "--bg"),
    ("--accent-hover", "--surface"),
    ("--accent-ink", "--accent"),
    ("--on-accent-soft", "--accent-soft"),
)
NON_TEXT_PAIRS = (
    ("--focus", "--bg"),
    ("--focus", "--surface"),
    ("--line", "--bg"),
    ("--line", "--surface"),
)
HEX = re.compile(r"^#([0-9a-fA-F]{6})$")
DECL = re.compile(r"(--[a-z0-9-]+)\s*:\s*([^;]+);")
LIGHT = r'(?m)^:root,\s*:root\[data-theme="light"\]'
MEDIA_DARK = r':root:not\(\[data-theme="light"\]\)'
TOGGLE_DARK = r'(?m)^:root\[data-theme="dark"\]'


def block(css: str, selector: str) -> dict[str, str]:
    """Return the custom properties of the first rule matching selector."""
    match = re.search(selector + r"\s*\{([^}]*)\}", css)
    if not match:
        raise SystemExit(f"error: no rule matching {selector!r}")
    body = re.sub(r"/\*.*?\*/", "", match.group(1), flags=re.DOTALL)
    return {k: v.strip() for k, v in DECL.findall(body)}


def luminance(value: str) -> float:
    match = HEX.match(value)
    if not match:
        raise ValueError(f"not a six-digit hex colour: {value}")
    channels = []
    for k in range(0, 6, 2):
        c = int(match.group(1)[k : k + 2], 16) / 255
        channels.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    r, g, b = channels
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a: str, b: str) -> float:
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def check(name: str, tokens: dict[str, str]) -> list[str]:
    pairs = [(f, b, 7.0) for f, b in TEXT_PAIRS] + [
        (f, b, 3.0) for f, b in NON_TEXT_PAIRS
    ]
    failures = []
    for fg, bg, floor in pairs:
        if fg not in tokens or bg not in tokens:
            failures.append(f"{name}: {fg} on {bg}: token not declared")
            continue
        r = ratio(tokens[fg], tokens[bg])
        if r < floor:
            failures.append(
                f"{name}: {fg} {tokens[fg]} on {bg} {tokens[bg]} = {r:.2f}:1, needs {floor:g}:1"
            )
    print(f"{name}: {len(pairs)} pair(s)")
    return failures


def dark_drift(media: dict[str, str], toggle: dict[str, str]) -> list[str]:
    return [
        f"dark blocks disagree on {key}: media {media.get(key)!r} vs toggle {toggle.get(key)!r}"
        for key in sorted(set(media) | set(toggle))
        if media.get(key) != toggle.get(key)
    ]


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else CSS
    css = path.read_text(encoding="utf-8")
    light = block(css, LIGHT)
    media_dark = block(css, MEDIA_DARK)
    toggle_dark = block(css, TOGGLE_DARK)
    failures = (
        check("light", light)
        + check("dark", toggle_dark)
        + dark_drift(media_dark, toggle_dark)
    )
    for failure in failures:
        print(f"FAIL {failure}")
    print("result:", "FAIL" if failures else "CLEAN")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
