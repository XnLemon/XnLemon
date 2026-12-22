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
    ("memory", "tRPC-Agent-Go · Memory", "Agent 记忆机制源码解析", "01"),
    ("session", "tRPC-Agent-Go · Session / Context", "会话与上下文管理", "02"),
    ("something", "Something · xnlemon.top", "随笔与近况", "03"),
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


def moon_icon(cx: float, cy: float, r: float, phase: int, color: str, cutout: str) -> str:
    """Draw delicate vector moon phases (1..4) in Cosmic Princess Kaguya style."""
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
    """Transparent-background Hero: Avatar / Name / Signature & Contact."""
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

  <!-- Block 1: Avatar with slowly rotating celestial ring -->
  <g class="spin-orbit">
    <circle cx="48" cy="84" r="45.5" fill="none" stroke="{t['moon']}" stroke-width="0.9" stroke-opacity="0.48" stroke-dasharray="4 6"/>
    <circle cx="93.5" cy="84" r="2.2" fill="{t['moon']}" fill-opacity="0.85"/>
    <circle cx="15" cy="52" r="1.4" fill="{t['bamboo']}" fill-opacity="0.75"/>
  </g>
  <circle cx="48" cy="84" r="41" fill="none" stroke="{t['thread']}" stroke-width="1.35" stroke-opacity="0.78"/>
  <image href="data:image/png;base64,{avatar_b64}" x="10.5" y="46.5" width="75" height="75" clip-path="url(#avatar-clip)" preserveAspectRatio="xMidYMid slice"/>

  <!-- Block 2: Name -->
  <text x="110" y="82" font-family="{FONT_SANS}" font-size="31" font-weight="700" fill="{t['value']}" letter-spacing="-0.6">XnLemon</text>
  <text x="111" y="106" font-family="{FONT_MONO}" font-size="12" fill="{t['sub']}">a.k.a. Nene7ko · Backend Engineer</text>

  <!-- Red Thread + Twinkling Moon Star Divider -->
  <path d="M 10 150 C 115 142, 235 158, 380 148" fill="none" stroke="url(#hero-line-{theme_name})" stroke-width="1.5" stroke-linecap="round"/>
  <path class="star-a" d="M 386 143 L 387.8 146.8 L 391.6 148.5 L 387.8 150.2 L 386 154 L 384.2 150.2 L 380.4 148.5 L 384.2 146.8 Z" fill="{t['moon']}"/>
  <circle class="star-b" cx="400" cy="142" r="1.3" fill="{t['bamboo']}"/>

  <!-- Block 3: Signature & Contact -->
  <text x="10" y="184" font-family="{FONT_SANS}" font-size="14" font-weight="500" fill="{t['label']}">Go / Java · Microservices · AI Agent Infra</text>
  <text x="10" y="212" font-family="{FONT_SANS}" font-size="13" fill="{t['sub']}">OpenSource For Fun. NOT For Benefit.</text>
  <text x="10" y="236" font-family="{FONT_SANS}" font-size="13" fill="{t['sub']}">Smile 4Ever. My Lover Sum7er.</text>

  <text x="10" y="270" font-family="{FONT_MONO}" font-size="11" fill="{t['eyebrow']}">Go · Java · Spring · Kafka · Redis · MySQL · Docker</text>
  <circle cx="14" cy="297.5" r="2.6" fill="{t['thread']}"/>
  <text x="24" y="301" font-family="{FONT_MONO}" font-size="11.5" fill="{t['label']}">xianingawa@gmail.com  ·  QQ 1604009816</text>
