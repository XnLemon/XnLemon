#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate Cosmic Princess Kaguya! (Tsukuyomi) dual-theme SVG visuals for XnLemon's GitHub profile."""

import base64
import os
from xml.sax.saxutils import escape

FONT_SANS = "'SF Pro Display', -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
FONT_MONO = "'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

THEMES = {
    "light": {
        "surface": "#faf8f4",
        "surface_opacity": "0.72",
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
    },
    "dark": {
        "surface": "#121a2a",
        "surface_opacity": "0.62",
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
    },
}

METRICS = [
    ("711", "Commits", "12-month orbit"),
    ("432", "Pull Requests", "authored"),
    ("90", "PR Reviews", "code reviews"),
    ("40", "Upstream Merged", "Apache · OB · tRPC"),
]

# phase: 1=waxing crescent, 2=first quarter, 3=waxing gibbous, 4=full moon
PROJECTS = [
    ("pixiu", "Apache Dubbo-Go-Pixiu", "21 merged", "Admin v2 React UI · MCP SSE · gRPC/HTTP proxy", 1),
    ("dubbo", "Apache Dubbo-Go", "11 merged", "Scoped extension API · RPC reliability · Metadata", 2),
    ("powercontext", "OceanBase PowerContext", "5 merged", "OpenClaw memory plugin · Claude Code · Workflows", 3),
    ("trpc", "tRPC-Agent-Go", "3 merged", "A2A identity coordination · Task cancellation", 4),
]

BLOGS = [
    ("memory", "tRPC-Agent-Go · Memory", "Agent 记忆机制源码解析"),
    ("session", "tRPC-Agent-Go · Session / Context", "会话与上下文管理"),
    ("something", "Something · xnlemon.top", "随笔与近况"),
]


def moon_icon(cx: float, cy: float, r: float, phase: int, color: str, cutout: str) -> str:
    """Draw delicate vector moon phases (1..4) in Cosmic Princess Kaguya style."""
    if phase == 1:
        # Waxing crescent
        return (
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}" fill-opacity="0.92"/>'
            f'<circle cx="{cx - r * 0.48:.1f}" cy="{cy - r * 0.12:.1f}" r="{r * 0.88:.1f}" fill="{cutout}"/>'
        )
    if phase == 2:
        # Half moon
        return (
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" stroke-width="1.2" stroke-opacity="0.55"/>'
            f'<path d="M {cx} {cy - r} A {r} {r} 0 0 1 {cx} {cy + r} Z" fill="{color}" fill-opacity="0.92"/>'
        )
    if phase == 3:
        # Gibbous with inner halo
        return (
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}" fill-opacity="0.22" stroke="{color}" stroke-width="1.1"/>'
            f'<circle cx="{cx + r * 0.14:.1f}" cy="{cy}" r="{r * 0.72:.1f}" fill="{color}" fill-opacity="0.9"/>'
        )
    # Full moon with orbital ring
    return (
        f'<circle cx="{cx}" cy="{cy}" r="{r + 2.4:.1f}" fill="none" stroke="{color}" stroke-width="0.9" stroke-opacity="0.45"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}" fill-opacity="0.95"/>'
    )


