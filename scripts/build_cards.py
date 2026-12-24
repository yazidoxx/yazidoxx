#!/usr/bin/env python3
"""Build the profile's self-contained SVGs with the Python standard library.

Run python scripts/build_cards.py after editing the cards. The split grids in
data/focus.svg and data/connect.svg show both layouts side by side, with shared
artwork in defs. Edit the other sections here. Portrait and checklist data live
in data/portrait.txt and data/consort-2025.json.
"""
import base64
import json
import pathlib
import xml.etree.ElementTree as ET
from html import escape

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "cards"
DATA = ROOT / "data"
NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)

ROLE = "PhD STUDENT & RESEARCH ASSISTANT"
PLACE = "QUEST Center, Berlin Institute of Health at Charité"
MISSION = "I build tools to screen clinical trial reports for"
DETECTS = ("data sharing, reuse and", "CONSORT adherence.")
PAPER_TITLE = ("Supporting reanalysis and reuse", "of clinical trial data: a case study")
AUTHORS = ("Burgwinkel C, Chiam HC, Tai KH,", "et al., including")
REPOS = [  # file, title, description lines, languages, accent
    ("quest-pdf-tools", "quest-pdf-tools", ("Extract sections, tables and", "figures from scientific PDFs."), "Python", "#0c6b52"),
    ("scicitecheck", "SciCiteCheck", ("Check access to cited datasets", "across 16 repositories."), "Python, R", "#6a2c5b"),
    ("datathlon1", "datathlon1", ("Reproduce tables and figures", "from the CAO/ARO/AIO-04 trial."), "R, Quarto", "#d6920c"),
]

PAPER, INK, SOFT, RULE = "#eef1ee", "#14211d", "#3c4a45", "#d6deda"
GREEN, PLUM, AMBER = "#0c6b52", "#6a2c5b", "#f0b43c"
WIDTH, PHONE, GAP, RADIUS = 880, 400, 12, 14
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


def encoded(path):
    return base64.b64encode(path.read_bytes()).decode("ascii")


def font_css(keys):
    rules = []
    for key in keys:
        family, style, weight, name = FONTS[key]
        data = encoded(ROOT / "fonts" / f"{name}.woff2")
        rules.append(f"@font-face{{font-family:'{family}';font-style:{style};font-weight:{weight};"
                     f"src:url(data:font/woff2;base64,{data}) format('woff2')}}")
    return "\n".join(rules)


def font_notices(keys):
    # Keep the license with each image, including when downloaded on its own.
    notices = []
    for name, members in (("Newsreader", {"serif", "italic"}), ("IBMPlex", {"sans", "bold", "mono"})):
        if members.intersection(keys):
            notices.append((ROOT / "fonts" / f"OFL-{name}.txt").read_text(encoding="utf-8"))
    text = "\n".join(line.rstrip() for block in notices for line in block.splitlines())
    return escape(text, quote=False)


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
    styles = font_css(fonts) + "\n" + css.strip() + "\n@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    image = (f'<svg xmlns="{NS}" viewBox="0 0 {canvas:.2f} {height + below}" '
             f'width="{canvas:.2f}" height="{height + below}" role="img" aria-label="{escape(label)}">\n'
             f'<style>{styles}</style>\n{body}\n<metadata>\n{font_notices(fonts)}\n</metadata>\n</svg>\n')
    ET.fromstring(image)  # Catch malformed markup before overwriting a working card.
    (OUT / f"{name}.svg").write_bytes(image.encode("utf-8"))


def bento(name):
    """Export a pair of cards in two sizes. Inline the drawings so each animation
    runs directly on the shapes, even in SVG viewers that don't animate use.
    """
    source = ET.parse(DATA / f"{name}.svg").getroot()
    definitions = source.find("{*}defs")
    drawings = {g.attrib["id"]: g for g in definitions.findall("{*}g")}
    for drawing in drawings.values():
        definitions.remove(drawing)

    def markup(part):
        return ET.tostring(part, encoding="unicode").replace(f' xmlns="{NS}"', "").strip()

    for layout in source.findall("{*}svg"):
        for parent in list(layout.iter()):
            for i, child in enumerate(parent):
                if child.tag == f"{{{NS}}}use":
                    parent[i] = drawings[child.attrib["href"].removeprefix("#")]
        body = markup(definitions) + "\n" + "".join(markup(el) for el in layout)
        suffix = "-phone" if layout.attrib["id"] == "phone" else ""
        save(name + suffix, int(layout.attrib["width"]), int(layout.attrib["height"]), body,
             ["serif", "italic", "sans", "bold"], source.findtext("{*}title"), source.findtext("{*}style"))