</svg>
"""


def render_metrics(theme_name: str) -> str:
    """Borderless, transparent-background Tsukuyomi Lunar-Orbit Activity Visual with living shimmer."""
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
    for i, (val, label, sub) in enumerate(METRICS):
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

    bamboo_left = f"""  <g opacity="0.58">
    <line x1="22" y1="36" x2="22" y2="160" stroke="{t['bamboo']}" stroke-width="1.6" stroke-linecap="round"/>
    <line x1="17" y1="74" x2="27" y2="74" stroke="{t['bamboo']}" stroke-width="1.5" stroke-linecap="round"/>
    <line x1="17" y1="120" x2="27" y2="120" stroke="{t['bamboo']}" stroke-width="1.5" stroke-linecap="round"/>
    <path d="M 22 72 Q 36 62 46 66 Q 35 76 22 74 Z" fill="{t['bamboo']}" fill-opacity="0.55"/>
    <path d="M 22 118 Q 10 110 6 114 Q 13 122 22 120 Z" fill="{t['bamboo']}" fill-opacity="0.45"/>
  </g>"""

    bamboo_right = f"""  <g opacity="0.58">
    <line x1="718" y1="36" x2="718" y2="160" stroke="{t['bamboo']}" stroke-width="1.6" stroke-linecap="round"/>
    <line x1="713" y1="70" x2="723" y2="70" stroke="{t['bamboo']}" stroke-width="1.5" stroke-linecap="round"/>
    <line x1="713" y1="116" x2="723" y2="116" stroke="{t['bamboo']}" stroke-width="1.5" stroke-linecap="round"/>
    <path d="M 718 68 Q 704 58 694 62 Q 705 72 718 70 Z" fill="{t['bamboo']}" fill-opacity="0.55"/>
    <path d="M 718 114 Q 729 106 734 110 Q 727 118 718 116 Z" fill="{t['bamboo']}" fill-opacity="0.45"/>
  </g>"""

    center_moon = f"""  <g class="float-y">
    <circle class="moon-halo" cx="370" cy="36" r="20" fill="{t['moon_glow']}"/>
    <circle cx="370" cy="36" r="10.8" fill="{t['moon']}" fill-opacity="0.94"/>
    <circle cx="364.3" cy="33.4" r="9.4" fill="{t['node_ring']}"/>
    <path class="star-a" d="M 393 22 L 394.6 25.4 L 398 27 L 394.6 28.6 L 393 32 L 391.4 28.6 L 388 27 L 391.4 25.4 Z" fill="{t['moon']}"/>
    <circle class="star-b" cx="342" cy="29" r="1.5" fill="{t['bamboo']}"/>
    <circle class="star-c" cx="401" cy="42" r="1.3" fill="{t['thread']}"/>
  </g>"""

    # Subtle ambient fireflies / stardust motes
    fireflies = f"""  <g>
    <circle class="star-b" cx="64" cy="54" r="1.4" fill="{t['moon']}"/>
    <circle class="star-c" cx="195" cy="58" r="1.2" fill="{t['bamboo']}"/>
    <circle class="star-a" cx="548" cy="56" r="1.3" fill="{t['moon']}"/>
    <circle class="star-b" cx="676" cy="50" r="1.4" fill="{t['thread']}"/>
  </g>"""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Tsukuyomi 2026 Orbit — 711 commits, 432 pull requests, 90 PR reviews, 40 upstream merged PRs">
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
  </defs>

  <!-- Subtle Cyber-Wa HUD Corner Brackets -->
  <path d="M 10 26 L 10 12 L 24 12" fill="none" stroke="{t['border']}" stroke-width="1.2"/>
  <path d="M 730 26 L 730 12 L 716 12" fill="none" stroke="{t['border']}" stroke-width="1.2"/>
  <path d="M 10 172 L 10 186 L 24 186" fill="none" stroke="{t['border']}" stroke-width="1.2"/>
  <path d="M 730 172 L 730 186 L 716 186" fill="none" stroke="{t['border']}" stroke-width="1.2"/>

  <!-- Eyebrow -->
  <text x="36" y="25" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" letter-spacing="1.8" fill="{t['eyebrow']}">TSUKUYOMI · 2026</text>
  <text x="704" y="25" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" letter-spacing="1.2" fill="{t['eyebrow']}">☾ ORBITAL LOG</text>

{center_moon}
{bamboo_left}
{bamboo_right}
{fireflies}

  <!-- Celestial Orbital Arcs -->
  <path d="{orbit_arc}" fill="none" stroke="url(#orbit-grad-{theme_name})" stroke-width="1.1" stroke-dasharray="4 4"/>
  <path d="{orbit_arc_2}" fill="none" stroke="{t['orbit']}" stroke-width="0.9" stroke-opacity="0.55"/>

  <!-- Signature Red Thread + Gliding Light Pulse -->
  <path id="red-thread-path" d="{thread_main}" fill="none" stroke="url(#thread-{theme_name})" stroke-width="1.75" stroke-linecap="round"/>
  <circle r="2.6" fill="{t['moon']}" fill-opacity="0.9">
    <animateMotion dur="9s" repeatCount="indefinite" path="{thread_main}"/>
    <animate attributeName="opacity" values="0;0.95;0.95;0" keyTimes="0;0.12;0.88;1" dur="9s" repeatCount="indefinite"/>
  </circle>

{"".join(nodes_svg)}
</svg>
"""