def render_hero(theme_name: str, avatar_b64: str) -> str:
    """Transparent-background Hero: Avatar / Name / Signature with subtle moon & red-thread accents."""
    t = THEMES[theme_name]
    w, h = 425, 310
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="XnLemon (Nene7ko) — Backend Engineer">
  <defs>
    <clipPath id="avatar-clip">
      <circle cx="48" cy="84" r="38"/>
    </clipPath>
    <linearGradient id="hero-line-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['thread']}" stop-opacity="0.95"/>
      <stop offset="65%" stop-color="{t['moon']}" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="{t['bamboo']}" stop-opacity="0.05"/>
    </linearGradient>
  </defs>

  <!-- Block 1: Avatar with orbital halo -->
  <circle cx="48" cy="84" r="42" fill="none" stroke="{t['thread']}" stroke-width="1.3" stroke-opacity="0.72"/>
  <path d="M 18 52 A 46 46 0 0 1 82 54" fill="none" stroke="{t['moon']}" stroke-width="1" stroke-opacity="0.55" stroke-dasharray="3 4"/>
  <image href="data:image/png;base64,{avatar_b64}" x="10" y="46" width="76" height="76" clip-path="url(#avatar-clip)" preserveAspectRatio="xMidYMid slice"/>

  <!-- Block 2: Name -->
  <text x="108" y="82" font-family="{FONT_SANS}" font-size="31" font-weight="700" fill="{t['value']}" letter-spacing="-0.6">XnLemon</text>
  <text x="109" y="106" font-family="{FONT_MONO}" font-size="12" fill="{t['sub']}">a.k.a. Nene7ko · Backend Engineer</text>

  <!-- Red Thread + Moon Star Divider -->
  <path d="M 10 152 C 115 144, 235 160, 382 150" fill="none" stroke="url(#hero-line-{theme_name})" stroke-width="1.5" stroke-linecap="round"/>
  <path d="M 386 146 L 387.8 149.4 L 391.2 151 L 387.8 152.6 L 386 156 L 384.2 152.6 L 380.8 151 L 384.2 149.4 Z" fill="{t['moon']}" fill-opacity="0.85"/>

  <!-- Block 3: Signature -->
  <text x="10" y="188" font-family="{FONT_SANS}" font-size="14" font-weight="500" fill="{t['label']}">Go / Java · Microservices · AI Agent Infra</text>
  <text x="10" y="218" font-family="{FONT_SANS}" font-size="13" fill="{t['sub']}">OpenSource For Fun. NOT For Benefit.</text>
  <text x="10" y="242" font-family="{FONT_SANS}" font-size="13" fill="{t['sub']}">Smile 4Ever. My Lover Sum7er.</text>

  <text x="10" y="278" font-family="{FONT_MONO}" font-size="11" fill="{t['eyebrow']}">Go · Java · Spring · Kafka · Redis · MySQL · Docker</text>
