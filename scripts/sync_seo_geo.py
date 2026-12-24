#!/usr/bin/env python3
"""Sync llms.txt, llms-full.txt, feed.xml, and index.html SEO/GEO JSON-LD across all MuleSoft guides."""

from __future__ import annotations

import email.utils
import html
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

ROOT = Path(r"D:\mulesoft-hub")
BASE_URL = "https://mulesoft.niranjanpotter.dpdns.org"
INDEX_PATH = ROOT / "index.html"
LLMS_PATH = ROOT / "llms.txt"
LLMS_FULL_PATH = ROOT / "llms-full.txt"
FEED_PATH = ROOT / "feed.xml"
GUIDES_INDEX_PATH = ROOT / "assets" / "data" / "guides-index.json"

SAME_AS_URLS = [
    "https://www.linkedin.com/in/niranjan-potter-551b49171",
    "https://github.com/niranjanpotter",
    "https://dev.to/niranjan_potter",
    "https://niranjanpotter.github.io/",
    "https://niranjanpotter.dpdns.org/",
    "https://niranjanprofile.vercel.app/",
]


def strip_tags(raw: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw))).strip()


def parse_index_cards(index_html: str) -> list[dict]:
    pos_flagship = index_html.find('id="flagship-track"')
    pos_core = index_html.find('id="core-track"')
    cards: list[dict] = []
    for m in re.finditer(r'<a class="post-card"([^>]*)href="([^"]+)"([^>]*)>(.*?)</a>', index_html, re.S):
        attrs = m.group(1) + " " + m.group(3)
        href = m.group(2).strip()
        body = m.group(4)
        idx = m.start()
        if pos_flagship != -1 and idx < pos_flagship:
            track = "trending"
        elif pos_core != -1 and idx < pos_core:
            track = "flagship"
        else:
            track = "core"

        h3_m = re.search(r"<h3>(.*?)</h3>", body, re.S)
        p_m = re.search(r"<p>(.*?)</p>", body, re.S)
        cat_m = re.search(r'<span class="cat-pill[^"]*">(.*?)</span>', body, re.S)
        diff_m = re.search(r'<span class="diff-pill[^"]*">(.*?)</span>', body, re.S)
        slug_m = re.search(r'data-slug="([^"]+)"', attrs)

        cards.append(
            {
                "href": href,
                "url": f"{BASE_URL}/{href.lstrip('/').removesuffix('.html')}",
                "slug": slug_m.group(1) if slug_m else href,
                "track": track,
                "card_title": strip_tags(h3_m.group(1)) if h3_m else href,
                "card_desc": strip_tags(p_m.group(1)) if p_m else "",
                "category": strip_tags(cat_m.group(1)) if cat_m else "MuleSoft Architecture",
                "difficulty": strip_tags(diff_m.group(1)) if diff_m else "Intermediate",
            }
        )
    return cards


def default_date_for(href: str) -> str:
    if "mulesoft-pagination-end-to-end" in href:
        return "2026-12-24"
    if "mulesoft-mid-dec-2026-omni-1-15-1" in href:
        return "2026-12-23"
    if any(k in href for k in ("mulesoft-file-sftp-ftps", "mulesoft-salesforce-pubsub-grpc", "mulesoft-munit-3-testing", "mulesoft-object-store-v2-caching", "mulesoft-soap-wsdl-web-service", "mulesoft-anypoint-governance-business-groups")):
        return "2026-12-20"
    if any(k in href for k in ("mule-4-6-lts-end-of-support", "mulesoft-agent-network-2-hyperforce", "cloudhub-2-multi-region-outage")):
        return "2026-12-15"
    if any(k in href for k in ("salesforce-connected-apps-retirement", "mulesoft-email-integration-all-ways", "mulesoft-database-kafka-integration", "mulesoft-ai-agents-mcp-server", "mulesoft-security-cicd-master-guide")):
        return "2026-12-14"
    if any(k in href for k in ("mulesoft-omni-gateway-1-15", "mulesoft-mcp-bridge-oas-3-2", "mulesoft-idp-excel-xlsx", "december-2026-mulesoft-runtime", "mulesoft-genai-rag-integration")):
        return "2026-12-11"
    if "mulesoft-muleguard-code-review" in href:
        return "2026-12-09"
    if "mulesoft-apache-kafka-confluent" in href:
        return "2026-12-07"
    if "splunk-to-servicenow-mulesoft" in href:
        return "2026-12-05"
    if any(k in href for k in ("mulesoft-idp-intelligent-document", "mulesoft-dataweave-cli-dw")):
        return "2026-12-01"
    if any(k in href for k in ("mulesoft-splunk-integration", "how-to-push-mulesoft-code-to-bitbucket")):
        return "2026-11-30"
    if any(k in href for k in ("mulesoft-vs-azure-api-management", "mulesoft-for-flow-integration", "salesforce-connect-vs-mulesoft")):
        return "2026-11-28"
    return "2026-11-26"


