#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate Cosmic Princess Kaguya! (Tsukuyomi) dual-theme SVG visuals & sync latest 3 xnlemon.top blog posts."""

import argparse
import base64
import json
import os
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path
import urllib.request
from xml.sax.saxutils import escape

FONT_SANS = "'SF Pro Display', -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
FONT_MONO = "'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"
BLOG_CONTENT_URL = "https://xnlemon.top/data/content.js"
BLOG_BASE_URL = "https://xnlemon.top/#post/"

THEMES = {
    "light": {
        "surface": "#faf8f4",
        "surface_opacity": "0.74",
        "border": "#dfd9ce",
        "eyebrow": "#7a828c",
        "value": "#1f2328",
        "label": "#3b434c",
        "sub": "#6b737d",
        "thread": "#d63649",
        "thread_soft": "#eb96a0",
        "moon": "#c98a1e",
        "moon_glow": "#f3cf7a",
        "bamboo": "#258f84",
        "orbit": "#cfc8bc",
        "pill_bg": "#f9e8ea",
        "pill_text": "#b82537",
        "node_ring": "#ffffff",
        "watermark": "#c98a1e",
    },
    "dark": {
        "surface": "#121a2a",
        "surface_opacity": "0.64",
        "border": "#263550",
        "eyebrow": "#7e8ea8",
        "value": "#f0f5fc",
        "label": "#c5d1e5",
        "sub": "#8393ad",
        "thread": "#f25a6d",
        "thread_soft": "#9e3848",
        "moon": "#f6d379",
        "moon_glow": "#f6d379",
        "bamboo": "#4fd1c5",
        "orbit": "#2a3b59",
        "pill_bg": "#2b1620",
        "pill_text": "#ff8090",
        "node_ring": "#0d1117",
        "watermark": "#f6d379",
    },
}

ROOT = Path(__file__).resolve().parents[1]
STATS = ROOT / "scripts" / "github_stats.json"


def fetch_stats():
    # Use public search for lifetime PR counts, including PRs to other owners.
    def count(filters):
        query = f"is:pr is:public author:XnLemon {filters}"
        result = json.loads(subprocess.check_output([
            "gh", "api", "-X", "GET", "search/issues", "-f", f"q={query}", "-f", "per_page=1",
        ]))
        if result["incomplete_results"]:
            raise RuntimeError(f"Incomplete GitHub search for {filters}")
        return result["total_count"]

    query = """{user(login:"XnLemon"){contributionsCollection{
        totalCommitContributions totalPullRequestReviewContributions
    }}}"""
    data = json.loads(subprocess.check_output(["gh", "api", "graphql", "-f", f"query={query}"]))
    contributions = data["data"]["user"]["contributionsCollection"]
    return {
        "year": datetime.now(timezone.utc).year,
        "commits": contributions["totalCommitContributions"],
        "pull_requests": count(""),
        "reviews": contributions["totalPullRequestReviewContributions"],
        "merged": {slug: count(f"is:merged repo:{repo}") for slug, _, repo, _, _ in PROJECTS},
    }


def metrics_label(stats):
    return (f"Tsukuyomi {stats['year']} Orbit — {stats['commits']} commits, "
            f"{stats['pull_requests']} public pull requests, {stats['reviews']} PR reviews, "
            f"{sum(stats['merged'].values())} upstream merged PRs")


# phase: 1=waxing crescent, 2=first quarter, 3=waxing gibbous, 4=full moon
PROJECTS = [
    ("pixiu", "Apache Dubbo-Go-Pixiu", "apache/dubbo-go-pixiu", "Admin v2 React UI · MCP SSE · gRPC/HTTP proxy", 1),
    ("dubbo", "Apache Dubbo-Go", "apache/dubbo-go", "Scoped extension API · RPC reliability · Metadata", 2),
    ("powercontext", "OceanBase PowerContext", "oceanbase/powercontext", "OpenClaw memory · Claude Code · Workflows", 3),
    ("trpc", "tRPC-Agent-Go", "trpc-group/trpc-agent-go", "A2A identity coordination · Task cancellation", 4),
]

DEFAULT_BLOGS = [
    {
        "id": "letter-to-xianing-2026",
        "title": "给夏柠的信，写在 2026 年末",
        "date": "2026.12.22",
        "category": "随笔",
        "excerpt": "从五月的那四个字母，到十二月的这四个字母，刚好两百天。",
    },
    {
        "id": "feat-dubbo-go-extension",
        "title": "Dubbo-go - 统一 Extension Feat",
        "date": "2026.09.22",
        "category": "Tech",
        "excerpt": "复盘 Dubbo-go Issue #3672 与 PR #3687，打通通用扩展 Config API。",
    },
    {
        "id": "powercontext-openclaw",
        "title": "OpenClaw 接入 PowerContext：让常驻 Agent 记住上下文",
        "date": "2026.09.14",
        "category": "Agent",
        "excerpt": "记录给 OpenClaw 编写 PowerContext 记忆插件与工作协同流。",
    },
]