</svg>
"""


def render_metrics(theme_name: str) -> str:
    """Borderless, transparent-background Tsukuyomi Lunar-Orbit Activity Visual."""
    t = THEMES[theme_name]
    w, h = 740, 194
    xs = [108, 282, 458, 632]
    ys = [96, 86, 98, 88]

    thread_main = (
        f"M 18 102 C 58 84, 78 96, {xs[0]} {ys[0]} "
        f"C 166 96, 220 74, {xs[1]} {ys[1]} "
        f"C 344 98, 396 108, {xs[2]} {ys[2]} "
        f"C 518 88, 574 82, {xs[3]} {ys[3]} "
        f"C 674 92, 698 84, 722 76"
    )
    orbit_arc = "M 32 108 Q 370 28 708 108"
    orbit_arc_2 = "M 76 116 Q 370 50 664 116"

    nodes_svg = []
    for i, (val, label, sub) in enumerate(METRICS):
        x, y = xs[i], ys[i]
        nodes_svg.append(
            f"""  <g>
    <circle cx="{x}" cy="{y}" r="8.5" fill="{t['thread']}" fill-opacity="0.14"/>
    <circle cx="{x}" cy="{y}" r="3.6" fill="{t['thread']}" stroke="{t['node_ring']}" stroke-width="1.6"/>
    <line x1="{x}" y1="{y + 9}" x2="{x}" y2="{y + 20}" stroke="{t['orbit']}" stroke-width="1" stroke-dasharray="2 2"/>
    <text x="{x}" y="144" text-anchor="middle" font-family="{FONT_SANS}" font-size="27" font-weight="700" fill="{t['value']}" letter-spacing="-0.5">{val}</text>
    <text x="{x}" y="164" text-anchor="middle" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="{t['label']}">{label}</text>
    <text x="{x}" y="180" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" fill="{t['sub']}">{sub}</text>
  </g>"""
        )

    # Stylized glowing bamboo-node vertical stalks on far left & far right (Cosmic Princess Kaguya motif)
    bamboo_left = f"""  <g opacity="0.55">
    <line x1="22" y1="36" x2="22" y2="156" stroke="{t['bamboo']}" stroke-width="1.6" stroke-linecap="round"/>
    <line x1="17" y1="74" x2="27" y2="74" stroke="{t['bamboo']}" stroke-width="1.5" stroke-linecap="round"/>
    <line x1="17" y1="118" x2="27" y2="118" stroke="{t['bamboo']}" stroke-width="1.5" stroke-linecap="round"/>
    <path d="M 22 72 Q 36 62 46 66 Q 35 76 22 74 Z" fill="{t['bamboo']}" fill-opacity="0.55"/>
    <path d="M 22 116 Q 10 108 6 112 Q 13 120 22 118 Z" fill="{t['bamboo']}" fill-opacity="0.45"/>
  </g>"""

    bamboo_right = f"""  <g opacity="0.55">
    <line x1="718" y1="36" x2="718" y2="156" stroke="{t['bamboo']}" stroke-width="1.6" stroke-linecap="round"/>
    <line x1="713" y1="68" x2="723" y2="68" stroke="{t['bamboo']}" stroke-width="1.5" stroke-linecap="round"/>
    <line x1="713" y1="114" x2="723" y2="114" stroke="{t['bamboo']}" stroke-width="1.5" stroke-linecap="round"/>
    <path d="M 718 66 Q 704 56 694 60 Q 705 70 718 68 Z" fill="{t['bamboo']}" fill-opacity="0.55"/>
    <path d="M 718 112 Q 729 104 734 108 Q 727 116 718 114 Z" fill="{t['bamboo']}" fill-opacity="0.45"/>
  </g>"""

    # Top center crescent moon + cosmic sparkles
    center_moon = f"""  <g>
    <circle cx="370" cy="34" r="16" fill="{t['moon_glow']}" fill-opacity="0.14"/>
    <circle cx="370" cy="34" r="10.5" fill="{t['moon']}" fill-opacity="0.92"/>
    <circle cx="364.5" cy="31.5" r="9.2" fill="{t['node_ring']}"/>
    <path d="M 392 22 L 393.5 25 L 396.5 26.5 L 393.5 28 L 392 31 L 390.5 28 L 387.5 26.5 L 390.5 25 Z" fill="{t['moon']}" fill-opacity="0.85"/>
    <circle cx="344" cy="28" r="1.4" fill="{t['bamboo']}" fill-opacity="0.8"/>
    <circle cx="399" cy="40" r="1.2" fill="{t['thread']}" fill-opacity="0.8"/>
  </g>"""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Tsukuyomi 2026 Orbit — 711 commits, 432 pull requests, 90 PR reviews, 40 upstream merged PRs">
  <defs>
    <linearGradient id="thread-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['thread']}" stop-opacity="0.1"/>
      <stop offset="14%" stop-color="{t['thread']}" stop-opacity="0.95"/>
      <stop offset="86%" stop-color="{t['thread']}" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{t['thread']}" stop-opacity="0.1"/>
    </linearGradient>
    <linearGradient id="orbit-grad-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['bamboo']}" stop-opacity="0.08"/>
      <stop offset="50%" stop-color="{t['moon']}" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="{t['bamboo']}" stop-opacity="0.08"/>
    </linearGradient>
  </defs>

  <!-- Subtle Cyber-Wa HUD Corner Brackets (no closed box) -->
  <path d="M 10 26 L 10 12 L 24 12" fill="none" stroke="{t['border']}" stroke-width="1.2"/>
  <path d="M 730 26 L 730 12 L 716 12" fill="none" stroke="{t['border']}" stroke-width="1.2"/>
  <path d="M 10 168 L 10 182 L 24 182" fill="none" stroke="{t['border']}" stroke-width="1.2"/>
  <path d="M 730 168 L 730 182 L 716 182" fill="none" stroke="{t['border']}" stroke-width="1.2"/>

  <!-- Eyebrow -->
  <text x="36" y="25" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" letter-spacing="1.8" fill="{t['eyebrow']}">TSUKUYOMI · 2026</text>
  <text x="704" y="25" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" letter-spacing="1.2" fill="{t['eyebrow']}">☾ ORBITAL LOG</text>

{center_moon}
{bamboo_left}
{bamboo_right}

  <!-- Celestial Orbital Arcs -->
  <path d="{orbit_arc}" fill="none" stroke="url(#orbit-grad-{theme_name})" stroke-width="1.1" stroke-dasharray="4 4"/>
  <path d="{orbit_arc_2}" fill="none" stroke="{t['orbit']}" stroke-width="0.9" stroke-opacity="0.55"/>

  <!-- Signature Red Thread -->
  <path d="{thread_main}" fill="none" stroke="url(#thread-{theme_name})" stroke-width="1.75" stroke-linecap="round"/>

{"".join(nodes_svg)}
</svg>
"""


