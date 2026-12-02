#!/usr/bin/env python3
"""Turn the game's frames into HTML text: _includes/screens/NAME.html.

    scripts/screens.py [FRAMES]     # default: the folder game-dump.sh wrote

Each shot in _data/screens.json names a frame (FRAMES/FRAME.json, one
screen's cells as scripts/dump.rs wrote them from the game's own drawing),
an optional crop [x0, y0, x1, y1) and a description. Each becomes a <pre>
of real characters: runs of cells with one style become one <span>,
coloured inline from the frame's own 24-bit colours, so the text stays
crisp at any size, can be searched and copied, and costs a few kilobytes.

- A cell in the terminal's own colours takes the theme's ground and ink;
  in a monochrome shot ("mono": true), a plain terminal's grey on black.
- Bold is bold, dim is the ink mixed halfway to the ground, reverse swaps
  ink and ground, underline is underlined.
- Block glyphs (the wordmark's half blocks, the table's edge) are painted
  by a CSS gradient rather than drawn, so rows meet with no seam; each
  styled run is a block one line tall (the site's .screen span rule).
  The glyph stays in the text, transparent, so a copy keeps it.
- A glyph the site's font lacks (JetBrains Mono has no suits or braille)
  goes in <span class="g">, which the stylesheet sets one cell wide, so
  the rest of its line stays on the grid.

A shot marked "hidden" is decoration with its words elsewhere (the title
art, whose text label is on its frame) and gets aria-hidden; every other
shot is role="img" with its description as its label, and its caption
goes under it on the page.
"""
import html
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
WORK = os.environ.get("NG_WORK") or os.path.join(os.environ.get("TMPDIR", "/tmp"), "nightgame-site-work")

# The orders game-dump.sh types in the screen-reader session, in turn.
ORDERS = ["time 16", "look", "quit"]

MONO_BG = "#0c0c0c"
MONO_INK = "#c8c8c8"

# Ratatui's modifier bits.
BOLD, DIM, ITALIC, UNDERLINED, REVERSED, HIDDEN = 1, 2, 4, 8, 64, 128

# JetBrains Mono's character set (fc-query on JetBrainsMono-Regular.otf,
# version 2.304, the file in assets/fonts), the ranges the screens use.
COVERED = [(0x20, 0x7E), (0xA0, 0x17F), (0x2010, 0x203F), (0x2190, 0x2199),
           (0x2300, 0x23FE), (0x2500, 0x25A1), (0x25AA, 0x25AB), (0x25B2, 0x25CC),
           (0x25CE, 0x25CF), (0x25D4, 0x25D5), (0x25E6, 0x25EB), (0x25EF, 0x25EF)]

# Block glyph -> how its ink fills the cell (gradient direction, and
# whether the ink takes the first half). None is all ink.
BLOCKS = {
    "▀": ("to bottom", True),   # upper half
    "▄": ("to bottom", False),  # lower half
    "▌": ("to right", True),    # left half
    "▐": ("to right", False),   # right half
    "█": None,                  # full
}


def covered(ch):
    o = ord(ch)
    return any(a <= o <= b for a, b in COVERED)


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def hexc(c):
    return "#%02x%02x%02x" % c


def mix(a, b, t=0.5):
    a, b = rgb(a), rgb(b)
    return hexc(tuple(round(x + (y - x) * t) for x, y in zip(a, b)))


def text_html(t):
    return "".join(html.escape(c) if covered(c) else f'<span class="g">{html.escape(c)}</span>' for c in t)


def resolve(cell, ground, ink):
    """A cell's ink, ground, bold and underline after its modifiers."""
    sym, fg, bg, mods = cell
    fg = fg if isinstance(fg, str) and fg.startswith("#") else ink
    bg = bg if isinstance(bg, str) and bg.startswith("#") else ground
    if mods & REVERSED:
        fg, bg = bg, fg
    if mods & DIM:
        fg = mix(fg, bg)
    if mods & HIDDEN:
        fg = bg
    return sym, fg, bg, bool(mods & BOLD), bool(mods & UNDERLINED)


