#!/usr/bin/env python3
"""Generate the Retro CRT Terminal TUI profile SVG suite for @Imzl-zl.

Adapted from GitSkins themes/crt-terminal/generator.py (MIT).
Emits paired Light/Dark SVGs into ../assets with real GitHub data.
The left pane renders the real GitHub avatar quantized to 24x24 pixels.
"""

from __future__ import annotations

from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
AVATAR_PATH = ROOT / "scripts" / "avatar.jpg"

USER = "Imzl-zl"

FONT_MONO = (
    '"JetBrains Mono", "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace'
)

THEMES = {
    "light": {
        "bg": "#F7F5EE",
        "chrome": "#EAE5D8",
        "pane": "#FCFBF7",
        "border": "#C5BFAF",
        "border_soft": "#DDD8CA",
        "text": "#182026",
        "sub": "#44515C",
        "muted": "#6E7B85",
        "green": "#0E7C5B",
        "cyan": "#0274A6",
        "blue": "#1D5FD6",
        "amber": "#B45309",
        "magenta": "#A21CAF",
        "red": "#DC2626",
        "status_bg": "#E3DED0",
        "pill_bg": "#0E7C5B",
        "pill_fg": "#FFFFFF",
        "scan_opacity": "0.02",
        "scan_color": "#000000",
        "ansi": ["#182026", "#DC2626", "#0E7C5B", "#B45309", "#1D5FD6", "#A21CAF", "#0274A6", "#6E7B85"],
        # avatar palette
        "av_bg": "#182026",
        "av_fg": "#F7F5EE",
    },
    "dark": {
        "bg": "#0A0F12",
        "chrome": "#11181E",
        "pane": "#0E151A",
        "border": "#22313D",
        "border_soft": "#19242D",
        "text": "#E6F1F5",
        "sub": "#A8BDC9",
        "muted": "#647B8A",
        "green": "#34D399",
        "cyan": "#38BDF8",
        "blue": "#60A5FA",
        "amber": "#FBBF24",
        "magenta": "#F472B6",
        "red": "#F87171",
        "status_bg": "#111A21",
        "pill_bg": "#34D399",
        "pill_fg": "#071412",
        "scan_opacity": "0.05",
        "scan_color": "#FFFFFF",
        "ansi": ["#1F2D38", "#F87171", "#34D399", "#FBBF24", "#60A5FA", "#F472B6", "#38BDF8", "#E6F1F5"],
        # avatar palette (inverted to sit on dark pane)
        "av_bg": "#E6F1F5",
        "av_fg": "#0A0F12",
    },
}


def load_avatar_grid(size: int = 16, threshold: int = 220) -> list[list[bool]]:
    """Quantize the real GitHub avatar into a boolean pixel grid.

    The avatar is a thin-stroke monochrome smiley: downsample to a small
    grid so stroke pixels survive, then threshold luminance — True marks
    a dark (ink) pixel. Threshold 220 preserves the eye/mouth strokes.
    """
    from PIL import Image

    img = Image.open(AVATAR_PATH).convert("L").resize((size, size), Image.BOX)
    px = img.load()
    return [[px[c, r] < threshold for c in range(size)] for r in range(size)]


def avatar_svg(ox: float, oy: float, cell: float, t: dict[str, str]) -> str:
    """Render the pixel portrait: theme-tinted backing plate + ink paths."""
    grid = load_avatar_grid()
    n = len(grid)
    paths: list[str] = []
    for r, row in enumerate(grid):
        c = 0
        while c < n:
            if row[c]:
                s = c
                while c < n and row[c]:
                    c += 1
                x = ox + s * cell
                y = oy + r * cell
                w = (c - s) * cell
                paths.append(f"M{x:.1f} {y:.1f}h{w:.1f}v{cell:.1f}h-{w:.1f}z")
            else:
                c += 1
    side = n * cell
    return (
        f'<g shape-rendering="crispEdges">'
        f'<rect x="{ox - 1}" y="{oy - 1}" width="{side + 2}" height="{side + 2}" '
        f'fill="{t["av_bg"]}" stroke="{t["border"]}" stroke-width="1"/>'
        f'<path fill="{t["av_fg"]}" d="{"".join(paths)}"/>'
        f"</g>"
    )