def render_project_track(theme_name: str, title: str, badge: str, desc: str, phase: int) -> str:
    """Tsukuyomi Cyber-Wa Bamboo-Slip Track Panel (HUD brackets + moon phase + translucent surface)."""
    t = THEMES[theme_name]
    w, h = 362, 86
    moon = moon_icon(24, 32, 6.2, phase, t["moon"], t["surface"])
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)} — {escape(badge)}">
  <!-- Soft translucent glass body (no heavy full border) -->
  <rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="10" fill="{t['surface']}" fill-opacity="{t['surface_opacity']}"/>
  <!-- Cyber-Wa HUD Corner Brackets -->
  <path d="M 2 18 L 2 8 Q 2 2 8 2 L 20 2" fill="none" stroke="{t['bamboo']}" stroke-width="1.3" stroke-opacity="0.75"/>
  <path d="M {w - 2} {h - 18} L {w - 2} {h - 8} Q {w - 2} {h - 2} {w - 8} {h - 2} L {w - 20} {h - 2}" fill="none" stroke="{t['thread']}" stroke-width="1.3" stroke-opacity="0.75"/>
  <!-- Subtle bottom hairline -->
  <line x1="16" y1="{h - 2}" x2="{w - 24}" y2="{h - 2}" stroke="{t['border']}" stroke-width="0.8" stroke-opacity="0.6"/>

  <!-- Moon Phase Node -->
  {moon}

  <!-- Title & Merged Pill -->
  <text x="40" y="37" font-family="{FONT_SANS}" font-size="14" font-weight="650" fill="{t['value']}">{escape(title)}</text>
  <rect x="276" y="21" width="72" height="20" rx="10" fill="{t['pill_bg']}"/>
  <text x="312" y="34.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.8" font-weight="600" fill="{t['pill_text']}">{escape(badge)}</text>

  <!-- Subtitle -->
  <text x="40" y="61" font-family="{FONT_SANS}" font-size="11.3" fill="{t['sub']}">{escape(desc)}</text>
</svg>
"""


def render_blog_strip(theme_name: str, title: str, desc: str) -> str:
    """Delicate translucent Tsukuyomi writing strip with HUD accent."""
    t = THEMES[theme_name]
    w, h = 420, 46
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="9" fill="{t['surface']}" fill-opacity="{t['surface_opacity']}"/>
  <path d="M 1 13 L 1 6 Q 1 1 6 1 L 14 1" fill="none" stroke="{t['moon']}" stroke-width="1.2" stroke-opacity="0.7"/>
  <path d="M {w - 1} {h - 13} L {w - 1} {h - 6} Q {w - 1} {h - 1} {w - 6} {h - 1} L {w - 14} {h - 1}" fill="none" stroke="{t['thread']}" stroke-width="1.2" stroke-opacity="0.7"/>
  <path d="M 18 18 L 19.6 21.4 L 23 23 L 19.6 24.6 L 18 28 L 16.4 24.6 L 13 23 L 16.4 21.4 Z" fill="{t['thread']}" fill-opacity="0.9"/>
  <text x="32" y="21" font-family="{FONT_SANS}" font-size="12.5" font-weight="600" fill="{t['value']}">{escape(title)}</text>
  <text x="32" y="36" font-family="{FONT_SANS}" font-size="10.5" fill="{t['sub']}">{escape(desc)}</text>
  <text x="400" y="27" text-anchor="end" font-family="{FONT_MONO}" font-size="11.5" fill="{t['eyebrow']}">↗</text>
</svg>
"""


def render_connect(theme_name: str) -> str:
    """Transparent minimal footer strip for Contact & status."""
    t = THEMES[theme_name]
    w, h = 420, 56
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
        for slug, title, badge, desc, phase in PROJECTS:
            files[f"card-{slug}-{theme}.svg"] = render_project_track(theme, title, badge, desc, phase)
        for slug, title, desc in BLOGS:
            files[f"blog-{slug}-{theme}.svg"] = render_blog_strip(theme, title, desc)

        for fname, content in files.items():
            path = os.path.join(assets_dir, fname)
            with open(path, "w", encoding="utf-8") as out:
                out.write(content)
    print(f"Generated Cosmic Princess Kaguya (Tsukuyomi) SVGs in {assets_dir}")


if __name__ == "__main__":
    main()
