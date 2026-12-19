#!/usr/bin/env python3
"""Draw the profile README's cards as animated SVGs in cards/.

    python scripts/build_cards.py        (standard library only)

GitHub shows the cards through <img>, so each file is self-contained: CSS
animation only, fonts embedded, no scripts and no outside requests. Text is
edited in the constants below; the checklist comes from data/consort-2025.json
and the portrait from data/portrait.txt (see make_portrait.py).
"""
import base64
import json
import pathlib
from html import escape

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "cards"

# ---- content ------------------------------------------------------------------
ROLE = "PhD STUDENT & RESEARCH ASSISTANT"
PLACE = "QUEST Center, Berlin Institute of Health at Charité"
DETECTS = "data sharing, data reuse and CONSORT adherence"

# Keep phrases together in the fixed SVG layouts. Newlines mark normal
# breaks. A | supplies alternate phone breaks. Use both for a shared break.
WORKING = dict(
    look="green", title=("Currently", "working on"), art="scan",
    lead="Developing automated screening tools|to detect data sharing,\n"
         "data reuse, and|adherence to CONSORT reporting guidelines\n|"
         "in clinical trial publications.",
    text="My research focuses on improving transparency|and reproducibility in\n"
         "clinical trials through|meta-research and AI-driven literature screening.")
LEARNING = dict(
    look="amber", title=("Currently", "learning"), art="shelf",
    points=["Advanced machine learning for\nliterature reviews",
            "AI-driven text mining methods\nfor biomedical research",
            "Best practices for systematic\nreviews in clinical research"])
COLLABORATE = dict(
    look="plum", title=("Let's", "collaborate on"), art="network",
    points=["Automated literature screening\nfor clinical trial publications",
            "Data-sharing practices across\nclinical studies",
            "Meta-research on the quality of\nclinical trial reporting"],
    invite="Working on open science and\nresponsible research practices?",
    action="Let's connect")
HELP = dict(
    look="ink", title=("Looking for", "help with"), art="pipeline",
    points=["Enhancing machine learning models\nfor automated manuscript screening",
            "Integrating AI-driven tools\ninto|existing pipelines",
            "Expanding automated detection of|data-sharing practices\nin clinical|trial repositories"])

PAPER_TITLE = "Supporting reanalysis and reuse of clinical trial data: a case study"
PAPER_CITE = "Burgwinkel C, Chiam HC, Tai KH, et al., including Zalai Y. Trials 2026;27:351."

REPOS = [  # file, name, text, footer
    ("quest-pdf-tools", "quest-pdf-tools", "Layout detection and section, table and figure extraction for scientific PDFs.", "Python"),
    ("scicitecheck", "SciCiteCheck", "Looks up cited datasets in 16 repositories and reports if they are accessible.", "Python, R"),
    ("datathlon1", "datathlon1", "R code reproducing the tables and figures of the CAO/ARO/AIO-04 trial.", "R, Quarto"),
]

# ---- look -----------------------------------------------------------------------
PAPER, INK, SOFT, MUTED, RULE = "#eef1ee", "#14211d", "#3c4a45", "#5f6d68", "#d3dad5"
GREEN, PLUM, AMBER = "#0c6b52", "#6a2c5b", "#f0b43c"
LOOKS = {  # background, main text, secondary text, accent
    "paper": (PAPER, INK, SOFT, GREEN), "ink": (INK, "#ffffff", "#d5dfda", AMBER),
    "green": (GREEN, "#ffffff", "#e3f1ec", AMBER), "plum": (PLUM, "#ffffff", "#f3e6f0", AMBER),
    "amber": (AMBER, INK, "#33301d", INK),
}

WIDTH, PHONE, GAP, RADIUS, PAD = 880, 400, 12, 14, 24
THIRD = (WIDTH - 2 * GAP) / 3

SERIF = "font-family=\"Newsreader, Georgia, serif\""
SANS = "font-family=\"'IBM Plex Sans', system-ui, sans-serif\""
MONO = "font-family=\"'IBM Plex Mono', ui-monospace, Menlo, monospace\""
FONTS = {
    "serif": ("Newsreader", "normal", 400, "newsreader-400"),
    "italic": ("Newsreader", "italic", 400, "newsreader-400-italic"),
    "sans": ("IBM Plex Sans", "normal", 400, "plexsans-400"),
    "bold": ("IBM Plex Sans", "normal", 600, "plexsans-600"),
    "mono": ("IBM Plex Mono", "normal", 400, "plexmono-400"),
}

