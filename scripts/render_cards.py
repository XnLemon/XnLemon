#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate all Light & Dark dual-theme SVG cards for XnLemon's GitHub profile README."""

import base64
import os
from xml.sax.saxutils import escape

FONT_SANS = "'SF Pro Display', -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
FONT_MONO = "'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

THEMES = {
    "light": {
        "bg_start": "#fdfcfa",
        "bg_end": "#f5f2ec",
        "border": "#e6e1d8",
        "eyebrow": "#7a828c",
        "value": "#1f2328",
        "label": "#424a53",
        "sub": "#6e7781",
        "thread": "#d63649",
        "thread_soft": "#e98a95",
        "pill_bg": "#f9e8ea",
        "pill_text": "#b82537",
        "node_ring": "#fdfcfa",
        "divider": "#ebe6dd",
        "avatar_ring": "#d63649",
    },
    "dark": {
        "bg_start": "#101622",
        "bg_end": "#151e30",
        "border": "#243046",
        "eyebrow": "#7d8aa0",
        "value": "#eef3f9",
        "label": "#c2cde0",
        "sub": "#8392ab",
        "thread": "#f05668",
        "thread_soft": "#9e3848",
        "pill_bg": "#2b1720",
        "pill_text": "#ff7b8a",
        "node_ring": "#101622",
        "divider": "#1f2a3d",
        "avatar_ring": "#f05668",
    },
}

METRICS = [
    ("711", "Commits", "past 12 months"),
    ("432", "Pull Requests", "authored"),
    ("90", "PR Reviews", "code reviews"),
    ("40", "Upstream Merged", "Apache · OB · tRPC"),
]

PROJECTS = [
    ("pixiu", "Apache Dubbo-Go-Pixiu", "21 merged", "Admin v2 React UI · MCP SSE · gRPC/HTTP proxy"),
    ("dubbo", "Apache Dubbo-Go", "11 merged", "Scoped extension API · RPC reliability · Metadata"),
    ("powercontext", "OceanBase PowerContext", "5 merged", "OpenClaw memory plugin · Claude Code · Workflows"),
    ("trpc", "tRPC-Agent-Go", "3 merged", "A2A identity coordination · Task cancellation"),
]

BLOGS = [
    ("memory", "tRPC-Agent-Go · Memory", "Agent 记忆机制源码解析"),
    ("session", "tRPC-Agent-Go · Session / Context", "会话与上下文管理"),
    ("something", "Something · xnlemon.top", "随笔与近况"),
]


def render_hero(theme_name: str, avatar_b64: str) -> str:
    """Transparent-background Hero: Avatar / Name / Signature (3 clean blocks)."""
    t = THEMES[theme_name]
    w, h = 425, 310
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="XnLemon (Nene7ko) — Backend Engineer">
  <defs>
    <clipPath id="avatar-clip">
      <circle cx="48" cy="84" r="38"/>
    </clipPath>
    <linearGradient id="hero-line-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['thread']}" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{t['thread']}" stop-opacity="0.05"/>
    </linearGradient>
  </defs>

  <!-- Block 1: Avatar (synced with GitHub) -->
  <circle cx="48" cy="84" r="41.5" fill="none" stroke="{t['avatar_ring']}" stroke-width="1.5" stroke-opacity="0.72"/>
  <image href="data:image/png;base64,{avatar_b64}" x="10" y="46" width="76" height="76" clip-path="url(#avatar-clip)" preserveAspectRatio="xMidYMid slice"/>

  <!-- Block 2: Name -->
  <text x="106" y="82" font-family="{FONT_SANS}" font-size="31" font-weight="700" fill="{t['value']}" letter-spacing="-0.6">XnLemon</text>
  <text x="107" y="106" font-family="{FONT_MONO}" font-size="12.5" fill="{t['sub']}">a.k.a. Nene7ko · Backend Engineer</text>

  <!-- Subtle Red Thread Divider -->
  <path d="M 10 152 C 120 146, 235 158, 375 150" fill="none" stroke="url(#hero-line-{theme_name})" stroke-width="1.5" stroke-linecap="round"/>

  <!-- Block 3: Signature -->
  <text x="10" y="188" font-family="{FONT_SANS}" font-size="14" font-weight="500" fill="{t['label']}">Go / Java · Microservices · AI Agent Infra</text>
  <text x="10" y="218" font-family="{FONT_SANS}" font-size="13" fill="{t['sub']}">OpenSource For Fun. NOT For Benefit.</text>
  <text x="10" y="242" font-family="{FONT_SANS}" font-size="13" fill="{t['sub']}">Smile 4Ever. My Lover Sum7er.</text>

  <text x="10" y="278" font-family="{FONT_MONO}" font-size="11" fill="{t['eyebrow']}">Go · Java · Spring · Kafka · Redis · MySQL · Docker</text>