ANIM_CSS = """  <style>
    @keyframes spinSlow { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
    @keyframes pulseSoft { 0%, 100% { opacity: 0.14; } 50% { opacity: 0.34; } }
    @keyframes twinkle { 0%, 100% { opacity: 0.25; } 50% { opacity: 0.95; } }
    @keyframes floatSoft { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-2.5px); } }
    .spin-orbit { transform-origin: 48px 84px; animation: spinSlow 42s linear infinite; }
    .moon-halo { animation: pulseSoft 5.2s ease-in-out infinite; }
    .star-a { animation: twinkle 3.6s ease-in-out infinite; }
    .star-b { animation: twinkle 4.8s ease-in-out 1.4s infinite; }
    .star-c { animation: twinkle 5.6s ease-in-out 2.6s infinite; }
    .float-y { animation: floatSoft 6s ease-in-out infinite; }
    @media (prefers-reduced-motion: reduce) {
      .spin-orbit, .moon-halo, .star-a, .star-b, .star-c, .float-y { animation: none !important; }
    }
  </style>"""


def truncate_visual(text: str, max_units: int) -> str:
    """Truncate mixed CJK/ASCII strings by visual width (CJK=2, ASCII=1)."""
    text = re.sub(r"\s+", " ", (text or "").strip())
    units = 0
    out = []
    for ch in text:
        w = 2 if ord(ch) > 127 else 1
        if units + w > max_units:
            return "".join(out).rstrip(" ·,-—：:") + "…"
        out.append(ch)
        units += w
    return "".join(out)


def fetch_latest_blogs(limit: int = 3, local_js: str | None = None) -> list[dict]:
    """Load top N essays from xnlemon.top/data/content.js (or local cache)."""
    if local_js:
        with open(local_js, "r", encoding="utf-8") as f:
            raw = f.read()
    else:
        req = urllib.request.Request(BLOG_CONTENT_URL, headers={"User-Agent": "XnLemon-Profile-Sync/1.0"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = resp.read().decode("utf-8")

    m = re.search(r"window\.BLOG_DATA\s*=\s*(\{.*\})\s*;?\s*$", raw, re.S)
    if not m:
        raise ValueError("Could not locate window.BLOG_DATA in content.js")
    data = json.loads(m.group(1))
    essays = data.get("essays", [])
    result = []
    for e in essays[:limit]:
        result.append(
            {
                "id": e.get("id", ""),
                "title": e.get("title", ""),
                "date": e.get("date", ""),
                "category": e.get("category", ""),
                "excerpt": e.get("excerpt", ""),
            }
        )
    return result


def moon_icon(cx: float, cy: float, r: float, phase: int, color: str, cutout: str) -> str:
    if phase == 1:
        return (
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}" fill-opacity="0.92"/>'
            f'<circle cx="{cx - r * 0.48:.1f}" cy="{cy - r * 0.12:.1f}" r="{r * 0.88:.1f}" fill="{cutout}"/>'
        )
    if phase == 2:
        return (
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" stroke-width="1.2" stroke-opacity="0.55"/>'
            f'<path d="M {cx} {cy - r} A {r} {r} 0 0 1 {cx} {cy + r} Z" fill="{color}" fill-opacity="0.92"/>'
        )
    if phase == 3:
        return (
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}" fill-opacity="0.22" stroke="{color}" stroke-width="1.1"/>'
            f'<circle cx="{cx + r * 0.14:.1f}" cy="{cy}" r="{r * 0.72:.1f}" fill="{color}" fill-opacity="0.9"/>'
        )
    return (
        f'<circle cx="{cx}" cy="{cy}" r="{r + 2.4:.1f}" fill="none" stroke="{color}" stroke-width="0.9" stroke-opacity="0.45"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}" fill-opacity="0.95"/>'
    )


