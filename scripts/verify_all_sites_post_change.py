#!/usr/bin/env python3
"""Cross-site numbering, SEO, AEO, GEO, sitemap, RSS, and live HTTP verifier.

Covers Niranjan's 3 active websites (resortexotika.dpdns.org is excluded):
  1. D:\\mulesoft-hub                -> https://mulesoft.niranjanpotter.dpdns.org/
  2. D:\\niranjanpotter.github.io    -> https://niranjanpotter.github.io/
  3. D:\\enterprise-integration-hub  -> https://niranjanpotter.dpdns.org/

Usage:
  python verify_all_sites_post_change.py --check
  python verify_all_sites_post_change.py --fix
  python verify_all_sites_post_change.py --check --live
"""

from __future__ import annotations

import argparse
import html as html_lib
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

MH_ROOT = Path(r"D:\mulesoft-hub")
GH_ROOT = Path(r"D:\niranjanpotter.github.io")
EIH_ROOT = Path(r"D:\enterprise-integration-hub")

MH_NON_GUIDE_ROOT = {
    "index.html",
    "404.html",
    "about.html",
    "privacy.html",
    "google6c99568bfd480d15.html",
    "guide.html",
    "integrationmind.html",
}

EIH_TRUST_PAGES = {"about.html", "privacy.html", "404.html"}

EIH_DOTS_COUNT = 18

MH_URL = "https://mulesoft.niranjanpotter.dpdns.org"
GH_URL = "https://niranjanpotter.github.io"
EIH_URL = "https://niranjanpotter.dpdns.org"


def get_ground_truth() -> dict[str, int]:
    mh_idx = (MH_ROOT / "index.html").read_text(encoding="utf-8", errors="ignore")
    card_hrefs = set(re.findall(r'<a class="post-card"[^>]*href="([^"]+)"', mh_idx))

    disk_guides = {
        p.name for p in MH_ROOT.glob("*.html") if p.name not in MH_NON_GUIDE_ROOT
    } | {
        f"blog/{p.name}" for p in (MH_ROOT / "blog").glob("*.html") if p.name != "index.html"
    }

    search_idx = json.loads((GH_ROOT / "assets" / "data" / "search-index.json").read_text(encoding="utf-8"))
    topic_files = sorted((GH_ROOT / "topics").glob("*.html"))
    eih_htmls = [p for p in sorted(EIH_ROOT.glob("*.html")) if p.name not in EIH_TRUST_PAGES]

    return {
        "guide_count": len(disk_guides),
        "card_count": len(card_hrefs),
        "qa_count": len(search_idx),
        "topic_count": len(topic_files),
        "module_count": len(topic_files) + 1,
        "eih_page_count": len(eih_htmls),
        "eih_dots_count": EIH_DOTS_COUNT,
    }


def get_mh_guide_files() -> list[Path]:
    root_guides = [
        p for p in sorted(MH_ROOT.glob("*.html")) if p.name not in MH_NON_GUIDE_ROOT
    ]
    blog_guides = [
        p for p in sorted((MH_ROOT / "blog").glob("*.html")) if p.name != "index.html"
    ]
    return root_guides + blog_guides