def portrait():
    rows = (DATA / "portrait.txt").read_text(encoding="utf-8").splitlines()
    cols = max(map(len, rows))
    letters = "\n".join(
        f'<text x="0" y="{i * 4 + 3.4:.1f}" textLength="340" lengthAdjust="spacingAndGlyphs">'
        f'{escape(row.ljust(cols)).replace(" ", "&#160;")}</text>' for i, row in enumerate(rows))
    return f"""<defs>
<pattern id="grid" patternUnits="userSpaceOnUse" width="12" height="12"><circle r=".95" cx="4" cy="4" fill="{GREEN}" opacity=".28"/></pattern>
<linearGradient id="scan" x2="0" y2="1"><stop stop-color="#35ab86" stop-opacity="0"/><stop offset="1" stop-color="#58c59e" stop-opacity=".3"/></linearGradient>
</defs>
<circle cx="170" cy="193" r="152" fill="#d5e6db"/>
<circle cx="170" cy="193" r="165" fill="none" stroke="#90b5a3" stroke-width="1.2" stroke-dasharray="1 6"/>
<path d="M22 221v143h295V165c-8-72-75-128-148-128S24 94 22 174Z" fill="url(#grid)" opacity=".55"/>
<path d="M10 150h23m-11-11v22m280 96h25m-13-12v24" stroke="{GREEN}" stroke-width="1.8"/>
<circle r="5.6" cx="303" cy="95" fill="{AMBER}"/>
<g fill="#0d2820" stroke="#10291f" stroke-width=".28" font-size="4.65" {MONO} xml:space="preserve">{letters}</g>
<g class="scan" opacity="0"><path fill="url(#scan)" d="M23-47h294V0H23Z"/><path stroke="{GREEN}" stroke-width="2.6" d="M23 0h294"/></g>"""


def hero(phone):
    # QUEST wordmark from quest-bih/dashboard and consortium mark from share-ctd.eu.
    quest = encoded(ROOT / "logos" / "bih-quest.png")
    share = encoded(ROOT / "logos" / "share-ctd.png")
    css = """
.quest{mix-blend-mode:multiply}
.scan{animation:sweep 14s ease-in-out 1s infinite}
@keyframes sweep{0%{transform:translateY(-20px);opacity:0}3.5%,16.4%{opacity:.82}20%,100%{opacity:0;transform:translateY(410px)}}
"""
    if phone:
        width, height, size = PHONE, 416, 74.2
        face = 'x="219" y="37" width="172.4" height="199"'
        separator = "M21 236H379"
        wordmark = 'x="36" y="242" width="168" height="65.6"'
        logo = 'x="228" y="253" width="136" height="43.6"'
        dot_x, dot_y, radius = 25.5, 29.5, 4.3
        role_x, role_size, spacing = 39, 11.68, ".29"
        name_x, name_y, x, y = 18.6, 124, 21, 336
        lines = DETECTS
    else:
        width, height, size = WIDTH, 375, 94.8
        face = 'x="570" y="28" width="301" height="347"'
        separator = "M284 92V243"
        wordmark = 'x="314" y="80" width="242" height="94.4"'
        logo = 'x="337" y="179" width="196" height="62.5"'
        dot_x, dot_y, radius = 46, 49, 5.2
        role_x, role_size, spacing = 65.5, 14, ".77"
        name_x, name_y, x, y = 36, 152, 41, 295
        lines = [" ".join(DETECTS)]
    emphasis = f'{SERIF} font-style="italic" font-size="{22.48 if phone else 28.7}" letter-spacing="-.025em" fill="{GREEN}"'
    body = f"""{panel(width, height)}
<svg {face} overflow="hidden" viewBox="0 0 340 392">{portrait()}</svg>
<circle cx="{dot_x}" cy="{dot_y}" r="{radius + 3.3}" fill="{AMBER}" opacity=".2"/>
<circle cx="{dot_x}" cy="{dot_y}" r="{radius}" fill="{AMBER}"/>
<text x="{role_x}" y="{dot_y + role_size * .35:.1f}" {MONO} font-size="{role_size}" letter-spacing="{spacing}" fill="{GREEN}">{escape(ROLE)}</text>
<text x="{name_x}" y="{name_y}" {SERIF} font-size="{size}" letter-spacing="-.043em" fill="{INK}">Yazid</text>
<text x="{name_x}" y="{name_y + (.876 * size):.1f}" {SERIF} font-style="italic" font-size="{size}" letter-spacing="-.035em" fill="{GREEN}">Zalai</text>
<path d="{separator}" stroke="#c7d4cb" stroke-width="1.2"/>
<image class="quest" {wordmark} href="data:image/png;base64,{quest}"><title>BIH QUEST Center for Responsible Research</title></image>
<image {logo} href="data:image/png;base64,{share}"><title>SHARE-CTD</title></image>
<text x="{x}" y="{y}" {SANS} font-size="{15.48 if phone else 19.27}" fill="{INK}" letter-spacing="-.012em">{escape(MISSION)}</text>
{paragraph(lines, x, y + (30 if phone else 34), 24.5, emphasis)}"""
    save("hero-phone" if phone else "hero", width, height, body, ["serif", "italic", "sans", "mono"],
         f"Yazid Zalai. PhD student and research assistant, {PLACE}. {MISSION} {' '.join(DETECTS)}", css)