def build_hero(mode: str) -> str:
    t = THEMES[mode]
    uid = f"scan-hero-{mode}"
    rows = [
        ("role", "Tooling Maker · Plugin Author"),
        ("focus", "DeepSeek Harness plugins &amp; agents"),
        ("stack", "JavaScript · TypeScript · Dart · Python · C#"),
        ("flagship", "dsh-toolbox-ui ★49 · dsh-mobile ★8"),
        ("repos", "108 public · tooling, automation &amp; weird toys"),
        ("locale", "Asia/Shanghai · UTC+8"),
    ]
    neo_lines = []
    for i, (k, v) in enumerate(rows):
        y = 104 + i * 22
        neo_lines.append(
            f'  <text x="316" y="{y}" font-family=\'{FONT_MONO}\' font-size="11.5" font-weight="700" fill="{t["cyan"]}">{k:<9}</text>'
            f'<text x="394" y="{y}" font-family=\'{FONT_MONO}\' font-size="11.5" fill="{t["muted"]}">:</text>'
            f'<text x="408" y="{y}" font-family=\'{FONT_MONO}\' font-size="11.5" fill="{t["text"]}">{v}</text>'
        )
    neo_block = "\n".join(neo_lines)

    ansi_swatches = "".join(
        f'<rect x="{316 + i * 24}" y="242" width="20" height="11" fill="{c}" shape-rendering="crispEdges"/>'
        for i, c in enumerate(t["ansi"])
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="846" height="306" viewBox="0 0 846 306" role="img" aria-label="Imzl-zl — Retro CRT Terminal TUI Profile">
  <title>imzl-zl@github: ~/profile</title>
  <defs>
    <pattern id="{uid}" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="{t["scan_color"]}" fill-opacity="{t["scan_opacity"]}"/>
    </pattern>
  </defs>
  <style>
    @keyframes ttyBlink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0.12; }}
    }}
    .tty-cursor {{ animation: ttyBlink 1.3s steps(1, end) infinite; }}
    @media (prefers-reduced-motion: reduce) {{
      .tty-cursor {{ animation: none !important; }}
    }}
  </style>

  <!-- Terminal Window Frame -->
  <rect x="0.5" y="0.5" width="845" height="305" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>
  <rect x="1" y="29" width="844" height="252" fill="url(#{uid})"/>

  <!-- Top TTY Title Bar -->
  <rect x="1" y="1" width="844" height="28" fill="{t["chrome"]}"/>
  <line x1="0.5" y1="29.5" x2="845.5" y2="29.5" stroke="{t["border"]}" stroke-width="1"/>
  <rect x="14" y="11" width="8" height="8" fill="{t["red"]}" shape-rendering="crispEdges"/>
  <rect x="28" y="11" width="8" height="8" fill="{t["amber"]}" shape-rendering="crispEdges"/>
  <rect x="42" y="11" width="8" height="8" fill="{t["green"]}" shape-rendering="crispEdges"/>
  <text x="423" y="19" text-anchor="middle" font-family='{FONT_MONO}' font-size="11" font-weight="600" fill="{t["sub"]}">imzl-zl@github: ~/profile — zsh</text>
  <text x="832" y="19" text-anchor="end" font-family='{FONT_MONO}' font-size="10.5" fill="{t["muted"]}">tmux 3.4</text>

  <!-- Split tmux Vertical Divider -->
  <line x1="296.5" y1="29.5" x2="296.5" y2="281.5" stroke="{t["border"]}" stroke-width="1"/>

  <!-- Left Pane: Real GitHub Avatar (24x24 pixels) + $ whoami -->
  <text x="18" y="52" font-family='{FONT_MONO}' font-size="10.5" fill="{t["muted"]}">[pane 0: identity]</text>
  {avatar_svg(58.0, 66.0, 9.0, t)}

  <text x="20" y="236" font-family='{FONT_MONO}' font-size="11.5" fill="{t["green"]}">$ <tspan fill="{t["sub"]}">whoami</tspan></text>
  <text x="20" y="256" font-family='{FONT_MONO}' font-size="12" font-weight="700" fill="{t["text"]}">Imzl-zl</text>
  <rect class="tty-cursor" x="80" y="245" width="7" height="13" fill="{t["green"]}" shape-rendering="crispEdges"/>

  <!-- Right Pane: neofetch Profile Readout -->
  <text x="316" y="52" font-family='{FONT_MONO}' font-size="10.5" fill="{t["muted"]}">[pane 1: neofetch --github]</text>
  <text x="316" y="75" font-family='{FONT_MONO}' font-size="14" font-weight="700" fill="{t["green"]}">imzl-zl<tspan fill="{t["muted"]}">@</tspan><tspan fill="{t["cyan"]}">github.com</tspan></text>
  <line x1="316" y1="84.5" x2="826" y2="84.5" stroke="{t["border"]}" stroke-width="1" stroke-dasharray="4 3"/>
{neo_block}
  {ansi_swatches}
  <text x="826" y="251" text-anchor="end" font-family='{FONT_MONO}' font-size="10" fill="{t["muted"]}">shell: pwsh · os: win11</text>

  <!-- Bottom tmux Status Bar -->
  <rect x="1" y="281" width="844" height="24" fill="{t["status_bg"]}"/>
  <line x1="0.5" y1="281.5" x2="845.5" y2="281.5" stroke="{t["border"]}" stroke-width="1"/>
  <rect x="1" y="281" width="74" height="24" fill="{t["pill_bg"]}"/>
  <text x="38" y="297" text-anchor="middle" font-family='{FONT_MONO}' font-size="10.5" font-weight="700" fill="{t["pill_fg"]}">NORMAL</text>
  <text x="88" y="297" font-family='{FONT_MONO}' font-size="10.5" fill="{t["text"]}"><tspan fill="{t["green"]}" font-weight="700">0:profile*</tspan>  <tspan fill="{t["sub"]}">1:dsh-toolbox  2:dsh-oncall  3:dsh-mobile  4:dsh-redo</tspan></text>
  <text x="832" y="297" text-anchor="end" font-family='{FONT_MONO}' font-size="10.5" fill="{t["muted"]}">UTF-8 │ MIT │ 100%</text>