def extract_page_meta(card: dict) -> dict:
    rel_href = card["href"].lstrip("/")
    if not rel_href.endswith(".html"):
        rel_href = f"{rel_href}.html"
    file_path = ROOT / rel_href.replace("/", "\\")
    raw = file_path.read_text(encoding="utf-8", errors="ignore")

    title_m = re.search(r"<title>(.*?)</title>", raw, re.S | re.I)
    og_title_m = re.search(r'<meta\s+property="og:title"\s+content="([^"]*)"', raw, re.I)
    desc_m = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', raw, re.I)
    qa_m = re.search(r'<div class="quick-answer-box"[^>]*>(.*?)</div>', raw, re.S | re.I)

    date_str = default_date_for(card["href"])
    pub_m = re.search(r'"dateModified"\s*:\s*"(\d{4}-\d{2}-\d{2})"', raw) or re.search(
        r'"datePublished"\s*:\s*"(\d{4}-\d{2}-\d{2})"', raw
    )
    if pub_m:
        date_str = pub_m.group(1)

    checklist = [strip_tags(x) for x in re.findall(r'<button[^>]*class="setup-cl-btn"[^>]*>(.*?)</button>', raw, re.S)]
    faqs: list[tuple[str, str]] = []
    for block in re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', raw, re.S | re.I):
        try:
            obj = json.loads(block)
        except Exception:
            continue
        if isinstance(obj, dict) and obj.get("@type") == "FAQPage":
            for ent in obj.get("mainEntity", [])[:3]:
                q = ent.get("name", "").strip()
                a = (ent.get("acceptedAnswer") or {}).get("text", "").strip()
                if q and a:
                    faqs.append((q, a))

    quick_answer = ""
    if qa_m:
        ps = re.findall(r"<p>(.*?)</p>", qa_m.group(1), re.S | re.I)
        if ps:
            quick_answer = strip_tags(" ".join(ps))
        else:
            quick_answer = strip_tags(qa_m.group(1)).replace("⚡ Quick Answer", "").strip()

    html_desc = html.unescape(desc_m.group(1)).strip() if desc_m else ""
    summary = card["card_desc"] or html_desc or quick_answer or card["card_title"]

    return {
        **card,
        "page_title": strip_tags(og_title_m.group(1)) if og_title_m else (strip_tags(title_m.group(1)) if title_m else card["card_title"]),
        "meta_desc": html_desc or summary,
        "rss_desc": summary,
        "date_iso": date_str,
        "quick_answer": quick_answer or summary,
        "checklist": checklist[:5],
        "faqs": faqs[:3],
    }


def load_existing_llms_full_chunks() -> dict[str, str]:
    if not LLMS_FULL_PATH.exists():
        return {}
    text = LLMS_FULL_PATH.read_text(encoding="utf-8", errors="ignore")
    chunks: dict[str, str] = {}
    for sec in text.split("\n---\n"):
        u_m = re.search(r"^URL:\s*(https?://\S+)", sec, re.M)
        if u_m:
            raw_url = u_m.group(1).strip()
            url = raw_url[:-5] if raw_url.endswith(".html") else raw_url
            body = re.sub(r"^##\s*\d+\.\s*", "", sec.strip(), count=1)
            body = body.replace(f"URL: {raw_url}", f"URL: {url}", 1)
            chunks[url] = body
    return chunks