def checklist(phone):
    sections = json.loads((DATA / "consort-2025.json").read_text(encoding="utf-8"))
    names = {"Title and Abstract": "Title and abstract", "Open Science / Other Information": "Open science"}
    tags = {"2": "Registration", "3": "Protocol", "4": "Data sharing", "5a": "Funding", "5b": "Conflicts"}
    width, x0, left, y = (PHONE, 123, 19, 110) if phone else (WIDTH, 201, 33.5, 100)
    columns, gap, cell_h, space = (7, 4, 30, 9.5) if phone else (12, 5.6, 31.7, 7.2)
    inner = width - x0 - left
    cell_w = (inner + gap) / columns - gap
    out = []
    n = 0
    for section in sections:
        name = names.get(section["section"], section["section"])
        accent = name == "Open science"
        title = ["Title and", "abstract"] if phone and name == "Title and abstract" else [name]
        label = (f'{SANS} font-size="{14.6 if phone else 16.4}" letter-spacing="-.01em" '
                 f'font-weight="{600 if accent else 400}" fill="{GREEN if accent else SOFT}"')
        out.append(paragraph(title, left, y + (12 if len(title) > 1 else 21), 17, label))
        rows = 1
        for i, item in enumerate(section["items"]):
            num = item["num"]
            row, col = divmod(i, columns)
            x, w = x0 + col * (cell_w + gap), cell_w
            bg, fg, stroke = "#fff", INK, RULE
            number = escape(num)
            if accent:
                # The central data sharing item spans the full middle row on phones.
                if phone:
                    row, col = ((0, 0), (0, 1), (1, 0), (2, 0), (2, 1))[i]
                    x = x0 + col * (inner + gap) / 2
                    w = inner if num == "4" else (inner - gap) / 2
                else:
                    widths = [135, 112, 138, 119, 122]
                    x, w = x0 + sum(widths[:i]) + 5 * i, widths[i]
                bg, fg = (GREEN, "#fff") if num == "4" else ("#d7e8df", "#07543f")
                stroke = "none"
                number += (f'<tspan dx="5" {SANS} font-size="{12.9 if phone else 13.6}" '
                           f'font-weight="600" letter-spacing="-.02em">{tags[num]}</tspan>')
            rows = max(rows, row + 1)
            top = y + row * (cell_h + gap)
            out.append(f'<g class="item" style="--step:{n}"><title>{escape(num)} {escape(item["title"])}</title>'
                       f'<rect x="{x:.2f}" y="{top:.2f}" width="{w:.2f}" height="{cell_h}" rx="5.8" fill="{bg}" stroke="{stroke}"/>'
                       f'<text x="{x + w / 2:.2f}" y="{top + cell_h / 2 + 5:.2f}" text-anchor="middle" {MONO} '
                       f'font-size="{13.1 if phone else 14.3}" fill="{fg}">{number}</text></g>')
            n += 1
        y += max(rows * (cell_h + gap) - gap, len(title) * 16.5) + space
    height = round(y + (14 if phone else 24))
    css = """
.item{animation:review 13s ease-out calc(.45s + var(--step)*.075s) infinite}
@keyframes review{0%,6%,100%{transform:none}2%{transform:translateY(-1.6px)}}
"""
    body = f"""{panel(width, height)}
<text x="{left}" y="{46 if phone else 62}" {SERIF} font-size="{27.1 if phone else 36.8}" letter-spacing="-.036em" fill="{INK}">Was the trial <tspan font-style="italic" fill="{GREEN}">reported in full?</tspan></text>
<text x="{left if phone else width - left}" y="{75 if phone else 56}" text-anchor="{'start' if phone else 'end'}" {MONO} font-size="13.5" fill="{SOFT}">CONSORT 2025 · {n} checks</text>
<path d="M{left} {95 if phone else 86}H{width - left}" stroke="#cbd6ce"/>
{''.join(out)}"""
    save("checklist-phone" if phone else "checklist", width, height, body,
         ["serif", "italic", "sans", "bold", "mono"],
         f"The {n} CONSORT 2025 checks, grouped by section. Open science and data sharing are highlighted.", css)