def render_hero(theme_name: str, avatar_b64: str) -> str:
    t = THEMES[theme_name]
    w, h = 425, 332
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="XnLemon (Nene7ko) — Backend Engineer">
{ANIM_CSS}
  <defs>
    <clipPath id="avatar-clip">
      <circle cx="48" cy="84" r="37.5"/>
    </clipPath>
    <linearGradient id="hero-line-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['thread']}" stop-opacity="0.95"/>
      <stop offset="65%" stop-color="{t['moon']}" stop-opacity="0.68"/>
      <stop offset="100%" stop-color="{t['bamboo']}" stop-opacity="0.06"/>
    </linearGradient>
  </defs>

  <g class="spin-orbit">
    <circle cx="48" cy="84" r="45.5" fill="none" stroke="{t['moon']}" stroke-width="0.9" stroke-opacity="0.48" stroke-dasharray="4 6"/>
    <circle cx="93.5" cy="84" r="2.2" fill="{t['moon']}" fill-opacity="0.85"/>
    <circle cx="15" cy="52" r="1.4" fill="{t['bamboo']}" fill-opacity="0.75"/>
  </g>
  <circle cx="48" cy="84" r="41" fill="none" stroke="{t['thread']}" stroke-width="1.35" stroke-opacity="0.78"/>
  <image href="data:image/png;base64,{avatar_b64}" x="10.5" y="46.5" width="75" height="75" clip-path="url(#avatar-clip)" preserveAspectRatio="xMidYMid slice"/>

  <text x="110" y="82" font-family="{FONT_SANS}" font-size="31" font-weight="700" fill="{t['value']}" letter-spacing="-0.6">XnLemon</text>
  <text x="111" y="106" font-family="{FONT_MONO}" font-size="12" fill="{t['sub']}">a.k.a. Nene7ko · Backend Engineer</text>

  <path d="M 10 150 C 115 142, 235 158, 380 148" fill="none" stroke="url(#hero-line-{theme_name})" stroke-width="1.5" stroke-linecap="round"/>
  <path class="star-a" d="M 386 143 L 387.8 146.8 L 391.6 148.5 L 387.8 150.2 L 386 154 L 384.2 150.2 L 380.4 148.5 L 384.2 146.8 Z" fill="{t['moon']}"/>
  <circle class="star-b" cx="400" cy="142" r="1.3" fill="{t['bamboo']}"/>

  <text x="10" y="184" font-family="{FONT_SANS}" font-size="14" font-weight="500" fill="{t['label']}">Go / Java · Microservices · AI Agent Infra</text>
  <text x="10" y="212" font-family="{FONT_SANS}" font-size="13" fill="{t['sub']}">OpenSource For Fun. NOT For Benefit.</text>
  <text x="10" y="236" font-family="{FONT_SANS}" font-size="13" fill="{t['sub']}">Smile 4Ever. My Lover Sum7er.</text>

  <text x="10" y="270" font-family="{FONT_MONO}" font-size="11" fill="{t['eyebrow']}">Go · Java · Spring · Kafka · Redis · MySQL · Docker</text>
  <circle cx="14" cy="297.5" r="2.6" fill="{t['thread']}"/>
  <text x="24" y="301" font-family="{FONT_MONO}" font-size="11.5" fill="{t['label']}">xianingawa@gmail.com  ·  QQ 1604009816</text>