def fix_mulesoft_hub(gt: dict[str, int]) -> int:
    g = gt["guide_count"]
    q = gt["qa_count"]
    changed = 0

    for fp in get_mh_guide_files():
        orig = fp.read_text(encoding="utf-8", errors="ignore")
        txt = orig
        txt = re.sub(
            r'(<span class="portal-brand-pill">)2026 · (?:\d+\s+)?Guides(</span>)',
            rf"\g<1>2026 · {g} Guides\g<2>",
            txt,
        )
        txt = re.sub(
            r'(<label[^>]*for="portal-global-search"[^>]*>Search )\d+( (?:MuleSoft )?guides)',
            rf"\g<1>{g}\g<2>",
            txt,
        )
        txt = re.sub(r"Read \d+ End-to-End Setup Blogs", f"Read {g} End-to-End Setup Blogs", txt)
        txt = re.sub(
            r'(id="portal-global-search"[^>]*placeholder=")Search \d+ guides',
            rf"\g<1>Search {g} guides",
            txt,
        )
        txt = re.sub(r"\b\d+ Interview Q&amp;As\b", f"{q} Interview Q&amp;As", txt)
        txt = re.sub(r"\b\d+ scenario Q&amp;As\b", f"{q} scenario Q&amp;As", txt)
        txt = re.sub(r"\b\d+ scenario Q&As\b", f"{q} scenario Q&As", txt)
        txt = re.sub(r"\b(?:38|41|42|43|44|45|46|47|48|49|50|51|52|53|54|55|56|57|58|59|60|61|62|63|64|65|66|67|68)\+?\s+MuleSoft Setup Guides\b", f"{g} MuleSoft Setup Guides", txt)
        txt = re.sub(r"\bAll \d+ MuleSoft Blogs\b", f"All {g} MuleSoft Blogs", txt)
        if txt != orig:
            fp.write_text(txt, encoding="utf-8")
            changed += 1

    idx_path = MH_ROOT / "index.html"
    orig_idx = idx_path.read_text(encoding="utf-8", errors="ignore")
    idx = orig_idx
    trending_n = len(re.findall(r'<a class="post-card"[^>]*data-cat="[^"]*trending', idx))
    idx = re.sub(
        r'(<meta property="og:title" content="[^"]*?)\d+( End-to-End Hands-On Setup Guides")',
        rf"\g<1>{g}\g<2>",
        idx,
    )
    idx = re.sub(
        r'(<h1 id="portal-hero-h1">)\d+( End-to-End MuleSoft Setup Guides)',
        rf"\g<1>{g}\g<2>",
        idx,
    )
    idx = re.sub(r"All Guides \(\d+\)", f"All Guides ({g})", idx)
    if trending_n:
        idx = re.sub(r"View all \d+ trending guides", f"View all {trending_n} trending guides", idx)
        idx = re.sub(r"Trending Dec 2026 \(\d+\)", f"Trending Dec 2026 ({trending_n})", idx)
    idx = re.sub(r"browse all \d+ guides\.", f"browse all {g} guides.", idx)
    idx = re.sub(r"Found these \d+ guides helpful", f"Found these {g} guides helpful", idx)
    idx = re.sub(r"Showing \d+ of \d+ guides", f"Showing {g} of {g} guides", idx)
    idx = re.sub(
        r'(<span class="portal-brand-pill">)2026 · (?:\d+\s+)?Guides(</span>)',
        rf"\g<1>2026 · {g} Guides\g<2>",
        idx,
    )
    idx = re.sub(
        r'(id="portal-global-search"[^>]*placeholder=")Search \d+ guides',
        rf"\g<1>Search {g} guides",
        idx,
    )
    if idx != orig_idx:
        idx_path.write_text(idx, encoding="utf-8")
        changed += 1

    readme_path = MH_ROOT / "README.md"
    if readme_path.exists():
        orig_rm = readme_path.read_text(encoding="utf-8", errors="ignore")
        rm = re.sub(
            r"# Main knowledge hub with \d+ modules & \d+ Q&A cards",
            f"# Main Engineering Blog portal with {g} hands-on MuleSoft setup guides",
            orig_rm,
        )
        if rm != orig_rm:
            readme_path.write_text(rm, encoding="utf-8")
            changed += 1

    subprocess.run([sys.executable, str(MH_ROOT / "scripts" / "sync_seo_geo.py")], check=True)
    return changed