def arrow(x, y, size, colour=GREEN):
    return (f'<path transform="translate({x} {y}) scale({size / 24:.3f})" d="M5 19 19 5M6 5h13v13" '
            f'fill="none" stroke="{colour}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')


def journal():
    rings = "".join(
        f'<ellipse cx="56" cy="85" rx="51" ry="16.5" transform="rotate({i * 7 - 46} 56 85)" '
        f'stroke="{"#ffeac9" if i % 3 == 0 else "#f8c460"}" stroke-width="1.25" fill="none"/>'
        for i in range(19))
    return f"""<g transform="rotate(-5 44 53)">
<defs><clipPath id="cover"><rect x="6" y="5" width="75" height="93" rx="3"/></clipPath></defs>
<rect x="6" y="8" width="76" height="94" rx="4" fill="#bad3c4" stroke="#548070"/>
<rect x="5" y="5" width="76" height="93" rx="3" fill="{GREEN}"/>
<path d="M10 5v93" stroke="#064836" stroke-width="2"/>
<text x="16" y="32" {SERIF} font-size="24" letter-spacing="-1" fill="#fffdf3">Trials</text>
<path d="M16 40h54" stroke="#9acaba"/>
<g clip-path="url(#cover)">{rings}</g></g>"""


def publication(phone):
    width, height, x = (PHONE, 157, 102) if phone else (WIDTH, 151, 140)
    offset = "translate(20 37) scale(.773)" if phone else "translate(26 21) scale(1.025)"
    title = PAPER_TITLE if phone else [" ".join(PAPER_TITLE)]
    author = AUTHORS if phone else [" ".join(AUTHORS)]
    authors = paragraph(author, x, 111, 19.6, f'{SANS} font-size="{14.5 if phone else 16}" fill="{SOFT}" letter-spacing="-.012em"')
    authors = authors.removesuffix("</text>") + ' <tspan font-weight="600">Zalai Y</tspan>.</text>'
    head = f'{SANS} font-size="{18.35 if phone else 21.55}" letter-spacing="-.02em" font-weight="600" fill="{INK}"'
    body = f"""{panel(width, height)}
<g transform="{offset}">{journal()}</g>
<text x="{x}" y="{31.5 if phone else 51}" {SANS} fill="{GREEN}" font-size="{12.7 if phone else 15.6}"><tspan font-weight="600">Trials</tspan>  ·  2026  ·  Volume 27, Article 351</text>
{paragraph(title, x, 61 if phone else 82, 23, head)}
{authors}
{arrow(361, 17, 21) if phone else arrow(829, 24, 25.5)}"""
    save("publication-phone" if phone else "publication", width, height, body, ["serif", "sans", "bold"],
         f"{' '.join(PAPER_TITLE)}. {' '.join(AUTHORS)} Zalai Y. Trials 2026, 27, article 351.")