</svg>
"""


def render_metrics(theme_name: str, stats: dict) -> str:
    metrics = [
        (stats["commits"], "Commits", "12-month orbit"),
        (stats["pull_requests"], "Pull Requests", "public · all time"),
        (stats["reviews"], "PR Reviews", "12-month orbit"),
        (sum(stats["merged"].values()), "Upstream Merged", "Apache · OB · tRPC"),
    ]
    t = THEMES[theme_name]
    w, h = 740, 198
    xs = [108, 282, 458, 632]
    ys = [98, 88, 100, 90]

    thread_main = (
        f"M 18 104 C 58 86, 78 98, {xs[0]} {ys[0]} "
        f"C 166 98, 220 76, {xs[1]} {ys[1]} "
        f"C 344 100, 396 110, {xs[2]} {ys[2]} "
        f"C 518 90, 574 84, {xs[3]} {ys[3]} "
        f"C 674 94, 698 86, 722 78"
    )
    orbit_arc = "M 32 110 Q 370 28 708 110"
    orbit_arc_2 = "M 76 118 Q 370 50 664 118"

    nodes_svg = []
    for i, (val, label, sub) in enumerate(metrics):
        x, y = xs[i], ys[i]
        nodes_svg.append(
            f"""  <g>
    <circle cx="{x}" cy="{y}" r="9" fill="{t['thread']}" fill-opacity="0.14"/>
    <circle cx="{x}" cy="{y}" r="3.6" fill="{t['thread']}" stroke="{t['node_ring']}" stroke-width="1.6"/>
    <line x1="{x}" y1="{y + 9}" x2="{x}" y2="{y + 20}" stroke="{t['orbit']}" stroke-width="1" stroke-dasharray="2 2"/>
    <text x="{x}" y="146" text-anchor="middle" font-family="{FONT_SANS}" font-size="27" font-weight="700" fill="{t['value']}" letter-spacing="-0.5">{val}</text>
    <text x="{x}" y="166" text-anchor="middle" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="{t['label']}">{label}</text>
    <text x="{x}" y="182" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" fill="{t['sub']}">{sub}</text>
  </g>"""
        )

    def bamboo_leaf(x, y, angle_deg, length, width, opacity):
        return (
            f'<path d="M 0 0 Q {length * 0.38:.1f} {-width:.1f} {length:.1f} 0 '
            f'Q {length * 0.38:.1f} {width:.1f} 0 0 Z" '
            f'transform="translate({x:.1f} {y:.1f}) rotate({angle_deg})" '
            f'fill="{t["bamboo"]}" fill-opacity="{opacity}"/>'
        )

    def bamboo_culm(x_bot, y_bot, lean_dx, seg_heights, thickness, grad_id, opacity=0.82):
        parts = [f'<g opacity="{opacity}">']
        cur_x, cur_y = float(x_bot), float(y_bot)
        total_h = sum(seg_heights)
        nodes = []
        for idx, sh in enumerate(seg_heights):
            nxt_x = cur_x + lean_dx * (sh / total_h)
            nxt_y = cur_y - sh
            w_bot = thickness * (1.0 - idx * 0.06)
            w_top = thickness * (1.0 - (idx + 1) * 0.06)
            y0 = cur_y - (0.8 if idx > 0 else 0.0)
            y1 = nxt_y + 0.8
            parts.append(
                f'<path d="M {cur_x - w_bot / 2:.1f} {y0:.1f} '
                f'Q {(cur_x + nxt_x) / 2 - w_bot * 0.42:.1f} {(y0 + y1) / 2:.1f} {nxt_x - w_top / 2:.1f} {y1:.1f} '
                f'L {nxt_x + w_top / 2:.1f} {y1:.1f} '
                f'Q {(cur_x + nxt_x) / 2 + w_bot * 0.42:.1f} {(y0 + y1) / 2:.1f} {cur_x + w_bot / 2:.1f} {y0:.1f} Z" '
                f'fill="url(#{grad_id})"/>'
            )
            if idx < len(seg_heights) - 1:
                nw = w_top * 0.72 + 1.2
                parts.append(
                    f'<path d="M {nxt_x - nw:.1f} {nxt_y + 0.9:.1f} Q {nxt_x:.1f} {nxt_y + 2.1:.1f} {nxt_x + nw:.1f} {nxt_y + 0.9:.1f}" '
                    f'fill="none" stroke="{t["bamboo"]}" stroke-width="1.25" stroke-linecap="round"/>'
                )
                parts.append(
                    f'<path d="M {nxt_x - nw * 0.9:.1f} {nxt_y - 0.8:.1f} Q {nxt_x:.1f} {nxt_y + 0.3:.1f} {nxt_x + nw * 0.9:.1f} {nxt_y - 0.8:.1f}" '
                    f'fill="none" stroke="{t["bamboo"]}" stroke-width="0.9" stroke-opacity="0.7" stroke-linecap="round"/>'
                )
                nodes.append((nxt_x, nxt_y))
            cur_x, cur_y = nxt_x, nxt_y
        parts.append("</g>")
        return "\n".join(parts), nodes

    l_main_svg, l_nodes = bamboo_culm(26, 174, -4, [38, 36, 34, 30], 5.6, f"bamboo-grad-{theme_name}", 0.85)
    l_sub_svg, _ = bamboo_culm(16, 176, -8, [34, 32, 28, 24], 3.4, f"bamboo-grad-{theme_name}", 0.42)
    l_leaves = [
        f'<path d="M {l_nodes[2][0] + 2:.1f} {l_nodes[2][1]:.1f} Q {l_nodes[2][0] + 12:.1f} {l_nodes[2][1] - 6:.1f} {l_nodes[2][0] + 20:.1f} {l_nodes[2][1] - 11:.1f}" fill="none" stroke="{t["bamboo"]}" stroke-width="0.9" stroke-opacity="0.7"/>',
        bamboo_leaf(l_nodes[2][0] + 11, l_nodes[2][1] - 6, -34, 24, 2.7, 0.78),
        bamboo_leaf(l_nodes[2][0] + 16, l_nodes[2][1] - 9, -12, 28, 2.9, 0.88),
        bamboo_leaf(l_nodes[2][0] + 18, l_nodes[2][1] - 8, 14, 22, 2.5, 0.65),
        f'<path d="M {l_nodes[1][0] + 2:.1f} {l_nodes[1][1]:.1f} Q {l_nodes[1][0] + 11:.1f} {l_nodes[1][1] - 4:.1f} {l_nodes[1][0] + 18:.1f} {l_nodes[1][1] - 7:.1f}" fill="none" stroke="{t["bamboo"]}" stroke-width="0.85" stroke-opacity="0.65"/>',
        bamboo_leaf(l_nodes[1][0] + 12, l_nodes[1][1] - 5, -22, 23, 2.6, 0.68),
        bamboo_leaf(l_nodes[1][0] + 16, l_nodes[1][1] - 6, 6, 26, 2.8, 0.78),
        bamboo_leaf(l_nodes[1][0] + 14, l_nodes[1][1] - 4, 28, 19, 2.3, 0.52),
        bamboo_leaf(l_nodes[0][0] - 2, l_nodes[0][1] - 1, -152, 20, 2.4, 0.55),
        bamboo_leaf(l_nodes[0][0] - 2, l_nodes[0][1], 164, 17, 2.1, 0.42),
    ]
    bamboo_left = f"  <g>\n{l_sub_svg}\n{l_main_svg}\n    " + "\n    ".join(l_leaves) + "\n  </g>"

    r_main_svg, r_nodes = bamboo_culm(714, 174, 4, [38, 36, 34, 30], 5.6, f"bamboo-grad-{theme_name}", 0.85)
    r_sub_svg, _ = bamboo_culm(724, 176, 8, [34, 32, 28, 24], 3.4, f"bamboo-grad-{theme_name}", 0.42)
    r_leaves = [
        f'<path d="M {r_nodes[2][0] - 2:.1f} {r_nodes[2][1]:.1f} Q {r_nodes[2][0] - 12:.1f} {r_nodes[2][1] - 6:.1f} {r_nodes[2][0] - 20:.1f} {r_nodes[2][1] - 11:.1f}" fill="none" stroke="{t["bamboo"]}" stroke-width="0.9" stroke-opacity="0.7"/>',
        bamboo_leaf(r_nodes[2][0] - 11, r_nodes[2][1] - 6, -146, 24, 2.7, 0.78),
        bamboo_leaf(r_nodes[2][0] - 16, r_nodes[2][1] - 9, -168, 28, 2.9, 0.88),
        bamboo_leaf(r_nodes[2][0] - 18, r_nodes[2][1] - 8, 166, 22, 2.5, 0.65),
        f'<path d="M {r_nodes[1][0] - 2:.1f} {r_nodes[1][1]:.1f} Q {r_nodes[1][0] - 11:.1f} {r_nodes[1][1] - 4:.1f} {r_nodes[1][0] - 18:.1f} {r_nodes[1][1] - 7:.1f}" fill="none" stroke="{t["bamboo"]}" stroke-width="0.85" stroke-opacity="0.65"/>',
        bamboo_leaf(r_nodes[1][0] - 12, r_nodes[1][1] - 5, -158, 23, 2.6, 0.68),
        bamboo_leaf(r_nodes[1][0] - 16, r_nodes[1][1] - 6, 174, 26, 2.8, 0.78),
        bamboo_leaf(r_nodes[1][0] - 14, r_nodes[1][1] - 4, 152, 19, 2.3, 0.52),
        bamboo_leaf(r_nodes[0][0] + 2, r_nodes[0][1] - 1, -28, 20, 2.4, 0.55),
        bamboo_leaf(r_nodes[0][0] + 2, r_nodes[0][1], 16, 17, 2.1, 0.42),
    ]
    bamboo_right = f"  <g>\n{r_sub_svg}\n{r_main_svg}\n    " + "\n    ".join(r_leaves) + "\n  </g>"

    center_moon = f"""  <g class="float-y">
    <circle class="moon-halo" cx="370" cy="36" r="20" fill="{t['moon_glow']}"/>
    <circle cx="370" cy="36" r="10.8" fill="{t['moon']}" fill-opacity="0.94"/>
    <circle cx="364.3" cy="33.4" r="9.4" fill="{t['node_ring']}"/>
    <path class="star-a" d="M 393 22 L 394.6 25.4 L 398 27 L 394.6 28.6 L 393 32 L 391.4 28.6 L 388 27 L 391.4 25.4 Z" fill="{t['moon']}"/>
    <circle class="star-b" cx="342" cy="29" r="1.5" fill="{t['bamboo']}"/>
    <circle class="star-c" cx="401" cy="42" r="1.3" fill="{t['thread']}"/>
  </g>"""

    fireflies = f"""  <g>
    <circle class="star-b" cx="64" cy="54" r="1.4" fill="{t['moon']}"/>
    <circle class="star-c" cx="195" cy="58" r="1.2" fill="{t['bamboo']}"/>
    <circle class="star-a" cx="548" cy="56" r="1.3" fill="{t['moon']}"/>
    <circle class="star-b" cx="676" cy="50" r="1.4" fill="{t['thread']}"/>
  </g>"""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{metrics_label(stats)}">
{ANIM_CSS}
  <defs>
    <linearGradient id="thread-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['thread']}" stop-opacity="0.1"/>
      <stop offset="14%" stop-color="{t['thread']}" stop-opacity="0.95"/>
      <stop offset="86%" stop-color="{t['thread']}" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{t['thread']}" stop-opacity="0.1"/>
    </linearGradient>
    <linearGradient id="orbit-grad-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['bamboo']}" stop-opacity="0.08"/>
      <stop offset="50%" stop-color="{t['moon']}" stop-opacity="0.48"/>
      <stop offset="100%" stop-color="{t['bamboo']}" stop-opacity="0.08"/>
    </linearGradient>
    <linearGradient id="bamboo-grad-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['bamboo']}" stop-opacity="0.42"/>
      <stop offset="45%" stop-color="{t['bamboo']}" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{t['bamboo']}" stop-opacity="0.35"/>
    </linearGradient>
  </defs>

  <path d="M 10 26 L 10 12 L 24 12" fill="none" stroke="{t['border']}" stroke-width="1.2"/>
  <path d="M 730 26 L 730 12 L 716 12" fill="none" stroke="{t['border']}" stroke-width="1.2"/>
  <path d="M 10 172 L 10 186 L 24 186" fill="none" stroke="{t['border']}" stroke-width="1.2"/>
  <path d="M 730 172 L 730 186 L 716 186" fill="none" stroke="{t['border']}" stroke-width="1.2"/>

  <text x="36" y="25" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" letter-spacing="1.8" fill="{t['eyebrow']}">TSUKUYOMI · {stats['year']}</text>
  <text x="704" y="25" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" letter-spacing="1.2" fill="{t['eyebrow']}">☾ ORBITAL LOG</text>

{center_moon}
{bamboo_left}
{bamboo_right}
{fireflies}

  <path d="{orbit_arc}" fill="none" stroke="url(#orbit-grad-{theme_name})" stroke-width="1.1" stroke-dasharray="4 4"/>
  <path d="{orbit_arc_2}" fill="none" stroke="{t['orbit']}" stroke-width="0.9" stroke-opacity="0.55"/>

  <path id="red-thread-path" d="{thread_main}" fill="none" stroke="url(#thread-{theme_name})" stroke-width="1.75" stroke-linecap="round"/>
  <circle r="2.6" fill="{t['moon']}" fill-opacity="0.9">
    <animateMotion dur="9s" repeatCount="indefinite" path="{thread_main}"/>
    <animate attributeName="opacity" values="0;0.95;0.95;0" keyTimes="0;0.12;0.88;1" dur="9s" repeatCount="indefinite"/>
  </circle>

{"".join(nodes_svg)}
</svg>
"""