def render_project_track(theme_name: str, title: str, badge: str, desc: str, phase: int) -> str:
    """Tsukuyomi Cyber-Wa Bamboo-Slip Track Panel with subtle orbital watermark & phase index."""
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

  <!-- Soft translucent glass body -->
  <rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="10" fill="{t['surface']}" fill-opacity="{t['surface_opacity']}"/>

  <!-- Subtle celestial orbital ring watermark in bottom-right -->
  <g clip-path="url(#track-clip-{phase})" opacity="0.11">
    <circle cx="340" cy="80" r="34" fill="none" stroke="{t['watermark']}" stroke-width="1.1"/>
    <circle cx="340" cy="80" r="22" fill="none" stroke="{t['bamboo']}" stroke-width="0.9" stroke-dasharray="3 3"/>
  </g>

  <!-- Cyber-Wa HUD Corner Brackets -->
  <path d="M 2 18 L 2 8 Q 2 2 8 2 L 20 2" fill="none" stroke="{t['bamboo']}" stroke-width="1.35" stroke-opacity="0.78"/>
  <path d="M {w - 2} {h - 18} L {w - 2} {h - 8} Q {w - 2} {h - 2} {w - 8} {h - 2} L {w - 20} {h - 2}" fill="none" stroke="{t['thread']}" stroke-width="1.35" stroke-opacity="0.78"/>
  <line x1="16" y1="{h - 2}" x2="{w - 24}" y2="{h - 2}" stroke="{t['border']}" stroke-width="0.8" stroke-opacity="0.55"/>

  <!-- Moon Phase Node -->
  {moon}

  <!-- Title & Merged Pill -->
  <text x="40" y="37" font-family="{FONT_SANS}" font-size="14" font-weight="650" fill="{t['value']}">{escape(title)}</text>
  <rect x="276" y="21" width="72" height="20" rx="10" fill="{t['pill_bg']}"/>
  <text x="312" y="34.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.8" font-weight="600" fill="{t['pill_text']}">{escape(badge)}</text>

  <!-- Subtitle & Micro Phase Tag -->
  <text x="40" y="62" font-family="{FONT_SANS}" font-size="11.3" fill="{t['sub']}">{escape(desc)}</text>
  <text x="346" y="76" text-anchor="end" font-family="{FONT_MONO}" font-size="8.5" letter-spacing="0.8" fill="{t['eyebrow']}" fill-opacity="0.75">{phase_code}</text>
</svg>
"""


def render_blog_strip(theme_name: str, title: str, desc: str, idx: str) -> str:
    """Delicate translucent Tsukuyomi writing strip with index & HUD corner brackets."""
    t = THEMES[theme_name]
    w, h = 420, 48
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="9" fill="{t['surface']}" fill-opacity="{t['surface_opacity']}"/>
  <path d="M 1 13 L 1 6 Q 1 1 6 1 L 14 1" fill="none" stroke="{t['moon']}" stroke-width="1.2" stroke-opacity="0.72"/>
  <path d="M {w - 1} {h - 13} L {w - 1} {h - 6} Q {w - 1} {h - 1} {w - 6} {h - 1} L {w - 14} {h - 1}" fill="none" stroke="{t['thread']}" stroke-width="1.2" stroke-opacity="0.72"/>
  <text x="16" y="28" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="{t['thread']}" fill-opacity="0.88">{idx}</text>
  <line x1="34" y1="14" x2="34" y2="34" stroke="{t['border']}" stroke-width="1"/>
  <text x="45" y="22" font-family="{FONT_SANS}" font-size="12.5" font-weight="600" fill="{t['value']}">{escape(title)}</text>
  <text x="45" y="37" font-family="{FONT_SANS}" font-size="10.5" fill="{t['sub']}">{escape(desc)}</text>
  <text x="402" y="28" text-anchor="end" font-family="{FONT_MONO}" font-size="11.5" fill="{t['eyebrow']}">↗</text>
</svg>
"""


def render_writing_header(theme_name: str) -> str:
    """Transparent vertical-alignment header so the bottom-right column aligns flush with the bottom-left art."""
    t = THEMES[theme_name]
    w, h = 420, 108
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Writing">
  <text x="4" y="96" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" letter-spacing="1.8" fill="{t['eyebrow']}">☾  WRITING · XNLEMON.TOP</text>
  <line x1="205" y1="92.5" x2="416" y2="92.5" stroke="{t['border']}" stroke-width="0.9" stroke-opacity="0.7"/>
</svg>
"""


def render_connect(theme_name: str) -> str:
    """Transparent minimal closing flourish & status strip."""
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
            f"writing-header-{theme}.svg": render_writing_header(theme),
            f"connect-{theme}.svg": render_connect(theme),
        }
        for slug, title, badge, desc, phase in PROJECTS:
            files[f"card-{slug}-{theme}.svg"] = render_project_track(theme, title, badge, desc, phase)
        for slug, title, desc, idx in BLOGS:
            files[f"blog-{slug}-{theme}.svg"] = render_blog_strip(theme, title, desc, idx)

        for fname, content in files.items():
            path = os.path.join(assets_dir, fname)
            with open(path, "w", encoding="utf-8") as out:
                out.write(content)
    print(f"Generated polished Tsukuyomi SVGs in {assets_dir}")


if __name__ == "__main__":
    main()