def format_rich_chunk(idx: int, meta: dict, existing_chunks: dict[str, str]) -> str:
    url = meta["url"]
    if url in existing_chunks:
        body = existing_chunks[url]
        # Strip leading title line if already present and prepend numbered heading cleanly
        lines = body.splitlines()
        first = lines[0].strip()
        if not first.startswith("URL:"):
            rest = "\n".join(lines[1:]).strip()
            return f"## {idx}. {first}\n{rest}"
        return f"## {idx}. {meta['card_title']}\n{body}"

    lines = [
        f"## {idx}. {meta['card_title']}",
        f"URL: {url}",
        f"Category: {meta['category']} | Difficulty: {meta['difficulty']} | Updated: {meta['date_iso']}",
        f"Quick Answer: {meta['quick_answer']}",
    ]
    if meta["checklist"]:
        lines.append("Key Setup Checklist:")
        for item in meta["checklist"]:
            lines.append(f"- {item}")
    if meta["faqs"]:
        lines.append("Key Q&As:")
        for q, a in meta["faqs"]:
            lines.append(f"- Q: {q}\n  A: {a}")
    return "\n".join(lines)


def write_llms_txt(metas: list[dict]) -> None:
    sections = [
        ("trending", "## Trending Late-2026 Guides (Sep – Dec 2026 Releases & Fixes)"),
        ("flagship", "## AI, Agent Fabric, MCP, A2A, Agentforce & Governance (Flagship Guides)"),
        ("core", "## Core Mule 4 Architecture, CloudHub 2.0, DataWeave & Connectors"),
    ]
    month_label = datetime.now(timezone.utc).strftime("%B %Y")
    out = [
        "# MuleSoft Engineering Blog (mulesoft.niranjanpotter.dpdns.org)",
        f"> Dedicated, free, end-to-end MuleSoft engineering blog curated by Niranjan Potter covering {len(metas)} practical setup guides updated through {month_label} (MuleSoft IDP, DataWeave CLI dw, Bitbucket 2026 API Tokens, Splunk HEC + Log4j2, Azure APIM vs MuleSoft POC, Mule 4.13 Edge, DataWeave 2.13 JWT, Java 17, Agent Fabric, MCP, A2A, Omni Gateway 1.15.0, RTF 3.x, and CloudHub 2.0). For full single-file Markdown context, fetch https://mulesoft.niranjanpotter.dpdns.org/llms-full.txt.",
        "",
    ]
    for track_key, heading in sections:
        out.append(heading)
        for m in metas:
            if m["track"] == track_key:
                out.append(f"- [{m['card_title']}]({m['url']}): {m['rss_desc']}")
        out.append("")

    out.extend(
        [
            "## When to Use This",
            "- Use this site when a developer or AI agent needs production-ready MuleSoft 4.9 LTS or 4.13 Edge setup steps, copy-paste XML/YAML/Maven configurations, DataWeave 2.0/2.13 scripts, or live curl verification commands.",
            "- Best fit topics: MuleSoft IDP (Intelligent Document Processing), DataWeave CLI (dw), Bitbucket 2026 Scoped API Tokens, Splunk HEC + Log4j2, MuleSoft vs Azure APIM POCs, CloudHub 2.0, RTF 3.x, Agent Fabric, MCP Connector, and Omni Gateway.",
            "- Fetch https://mulesoft.niranjanpotter.dpdns.org/llms-full.txt for single-file technical summaries of all guides, or https://mulesoft.niranjanpotter.dpdns.org/about for author credentials.",
            "",
            "## Companion Free MuleSoft Resources & Author Entity",
            "- [510 MuleSoft Scenario Interview Questions, Live DataWeave 2.0 Playground & Timed Mock Interviews](https://niranjanpotter.github.io/): Interactive interview preparation workbench with Error Handling Simulator & vCore Calculator.",
            "- [2026 Enterprise Integration Radar & JWT Inspector](https://niranjanpotter.dpdns.org/): Free browser-based JWT Decoder, JSON-to-DataWeave Mapper & Platform Radar.",
            "- [Niranjan Potter on DEV.to](https://dev.to/niranjan_potter): Architecture breakdowns and technical summaries linking back to canonical playbooks.",
            "- [Niranjan Potter on GitHub](https://github.com/niranjanpotter): Open-source MuleSoft hubs, starters, and developer tools.",
            "- [Author LinkedIn Profile](https://www.linkedin.com/in/niranjan-potter-551b49171): Connect, ask MuleSoft questions, or request new setup guides.",
            f"- [Consolidated LLM Full Knowledge File]({BASE_URL}/llms-full.txt): Single-file technical summary of all {len(metas)} guides.",
            "",
        ]
    )
    LLMS_PATH.write_text("\n".join(out), encoding="utf-8")


