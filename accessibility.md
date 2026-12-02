---
title: Accessibility
summary: What works in Night Game today for players who listen rather than look, and what does not.
---

# Accessibility

*Baseball has been a game people listen to for a hundred years. Night Game is built to be one too. This page says what works today and what does not.*

## By ear

- **The screen-reader mode.** `nightgame --screen-reader` draws no screen. It prints the call one line at a time, for your own screen reader to say, and takes orders at a plain `Order:` prompt. Every bench-line order works there. `look` says the situation, `score` the score, `time` the inning and how long the game has run, `again` the last thing said, and `log 12` the last twelve lines.
- **Speech.** In the full screen, `s` turns on the computer's own voice: `spd-say` on Linux, `say` on a Mac. It says each line of the call, each answer to an order, and the row chosen in a menu, the box score or the Options page. Any key cuts it short, and `F2` or `Ctrl-R` says the last thing again.
- **No faster than speech.** While the voice speaks, the call waits for it, ten seconds at most at a stretch. The call never runs ahead of what you have heard.
- **The pace is yours.** `Space` pauses the call, and `+` and `-` set its speed, from `x1`, a line every second and a half, to `x16`.

## By eye

- **38 colour themes**, dark and light, each with its contrast figures and its look to players with colour-vision deficiencies worked out. Under 256 colours, text that would fall below 3:1 against its ground takes the nearest colour that does not, and the two clubs and the alarms never share a colour.
- **Standard symbols by default.** Nerd Font icons are an option, off until you turn them on, so every screen draws with symbols any font has and a screen reader can say.
- **80 columns by 24 rows** is enough for every screen. On a small screen the windows give way in a set order.

## By hand

The keyboard does everything. Menus also take a click. The keys are Ghost Boat's, as in every game on Ghost OS: `Space` pauses, `Enter` acts, `:` gives an order, `?` is help, `F1` the manual.

## What does not work yet

- **The screen-reader mode ends with the game.** It has no box score or cards. `--records` writes both clubs' records as Markdown and HTML, which a screen reader reads well, and `--headless` prints the call and the box score as plain text.
- **The screen-reader mode has no Options page.** Set the voice there with `--voice-speed` and `--voice-pitch`.
- **Speech plays on the computer the game runs on.** Over SSH it speaks on the server.
- **The webcast and the dugout are drawn for the eye.** `look` and the call carry the same facts.

Tell us what gets in your way: [command@ghost-boat.net](mailto:command@ghost-boat.net).