# Every element's plain attributes describe the finished card. Animations play once
# on load and lead up to it, so reduced motion (or no support) still shows it all.
CSS = """
@keyframes up{from{opacity:0;transform:translateY(14px)}}
@keyframes in{from{opacity:0}}
.up{animation:up .7s cubic-bezier(.2,.7,.2,1) backwards}
.in{animation:in .6s ease-out backwards}
.box{transform-box:fill-box;transform-origin:center}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


def after(seconds):
    return f'style="animation-delay:{seconds:.2f}s"'


def play(name, seconds, delay=0.0, ease="linear"):
    """Play an animation once; before it starts its first frame shows, after it the finished card."""
    return f'style="animation:{name} {seconds:.2f}s {ease} {delay:.2f}s backwards"'


def font_css(keys):
    css = ""
    for key in keys:
        family, style, weight, name = FONTS[key]
        data = base64.b64encode((ROOT / "fonts" / f"{name}.woff2").read_bytes()).decode()
        css += (f"@font-face{{font-family:'{family}';font-style:{style};font-weight:{weight};"
                f"src:url(data:font/woff2;base64,{data}) format('woff2')}}")
    return css


def fit(text, width, size):
    """Wrap text to a pixel width, using IBM Plex Sans's average letter width."""
    limit, lines = int(width / (size * 0.49)), [""]
    for word in text.split():
        if lines[-1] and len(lines[-1]) + len(word) + 1 > limit:
            lines.append("")
        lines[-1] = f"{lines[-1]} {word}".strip()
    return lines


def paragraph(lines, x, y, leading, attrs):
    return "".join(f'<text x="{x}" y="{y + i * leading}" {attrs}>{escape(line)}</text>'
                   for i, line in enumerate(lines))


def panel(width, height, colour=PAPER):
    return f'<rect width="{width:.2f}" height="{height}" rx="{RADIUS}" fill="{colour}"/>'


def save(name, width, height, body, fonts, label, css="", column=None, below=GAP):
    """Write one SVG. `column` (0-2) pads a third-width card so a row fills the page width."""
    canvas = width
    if column is not None:
        canvas = WIDTH / 3
        body = f'<g transform="translate({column * GAP / 3:.2f} 0)">{body}</g>'
    OUT.mkdir(exist_ok=True)
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {canvas:.2f} {height + below}" '
        f'width="{canvas:.2f}" height="{height + below}" role="img" aria-label="{escape(label)}">'
        f"<style>{font_css(fonts)}{css}{CSS}</style>{body}</svg>\n")


# ---- illustrations ----------------------------------------------------------
# Each takes the space it may use and the card's look, and returns (svg, css).
ART_HEIGHT = {"scan": 214, "shelf": 118, "network": 112, "pipeline": 112}


def scan(w, look):
    """A paper is read top to bottom; each thing the tools look for lights up when found."""
    _, ink, _, accent = LOOKS[look]
    h, start, length = ART_HEIGHT["scan"], .7, 2.8
    page = min(200, w * 0.37)
    chip_x = page + (64 if w > 450 else 26)
    chip_w, chip_h = w - chip_x, 50
    widths = [.82, .55, 0, .95, .88, .97, .6, 0, .92, .97, .84, .95, .5]
    targets = {4: "Data sharing", 8: "Data reuse", 11: "CONSORT adherence"}
    svg = f'<rect width="{page:.1f}" height="{h}" rx="6" fill="#fff"/>'
    for i, part in enumerate(widths):
        y = 18 + i * 14.6
        if part:
            svg += (f'<rect x="16" y="{y:.1f}" width="{(page - 32) * part:.1f}" height="{7 if i < 2 else 5}" rx="2.5" '
                    f'fill="{"#8d9a95" if i < 2 else "#cfd8d4"}"/>')
    for k, (i, word) in enumerate(targets.items()):
        y = 18 + i * 14.6 + 2.5
        chip_y = k * (h - chip_h) / 2
        mid = chip_y + chip_h / 2
        hit = start + y / h * length  # the moment the scan line reaches this passage
        svg += (f'<rect x="{chip_x:.1f}" y="{chip_y}" width="{chip_w:.1f}" height="{chip_h}" rx="8" fill="#fff" fill-opacity=".12"/>'
                f'<g {play("in", .3, hit)}><rect x="11" y="{y - 7:.1f}" width="{page - 22:.1f}" height="14" rx="4" fill="{accent}" fill-opacity=".55"/>'
                f'<path d="M{page - 11:.1f} {y:.1f}H{page + (chip_x - page) / 2:.1f}V{mid}H{chip_x:.1f}" fill="none" stroke="{accent}" stroke-width="2" stroke-linejoin="round"/>'
                f'<rect x="{chip_x:.1f}" y="{chip_y}" width="{chip_w:.1f}" height="{chip_h}" rx="8" fill="none" stroke="{accent}" stroke-width="2"/></g>'
                f'<circle cx="{chip_x + 25:.1f}" cy="{mid}" r="10" fill="none" stroke="{ink}" stroke-opacity=".5" stroke-width="1.5"/>'
                f'<g class="box" {play("tick", .45, hit + .15, "ease-out")}><circle cx="{chip_x + 25:.1f}" cy="{mid}" r="11" fill="{accent}"/>'
                f'<path d="M{chip_x + 20:.1f} {mid + .5}l3.6 3.8 6.6-7.6" fill="none" stroke="{INK}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></g>'
                f'<text x="{chip_x + 45:.1f}" y="{mid + 5.5}" {SANS} font-weight="600" font-size="{16 if w > 450 else 14}" fill="{ink}">{word}</text>')
    css = (f"@keyframes read{{0%{{opacity:0;transform:none}}6%,94%{{opacity:1}}100%{{opacity:0;transform:translateY({h - 4}px)}}}}"
           "@keyframes tick{0%{transform:scale(0)}60%{transform:scale(1.25)}}")
    svg += (f'<g opacity="0" {play("read", length, start)}><rect x="-6" y="0" width="{page + 12:.1f}" height="4" rx="2" fill="{accent}"/>'
            f'<rect x="0" y="-26" width="{page:.1f}" height="26" fill="{accent}" fill-opacity=".14"/></g>')
    return svg, css