def render_project_track(theme_name: str, title: str, badge: str, desc: str, phase: int) -> str:
    t = THEMES[theme_name]
    w, h = 362, 88
    moon = moon_icon(24, 32, 6.2, phase, t["moon"], t["surface"])
    phase_code = f"0{phase}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)} — {escape(badge)}">
  <defs>
    <clipPath id="track-clip-{phase}">
      <rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="10"/>
    </clipPath>
  </defs>

  <rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="10" fill="{t['surface']}" fill-opacity="{t['surface_opacity']}"/>

  <g clip-path="url(#track-clip-{phase})" opacity="0.11">
    <circle cx="340" cy="80" r="34" fill="none" stroke="{t['watermark']}" stroke-width="1.1"/>
    <circle cx="340" cy="80" r="22" fill="none" stroke="{t['bamboo']}" stroke-width="0.9" stroke-dasharray="3 3"/>
  </g>

  <path d="M 2 18 L 2 8 Q 2 2 8 2 L 20 2" fill="none" stroke="{t['bamboo']}" stroke-width="1.35" stroke-opacity="0.78"/>
  <path d="M {w - 2} {h - 18} L {w - 2} {h - 8} Q {w - 2} {h - 2} {w - 8} {h - 2} L {w - 20} {h - 2}" fill="none" stroke="{t['thread']}" stroke-width="1.35" stroke-opacity="0.78"/>
  <line x1="16" y1="{h - 2}" x2="{w - 24}" y2="{h - 2}" stroke="{t['border']}" stroke-width="0.8" stroke-opacity="0.55"/>

  {moon}

  <text x="40" y="37" font-family="{FONT_SANS}" font-size="14" font-weight="650" fill="{t['value']}">{escape(title)}</text>
  <rect x="276" y="21" width="72" height="20" rx="10" fill="{t['pill_bg']}"/>
  <text x="312" y="34.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.8" font-weight="600" fill="{t['pill_text']}">{escape(badge)}</text>

  <text x="40" y="62" font-family="{FONT_SANS}" font-size="11.3" fill="{t['sub']}">{escape(desc)}</text>
  <text x="346" y="76" text-anchor="end" font-family="{FONT_MONO}" font-size="8.5" letter-spacing="0.8" fill="{t['eyebrow']}" fill-opacity="0.75">{phase_code}</text>