</svg>
"""


def render_metrics(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 740, 152
    xs = [105, 282, 458, 635]
    thread_main = (
        f"M 24 58 C 68 46, 82 54, {xs[0]} 54 "
        f"C 162 54, 218 64, {xs[1]} 54 "
        f"C 340 44, 398 62, {xs[2]} 54 "
        f"C 518 46, 578 58, {xs[3]} 54 "
        f"C 672 52, 694 46, 716 52"
    )
    thread_echo = (
        f"M 24 62 C 74 52, 90 58, {xs[0]} 57 "
        f"C 168 56, 224 68, {xs[1]} 57 "
        f"C 346 47, 404 66, {xs[2]} 57 "
        f"C 524 49, 584 62, {xs[3]} 57 "
        f"C 676 55, 698 50, 716 56"
    )

    nodes_svg = []
    for i, (val, label, sub) in enumerate(METRICS):
        x = xs[i]
        nodes_svg.append(
            f"""  <g>
    <circle cx="{x}" cy="54" r="6.5" fill="{t['thread']}" fill-opacity="0.16"/>
    <circle cx="{x}" cy="54" r="3.4" fill="{t['thread']}" stroke="{t['node_ring']}" stroke-width="1.6"/>
    <text x="{x}" y="94" text-anchor="middle" font-family="{FONT_SANS}" font-size="25" font-weight="700" fill="{t['value']}" letter-spacing="-0.4">{val}</text>
    <text x="{x}" y="114" text-anchor="middle" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="{t['label']}">{label}</text>
    <text x="{x}" y="130" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" fill="{t['sub']}">{sub}</text>
  </g>"""
        )

    dividers = "\n".join(
        f'  <line x1="{dx}" y1="74" x2="{dx}" y2="128" stroke="{t["divider"]}" stroke-width="1"/>'
        for dx in (194, 370, 546)
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="XnLemon GitHub 2026 Activity — 711 commits, 432 pull requests, 90 PR reviews, 40 upstream merged PRs">
  <defs>
    <linearGradient id="bg-{theme_name}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['bg_start']}"/>
      <stop offset="100%" stop-color="{t['bg_end']}"/>
    </linearGradient>
    <linearGradient id="thread-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['thread']}" stop-opacity="0.15"/>
      <stop offset="15%" stop-color="{t['thread']}" stop-opacity="0.95"/>
      <stop offset="85%" stop-color="{t['thread']}" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{t['thread']}" stop-opacity="0.15"/>
    </linearGradient>
  </defs>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" fill="url(#bg-{theme_name})" stroke="{t['border']}" stroke-width="1"/>

  <text x="26" y="29" font-family="{FONT_MONO}" font-size="10" font-weight="600" letter-spacing="1.6" fill="{t['eyebrow']}">2026 · ACTIVITY SNAPSHOT</text>
  <circle cx="654" cy="25.5" r="3" fill="{t['thread']}"/>
  <text x="663" y="29" font-family="{FONT_MONO}" font-size="10.5" fill="{t['eyebrow']}">@XnLemon</text>

  <path d="{thread_echo}" fill="none" stroke="{t['thread_soft']}" stroke-width="1" stroke-opacity="0.35"/>
  <path d="{thread_main}" fill="none" stroke="url(#thread-{theme_name})" stroke-width="1.6" stroke-linecap="round"/>

{dividers}
{"".join(nodes_svg)}
</svg>
"""