</svg>
"""


def build_button(mode: str, cmd: str, arg: str, width: int, primary: bool = False) -> str:
    t = THEMES[mode]
    bg = t["pill_bg"] if primary else t["pane"]
    prompt_c = t["pill_fg"] if primary else t["green"]
    cmd_c = t["pill_fg"] if primary else t["muted"]
    arg_c = t["pill_fg"] if primary else t["text"]
    stroke = t["green"] if primary else t["border"]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="30" viewBox="0 0 {width} 30" role="img" aria-label="{cmd} {arg}">
  <rect x="0.5" y="0.5" width="{width - 1}" height="29" fill="{bg}" stroke="{stroke}" stroke-width="1"/>
  <text x="11" y="19" font-family='{FONT_MONO}' font-size="11" font-weight="700" fill="{prompt_c}">$ <tspan font-weight="500" fill="{cmd_c}">{cmd} </tspan><tspan font-weight="700" fill="{arg_c}">{arg}</tspan></text>
  <text x="{width - 10}" y="19" text-anchor="end" font-family='{FONT_MONO}' font-size="11" fill="{prompt_c}">&#8599;</text>
</svg>
"""


def build_section(mode: str, cmd: str, right_note: str) -> str:
    t = THEMES[mode]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="846" height="34" viewBox="0 0 846 34" role="img" aria-label="{cmd}">
  <line x1="0" y1="6.5" x2="846" y2="6.5" stroke="{t["border"]}" stroke-width="1"/>
  <text x="0" y="25" font-family='{FONT_MONO}' font-size="12" font-weight="700" fill="{t["cyan"]}">~/imzl-zl <tspan fill="{t["green"]}">$</tspan> <tspan fill="{t["text"]}">{cmd}</tspan></text>
  <text x="846" y="25" text-anchor="end" font-family='{FONT_MONO}' font-size="10.5" fill="{t["muted"]}">[{right_note}]</text>