def repo_art(i):
    """Illustrations share a 240 by 63 canvas across the two card sizes."""
    if i == 0:
        css = """
.beam{animation:search 8.5s ease-in-out 1s infinite}
@keyframes search{0%{opacity:0;transform:translateX(0)}5%,29%{opacity:.9}34%,100%{opacity:0;transform:translateX(239px)}}
"""
        cells = "".join(f'<rect x="{177 + k % 3 * 19}" y="{13 + k // 3 * 13}" width="15.5" height="10" '
                        f'rx="1.3" fill="{GREEN}" opacity="{.82 if k < 3 else .4}"/>' for k in range(9))
        return f"""<g fill="#deeae2" stroke="{GREEN}" stroke-width="1.7">
<rect x="1" y="4" width="88" height="55" rx="5"/>
<rect x="99" y="4" width="60" height="55" rx="5"/>
<rect x="169" y="4" width="70" height="55" rx="5"/></g>
<path d="M12 16h52M12 27h66M12 37h59M12 47h38" stroke="{GREEN}" stroke-width="4" stroke-linecap="round" opacity=".69"/>
<path d="m106 49 13-21 10 12 10-16 13 25Z" fill="#62a390"/><circle cx="117" cy="19" r="4.4" fill="#d79a2f"/>
{cells}<path class="beam" d="M0 0v63" stroke="#eba52c" stroke-width="3" opacity="0"/>""", css
    if i == 1:
        css = """
.lookup{animation:search 8.5s ease-out calc(.48s + .135s * var(--n)) infinite}
@keyframes search{0%,9%,100%{transform:none}4%{transform:scale(1.28)}}
"""
        dots = "".join(
            f'<g transform="translate({12 + 30.8 * (k % 8):.1f} {16 if k < 8 else 47})">'
            f'<g class="lookup" style="--n:{k}"><circle r="8.6" fill="#fff" stroke="{PLUM}" stroke-width="2"/>'
            f'<circle r="4.5" fill="{PLUM}"/></g></g>' for k in range(16))
        return f"""<path d="M12 16h216v31H12Z M12 47 74 16 136 47 197 16" stroke="#af84a4" stroke-width="1.4" stroke-dasharray="2 4" fill="none"/>
{dots}<g transform="translate(136 16)"><circle r="13.5" fill="{PLUM}"/>
<path d="m-6 0 4 4 8-8" stroke="#fff" fill="none" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"/></g>""", css
    css = """
.bar{transform-box:fill-box;transform-origin:bottom;animation:lift 8.5s ease-in-out calc(1s + .16s * var(--n)) infinite}
@keyframes lift{0%,19%,100%{transform:none}9%{transform:scaleY(.66)}}
"""
    bars = "".join(
        f'<rect class="bar" style="--n:{k}" x="{5 + k * 26.2:.1f}" y="{59 - h}" width="19" height="{h}" '
        f'fill="{AMBER}" stroke="{INK}" rx="2.2" stroke-width="1.5"/>'
        for k, h in enumerate((22, 38, 30, 51, 43, 35, 54, 24, 41)))
    return (f'<path d="M0 12h240M0 35h240" stroke="#a9b5b0" stroke-dasharray="2.5 4.2"/>'
            f'{bars}<path d="M0 59h240" stroke="{INK}" stroke-width="1.6"/>'), css


def repo(i, phone):
    name, title, lines, languages, tone = REPOS[i]
    art, css = repo_art(i)
    width, height, x = (PHONE, 134, 136.5) if phone else (THIRD, 236, 23.4)
    offset = "translate(19 54) scale(.417)" if phone else "translate(23.4 21.3) scale(.994)"
    line = "" if phone else f'<path d="M23 188H262" stroke="{RULE}"/>'
    desc = f'{SANS} font-size="{16.2 if phone else 16}" fill="{SOFT}" letter-spacing="-.012em"'
    body = f"""{panel(width, height)}
<g transform="{offset}">{art}</g>
<text x="{x}" y="{36 if phone else 116}" {SANS} font-size="{18.8 if phone else 20.1}" font-weight="600" letter-spacing="-.02em" fill="{INK}">{escape(title)}</text>
{arrow(361, 20, 20, SOFT) if phone else arrow(240, 99, 21, SOFT)}
{paragraph(lines, x, 62 if phone else 147.5, 22, desc)}
{line}<circle cx="{x + 5}" cy="{107 if phone else 207}" r="5" fill="{tone}"/>
<text x="{x + 18}" y="{112 if phone else 212}" {MONO} font-size="{13.6 if phone else 14}" fill="#465953">{escape(languages)}</text>"""
    save(f"repo-{name}" + ("-phone" if phone else ""), width, height, body, ["sans", "bold", "mono"],
         f"{title}. {' '.join(lines)} {languages}.", css, column=None if phone else i, below=GAP if phone else 0)


def heading(name, plain, italic, phone):
    width, height, size = (PHONE, 57, 28.4) if phone else (WIDTH, 65, 35.6)
    for theme, colour in (("light", INK), ("dark", "#e6edf3")):
        body = (f'<text x="1.5" y="{40 if phone else 45}" {SERIF} font-size="{size}" letter-spacing="-.026em" fill="{colour}">'
                f'{escape(plain)} <tspan font-style="italic">{escape(italic)}</tspan></text>')
        save(f"title-{name}-{theme}" + ("-phone" if phone else ""), width, height, body,
             ["serif", "italic"], f"{plain} {italic}", below=0)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    bento("focus")
    bento("connect")
    for phone in (False, True):
        hero(phone)
        checklist(phone)
        publication(phone)
        for i in range(len(REPOS)):
            repo(i, phone)
        heading("published", "Published", "work", phone)
        heading("code", "Open", "research code", phone)
    for f in sorted(OUT.glob("*.svg")):
        print(f"{f.name:36} {f.stat().st_size // 1024} KB")