def fix_github_io(gt: dict[str, int]) -> int:
    g = gt["guide_count"]
    q = gt["qa_count"]
    m = gt["module_count"]
    changed = 0

    idx_path = GH_ROOT / "index.html"
    orig_idx = idx_path.read_text(encoding="utf-8", errors="ignore")
    idx = orig_idx
    t_cnt = gt["topic_count"]
    idx = re.sub(r"Show all \d+ Q&amp;A answers", f"Show all {q} Q&amp;A answers", idx)
    idx = re.sub(
        r"dedicated \d+-guide MuleSoft Engineering Blog",
        f"dedicated {g}-guide MuleSoft Engineering Blog",
        idx,
    )
    idx = re.sub(r"\d+ production setup guides", f"{g} production setup guides", idx)
    idx = re.sub(r"All Sections \(\d+\)", f"All Sections ({m})", idx)
    idx = re.sub(r"open any of the \d+ topic URLs below\.", f"open any of the {t_cnt} topic URLs below.", idx)
    idx = re.sub(
        r'(<span class="metric-val"[^>]*>)\d+(</span>\s*<span class="metric-label">Technical Modules</span>)',
        rf"\g<1>{m}\g<2>",
        idx,
    )
    if idx != orig_idx:
        idx_path.write_text(idx, encoding="utf-8")
        changed += 1

    for js_name in ("hub.js", "hub.min.js"):
        jp = GH_ROOT / "assets" / "js" / js_name
        if jp.exists():
            orig_js = jp.read_text(encoding="utf-8", errors="ignore")
            js = re.sub(
                r"\b\d+ real scenarios across \d+\b",
                f"{q} real scenarios across {m}",
                orig_js,
            )
            if js != orig_js:
                jp.write_text(js, encoding="utf-8")
                changed += 1

    for fp in list(sorted((GH_ROOT / "topics").glob("*.html"))) + [
        GH_ROOT / "scripts" / "generate_topic_pages.py"
    ]:
        if not fp.exists():
            continue
        orig = fp.read_text(encoding="utf-8", errors="ignore")
        txt = re.sub(r"📝 \d+ Setup Guides ↗", f"📝 {g} Setup Guides ↗", orig)
        if txt != orig:
            fp.write_text(txt, encoding="utf-8")
            changed += 1

    subprocess.run([sys.executable, str(GH_ROOT / "scripts" / "sync_seo_geo.py")], check=True)
    return changed


def _canonical_eih_tail(qa_count: int, guide_count: int, indent: str) -> str:
    return (
        f'{indent}<a class="dots-tool-item" href="/muleguard" style="border: 1px solid rgba(56, 189, 248, 0.4); background: rgba(56, 189, 248, 0.06);">\n'
        f'{indent}  <span class="dots-tool-title">🛡️ 14. MuleGuard: VS Code &amp; Maven Suite ↗</span>\n'
        f'{indent}  <span class="dots-tool-sub">Enterprise code review, security scanner, DataWeave advisor &amp; CI/CD quality gate</span>\n'
        f"{indent}</a>\n"
        f'{indent}<a class="dots-tool-item" href="/cloudhub2-vcore-sizing-capacity-calculator" style="border: 1px solid rgba(34, 197, 94, 0.4); background: rgba(34, 197, 94, 0.06);">\n'
        f'{indent}  <span class="dots-tool-title">☁️ 15. CloudHub 2.0 vCore Sizing Calculator</span>\n'
        f'{indent}  <span class="dots-tool-sub">Interactive HA/DR vCore, RAM headroom &amp; FinOps estimator + pom.xml</span>\n'
        f"{indent}</a>\n"
        f'{indent}<a class="dots-tool-item" href="https://niranjanpotter.github.io/" target="_blank" rel="noopener noreferrer">\n'
        f'{indent}  <span class="dots-tool-title">📘 16. MuleSoft {qa_count} Q&amp;A Interview Hub ↗</span>\n'
        f'{indent}  <span class="dots-tool-sub">Interactive Mule 4, DataWeave 2.0 &amp; CloudHub 2.0 scenario simulator</span>\n'
        f"{indent}</a>\n"
        f'{indent}<a class="dots-tool-item" href="https://mulesoft.niranjanpotter.dpdns.org/" target="_blank" rel="noopener noreferrer">\n'
        f'{indent}  <span class="dots-tool-title">📝 17. {guide_count} MuleSoft Production Guides ↗</span>\n'
        f'{indent}  <span class="dots-tool-sub">End-to-end setup labs: Mule 4.13, DW 2.13 JWT, Vibes, ACB &amp; Agent Fabric</span>\n'
        f"{indent}</a>\n"
        f'{indent}<a class="dots-tool-item" href="https://niranjanprofile.vercel.app/" target="_blank" rel="noopener noreferrer">\n'
        f'{indent}  <span class="dots-tool-title">🌐 18. Niranjan\'s Architect Portfolio ↗</span>\n'
        f'{indent}  <span class="dots-tool-sub">Certifications, enterprise integration case studies &amp; contact</span>\n'
        f"{indent}</a>"
    )