</svg>
"""


def render_blog_strip(theme_name: str, post: dict, idx: str) -> str:
    t = THEMES[theme_name]
    w, h = 420, 48
    title_txt = truncate_visual(post["title"], 44)
    meta_prefix = " · ".join(p for p in [post.get("date", ""), post.get("category", "")] if p)
    sub_raw = f"{meta_prefix} · {post.get('excerpt', '')}" if meta_prefix else post.get("excerpt", "")
    sub_txt = truncate_visual(sub_raw, 56)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(post['title'])}">
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="9" fill="{t['surface']}" fill-opacity="{t['surface_opacity']}"/>
  <path d="M 1 13 L 1 6 Q 1 1 6 1 L 14 1" fill="none" stroke="{t['moon']}" stroke-width="1.2" stroke-opacity="0.72"/>
  <path d="M {w - 1} {h - 13} L {w - 1} {h - 6} Q {w - 1} {h - 1} {w - 6} {h - 1} L {w - 14} {h - 1}" fill="none" stroke="{t['thread']}" stroke-width="1.2" stroke-opacity="0.72"/>
  <text x="16" y="28" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="{t['thread']}" fill-opacity="0.88">{idx}</text>
  <line x1="34" y1="14" x2="34" y2="34" stroke="{t['border']}" stroke-width="1"/>
  <text x="45" y="22" font-family="{FONT_SANS}" font-size="12.3" font-weight="600" fill="{t['value']}">{escape(title_txt)}</text>
  <text x="45" y="37" font-family="{FONT_SANS}" font-size="10.2" fill="{t['sub']}">{escape(sub_txt)}</text>
  <text x="404" y="28" text-anchor="end" font-family="{FONT_MONO}" font-size="11.5" fill="{t['eyebrow']}">↗</text>
</svg>
"""