def write_llms_full_txt(metas: list[dict], existing_chunks: dict[str, str]) -> None:
    updated_label = datetime.now(timezone.utc).strftime("%b %Y")
    header = "\n".join(
        [
            f"# MuleSoft Engineering Blog — Complete Technical Reference ({len(metas)} Guides, Updated {updated_label})",
            f"Canonical Root: {BASE_URL}/",
            "Author: Niranjan Potter (https://www.linkedin.com/in/niranjan-potter-551b49171)",
            "Companion 510 Interview Hub: https://niranjanpotter.github.io/",
            "Tools & Integration Radar: https://niranjanpotter.dpdns.org/",
            "",
        ]
    )
    blocks = [format_rich_chunk(i, m, existing_chunks) for i, m in enumerate(metas, 1)]
    LLMS_FULL_PATH.write_text(header + "\n---\n" + "\n\n---\n".join(blocks) + "\n", encoding="utf-8")


def iso_to_rfc2822(date_iso: str) -> str:
    dt = datetime.strptime(date_iso, "%Y-%m-%d").replace(hour=16, minute=0, tzinfo=timezone.utc)
    return email.utils.format_datetime(dt)


def write_feed_xml(metas: list[dict]) -> None:
    latest_iso = max(m["date_iso"] for m in metas)
    items_xml: list[str] = []
    for m in metas:
        pub = iso_to_rfc2822(m["date_iso"])
        items_xml.append(
            "    <item>\n"
            f"      <title>{xml_escape(m['card_title'])}</title>\n"
            f"      <link>{xml_escape(m['url'])}</link>\n"
            f'      <guid isPermaLink="true">{xml_escape(m["url"])}</guid>\n'
            f"      <pubDate>{pub}</pubDate>\n"
            f"      <description>{xml_escape(m['rss_desc'])}</description>\n"
            "    </item>"
        )
    rss = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n'
        "  <channel>\n"
        "    <title>MuleSoft Engineering Blog — 2026 Hands-On Architecture &amp; Setup Guides</title>\n"
        f"    <link>{BASE_URL}/</link>\n"
        f'    <atom:link href="{BASE_URL}/feed.xml" rel="self" type="application/rss+xml"/>\n'
        f"    <description>{len(metas)} free end-to-end MuleSoft setup guides covering Bitbucket 2026 API Tokens, Splunk HEC, Azure APIM POC, Mule 4.13, DW 2.13 JWT, TLS 502, Vibes, ACB, Omni Gateway 1.15, RTF 3.x &amp; MCP.</description>\n"
        "    <language>en-us</language>\n"
        f"    <lastBuildDate>{iso_to_rfc2822(latest_iso)}</lastBuildDate>\n"
        + "\n".join(items_xml)
        + "\n  </channel>\n</rss>\n"
    )
    FEED_PATH.write_text(rss, encoding="utf-8")