def shelf(w, look):
    """Literature screening: a shelf of papers is sifted until the relevant few remain."""
    colour, ink, _, _ = LOOKS[look]
    iw, ih = 25, 34
    cols = int((w + 9) // (iw + 9))
    gap = (w - cols * iw) / (cols - 1)
    keep = {2, cols + 4, 2 * cols + 1, 2 * cols + 5}
    css = ("@keyframes drop{from{opacity:1}}"
           "@keyframes keep{0%{opacity:0;transform:scale(.8)}60%{opacity:1;transform:scale(1.18)}}")
    svg = ""
    for i in range(cols * 3):
        row, col = divmod(i, cols)
        x, y = col * (iw + gap), row * (ih + 8)
        lines = "".join(f'M{x + 6:.1f} {y + 10 + j * 6}h{(13, 13, 8)[j]}' for j in range(3))
        sheet = f'<rect x="{x + 1:.1f}" y="{y + 1}" width="{iw - 2}" height="{ih - 2}" rx="3"'
        if i in keep:
            svg += (f'{sheet} fill="none" stroke="{ink}" stroke-width="1.6"/><path d="{lines}" stroke="{ink}" stroke-width="1.6"/>'
                    f'<g class="box" {play("keep", .5, 2.9 + i * .02, "ease-out")}>{sheet} fill="{ink}" stroke="{ink}" stroke-width="1.6"/>'
                    f'<path d="{lines}" stroke="{colour}" stroke-width="1.8"/></g>')
        else:
            svg += (f'<g opacity=".2" {play("drop", .5, .9 + (col + row * 2) * .15)}>{sheet} fill="none" stroke="{ink}" stroke-width="1.6"/>'
                    f'<path d="{lines}" stroke="{ink}" stroke-width="1.6"/></g>')
    return svg, css


def network(w, look):
    """People and projects linking up: signals run between the outer points and the centre."""
    _, ink, _, accent = LOOKS[look]
    h = ART_HEIGHT["network"]
    cx, cy = w / 2, h / 2
    spots = [(.07, .2, 9), (.3, .86, 7), (.36, .12, 6), (.7, .9, 8), (.78, .14, 7), (.95, .58, 10)]
    svg = css = ""
    for i, (fx, fy, r) in enumerate(spots):
        x, y = fx * w, fy * h
        svg += f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{cx:.1f}" y2="{cy:.1f}" stroke="{ink}" stroke-opacity=".35" stroke-width="1.5" {play("in", .5, .9 + i * .3)}/>'
        css += (f"@keyframes run{i}{{0%{{opacity:0;transform:translate({x:.1f}px,{y:.1f}px)}}15%{{opacity:1}}"
                f"90%{{opacity:1;transform:translate({cx:.1f}px,{cy:.1f}px)}}100%{{opacity:0;transform:translate({cx:.1f}px,{cy:.1f}px)}}}}")
    css += ("@keyframes pop{0%{transform:scale(0)}65%{transform:scale(1.25)}}"
            "@keyframes ring{0%{opacity:.7;transform:scale(.5)}100%{opacity:0;transform:scale(1.9)}}")
    for i, (fx, fy, r) in enumerate(spots):
        svg += (f'<circle opacity="0" r="4" fill="{accent}" {play(f"run{i}", .9, 1.2 + i * .3, "ease-in")}/>'
                f'<circle class="box" cx="{fx * w:.1f}" cy="{fy * h:.1f}" r="{r}" fill="{ink}" {play("pop", .5, .5 + i * .12, "ease-out")}/>')
    svg += (f'<circle class="box" opacity="0" cx="{cx:.1f}" cy="{cy}" r="22" fill="none" stroke="{accent}" stroke-width="2" {play("ring", 1.2, 3.5, "ease-out")}/>'
            f'<circle cx="{cx:.1f}" cy="{cy}" r="15" fill="{accent}"/>')
    return svg, css


def pipeline(w, look):
    """Papers travel through the screening model and pipeline to trial repositories."""
    colour, ink, soft, accent = LOOKS[look]
    r = 36 if w > 450 else 27
    y, size = r + 10, r / 25
    x0, x1 = r + 10, w - r - 14
    xs = [x0 + (x1 - x0) * i / 3 for i in range(4)]
    icons = [
        "M-7 -10h9l5 5v15h-14zM-3 -1h6M-3 4h6",
        "M-9 -7L0 0L-9 7M0 0H9M-9 -7h.01M-9 7h.01M9 0h.01",
        "M-10 -6h12l-4 -4M2 -6l-4 4M10 6h-12l4 -4M-2 6l4 4",
        "M-9 -6a9 3.6 0 0 0 18 0a9 3.6 0 0 0 -18 0v12a9 3.6 0 0 0 18 0v-12M-9 0a9 3.6 0 0 0 18 0",
    ]
    css = (f"@keyframes ride{{from{{transform:translateX({x0:.1f}px)}}}}"
           "@keyframes pass{0%{opacity:.9;transform:scale(.9)}100%{opacity:0;transform:scale(1.45)}}"
           "@keyframes station{0%{transform:scale(0)}65%{transform:scale(1.1)}}")
    svg = (f'<line x1="{x0}" y1="{y}" x2="{x1:.1f}" y2="{y}" stroke="{ink}" stroke-opacity=".45" stroke-width="2" '
           f'stroke-dasharray="4 8" {play("in", .6, .6)}/>')
    for i in range(3):
        svg += (f'<g transform="translate({xs[i] + (xs[1] - xs[0]) / 2:.1f} 0)" {play("ride", .9 * (i + 1), 1.2 + (2 - i) * .35, "ease-in-out")}>'
                f'<rect x="-8" y="{y - 10}" width="16" height="20" rx="2.5" fill="{accent}"/>'
                f'<path d="M-4 {y - 4}h8M-4 {y}h8M-4 {y + 4}h5" stroke="{colour}" stroke-width="1.5"/></g>')
    for i, (x, word) in enumerate(zip(xs, ["Papers", "Model", "Pipeline", "Repositories"])):
        svg += (f'<circle class="box" opacity="0" cx="{x:.1f}" cy="{y}" r="{r}" fill="none" stroke="{accent}" stroke-width="2" {play("pass", .9, 1.3 + i * .85, "ease-out")}/>'
                f'<g class="box" {play("station", .5, .3 + i * .15, "ease-out")}><circle cx="{x:.1f}" cy="{y}" r="{r}" fill="{colour}" stroke="{ink}" stroke-width="1.6"/>'
                f'<path transform="translate({x:.1f} {y}) scale({size:.2f})" d="{icons[i]}" fill="none" stroke="{ink}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></g>'
                f'<text x="{x:.1f}" y="{y + r + 25}" text-anchor="middle" {SANS} font-size="{15 if w > 450 else 13.5}" fill="{soft}">{word}</text>')
    return svg, css


ART = {"scan": scan, "shelf": shelf, "network": network, "pipeline": pipeline}


# ---- cards ------------------------------------------------------------------------
def hero():
    height = 400
    # Source: https://github.com/quest-bih/dashboard/blob/4f91a2f37e0b221bf8524bf12d5aad997cf2c0e7/shiny_app/www/BIH-QUEST_Logo_2021_rgb_large.png
    quest = base64.b64encode((ROOT / "logos" / "bih-quest.png").read_bytes()).decode()
    # The consortium's own logo (as on https://www.share-ctd.eu), transparent background.
    share = base64.b64encode((ROOT / "logos" / "share-ctd.png").read_bytes()).decode()
    rows = (ROOT / "data" / "portrait.txt").read_text().splitlines()
    cols = max(map(len, rows))
    art_h = 352
    line = art_h / len(rows)
    art_w = cols * line * 0.5
    left = WIDTH - art_w + 8
    portrait = "".join(
        f'<text class="in" {after(0.2 + i * 0.012)} xml:space="preserve" x="{left:.1f}" '
        f'y="{height - art_h + (i + 0.8) * line:.2f}" textLength="{art_w:.1f}">{escape(row.ljust(cols)).replace(" ", "&#160;")}</text>'
        for i, row in enumerate(rows))
    # Blend the white background of the supplied wordmark into the card, including during the fade.
    css = (".quest{mix-blend-mode:multiply}"
           "@keyframes sweep{from{transform:translateY(-140px)}to{transform:translateY(420px)}}")
    body = f"""{panel(WIDTH, height)}
<clipPath id="c">{panel(WIDTH, height)}</clipPath>
<linearGradient id="s" x2="0" y2="1"><stop stop-color="{PAPER}" stop-opacity="0"/><stop offset=".85" stop-color="{PAPER}" stop-opacity=".9"/><stop offset="1" stop-color="{PAPER}" stop-opacity="0"/></linearGradient>
<g clip-path="url(#c)"><g {MONO} font-size="{line * 1.12:.2f}" fill="{INK}">{portrait}</g>
<g transform="translate(0 -140)" {play("sweep", 2.6, 1.5, "ease-in-out")}><rect x="{left - 10:.1f}" width="{art_w + 20:.1f}" height="130" fill="url(#s)"/>
<rect x="{left + 40:.1f}" y="112" width="{art_w - 80:.1f}" height="2" rx="1" fill="{GREEN}"/></g></g>
<text class="in" x="44" y="58" {MONO} font-size="13" letter-spacing=".6" fill="{GREEN}">{escape(ROLE)}</text>
<text class="up" {after(.1)} x="41" y="154" {SERIF} font-size="92" letter-spacing="-2.2" fill="{INK}">Yazid</text>
<text class="up" {after(.2)} x="41" y="234" {SERIF} font-style="italic" font-size="92" letter-spacing="-2.2" fill="{GREEN}">Zalai</text>
<g class="in quest" {after(.3)}>
<path d="M296 88v148" stroke="{RULE}" stroke-width="1.5"/>
<image x="316" y="66" width="260" height="101.4" href="data:image/png;base64,{quest}"><title>BIH QUEST Center for Responsible Research</title></image>
</g>
<image class="in" {after(.4)} x="336" y="168" width="220" height="70" href="data:image/png;base64,{share}"><title>SHARE-CTD: Cooperate to share and gain</title></image>
<g class="up" {after(.35)} {SANS} font-size="18" fill="{SOFT}"><text x="44" y="283">I develop automated screening tools to detect</text></g>
<text class="up" {after(.55)} x="43" y="316" {SERIF} font-style="italic" font-size="27" letter-spacing="-.3" fill="{GREEN}">{escape(DETECTS)}<tspan x="43" dy="32">in clinical trial publications.</tspan></text>"""
    save("hero", WIDTH, height, body, ["serif", "italic", "sans", "mono"],
         f"Yazid Zalai. PhD student and research assistant, {PLACE}. I develop automated screening tools "
         f"to detect {DETECTS} in clinical trial publications.", css)


def card_lines(text, phone):
    if phone and "|" in text:
        return [s.strip() for s in text.replace("\n", " ").split("|")]
    return [s.strip() for s in text.replace("|", " ").splitlines()]


def justified_paragraph(lines, x, y, width, size, leading, attrs):
    """Justify all but the last line. SVG spacing leaves the glyph shapes intact."""
    out = []
    for i, line in enumerate(lines):
        justify = (f' textLength="{width:.2f}" lengthAdjust="spacing" word-spacing="2"'
                   if i < len(lines) - 1 else "")
        out.append(f'<text x="{x:.2f}" y="{y + i * leading:.2f}" {SANS} font-size="{size}" '
                   f'{attrs}{justify}>{escape(line)}</text>')
    return "".join(out)


def tile_text(lines, x, cy, width, size, ink):
    leading = size + 6
    y = cy - (len(lines) - 1) * leading / 2 + size * .34
    return justified_paragraph(lines, x, y, width, size, leading, f'fill="{ink}"')


# 24px line icons for the extra space beside a point on phones or above it
# in the wide grid. Narrow desktop cards keep the whole width for the words.
ICONS = {
    "shelf": (
        "M7 6.8l9 4.4m-9 6l9-4.4M5 8v8"
        "M3 6a2 2 0 1 0 4 0a2 2 0 1 0 -4 0M3 18a2 2 0 1 0 4 0a2 2 0 1 0 -4 0"
        "M16 12a2 2 0 1 0 4 0a2 2 0 1 0 -4 0",
        "M3 8V4h4m10 0h4v4M3 16v4h4m10 0h4v-4M7 9h10M7 12h10M7 15h6",
        "M3 5l1.5 1.5L7 3.5M11 5h10M3 12l1.5 1.5L7 10.5M11 12h10M3 19l1.5 1.5L7 17.5M11 19h10",
    ),
    "network": (
        "M11 21H4V3h10l4 4v3M13 3v5h5M8 8h2M8 12h3M20 16a4 4 0 1 1-8 0a4 4 0 1 1 8 0M19 19l3 3",
        "M8 11l8-5M8 13l8 5M8 12a3 3 0 1 1-6 0a3 3 0 1 1 6 0M22 5a3 3 0 1 1-6 0a3 3 0 1 1 6 0"
        "M22 19a3 3 0 1 1-6 0a3 3 0 1 1 6 0",
        "M3 3v18h18M8 16v-5m5 5V5m5 11V8",
    ),
    "pipeline": (
        "M3 6h4m4 0h10M3 12h10m4 0h4M3 18h4m4 0h10"
        "M7 6a2 2 0 1 0 4 0a2 2 0 1 0-4 0M13 12a2 2 0 1 0 4 0a2 2 0 1 0-4 0M7 18a2 2 0 1 0 4 0a2 2 0 1 0-4 0",
        "M8 3v5m8-5v5M5 8h14v3a7 7 0 1 1-14 0ZM12 18v3",
        "M3 6a9 3.5 0 1 0 18 0a9 3.5 0 1 0-18 0M3 6v12a9 3.5 0 1 0 18 0V6M3 12a9 3.5 0 1 0 18 0",
    )
}


LINK_ARROW = "M5 19L19 5M6 5h13v13"
LINK_INK = "#ffcc66"


def icon(path, x, y, colour, scale=1.25):
    return (f'<path transform="translate({x - 12 * scale:.2f} {y - 12 * scale:.2f}) scale({scale})" d="{path}" '
            f'fill="none" stroke="{colour}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>')


def tiles(spec, width, room, t, phone):
    """Justify points in stacked tiles or a two-column grid with a spanning row."""
    _, ink, soft, accent = LOOKS[spec["look"]]
    wide = width > 450
    gap, pad = 8, 16 if wide or phone else 13
    points = [card_lines(p, phone) for p in spec["points"]]
    if "invite" in spec:
        points.append(card_lines(spec["invite"], phone))
    invitation = 26  # extra line for the link in the last collaboration tile
    if wide:
        # Divide the text area in proportion to the two phrases.
        first = (width - gap - 4 * pad) * .58 + 2 * pad
        rows = [[(0, first), (1, width - gap - first)], [(2, width)]]
        sizes = [16.5, 19]
    else:
        rows = [[(i, width)] for i in range(len(points))]
        phone_size = 16 if spec["art"] == "pipeline" else 18
        sizes = [phone_size if phone else 15] * len(rows)

    heights = [max(len(points[i]) for i, _ in row) * (size + 6) + 2 * pad - 4
               for row, size in zip(rows, sizes)]
    if wide:
        # Reserve space above each label for its icon. Each row spans two
        # collaboration tiles, including the link in the bottom row.
        heights = [max(heights) + 48] * len(rows)
    if wide or "invite" in spec:
        heights[-1] += invitation

    spare = max(0, room - sum(heights) - gap * (len(rows) - 1)) / len(rows)
    svg, y = "", 0
    for row, height, size in zip(rows, heights, sizes):
        height, x = height + spare, 0
        for i, w in row:
            invite = i == len(spec["points"])
            fill = accent if invite else ink
            svg += (f'<g class="up" {after(t + i * .14)}><rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" '
                    f'height="{height:.2f}" rx="9" fill="{fill}" fill-opacity=".12"/>')
            cy = y + height / 2
            left, right = x + pad, x + w - pad
            if wide:
                svg += icon(ICONS[spec["art"]][i], left + 14, cy - 30, accent)
                cy += 24
            elif phone:
                path = LINK_ARROW if invite else ICONS[spec["art"]][i]
                svg += icon(path, x + 40, cy, accent)
                left += 59 if spec["art"] == "pipeline" else 66

            if invite:
                svg += tile_text(points[i], left, cy - 14, right - left, size - .5, soft)
                svg += (f'<text x="{left}" y="{cy + 30:.2f}" {SANS} font-size="{size}" font-weight="600" '
                        f'fill="{LINK_INK}">{escape(spec["action"])}</text>')
                if not phone:
                    svg += icon(LINK_ARROW, right - 6, cy + 25, LINK_INK, .85)
            else:
                svg += tile_text(points[i], left, cy, right - left, size, ink)
            svg += "</g>"
            x += w + gap
        y += height + gap
    return svg, y - gap


def cell(spec, width, height=None, t=0.0):
    """One bento card: words at the top, illustration at the bottom.

    Returns (svg, css, height). Without a height it is as tall as its content.
    """
    colour, ink, soft, _ = LOOKS[spec["look"]]
    phone = width == PHONE
    inner, y, out = width - 2 * PAD, PAD, []

    def words(text, font_size, leading, attrs):
        nonlocal y
        rows = card_lines(text, phone)
        out.append(justified_paragraph(rows, PAD, y + font_size, inner, font_size, leading, attrs))
        y += len(rows) * leading

    plain, italic = spec["title"]
    big = 32 if phone else 40 if width > 500 else 29
    baseline = 27 if width < PHONE else big * .78
    out.append(f'<text x="{PAD - 1}" y="{y + baseline:.1f}" {SERIF} font-size="{big}" letter-spacing="-.7" fill="{ink}">'
               f'{escape(plain)} <tspan font-style="italic">{escape(italic)}</tspan></text>')
    y += 42 if phone else 48
    if "lead" in spec:
        words(spec["lead"], 18 if phone else 19, 26, f'fill="{ink}" font-weight="600"')
        y += 8
    if "text" in spec:
        words(spec["text"], 15.6 if phone else 16, 23, f'fill="{soft}"')

    art_h = ART_HEIGHT[spec["art"]]
    if spec["art"] == "pipeline" and phone:
        art_h = 96  # smaller circles on phones
    if "points" in spec:
        room = height - y - 22 - art_h - PAD if height else 0
        drawn, used = tiles(spec, inner, room, t + .25, phone)
        out.append(f'<g transform="translate({PAD} {y})">{drawn}</g>')
        y += used
    needed = round(y + 22 + art_h + PAD)
    height = height or needed
    if needed > height:
        raise SystemExit(f'"{plain} {italic}" needs {needed}px but has {height}px')
    art, css = ART[spec["art"]](inner, spec["look"])
    out.append(f'<g transform="translate({PAD} {height - PAD - art_h})">{art}</g>')
    return f'<g class="up" {after(t)}>{panel(width, height, colour)}{"".join(out)}</g>', css, height


def describe(spec):
    parts = [spec.get("lead", "")] + [p + "." for p in spec.get("points", [])] + [spec.get("text", "")]
    if "invite" in spec:
        parts.extend([spec["invite"], spec["action"] + "."])
    return f'{" ".join(spec["title"])}: ' + " ".join(line for p in parts for line in card_lines(p, False))


def pair(name, left, right, columns):
    """Two cards side by side (widths in sixths), plus a stacked version for phones."""
    fonts, label = ["serif", "italic", "sans", "bold"], f"{describe(left)} {describe(right)}"
    unit = (WIDTH + GAP) / 6
    widths = [c * unit - GAP for c in columns]
    height = max(cell(s, w)[2] for s, w in zip((left, right), widths))
    a, css_a, _ = cell(left, widths[0], height, .1)
    b, css_b, _ = cell(right, widths[1], height, .25)
    save(name, WIDTH, height, f'{a}<g transform="translate({columns[0] * unit:.2f} 0)">{b}</g>', fonts, label, css_a + css_b)

    a, css_a, top = cell(left, PHONE, t=.1)
    b, css_b, bottom = cell(right, PHONE, t=.25)
    save(f"{name}-phone", PHONE, top + GAP + bottom, f'{a}<g transform="translate(0 {top + GAP})">{b}</g>', fonts, label, css_a + css_b)


def checklist():
    sections = json.loads((ROOT / "data" / "consort-2025.json").read_text())
    names = {"Title and Abstract": "Title and abstract", "Open Science / Other Information": "Open science"}
    cell_w, cell_h, step_x, step_y, x0, y = 46, 30, 52, 36, 208, 116
    total = sum(len(s["items"]) for s in sections)
    n, out = 0, []
    for section in sections:
        name = names.get(section["section"], section["section"])
        accent = name == "Open science"
        out.append(f'<text x="40" y="{y + 20}" {SANS} font-size="15" fill="{GREEN if accent else SOFT}">{escape(name)}</text>')
        for i, item in enumerate(section["items"]):
            row, col = divmod(i, 12)
            x, top = x0 + col * step_x, y + row * step_y
            fill, text = (GREEN, "#ffffff") if accent else ("#ffffff", INK)
            box = f'x="{x}" y="{top}" width="{cell_w}" height="{cell_h}" rx="5"'
            wait = .4 + n / total * 2.6
            out.append(f'<g class="box" {play("hop", .5, wait, "ease-out")}><rect {box} fill="{fill}" stroke="{GREEN if accent else RULE}"/>'
                       f'<rect {box} fill="{"#3aa283" if accent else AMBER}" opacity="0" {play("flash", .9, wait, "ease-out")}/>'
                       f'<text x="{x + cell_w / 2}" y="{top + 20}" text-anchor="middle" {MONO} font-size="13" fill="{text}">{item["num"]}</text></g>')
            n += 1
        y += (1 + (len(section["items"]) - 1) // 12) * step_y + 8
    height = y + 22
    css = ("@keyframes flash{0%{opacity:0}20%{opacity:1}100%{opacity:0}}"
           "@keyframes hop{40%{transform:scale(1.14)}}")
    body = f"""{panel(WIDTH, height)}
<text class="up" x="39" y="66" {SERIF} font-size="38" letter-spacing="-.5" fill="{INK}">Was the trial <tspan font-style="italic" fill="{GREEN}">reported in full?</tspan></text>
<text x="840" y="64" text-anchor="end" {SANS} font-size="14" fill="{MUTED}">The {n} CONSORT 2025 items I screen for</text>
{''.join(out)}"""
    save("checklist", WIDTH, height, body, ["serif", "italic", "sans", "mono"],
         f"The {n} items of the CONSORT 2025 checklist, grouped by section, with the open science items highlighted", css)


def publication():
    css = "@keyframes nudge{from{opacity:0;transform:translate(-10px,10px)}}@keyframes line{from{transform:scaleX(0)}}"
    for name, width, size in (("publication", WIDTH, 15), ("publication-phone", PHONE, 16)):
        title = fit(PAPER_TITLE, width - 2 * PAD - 40, size + 3)
        cite = fit(PAPER_CITE, width - 2 * PAD, size)
        y = 28 + len(title) * 25
        height = y + len(cite) * 23 + 26
        body = (f'{panel(width, height)}{paragraph(title, PAD, 43, 25, f"""{SANS} font-weight="600" font-size="{size + 3}" fill="{INK}" """)}'
                f'{paragraph(cite, PAD, y + 20, 23, f"""{SANS} font-size="{size}" fill="{SOFT}" """)}'
                f'<path d="M{width - 42} 44l14-14m-11 0h11v11" fill="none" stroke="{GREEN}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" {play("nudge", .7, 1.1, "ease-out")}/>'
                f'<rect x="{PAD}" y="{height - 14}" width="{width - 2 * PAD}" height="2" rx="1" fill="{GREEN}" '
                f'style="transform-box:fill-box;transform-origin:left;animation:line 1.4s ease-out .3s backwards"/>')
        save(name, width, height, body, ["sans", "bold"], f"{PAPER_TITLE}. {PAPER_CITE}", css)


def repo_art(i, w):
    """A 56px strip showing what the code does."""
    if i == 0:  # page elements get boxed one after another
        css = ""
        svg, x = "", 0
        for k, part in enumerate((.42, .26, .32)):
            bw = w * part - 8
            inside = ("".join(f'<rect x="{x + 9:.1f}" y="{11 + j * 10}" width="{(bw - 18) * (1, .9, .97, .6)[j]:.1f}" height="4" rx="2" fill="#b4c0bb"/>' for j in range(4)),
                      f'<path d="M{x + 9:.1f} 44l{(bw - 18) * .35:.1f}-20 {(bw - 18) * .25:.1f} 11 {(bw - 18) * .4:.1f}-23v32z" fill="#b4c0bb"/>',
                      "".join(f'<rect x="{x + 9 + c * (bw - 14) / 3:.1f}" y="{11 + j * 12}" width="{(bw - 30) / 3:.1f}" height="8" rx="1.5" fill="#b4c0bb"/>' for j in range(3) for c in range(3)))[k]
            svg += f'{inside}<rect x="{x + 1:.1f}" y="1" width="{bw - 2:.1f}" height="54" rx="5" fill="{GREEN}" fill-opacity=".1" stroke="{GREEN}" stroke-width="2" {play("in", .4, .6 + k * .5)}/>'
            x += w * part
        return svg, css
    if i == 1:  # sixteen repositories, looked up in turn
        css = "@keyframes ask{50%{transform:scale(1.35)}}"
        svg = ""
        for k in range(16):
            row, col = divmod(k, 8)
            cx, cy = 10 + col * (w - 20) / 7, 14 + row * 28
            svg += (f'<g class="box" {play("ask", .45, .5 + k * .12, "ease-out")}><circle cx="{cx:.1f}" cy="{cy}" r="8" fill="#fff" stroke="{PLUM}" stroke-width="1.8"/>'
                    f'<circle cx="{cx:.1f}" cy="{cy}" r="4" fill="{PLUM}" {play("in", .3, .6 + k * .12)}/></g>')
        return svg, css
    # reproduced bars rise to meet the published outlines
    css = "@keyframes rise{from{transform:scaleY(0)}}"
    svg, step = "", w / 9
    for k, bar in enumerate((24, 38, 30, 50, 44, 34, 52, 28, 40)):
        x = k * step
        svg += (f'<rect x="{x + 3:.1f}" y="{55 - bar}" width="{step - 8:.1f}" height="{bar}" fill="{AMBER}" '
                f'style="transform-box:fill-box;transform-origin:bottom;animation:rise 1.2s cubic-bezier(.3,.7,.2,1) {.6 + k * .12:.2f}s backwards"/>'
                f'<rect x="{x + 2:.1f}" y="{54 - bar}" width="{step - 6:.1f}" height="{bar + 1}" rx="2" fill="none" stroke="{INK}" stroke-width="1.5"/>')
    return svg, css


def repo(i, name, title, text, footer):
    height, inner = 236, THIRD - 2 * PAD
    art, css = repo_art(i, inner)
    body = f"""{panel(THIRD, height)}<g transform="translate({PAD} {PAD})">{art}</g><g class="up" {after(.1 + i * .12)}>
<text x="{PAD}" y="112" {SANS} font-weight="600" font-size="17" fill="{INK}">{escape(title)}</text>
{paragraph(fit(text, inner, 14), PAD, 138, 20, f'{SANS} font-size="14" fill="{SOFT}"')}
<text x="{PAD}" y="{height - 20}" {MONO} font-size="12.5" fill="{MUTED}">{escape(footer)}</text></g>"""
    save(f"repo-{name}", THIRD, height, body, ["sans", "bold", "mono"], f"{title}: {text}", css, column=i)


def heading(name, plain, italic):
    for theme, colour in (("light", INK), ("dark", "#e6edf3")):
        body = (f'<text class="up" x="2" y="44" {SERIF} font-size="36" letter-spacing="-.5" fill="{colour}">'
                f'{escape(plain)} <tspan font-style="italic">{escape(italic)}</tspan></text>')
        save(f"title-{name}-{theme}", WIDTH, 60, body, ["serif", "italic"], f"{plain} {italic}", below=0)


if __name__ == "__main__":
    hero()
    pair("focus", WORKING, LEARNING, (4, 2))
    pair("connect", COLLABORATE, HELP, (2, 4))
    checklist()
    publication()
    for i, args in enumerate(REPOS):
        repo(i, *args)
    heading("published", "Published", "work")
    heading("code", "Open", "research code")
    for f in sorted(OUT.glob("*.svg")):
        print(f"{f.name:28} {f.stat().st_size // 1024} KB")