</svg>
"""


def build_card(
    mode: str,
    *,
    tab: str,
    status: str,
    accent_key: str,
    title: str,
    link_label: str,
    line1: str,
    line2: str,
    spec: str,
) -> str:
    t = THEMES[mode]
    acc = t[accent_key]
    # Title sits at x=18 with the right-aligned link label ending at x=399.
    # Monospace char advance ≈ 0.6em; keep a ~10px gap between title and label.
    title_px = min(18.0, (381 - len(link_label) * 6.3 - 10) / (len(title) * 0.6))
    title_px = max(10.5, title_px)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="417" height="194" viewBox="0 0 417 194" role="img" aria-label="{tab} — {title}">
  <title>{tab} — {title}</title>
  <rect x="0.5" y="0.5" width="416" height="193" fill="{t["pane"]}" stroke="{t["border"]}" stroke-width="1"/>

  <!-- Top tmux Pane Tab Header -->
  <rect x="1" y="1" width="415" height="28" fill="{t["chrome"]}"/>
  <line x1="0.5" y1="29.5" x2="416.5" y2="29.5" stroke="{t["border"]}" stroke-width="1"/>
  <rect x="1" y="1" width="4" height="28" fill="{acc}"/>
  <text x="14" y="19" font-family='{FONT_MONO}' font-size="11" font-weight="700" fill="{t["text"]}">{tab}</text>
  <text x="399" y="18.5" text-anchor="end" font-family='{FONT_MONO}' font-size="10" fill="{t["sub"]}"><tspan fill="{acc}">■</tspan> {status}</text>

  <!-- Pane Content -->
  <text x="18" y="60" font-family='{FONT_MONO}' font-size="{title_px:.1f}" font-weight="700" fill="{t["text"]}">{title}</text>
  <text x="399" y="58" text-anchor="end" font-family='{FONT_MONO}' font-size="10.5" fill="{acc}">{link_label} &#8599;</text>

  <text x="18" y="88" font-family='{FONT_MONO}' font-size="11" fill="{t["sub"]}"><tspan fill="{t["muted"]}">&gt;</tspan> {line1}</text>
  <text x="18" y="108" font-family='{FONT_MONO}' font-size="11" fill="{t["sub"]}"><tspan fill="{t["muted"]}">&gt;</tspan> {line2}</text>

  <!-- Terminal Spec &amp; Bottom Prompt Line -->
  <line x1="18" y1="146.5" x2="399" y2="146.5" stroke="{t["border_soft"]}" stroke-width="1" stroke-dasharray="3 3"/>
  <rect x="18" y="162" width="7" height="7" fill="{acc}" shape-rendering="crispEdges"/>
  <text x="32" y="169.5" font-family='{FONT_MONO}' font-size="10.5" fill="{t["muted"]}">{spec}</text>
  <text x="399" y="169.5" text-anchor="end" font-family='{FONT_MONO}' font-size="11" font-weight="700" fill="{t["green"]}">&#8629;</text>
</svg>
"""


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    files: dict[str, str] = {}
    for mode in ("light", "dark"):
        files[f"hero-{mode}.svg"] = build_hero(mode)
        files[f"btn-toolbox-{mode}.svg"] = build_button(mode, "gh", "repo view dsh-toolbox-ui", 250, primary=True)
        files[f"btn-mobile-{mode}.svg"] = build_button(mode, "gh", "repo view dsh-mobile", 214)
        files[f"btn-repos-{mode}.svg"] = build_button(mode, "gh", "repo list", 150)
        files[f"sec-work-{mode}.svg"] = build_section(mode, "ls -la --flagship", "4 units · exit 0")
        files[f"sec-live-{mode}.svg"] = build_section(mode, "watch -n 6h ./telemetry.sh", "cron 0 */6 UTC")

        files[f"card-toolbox-{mode}.svg"] = build_card(
            mode,
            tab="[1] dsh-toolbox-ui.js",
            status="★ 49",
            accent_key="cyan",
            title="dsh-toolbox-ui",
            link_label="dsh-toolbox-ui",
            line1="Toolbox panel for DeepSeek Harness Web:",
            line2="MCP tools + skills manager &amp; skill hub.",
            spec="JavaScript · DSH Web Plugin · 49 ★",
        )
        files[f"card-oncall-{mode}.svg"] = build_card(
            mode,
            tab="[2] dsh-oncall.ts",
            status="★ 1",
            accent_key="magenta",
            title="dsh-oncall",
            link_label="dsh-oncall",
            line1="Transparent cross-provider failover routing",
            line2="for DeepSeek Harness agents.",
            spec="TypeScript · DSH Plugin · 1 ★",
        )
        files[f"card-mobile-{mode}.svg"] = build_card(
            mode,
            tab="[3] dsh-mobile.dart",
            status="★ 8",
            accent_key="green",
            title="deepseek-harness-mobile",
            link_label="dsh-mobile",
            line1="DSH in your pocket: mobile app + desktop",
            line2="plugin + relay, end-to-end encrypted.",
            spec="Dart · Flutter · E2EE · 8 ★",
        )
        files[f"card-redo-{mode}.svg"] = build_card(
            mode,
            tab="[4] dsh-redo.ts",
            status="★ 5",
            accent_key="amber",
            title="dsh-redo",
            link_label="dsh-redo",
            line1="Edit or retry sent messages and regenerate",
            line2="in place — a DSH plugin for second chances.",
            spec="TypeScript · DSH Plugin · 5 ★",
        )

    for fname, content in files.items():
        ET.fromstring(content)
        (ASSETS / fname).write_text(content, encoding="utf-8", newline="\n")
    print(f"[crt-terminal] Generated and XML-validated {len(files)} SVGs")


if __name__ == "__main__":
    main()