def fix_eih(gt: dict[str, int]) -> int:
    g = gt["guide_count"]
    q = gt["qa_count"]
    d = gt["eih_dots_count"]
    changed = 0

    for fp in [p for p in sorted(EIH_ROOT.glob("*.html")) if p.name not in EIH_TRUST_PAGES]:
        orig = fp.read_text(encoding="utf-8", errors="ignore")
        txt = orig
        txt = re.sub(
            r'(id="dots-search-input"[^>]*placeholder=")(?:🔍\s*)?Filter \d+ tools',
            rf"\g<1>Filter {d} tools",
            txt,
        )
        txt = re.sub(
            r"📝 17\. \d+ MuleSoft Production Guides ↗",
            f"📝 17. {g} MuleSoft Production Guides ↗",
            txt,
        )
        txt = re.sub(
            r"📝 \d+ MuleSoft (?:Setup|Production) Guides ↗",
            lambda m: m.group(0).replace(re.search(r"\d+", m.group(0)).group(0), str(g)),
            txt,
        )
        txt = re.sub(
            r'(href="https://mulesoft\.niranjanpotter\.dpdns\.org/"[^>]*>)\d+( Setup Guides</a>)',
            rf"\g<1>{g}\g<2>",
            txt,
        )
        txt = re.sub(
            r"📘 (?:16\.\s+)?MuleSoft \d+ Q&amp;A",
            lambda m: f"📘 {'16. ' if '16.' in m.group(0) else ''}MuleSoft {q} Q&amp;A",
            txt,
        )
        txt = re.sub(r"\bMuleSoft \d+ Q&amp;A Hub\b", f"MuleSoft {q} Q&amp;A Hub", txt)

        # Upgrade 17-item tail (14=MuleGuard..17=Portfolio) -> canonical 18-item tail
        pat_17 = re.compile(
            r'([ \t]*)<a class="dots-tool-item"[^>]*href="/muleguard"[^>]*>.*?'
            r'14\. MuleGuard: VS Code &amp; Maven Suite ↗</span>.*?</a>\s*'
            r'<a class="dots-tool-item"[^>]*href="https://niranjanpotter\.github\.io/"[^>]*>.*?'
            r'15\. MuleSoft \d+ Q&amp;A Interview Hub ↗</span>.*?</a>\s*'
            r'<a class="dots-tool-item"[^>]*href="https://mulesoft\.niranjanpotter\.dpdns\.org/"[^>]*>.*?'
            r'16\. \d+ MuleSoft Production Guides ↗</span>.*?</a>\s*'
            r'<a class="dots-tool-item"[^>]*href="https://niranjanprofile\.vercel\.app/"[^>]*>.*?'
            r'17\. Niranjan\'s Architect Portfolio ↗</span>.*?</a>',
            re.S,
        )
        txt = pat_17.sub(lambda m: _canonical_eih_tail(q, g, m.group(1)), txt, count=1)

        if txt != orig:
            fp.write_text(txt, encoding="utf-8")
            changed += 1

    subprocess.run([sys.executable, str(EIH_ROOT / "scripts" / "sync_seo_geo.py")], check=True)
    return changed


