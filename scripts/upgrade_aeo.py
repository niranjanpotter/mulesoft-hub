#!/usr/bin/env python3
"""Batch 2 AEO upgrade for D:\\mulesoft-hub:
1. Inject FAQPage JSON-LD on all 8 guides missing FAQPage schema (parsed from their <details class="qa"> items).
2. Inject .quick-answer-box on all 29 guides missing it (using the guide's own TL;DR / post-lede / meta description).
3. Convert generic section <h2> titles to question-style AEO headings while keeping every id="..." intact.
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

MH_ROOT = Path(r"D:\mulesoft-hub")


def strip_tags(raw: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw))).strip()


def clean_question_text(q: str) -> str:
    return re.sub(r"^\d+\.\s*", "", q).strip()


def get_guide_files() -> list[Path]:
    idx = (MH_ROOT / "index.html").read_text(encoding="utf-8")
    hrefs = re.findall(r'<a class="post-card"[^>]*href="([^"]+)"', idx)
    seen = []
    for h in hrefs:
        p = MH_ROOT / h.replace("/", "\\")
        if p.is_file() and p not in seen:
            seen.append(p)
    return seen


def inject_faq_schema(txt: str) -> tuple[str, bool]:
    if '"FAQPage"' in txt:
        return txt, False
    qas = re.findall(
        r'<details\s+class="qa"[^>]*>\s*<summary>(.*?)</summary>\s*<div>(.*?)</div>\s*</details>',
        txt,
        re.S | re.I,
    )
    if not qas:
        return txt, False
    entities = []
    for q_raw, a_raw in qas:
        q = clean_question_text(strip_tags(q_raw))
        a = strip_tags(a_raw)
        if q and a:
            entities.append(
                {
                    "@type": "Question",
                    "name": q,
                    "acceptedAnswer": {"@type": "Answer", "text": a},
                }
            )
    if not entities:
        return txt, False
    faq_obj = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": entities}
    tag = f'  <script type="application/ld+json">{json.dumps(faq_obj, ensure_ascii=False)}</script>\n</head>'
    new_txt, n = re.subn(r"</head>", lambda _: tag, txt, count=1, flags=re.I)
    return (new_txt, n == 1)


def extract_quick_answer_text(txt: str) -> str:
    desc_m = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', txt, re.I)
    lede_m = re.search(r'<p\s+class="post-lede"[^>]*>(.*?)</p>', txt, re.S | re.I)
    # Try first 2 TL;DR bullets if present, else overview paragraph / lede + meta description
    tldr_m = re.search(r'<h2\s+id="tldr"[^>]*>.*?</h2>\s*<ul>(.*?)</ul>', txt, re.S | re.I)
    if tldr_m:
        lis = [strip_tags(x) for x in re.findall(r"<li>(.*?)</li>", tldr_m.group(1), re.S | re.I)]
        if lis:
            joined = " ".join(lis[:2])
            if len(joined) > 420:
                joined = lis[0]
            return joined
    ov_m = re.search(r'<h2\s+id="overview"[^>]*>.*?</h2>\s*<p>(.*?)</p>', txt, re.S | re.I)
    lede = strip_tags(lede_m.group(1)) if lede_m else ""
    desc = html.unescape(desc_m.group(1)).strip() if desc_m else ""
    ov = strip_tags(ov_m.group(1)) if ov_m else ""
    if ov and len(ov) >= 60:
        return ov
    return desc or lede


def inject_quick_answer(txt: str) -> tuple[str, bool]:
    if "quick-answer-box" in txt:
        return txt, False
    ans = extract_quick_answer_text(txt)
    if not ans:
        return txt, False
    box = (
        '\n          <div class="quick-answer-box" role="note" aria-label="Quick answer">\n'
        '            <span class="quick-answer-head">⚡ Quick Answer</span>\n'
        f"            <p>{html.escape(ans)}</p>\n"
        "          </div>\n"
    )
    if "<!-- PORTAL:END:SHARE -->" in txt:
        return txt.replace("<!-- PORTAL:END:SHARE -->", "<!-- PORTAL:END:SHARE -->" + box, 1), True
    # Fallback after viral-share-bar closing div (e.g. splunk guide)
    m = re.search(r'(<div class="viral-share-bar".*?</div>)', txt, re.S)
    if m:
        return txt[: m.end(1)] + "\n" + box + txt[m.end(1) :], True
    return txt, False


def upgrade_question_h2s(txt: str) -> tuple[str, bool]:
    replacements = [
        (
            '<h2 id="what-and-why">What it is and why it matters</h2>',
            '<h2 id="what-and-why">What Is It and Why Does It Matter in Production?</h2>',
        ),
        (
            '<h2 id="overview">Overview &amp; Key Takeaways</h2>',
            '<h2 id="overview">How Does This MuleSoft Architecture Work? (Key Takeaways)</h2>',
        ),
        (
            '<h2 id="interview">Interview questions</h2>',
            '<h2 id="interview">What MuleSoft Interview Questions Should You Prepare?</h2>',
        ),
    ]
    changed = False
    for old, new in replacements:
        if old in txt:
            txt = txt.replace(old, new)
            changed = True
    return txt, changed


def main() -> None:
    files = get_guide_files()
    assert len(files) >= 45, f"Expected >= 45 guide files, got {len(files)}"

    added_faq = 0
    added_qa = 0
    upgraded_h2 = 0

    for fp in files:
        txt = fp.read_text(encoding="utf-8")
        txt, f_ok = inject_faq_schema(txt)
        txt, q_ok = inject_quick_answer(txt)
        txt, h_ok = upgrade_question_h2s(txt)
        if f_ok or q_ok or h_ok:
            fp.write_text(txt, encoding="utf-8")
        added_faq += int(f_ok)
        added_qa += int(q_ok)
        upgraded_h2 += int(h_ok)

    print(f"Processed {len(files)} guides:")
    print(f"  Injected FAQPage JSON-LD:   {added_faq}")
    print(f"  Injected quick-answer-box:  {added_qa}")
    print(f"  Upgraded question H2s on:   {upgraded_h2}")


if __name__ == "__main__":
    main()