def render(frame, shot):
    mono = shot.get("mono", False)
    ground = MONO_BG if mono or not frame.get("bg") else frame["bg"]
    ink = MONO_INK if mono or not isinstance(frame.get("value"), str) else frame["value"]
    rows = frame["rows"]
    x0, y0, x1, y1 = shot.get("crop") or (0, 0, frame["w"], frame["h"])
    lines = []
    for y in range(y0, y1):
        runs = []  # [style key, text]
        for x in range(x0, x1):
            sym, fg, bg, bold, under = resolve(rows[y][x], ground, ink)
            if sym == "":  # the second half of a wide character
                continue
            block = sym if sym in BLOCKS else None
            key = (fg, bg, bold, under, block)
            # A space shows only its ground: it joins the run before it
            # whatever that run's ink, if the ground is the same.
            plain_space = sym == " " and not under and block is None
            if plain_space and runs and runs[-1][0][1] == bg and runs[-1][0][4] is None and not runs[-1][0][3]:
                runs[-1][1] += sym
            elif runs and runs[-1][0] == key:
                runs[-1][1] += sym
            else:
                runs.append([key, sym])
        out = []
        for (fg, bg, bold, under, block), t in runs:
            css = []
            if block is not None:
                shape = BLOCKS[block]
                if shape is None:
                    css.append(f"background:{fg}")
                else:
                    way, first = shape
                    a, b = (fg, bg) if first else (bg, fg)
                    css.append(f"background:linear-gradient({way},{a} 50%,{b} 50%)")
                css.append("color:transparent")
            else:
                if fg != ink:
                    css.append(f"color:{fg}")
                if bg != ground:
                    css.append(f"background:{bg}")
            if bold:
                css.append("font-weight:700")
            if under:
                css.append("text-decoration:underline")
            body = html.escape(t) if block is not None else text_html(t)
            if css:
                out.append(f'<span style="{";".join(css)}">{body}</span>')
            else:
                out.append(body)
        lines.append("".join(out))
    cols = x1 - x0
    attrs = f'class="screen" style="--cols:{cols};background:{ground};color:{ink}"'
    if shot.get("hidden"):
        attrs += ' aria-hidden="true"'
    else:
        attrs += f' role="img" tabindex="0" aria-label="{html.escape(shot["alt"], quote=True)}"'
    return f"<pre {attrs}>" + "\n".join(lines) + "</pre>\n"


def main():
    frames = sys.argv[1] if len(sys.argv) > 1 else os.path.join(WORK, "out")
    with open(os.path.join(SITE, "_data", "screens.json"), encoding="utf-8") as f:
        shots = json.load(f)
    out_dir = os.path.join(SITE, "_includes", "screens")
    os.makedirs(out_dir, exist_ok=True)
    for shot in shots:
        with open(os.path.join(frames, shot["frame"] + ".json"), encoding="utf-8") as f:
            frame = json.load(f)
        page = render(frame, shot)
        with open(os.path.join(out_dir, shot["name"] + ".html"), "w", encoding="utf-8") as f:
            f.write(page)
        print(f"{shot['name']}: {len(page) // 1024} KB", file=sys.stderr)
    # The screen-reader session, as the game said it (game-dump.sh's
    # reader.txt). The orders typed are not echoed, so each prompt that
    # carries an answer takes the next of ORDERS, the lines game-dump.sh
    # typed; an empty prompt is the game waiting, and is left out. The
    # session is cut after the answer to `look`.
    said = os.path.join(frames, "reader.txt")
    if os.path.exists(said):
        orders = list(ORDERS)
        lines = []
        for raw in open(said, encoding="utf-8").read().splitlines():
            if raw.startswith("Order:"):
                answer = raw[len("Order:"):].strip()
                if not answer or not orders:
                    continue
                typed = orders.pop(0)
                lines.append(f'<span class="you">Order: {html.escape(typed)}</span>')
                lines.append(html.escape(answer))
                if typed == "look":
                    break
            else:
                lines.append(html.escape(raw))
        with open(os.path.join(out_dir, "reader.html"), "w", encoding="utf-8") as f:
            f.write('<pre class="transcript">' + "\n".join(lines) + "</pre>\n")

if __name__ == "__main__":
    main()
