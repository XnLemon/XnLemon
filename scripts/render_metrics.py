#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate Light & Dark dual-theme GitHub activity SVGs for XnLemon's profile README."""

import os

METRICS = [
    ("711", "Commits", "past 12 months"),
    ("432", "Pull Requests", "authored"),
    ("90", "PR Reviews", "code reviews"),
    ("40", "Upstream Merged", "Apache · OB · tRPC"),
]

THEMES = {
    "light": {
        "bg_start": "#fdfcfa",
        "bg_end": "#f5f2ec",
        "border": "#e6e1d8",
        "eyebrow": "#7a828c",
        "value": "#1f2328",
        "label": "#424a53",
        "sub": "#7a828c",
        "thread": "#d63649",
        "thread_soft": "#e98a95",
        "node_ring": "#fdfcfa",
        "divider": "#ebe6dd",
        "footer": "#8c959f",
    },
    "dark": {
        "bg_start": "#101622",
        "bg_end": "#151e30",
        "border": "#243046",
        "eyebrow": "#7d8aa0",
        "value": "#eef3f9",
        "label": "#b4c0d4",
        "sub": "#74839b",
        "thread": "#f05668",
        "thread_soft": "#9e3848",
        "node_ring": "#101622",
        "divider": "#1f2a3d",
        "footer": "#6e7d95",
    },
}


def render_svg(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 740, 152
    xs = [105, 282, 458, 635]
    # Smooth silk-thread curve passing right near y=54 across the 4 nodes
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
            f"""
  <g>
    <circle cx="{x}" cy="54" r="6.5" fill="{t['thread']}" fill-opacity="0.16"/>
    <circle cx="{x}" cy="54" r="3.4" fill="{t['thread']}" stroke="{t['node_ring']}" stroke-width="1.6"/>
    <text x="{x}" y="94" text-anchor="middle" font-family="'SF Pro Display', -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="25" font-weight="700" fill="{t['value']}" letter-spacing="-0.4">{val}</text>
    <text x="{x}" y="114" text-anchor="middle" font-family="'SF Pro Text', -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="11.5" font-weight="600" fill="{t['label']}">{label}</text>
    <text x="{x}" y="130" text-anchor="middle" font-family="'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace" font-size="9.5" fill="{t['sub']}">{sub}</text>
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

  <text x="26" y="29" font-family="'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace" font-size="10" font-weight="600" letter-spacing="1.6" fill="{t['eyebrow']}">2026 · ACTIVITY SNAPSHOT</text>
  <circle cx="654" cy="25.5" r="3" fill="{t['thread']}"/>
  <text x="663" y="29" font-family="'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace" font-size="10.5" fill="{t['eyebrow']}">@XnLemon</text>

  <path d="{thread_echo}" fill="none" stroke="{t['thread_soft']}" stroke-width="1" stroke-opacity="0.35"/>
  <path d="{thread_main}" fill="none" stroke="url(#thread-{theme_name})" stroke-width="1.6" stroke-linecap="round"/>

{dividers}
{"".join(nodes_svg)}
</svg>
"""


def main():
    out_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
    os.makedirs(out_dir, exist_ok=True)
    for name in ("light", "dark"):
        path = os.path.join(out_dir, f"metrics-{name}.svg")
        with open(path, "w", encoding="utf-8") as f:
            f.write(render_svg(name))
        print(f"Wrote {path}")


if __name__ == "__main__":
    main()
