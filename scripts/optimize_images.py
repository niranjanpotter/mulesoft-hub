#!/usr/bin/env python3
"""scripts/optimize_images.py - Convert heavy in-article PNG/JPG assets to WebP.

Preserves og-*.png files for social share crawlers (LinkedIn, X, Slack).
Requires Pillow (`pip install pillow`) OR ImageMagick (`magick` / `convert`).
Usage:
  python scripts/optimize_images.py --dry-run
  python scripts/optimize_images.py --apply
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT_DIR / "assets"
MIN_BYTES = 80_000  # 80 KB threshold


def convert_to_webp(src: Path, dst: Path, quality: int = 82) -> bool:
    try:
        from PIL import Image
        with Image.open(src) as im:
            im.save(dst, "WEBP", quality=quality, method=6)
        return dst.exists()
    except ImportError:
        pass

    cmd = shutil.which("magick") or shutil.which("convert")
    if cmd:
        res = subprocess.run(
            [cmd, str(src), "-strip", "-quality", str(quality), "-define", "webp:method=6", str(dst)],
            capture_output=True,
        )
        return res.returncode == 0 and dst.exists()

    print("ERROR: Install Pillow (`pip install pillow`) or ImageMagick to run WebP conversion.")
    sys.exit(1)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true", help="Convert images and update HTML references.")
    parser.add_argument("--quality", type=int, default=82)
    args = parser.parse_args()

    html_files = sorted(ROOT_DIR.rglob("*.html"))
    html_cache = {p: p.read_text(encoding="utf-8", errors="ignore") for p in html_files}

    candidates = [
        p for ext in ("*.png", "*.jpg", "*.jpeg")
        for p in sorted(ASSETS_DIR.rglob(ext))
        if not p.name.startswith("og-") and p.stat().st_size >= MIN_BYTES
    ]

    print(f"Found {len(candidates)} heavy images (>= {MIN_BYTES // 1000} KB, excluding og-*.png).")
    if not args.apply:
        total = sum(p.stat().st_size for p in candidates)
        print(f"Total convertible image weight: {total / 1024 / 1024:.2f} MB. Re-run with --apply to optimize.")
        return 0

    saved_bytes = 0
    converted = 0
    for src in candidates:
        orig_sz = src.stat().st_size
        dst = src.with_suffix(".webp")
        if convert_to_webp(src, dst, quality=args.quality):
            new_sz = dst.stat().st_size
            if new_sz < orig_sz * 0.85:
                rel_old = src.relative_to(ROOT_DIR).as_posix()
                rel_new = dst.relative_to(ROOT_DIR).as_posix()
                for hp, txt in html_cache.items():
                    if rel_old in txt:
                        html_cache[hp] = txt.replace(rel_old, rel_new)
                src.unlink()
                saved_bytes += (orig_sz - new_sz)
                converted += 1
            else:
                dst.unlink()

    for hp, txt in html_cache.items():
        hp.write_text(txt, encoding="utf-8")

    print(f"Converted {converted} images to WebP, saved {saved_bytes / 1024 / 1024:.2f} MB.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