def render_project_card(theme_name: str, title: str, badge: str, desc: str) -> str:
    t = THEMES[theme_name]
    w, h = 362, 88
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)} — {escape(badge)}">
  <defs>
    <linearGradient id="cbg-{theme_name}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['bg_start']}"/>
      <stop offset="100%" stop-color="{t['bg_end']}"/>
    </linearGradient>
  </defs>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="url(#cbg-{theme_name})" stroke="{t['border']}" stroke-width="1"/>
  <rect x="16" y="22" width="3" height="44" rx="1.5" fill="{t['thread']}" fill-opacity="0.85"/>
  <text x="30" y="37" font-family="{FONT_SANS}" font-size="14.5" font-weight="650" fill="{t['value']}">{escape(title)}</text>
  <rect x="272" y="21" width="74" height="21" rx="10.5" fill="{t['pill_bg']}"/>
  <text x="309" y="35" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="{t['pill_text']}">{escape(badge)}</text>
  <text x="30" y="61" font-family="{FONT_SANS}" font-size="11.5" fill="{t['sub']}">{escape(desc)}</text>
</svg>
"""


def render_blog_strip(theme_name: str, title: str, desc: str) -> str:
    t = THEMES[theme_name]
    w, h = 440, 46
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">
  <defs>
    <linearGradient id="bbg-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['bg_start']}"/>
      <stop offset="100%" stop-color="{t['bg_end']}"/>
    </linearGradient>
  </defs>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="url(#bbg-{theme_name})" stroke="{t['border']}" stroke-width="1"/>
  <circle cx="20" cy="23" r="3" fill="{t['thread']}"/>
  <text x="34" y="21" font-family="{FONT_SANS}" font-size="12.5" font-weight="600" fill="{t['value']}">{escape(title)}</text>
  <text x="34" y="36" font-family="{FONT_SANS}" font-size="10.5" fill="{t['sub']}">{escape(desc)}</text>
  <text x="418" y="27" text-anchor="end" font-family="{FONT_MONO}" font-size="12" fill="{t['eyebrow']}">↗</text>
</svg>
"""


def render_connect(theme_name: str) -> str:
    """Transparent minimal footer strip for Contact & status."""
    t = THEMES[theme_name]
    w, h = 440, 56
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Contact XnLemon">
  <text x="4" y="22" font-family="{FONT_MONO}" font-size="11.5" fill="{t['label']}">xianingawa@gmail.com  ·  QQ 1604009816</text>
  <text x="4" y="44" font-family="{FONT_SANS}" font-size="12" fill="{t['sub']}">Still Working &amp;&amp; Finding Better Job.</text>
</svg>
"""


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    assets_dir = os.path.join(root, "assets")
    os.makedirs(assets_dir, exist_ok=True)

    with open(os.path.join(assets_dir, "avatar.png"), "rb") as f:
        avatar_b64 = base64.b64encode(f.read()).decode("ascii")

    for theme in ("light", "dark"):
        files = {
            f"hero-{theme}.svg": render_hero(theme, avatar_b64),
            f"metrics-{theme}.svg": render_metrics(theme),
            f"connect-{theme}.svg": render_connect(theme),
        }
        for slug, title, badge, desc in PROJECTS:
            files[f"card-{slug}-{theme}.svg"] = render_project_card(theme, title, badge, desc)
        for slug, title, desc in BLOGS:
            files[f"blog-{slug}-{theme}.svg"] = render_blog_strip(theme, title, desc)

        for fname, content in files.items():
            path = os.path.join(assets_dir, fname)
            with open(path, "w", encoding="utf-8") as out:
                out.write(content)
    print(f"Generated all Light & Dark SVG cards in {assets_dir}")


if __name__ == "__main__":
    main()