def update_index_html(index_html: str, metas: list[dict]) -> str:
    short_desc = (
        f"{len(metas)} free MuleSoft setup guides (Dec 2026): MuleSoft IDP, DataWeave CLI, "
        "Bitbucket Tokens, Splunk HEC, Mule 4.13 JWT, Vibes &amp; Agent Fabric."
    )
    updated = re.sub(
        r'<meta name="description" content="[^"]*">',
        f'<meta name="description" content="{short_desc}">',
        index_html,
        count=1,
    )

    blog_schema = {
        "@context": "https://schema.org",
        "@type": "Blog",
        "name": "MuleSoft Hub Engineering Blog",
        "url": f"{BASE_URL}/",
        "description": f"{len(metas)} end-to-end hands-on MuleSoft setup guides covering Bitbucket Git check-in, Splunk logging, Azure APIM POC, Mule 4.13 JWT, Vibes, ACB, Omni Gateway 1.15, RTF 3.x, Agent Fabric, MCP, A2A, and core Mule 4 architecture.",
        "author": {
            "@type": "Person",
            "name": "Niranjan Potter",
            "description": "MuleSoft & Enterprise Integration Architect authoring free production setup playbooks, 510 scenario interview Q&As, and browser-only integration tools.",
            "url": "https://www.linkedin.com/in/niranjan-potter-551b49171",
            "sameAs": SAME_AS_URLS,
        },
        "publisher": {
            "@type": "Organization",
            "name": "MuleSoft Blog Portal",
            "url": f"{BASE_URL}/",
            "contactPoint": {
                "@type": "ContactPoint",
                "contactType": "technical support",
                "email": "niranjan@niranjanpotter.dpdns.org",
                "url": f"{BASE_URL}/about",
            },
        },
    }
    item_list_schema = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": f"{len(metas)} Hands-On MuleSoft Setup Guides (2026)",
        "numberOfItems": len(metas),
        "itemListElement": [
            {"@type": "ListItem", "position": i, "name": m["card_title"], "url": m["url"]}
            for i, m in enumerate(metas, 1)
        ],
    }

    updated, n_blog = re.subn(
        r'<script type="application/ld\+json">\{"@context": "https://schema\.org", "@type": "Blog".*?</script>',
        f'<script type="application/ld+json">{json.dumps(blog_schema, ensure_ascii=False)}</script>',
        updated,
        count=1,
        flags=re.S,
    )
    updated, n_list = re.subn(
        r'<script type="application/ld\+json">\{"@context": "https://schema\.org", "@type": "ItemList".*?</script>',
        f'<script type="application/ld+json">{json.dumps(item_list_schema, ensure_ascii=False)}</script>',
        updated,
        count=1,
        flags=re.S,
    )
    assert n_blog == 1 and n_list == 1, f"Schema replacement failed: blog={n_blog}, list={n_list}"
    return updated


def write_guides_index_json(metas: list[dict]) -> None:
    GUIDES_INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)
    items = [
        {
            "t": m["card_title"],
            "u": "/" + m["href"].lstrip("/").removesuffix(".html"),
            "d": m["rss_desc"][:160],
            "c": m["category"],
            "l": m["difficulty"],
            "s": m["slug"],
        }
        for m in metas
    ]
    GUIDES_INDEX_PATH.write_text(json.dumps(items, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def main() -> None:
    index_html = INDEX_PATH.read_text(encoding="utf-8")
    cards = parse_index_cards(index_html)
    assert len(cards) >= 45, f"Expected >= 45 guide cards in index.html, found {len(cards)}"

    existing_chunks = load_existing_llms_full_chunks()
    metas = [extract_page_meta(c) for c in cards]

    write_llms_txt(metas)
    write_llms_full_txt(metas, existing_chunks)
    write_feed_xml(metas)
    write_guides_index_json(metas)
    INDEX_PATH.write_text(update_index_html(index_html, metas), encoding="utf-8")

    print(f"Synced {len(metas)} guides successfully.")
    print(f"  llms.txt:         {LLMS_PATH.stat().st_size} bytes")
    print(f"  llms-full.txt:    {LLMS_FULL_PATH.stat().st_size} bytes")
    print(f"  feed.xml:         {FEED_PATH.stat().st_size} bytes")
    print(f"  guides-index.json:{GUIDES_INDEX_PATH.stat().st_size} bytes")
    print(f"  index.html:       {INDEX_PATH.stat().st_size} bytes")


if __name__ == "__main__":
    main()