def check_local(gt: dict[str, int]) -> list[str]:
    failures: list[str] = []
    g = gt["guide_count"]
    q = gt["qa_count"]
    m = gt["module_count"]
    d = gt["eih_dots_count"]

    if gt["card_count"] != g:
        failures.append(f"[mulesoft-hub] index.html card count ({gt['card_count']}) != disk guides ({g})")

    # --- 1. mulesoft-hub ---
    mh_sm_urls = len(re.findall(r"<loc>", (MH_ROOT / "sitemap.xml").read_text(encoding="utf-8")))
    mh_fd_items = len(re.findall(r"<item>", (MH_ROOT / "feed.xml").read_text(encoding="utf-8")))
    if mh_sm_urls != g + 1:
        failures.append(f"[mulesoft-hub] sitemap.xml URLs={mh_sm_urls}, expected {g + 1}")
    if mh_fd_items != g:
        failures.append(f"[mulesoft-hub] feed.xml items={mh_fd_items}, expected {g}")

    mh_idx_txt = (MH_ROOT / "index.html").read_text(encoding="utf-8", errors="ignore")
    if f'<h1 id="portal-hero-h1">{g} End-to-End MuleSoft Setup Guides' not in mh_idx_txt:
        failures.append(f"[mulesoft-hub] index.html hero H1 missing '{g} End-to-End MuleSoft Setup Guides'")
    if f"All Guides ({g})" not in mh_idx_txt:
        failures.append(f"[mulesoft-hub] index.html filter pill missing 'All Guides ({g})'")

    mh_stale_rx = re.compile(
        r"\b(?:268|308|345|360|389|464|476|480|485|500|510|525|530)\s+(?:Interview|scenario)\s+Q&|\b(?:36|38|41|42|43|44|45|46|47|48|49|50|51|52|53|54|55|56|57|58|59|60|61|62|63|64|65|66)\+?\s+(?:free\s+|hands-on\s+|End-to-End\s+|MuleSoft\s+|Setup\s+|Production\s+)*(?:guides|blogs)\b",
        re.I,
    )
    for fp in get_mh_guide_files() + [MH_ROOT / "index.html"]:
        t = fp.read_text(encoding="utf-8", errors="ignore")
        rel = fp.relative_to(MH_ROOT)
        pills = re.findall(r'class="portal-brand-pill">([^<]+)<', t)
        if not pills or any(p != f"2026 · {g} Guides" for p in pills):
            failures.append(f"[mulesoft-hub] {rel}: pill={pills}, expected '2026 · {g} Guides'")
        ph = re.findall(r'id="portal-global-search"[^>]*placeholder="([^"]+)"', t)
        if ph and not ph[0].startswith(f"Search {g} guides"):
            failures.append(f"[mulesoft-hub] {rel}: search placeholder={ph}, expected 'Search {g} guides...'")
        hit = mh_stale_rx.search(t)
        if hit and str(g) not in hit.group(0):
            failures.append(f"[mulesoft-hub] {rel}: stale count '{hit.group(0)}'")
        m_toc = re.search(
            r'<nav[^>]*toc[^>]*>.*?</nav>|<aside[^>]*toc[^>]*>.*?</aside>|<div[^>]*class="[^"]*toc[^"]*"[^>]*>.*?</div>',
            t,
            re.S | re.I,
        )
        if m_toc:
            m_ol = re.search(r'<ol[^>]*>(.*?)</ol>', m_toc.group(0), re.S | re.I)
            if m_ol:
                for li in re.findall(r'<li[^>]*>(.*?)</li>', m_ol.group(1), re.S | re.I):
                    txt_li = re.sub(r'<[^>]+>', '', li).strip()
                    if re.match(r'^\d+\.', txt_li):
                        failures.append(f"[mulesoft-hub] {rel}: duplicate numbered prefix inside TOC <ol> -> '{txt_li[:40]}'")
                        break

    for fname in ("llms.txt", "llms-full.txt"):
        txt = (MH_ROOT / fname).read_text(encoding="utf-8", errors="ignore")
        if str(g) not in txt or str(q) not in txt:
            failures.append(f"[mulesoft-hub] {fname}: missing guide count ({g}) or Q&A count ({q})")
    if "GPTBot" not in (MH_ROOT / "robots.txt").read_text(encoding="utf-8", errors="ignore"):
        failures.append("[mulesoft-hub] robots.txt missing GPTBot")
    if not (MH_ROOT / "b5905247b3806be94ce3724e080dbc15.txt").exists():
        failures.append("[mulesoft-hub] IndexNow key file missing")

    # --- 2. niranjanpotter.github.io ---
    gh_sm_urls = len(re.findall(r"<loc>", (GH_ROOT / "sitemap.xml").read_text(encoding="utf-8")))
    gh_fd_items = len(re.findall(r"<item>", (GH_ROOT / "feed.xml").read_text(encoding="utf-8")))
    if gt["topic_count"] < 45:
        failures.append(f"[github.io] topics count={gt['topic_count']}, expected >=45")
    if gh_sm_urls != gt["topic_count"] + 1:
        failures.append(f"[github.io] sitemap.xml URLs={gh_sm_urls}, expected {gt['topic_count'] + 1}")
    if gh_fd_items != gt["topic_count"] + 1:
        failures.append(f"[github.io] feed.xml items={gh_fd_items}, expected {gt['topic_count'] + 1}")

    gh_stale_rx = re.compile(
        r"\b(?:268|308|345|360|389|464|476|480|485|500|510|525|530)\s+(?:Q&|real\s+scenarios|Interview|scenario|answers)|\b(?:38|41|42|43|44|45|46|47|48|49|50|51|52|53|54|55|56|57|58|59|60|61|62|63|64|65|66)-?guide\b|\b(?:38|41|42|43|44|45|46|47|48|49|50|51|52|53|54|55|56|57|58|59|60|61|62|63|64|65|66)\s+(?:Free\s+)?(?:MuleSoft\s+)?(?:Setup|Production)\s+Guides\b",
        re.I,
    )
    for fp in (
        [GH_ROOT / "index.html", GH_ROOT / "llms.txt", GH_ROOT / "llms-full.txt", GH_ROOT / "feed.xml"]
        + [GH_ROOT / "assets" / "js" / "hub.js", GH_ROOT / "assets" / "js" / "hub.min.js"]
        + list(sorted((GH_ROOT / "topics").glob("*.html")))
    ):
        t = fp.read_text(encoding="utf-8", errors="ignore")
        rel = fp.relative_to(GH_ROOT)
        if fp.parent.name == "topics" and f"📝 {g} Setup Guides ↗" not in t:
            failures.append(f"[github.io] {rel}: missing '📝 {g} Setup Guides ↗'")
        hit = gh_stale_rx.search(t)
        if hit:
            failures.append(f"[github.io] {rel}: stale count '{hit.group(0)}'")
    for fname in ("llms.txt", "llms-full.txt"):
        txt = (GH_ROOT / fname).read_text(encoding="utf-8", errors="ignore")
        if str(g) not in txt or str(q) not in txt:
            failures.append(f"[github.io] {fname}: missing guide count ({g}) or Q&A count ({q})")
    if "GPTBot" not in (GH_ROOT / "robots.txt").read_text(encoding="utf-8", errors="ignore"):
        failures.append("[github.io] robots.txt missing GPTBot")
    if not (GH_ROOT / "e8c4f1a9b7d24e5093a6c8d1f2e4b7a3.txt").exists():
        failures.append("[github.io] IndexNow key file missing")

    # --- 3. enterprise-integration-hub ---
    eih_htmls = [p for p in sorted(EIH_ROOT.glob("*.html")) if p.name not in EIH_TRUST_PAGES]
    eih_sm_urls = len(re.findall(r"<loc>", (EIH_ROOT / "sitemap.xml").read_text(encoding="utf-8")))
    eih_fd_items = len(re.findall(r"<item>", (EIH_ROOT / "feed.xml").read_text(encoding="utf-8")))
    if eih_sm_urls != len(eih_htmls):
        failures.append(f"[eih] sitemap.xml URLs={eih_sm_urls}, expected {len(eih_htmls)}")
    if eih_fd_items != len(eih_htmls):
        failures.append(f"[eih] feed.xml items={eih_fd_items}, expected {len(eih_htmls)}")

    eih_stale_rx = re.compile(
        r"\b(?:268|308|345|360|389|464|476|480|485|500|510|525|530)\s+(?:Q&|real\s+scenarios|Interview|scenario|answers)|\b(?:38|41|42|43|44|61|62|63|64|65|66)\s+(?:MuleSoft|Hands-On)\b|Filter (?:15|17) tools",
        re.I,
    )
    for fp in eih_htmls:
        t = fp.read_text(encoding="utf-8", errors="ignore")
        items = re.findall(r'class="dots-tool-title">([^<]+)<', t)
        if len(items) != d:
            failures.append(f"[eih] {fp.name}: dots-tool-item count={len(items)}, expected {d}")
        else:
            nums = []
            for idx, it in enumerate(items, 1):
                mm = re.search(r"\b(\d+)\.", it)
                parsed = int(mm.group(1)) if mm else -1
                nums.append(parsed)
                if parsed != idx:
                    failures.append(f"[eih] {fp.name}: menu numbering mismatch at slot {idx} -> '{html_lib.unescape(it)}'")
            if len(items) >= 17:
                if f"{q} Q&amp;A" not in items[15]:
                    failures.append(f"[eih] {fp.name}: item 16 missing '{q} Q&amp;A' -> '{items[15]}'")
                if f"{g} MuleSoft Production Guides" not in items[16]:
                    failures.append(f"[eih] {fp.name}: item 17 missing '{g} MuleSoft Production Guides' -> '{items[16]}'")
        ph = re.findall(r'id="dots-search-input"[^>]*placeholder="([^"]+)"', t)
        if not ph or f"Filter {d} tools" not in ph[0]:
            failures.append(f"[eih] {fp.name}: dots-search placeholder={ph}, expected 'Filter {d} tools...'")
        hit = eih_stale_rx.search(t)
        if hit:
            failures.append(f"[eih] {fp.name}: stale count '{hit.group(0)}'")

    for fname in ("llms.txt", "llms-full.txt", "feed.xml"):
        t = (EIH_ROOT / fname).read_text(encoding="utf-8", errors="ignore")
        hit = eih_stale_rx.search(t)
        if hit:
            failures.append(f"[eih] {fname}: stale count '{hit.group(0)}'")
    eih_llms = (EIH_ROOT / "llms.txt").read_text(encoding="utf-8", errors="ignore")
    if str(g) not in eih_llms or str(q) not in eih_llms:
        failures.append(f"[eih] llms.txt missing guide count ({g}) or Q&A count ({q})")
    if "GPTBot" not in (EIH_ROOT / "robots.txt").read_text(encoding="utf-8", errors="ignore"):
        failures.append("[eih] robots.txt missing GPTBot")
    if not (EIH_ROOT / "e7a9c4b2f1d84e6093a5b7c8d1e2f3a4.txt").exists():
        failures.append("[eih] IndexNow key file missing")

    return failures


