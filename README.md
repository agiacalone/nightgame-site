# NIGHT GAME

*Every game is a night game.*

[![Night Game's radio screen in the bottom of the 8th: the line score, Comets 9, Riveters 7, and the call, in navy, chalk and infield dirt](assets/social.png)](https://night-game.org)

*The game's own radio screen, as the website shows it.*

*Out of uniform:* Night Game is a baseball simulation for your terminal. It plays a full game, pitch by pitch, under the current major-league rules, and you manage one club from the bench, with the players' true ratings hidden. It is set in the universe of [Ghost Boat](https://ghost-boat.com). Night Game is in development, under a working title, and not yet for sale.

This repository is the website, [night-game.org](https://night-game.org). [night-game.net](https://night-game.net) redirects here from its own repository, `night-game-net`.

## What is here

The site is built by GitHub Pages with Jekyll, with no theme: it draws its own console, in Night Game's Under the Lights colours. It is a sibling of [ghost-boat.com](https://ghost-boat.com) and [dog-watch.net](https://dog-watch.net), and its scripts are Dog Watch's site's, made over for Night Game.

| Path | What it is |
|---|---|
| `index.html` | The home page: notes from the press box |
| `manual.md`, `licence.md` | Papers copied from the game by `scripts/refresh-from-game.sh` |
| `roadmap.md`, `accessibility.md` | Papers written for players by hand |
| `records/` | One game's records (seed 2026) exactly as `nightgame --records` writes them: CSV, Markdown, gemtext and the printable HTML cards |
| `_config.yml` | The tagline, in `description`, and the only copy of it |
| `_data/tokens.json` | The shared palettes as design tokens, Under the Lights first; the stylesheet takes its colours from them |
| `_data/screens.json` | Each of the game's screens on the site: which frame, the crop, its description and its caption |
| `_includes/screens/` | The screens as HTML text, written by `scripts/screens.py`, and the screen-reader session (`reader.html`) |
| `assets/fonts/` | JetBrains Mono, served from the site, under the SIL Open Font License (`OFL.txt`) |
| `assets/social.png` | The link-preview picture, made by `scripts/social.sh` |
| `CNAME` | `night-game.org` |

### The scripts

| Script | What it does |
|---|---|
| `scripts/refresh-from-game.sh REF` | Brings the papers, screens, records and colours up to a branch or tag of the game (at `../dev`). Runs the next two. |
| `scripts/game-dump.sh REF` | Builds the game at `REF` in a scratch folder, plays the scenes in `scripts/scenes/`, writes each shot's cells, and runs the built game for `--records` and a `--screen-reader` session. `HOME` and the XDG folders point into the scratch folder, so no player's logbook or settings are touched. |
| `scripts/screens.py` | Turns those cells into HTML text, coloured from the game's own 24-bit colours. |
| `scripts/tokens.py` | Writes `_data/tokens.json` from Ghost OS's `crates/ui/palettes.ron`. |
| `scripts/social.sh` | Photographs the top of the radio screen for `assets/social.png`, with a headless Chromium on 127.0.0.1. |
| `scripts/pngs.sh OUTDIR NAME...` | Photographs screens as PNG pictures in the site's own stylesheet, for places that cannot show the HTML screens. |
| `scripts/check.py` | Checks the built site offline: internal links and anchors, headings, landmarks, labels and alt text, and the stylesheet's contrast. |

`scripts/dump.rs` is the piece `game-dump.sh` adds to the scratch copy of the game; it says how a scene is written. The game's own repository is never changed.

## Keeping the site in step

At each release of the game:

1. **Refresh.** `scripts/refresh-from-game.sh v0.3.0` (a tag or a branch). It copies the manual (the README, which the game shows on F1) and the licence, cleaned of version numbers, dates, attributions and links into the game's private repository; writes seed 2026's records; draws every screen again; and takes the palettes at the Ghost OS tag the game pins.
2. **Look at every screen.** A change to the engine or its generator plays seed 2026 differently, and every moment moves. Read the frames' `.txt` copies in the scratch folder, adjust each scene's `at` point in `scripts/scenes/`, then each description and caption in `_data/screens.json`, and the quotes in the home page's *From the booth*, which must say what the game says.
3. **Move the roadmap on.** In `roadmap.md`, the lines under *On trials* fold into *In the game*; the next release's lines take their place, from the changelog's *Unreleased* section; *Coming next* follows the game's `docs/roadmap.md`. Short lines, no version numbers or dates.
4. **Check the hand-written papers** (`accessibility.md`) and the home page against the game's README. They describe only what the build does; only the roadmap looks ahead.
5. **Build and check.** `docker run --rm -v "$PWD":/srv/jekyll jekyll/jekyll:4.2.2 jekyll build`, then `scripts/check.py`, then `scripts/social.sh`.

---

*Written up in the press box, by order of [RADM A. Giacalone](https://github.com/agiacalone), COMGHOSTFLT. Correspondence: [command@ghost-boat.net](mailto:command@ghost-boat.net).*