def render_writing_header(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 420, 108
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Writing">
  <text x="4" y="96" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" letter-spacing="1.8" fill="{t['eyebrow']}">☾  LATEST WRITING · XNLEMON.TOP</text>
  <line x1="252" y1="92.5" x2="416" y2="92.5" stroke="{t['border']}" stroke-width="0.9" stroke-opacity="0.7"/>
</svg>
"""


def render_views_wing(theme_name: str, side: str) -> str:
    """20px-tall Tsukuyomi red-thread & moon/star ornamental wings flanking the live Profile Views badge."""
    t = THEMES[theme_name]
    w, h = 96, 20
    if side == "left":
        return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="presentation">
  <defs>
    <linearGradient id="vw-l-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['thread']}" stop-opacity="0.04"/>
      <stop offset="70%" stop-color="{t['thread']}" stop-opacity="0.82"/>
      <stop offset="100%" stop-color="{t['moon']}" stop-opacity="0.9"/>
    </linearGradient>
  </defs>
  <path d="M 4 10 Q 38 6.5 72 10" fill="none" stroke="url(#vw-l-{theme_name})" stroke-width="1.25" stroke-linecap="round"/>
  <circle cx="82" cy="10" r="4.2" fill="{t['moon']}" fill-opacity="0.92"/>
  <circle cx="79.9" cy="9" r="3.6" fill="{t['node_ring']}"/>
  <path d="M 94 4 L 91 4 L 91 16 L 94 16" fill="none" stroke="{t['bamboo']}" stroke-width="1.1" stroke-opacity="0.72"/>
</svg>
"""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="presentation">
  <defs>
    <linearGradient id="vw-r-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['moon']}" stop-opacity="0.9"/>
      <stop offset="35%" stop-color="{t['bamboo']}" stop-opacity="0.78"/>
      <stop offset="100%" stop-color="{t['bamboo']}" stop-opacity="0.04"/>
    </linearGradient>
  </defs>
  <path d="M 2 4 L 5 4 L 5 16 L 2 16" fill="none" stroke="{t['thread']}" stroke-width="1.1" stroke-opacity="0.72"/>
  <path d="M 14 5.6 L 15.2 8.8 L 18.4 10 L 15.2 11.2 L 14 14.4 L 12.8 11.2 L 9.6 10 L 12.8 8.8 Z" fill="{t['moon']}" fill-opacity="0.92"/>
  <path d="M 24 10 Q 58 13.5 92 10" fill="none" stroke="url(#vw-r-{theme_name})" stroke-width="1.25" stroke-linecap="round"/>
</svg>
"""


def render_connect(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 420, 50
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Still Working and Finding Better Job">
  <defs>
    <linearGradient id="foot-line-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['thread']}" stop-opacity="0.08"/>
      <stop offset="50%" stop-color="{t['thread']}" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="{t['bamboo']}" stop-opacity="0.08"/>
    </linearGradient>
  </defs>
  <path d="M 4 14 Q 105 9 200 14 T 416 14" fill="none" stroke="url(#foot-line-{theme_name})" stroke-width="1.2"/>
  <circle cx="210" cy="14" r="2.6" fill="{t['moon']}"/>
  <text x="210" y="38" text-anchor="middle" font-family="{FONT_SANS}" font-size="12" fill="{t['sub']}">Still Working &amp;&amp; Finding Better Job.</text>
</svg>
"""


def update_readme_blogs(readme_path: str, posts: list[dict]) -> None:
    """Update the <!-- BLOG:START -->...<!-- BLOG:END --> block in README.md."""
    with open(readme_path, "r", encoding="utf-8") as f:
        text = f.read()

    blocks = []
    for i, post in enumerate(posts, 1):
        url = f"{BLOG_BASE_URL}{post['id']}"
        alt = escape(post["title"], {'"': "&quot;"})
        blocks.append(
            f'<a href="{url}"><picture>'
            f'<source media="(prefers-color-scheme: dark)" srcset="assets/blog-{i}-dark.svg">'
            f'<img width="420" src="assets/blog-{i}-light.svg" alt="{alt}">'
            f"</picture></a>"
        )
    replacement = "<!-- BLOG:START -->\n" + "\n\n".join(blocks) + "\n<!-- BLOG:END -->"
    updated, count = re.subn(
        r"<!-- BLOG:START -->.*?<!-- BLOG:END -->",
        lambda _: replacement,
        text,
        flags=re.S,
    )
    if count == 0:
        raise ValueError("BLOG markers not found in README.md")
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(updated)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sync-blog", action="store_true", help="Fetch latest 3 posts from xnlemon.top")
    parser.add_argument("--blog-js", default=None, help="Optional local content.js path")
    parser.add_argument("--sync-stats", action="store_true", help="Refresh GitHub statistics only")
    args = parser.parse_args()

    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    assets_dir = os.path.join(root, "assets")
    os.makedirs(assets_dir, exist_ok=True)

    stats = fetch_stats() if args.sync_stats else json.loads(STATS.read_text(encoding="utf-8"))
    readme = ROOT / "README.md"
    content = readme.read_text(encoding="utf-8")
    labels = {"metrics": metrics_label(stats)}
    for theme in ("light", "dark"):
        cards = {"metrics": render_metrics(theme, stats)}
        for slug, title, _, desc, phase in PROJECTS:
            badge = f"{stats['merged'][slug]} merged"
            cards[f"card-{slug}"] = render_project_track(theme, title, badge, desc, phase)
            labels[f"card-{slug}"] = f"{title} — {badge}"
        for name, svg in cards.items():
            (ROOT / "assets" / f"{name}-{theme}.svg").write_text(svg, encoding="utf-8")

    for name, label in labels.items():
        pattern = rf'(<img [^>]*src="assets/{name}-light.svg" alt=")[^"]*"'
        content, matches = re.subn(pattern, lambda m: m[1] + escape(label) + '"', content)
        if matches != 1:
            raise ValueError(f"Expected one README image for {name}")
    readme.write_text(content, encoding="utf-8")
    if args.sync_stats:
        STATS.write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
        print(metrics_label(stats))
        return

    if args.sync_blog or args.blog_js:
        blogs = fetch_latest_blogs(limit=3, local_js=args.blog_js)
    else:
        blogs = DEFAULT_BLOGS

    with open(os.path.join(assets_dir, "avatar.png"), "rb") as f:
        avatar_b64 = base64.b64encode(f.read()).decode("ascii")

    for theme in ("light", "dark"):
        files = {
            f"hero-{theme}.svg": render_hero(theme, avatar_b64),
            f"writing-header-{theme}.svg": render_writing_header(theme),
            f"connect-{theme}.svg": render_connect(theme),
            f"views-wing-l-{theme}.svg": render_views_wing(theme, "left"),
            f"views-wing-r-{theme}.svg": render_views_wing(theme, "right"),
        }
        for i, post in enumerate(blogs, 1):
            files[f"blog-{i}-{theme}.svg"] = render_blog_strip(theme, post, f"0{i}")

        for fname, content in files.items():
            path = os.path.join(assets_dir, fname)
            with open(path, "w", encoding="utf-8") as out:
                out.write(content)

    readme_path = os.path.join(root, "README.md")
    if os.path.exists(readme_path):
        update_readme_blogs(readme_path, blogs)

    print("Synced top 3 blog posts:")
    for i, b in enumerate(blogs, 1):
        print(f"  0{i}. [{b['date']}] {b['title']} -> {BLOG_BASE_URL}{b['id']}")


if __name__ == "__main__":
    main()