def fetch_live(url: str) -> tuple[int, str, dict[str, str]]:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; NiranjanSiteVerifier/1.0)",
            "Cache-Control": "no-cache",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        body = resp.read().decode("utf-8", errors="ignore")
        hdrs = {k.lower(): v for k, v in resp.headers.items()}
        return resp.status, body, hdrs


def check_live(gt: dict[str, int]) -> list[str]:
    failures: list[str] = []
    g = gt["guide_count"]
    q = gt["qa_count"]
    e = gt["eih_page_count"]

    targets = [
        (
            "mulesoft.niranjanpotter.dpdns.org",
            MH_URL,
            "b5905247b3806be94ce3724e080dbc15.txt",
            g + 1,
            g,
            True,
        ),
        (
            "niranjanpotter.github.io",
            GH_URL,
            "e8c4f1a9b7d24e5093a6c8d1f2e4b7a3.txt",
            gt["topic_count"] + 1,
            gt["topic_count"] + 1,
            False,
        ),
        (
            "niranjanpotter.dpdns.org",
            EIH_URL,
            "e7a9c4b2f1d84e6093a5b7c8d1e2f3a4.txt",
            e,
            e,
            False,
        ),
    ]

    for label, base, key_file, exp_sm, exp_fd, expect_cf in targets:
        try:
            st, home, hdrs = fetch_live(f"{base}/")
            if st != 200:
                failures.append(f"[LIVE {label}] / -> HTTP {st}")
            elif expect_cf and "cloudflare" not in hdrs.get("server", "").lower():
                failures.append(f"[LIVE {label}] expected Cloudflare Server header, got {hdrs.get('server')}")

            st_rb, rb, _ = fetch_live(f"{base}/robots.txt")
            if st_rb != 200 or "GPTBot" not in rb:
                failures.append(f"[LIVE {label}] /robots.txt status={st_rb}, GPTBot={'GPTBot' in rb}")

            st_sm, sm, _ = fetch_live(f"{base}/sitemap.xml")
            sm_n = len(re.findall(r"<loc>", sm))
            if st_sm != 200 or sm_n != exp_sm:
                failures.append(f"[LIVE {label}] /sitemap.xml status={st_sm}, urls={sm_n} (expected {exp_sm})")

            st_fd, fd, _ = fetch_live(f"{base}/feed.xml")
            fd_n = len(re.findall(r"<item>", fd))
            if st_fd != 200 or fd_n != exp_fd:
                failures.append(f"[LIVE {label}] /feed.xml status={st_fd}, items={fd_n} (expected {exp_fd})")

            st_lt, lt, _ = fetch_live(f"{base}/llms.txt")
            if st_lt != 200 or str(g) not in lt or str(q) not in lt:
                failures.append(f"[LIVE {label}] /llms.txt status={st_lt}, has_{g}={str(g) in lt}, has_{q}={str(q) in lt}")

            st_lf, lf, _ = fetch_live(f"{base}/llms-full.txt")
            if st_lf != 200 or len(lf) < 1000:
                failures.append(f"[LIVE {label}] /llms-full.txt status={st_lf}, bytes={len(lf)}")

            st_ky, _, _ = fetch_live(f"{base}/{key_file}")
            if st_ky != 200:
                failures.append(f"[LIVE {label}] /{key_file} status={st_ky}")

            if label == "mulesoft.niranjanpotter.dpdns.org":
                if f"{g} End-to-End MuleSoft Setup Guides" not in home or f"All Guides ({g})" not in home:
                    failures.append(
                        f"[LIVE {label}] home missing '{g} End-to-End MuleSoft Setup Guides' or 'All Guides ({g})'"
                    )

            if label == "niranjanpotter.dpdns.org":
                items = re.findall(r'class="dots-tool-title">([^<]+)<', home)
                if len(items) != gt["eih_dots_count"] or f"{g} MuleSoft Production Guides" not in home:
                    failures.append(
                        f"[LIVE {label}] home dots_items={len(items)}, has_{g}_guides={f'{g} MuleSoft Production Guides' in home}"
                    )

            print(
                f"LIVE OK CHECK [{label}]: home={st}, sitemap={sm_n} URLs, feed={fd_n} items, "
                f"llms.txt={len(lt)}B (has {g}&{q}: {str(g) in lt and str(q) in lt}), key={st_ky}"
            )
        except Exception as exc:
            failures.append(f"[LIVE {label}] request error: {exc}")

    return failures


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify and fix numbering & SEO files across all 3 sites.")
    parser.add_argument("--fix", action="store_true", help="Auto-fix stale numbers and regenerate llms/feed/sitemap.")
    parser.add_argument("--check", action="store_true", help="Run read-only local consistency checks.")
    parser.add_argument("--live", action="store_true", help="Also verify live HTTPS endpoints across all 3 domains.")
    args = parser.parse_args()

    gt = get_ground_truth()
    print(
        f"Ground Truth -> Guides: {gt['guide_count']} | Cards: {gt['card_count']} | "
        f"Q&As: {gt['qa_count']} | Modules: {gt['module_count']} ({gt['topic_count']} topics) | "
        f"EIH Pages: {gt['eih_page_count']} (Dots Menu: {gt['eih_dots_count']})"
    )

    if args.fix:
        c1 = fix_mulesoft_hub(gt)
        c2 = fix_github_io(gt)
        c3 = fix_eih(gt)
        print(f"Applied fixes -> mulesoft-hub: {c1} files | github.io: {c2} files | eih: {c3} files")

    failures = check_local(gt)
    if args.live:
        failures.extend(check_live(gt))

    if failures:
        print(f"\nFAILED ({len(failures)} issues):")
        for f in failures:
            print("  -", f)
        sys.exit(1)

    print("\nALL CHECKS PASSED (exit 0).")


if __name__ == "__main__":
    main()
