#!/usr/bin/env python3
"""scripts/build.py - Asset Verification & Cache-Busting Script for MuleSoft Hub.

Validates that minified blog-portal assets exist, computes SHA-256 content hashes,
and (with --apply) updates cache-busting query versions across all HTML pages.
Respects GEMINI.md by running in read-only check mode by default.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
CSS_MIN = ROOT_DIR / "assets" / "css" / "blog-portal.min.css"
JS_MIN = ROOT_DIR / "assets" / "js" / "blog-portal.min.js"


def sha256_short(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:10]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Verify or update MuleSoft Hub asset cache-busting versions."
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Write updated ?v=<hash> query strings across HTML files.",
    )
    args = parser.parse_args()

    missing = [p for p in (CSS_MIN, JS_MIN) if not p.exists()]
    if missing:
        for p in missing:
            print(f"ERROR: Missing required asset: {p.relative_to(ROOT_DIR)}")
        return 1

    css_hash = sha256_short(CSS_MIN)
    js_hash = sha256_short(JS_MIN)
    print(f"blog-portal.min.css : {CSS_MIN.stat().st_size:,} bytes (sha256: {css_hash})")
    print(f"blog-portal.min.js  : {JS_MIN.stat().st_size:,} bytes (sha256: {js_hash})")

    html_files = sorted(ROOT_DIR.rglob("*.html"))
    unminified_refs = []
    updated = 0

    css_pat = re.compile(r'blog-portal\.min\.css(?:\?v=[^\s">]+)?')
    js_pat = re.compile(r'blog-portal\.min\.js(?:\?v=[^\s">]+)?')

    for hf in html_files:
        text = hf.read_text(encoding="utf-8", errors="ignore")
        if "blog-portal.css" in text and "blog-portal.min.css" not in text:
            unminified_refs.append(str(hf.relative_to(ROOT_DIR)))

        if args.apply:
            new_text = css_pat.sub(f"blog-portal.min.css?v={css_hash}", text)
            new_text = js_pat.sub(f"blog-portal.min.js?v={js_hash}", new_text)
            if new_text != text:
                hf.write_text(new_text, encoding="utf-8")
                updated += 1

    if unminified_refs:
        print(f"WARNING: Unminified blog-portal.css found in: {', '.join(unminified_refs)}")
        return 1

    if args.apply:
        print(f"Updated cache-bust hashes in {updated} HTML files.")
    else:
        print(f"Check passed across {len(html_files)} HTML files (pass --apply to stamp new hashes).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
