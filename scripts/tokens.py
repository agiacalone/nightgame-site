#!/usr/bin/env python3
"""Write _data/tokens.json: the shared palettes as Night Game wears them.

    scripts/tokens.py [PALETTES]          # default: ../../ghost-os/dev/crates/ui/palettes.ron
    scripts/tokens.py --ref v0.21.0 [REPO] # the file at a tag of Ghost OS's repository

The palettes are Ghost OS's (crates/ui/palettes.ron), the colours all of
Anthony's games share. The site draws with nine roles of each: the
ground, labels, values, faint text, frames, red (the palette's warning
colour), blue (its silent-running blue), caution, and the accent (its
`own` colour, the home club's green in Under the Lights). This
writes each palette in those roles as design tokens in the W3C Design
Tokens Community Group's format, the same shape as Ghost Boat's
docs/tokens.json, with Under the Lights, Night Game's own, first. Jekyll
reads the file when it builds the site, and the stylesheet takes Under
the Lights' colours from it.

Each palette's description is its name; the comments in palettes.ron stay the engine's.
"""
import argparse
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
DEFAULT = os.path.join(SITE, "..", "..", "ghost-os", "dev", "crates", "ui", "palettes.ron")

# The site's roles: (token name, the palette's field, its fallback when the
# palette leaves it out, as Ghost OS's parser gives it, and what it is for,
# in the words of Ghost OS's `Theme`).
ROLES = [
    ("bg", "bg", None, "Ground: the screen behind everything."),
    ("label", "label", None, "Labels: names and titles, what a thing is."),
    ("value", "value", None, "Values: what a thing holds, the text that matters most."),
    ("faint", "faint", None, "Faint: what can be passed over: hints, keys, empty places."),
    ("frame", "frame", None, "Frames: the windows' borders."),
    ("red", "warning", None, "Red: the alarms, and what has gone wrong."),
    ("blue", "cond_blue", "#4fa8ff", "Blue: the log's hits, steals and run marks."),
    ("caution", "caution", None, "Caution: what needs the eye now: the keys, the bell."),
    ("accent", "own", None, "Accent: the palette's own-side colour, the outfield grass in Under the Lights."),
]

HOUSE = "Under the Lights"


def read(args):
    if args.ref:
        repo = args.source or os.path.join(SITE, "..", "..", "ghost-os", "dev")
        return subprocess.run(["git", "-C", repo, "show", f"{args.ref}:crates/ui/palettes.ron"],
                              check=True, capture_output=True, text=True).stdout
    with open(args.source or DEFAULT, encoding="utf-8") as f:
        return f.read()


def palettes(text):
    """Each palette: its fields and the comment above it."""
    out = []
    comment = []
    block = None
    for line in text.splitlines():
        s = line.strip()
        if block is None:
            if s.startswith("//"):
                comment.append(s[2:].strip())
            elif s == "(" and comment is not None:
                block = {}
            elif s and not s.startswith(("[", "]", "(", ")")):
                comment = []
            continue
        if s.startswith("),") or s == ")":
            out.append((block, " ".join(comment).strip()))
            block, comment = None, []
            continue
        m = re.match(r'(\w+):\s*"([^"]*)"', s)
        if m:
            block[m.group(1)] = m.group(2)
    return [(p, c) for p, c in out if "name" in p]


def kebab(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def colour(hexs, description):
    h = hexs.lower()
    comps = [round(int(h[i:i + 2], 16) / 255, 4) for i in (1, 3, 5)]
    return {"$type": "color",
            "$value": {"colorSpace": "srgb", "components": comps, "hex": h},
            "$description": description}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("source", nargs="?", help="palettes.ron, or with --ref the Ghost OS repository")
    ap.add_argument("--ref", help="a tag or branch of Ghost OS to read palettes.ron from")
    ap.add_argument("--out", default=os.path.join(SITE, "_data", "tokens.json"))
    args = ap.parse_args()
    found = palettes(read(args))
    if not any(p["name"] == HOUSE for p, _ in found):
        sys.exit(f"tokens.py: no palette named {HOUSE}")
    found.sort(key=lambda pc: pc[0]["name"] != HOUSE)
    doc = {"$description": "The palettes all of Anthony's games share, from Ghost OS's crates/ui/palettes.ron, "
                           "in the nine roles the site draws with; Under the Lights, Night Game's own, first. "
                           "Written by scripts/tokens.py."}
    for p, comment in found:
        # The palette's name only: its comment in palettes.ron is the engine's
        # own note, with dates and the names of games not yet announced, and
        # the public site shows neither.
        entry = {"$description": p["name"],
                 "$extensions": {"org.night-game": {"name": p["name"], "group": p.get("group", "")}}}
        for token, field, fallback, words in ROLES:
            v = p.get(field) or fallback or (p["value"] if field == "ready" else None)
            if not v:
                sys.exit(f"tokens.py: {p['name']} has no {field}")
            entry[token] = colour(v, words)
        doc[kebab(p["name"])] = entry
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"{args.out}: {len(found)} palettes, {HOUSE} first", file=sys.stderr)


if __name__ == "__main__":
    main()
