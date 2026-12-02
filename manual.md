---
title: "The manual"
summary: "Every flag, key and order in Night Game: the manual the game shows on F1."
---

# Night Game

This is a text-mode baseball simulation. It plays one full game, pitch by pitch, with true player ratings hidden from the screens and the current MLB rules, and you manage one club from the bench.

The program is `nightgame`, and it takes these flags:

- `--seed N` sets the seed. The same seed plays the same game. Without it, the seed comes from the clock.
- `--data DIR` reads the data files from `DIR`. Without it, the program uses `data/` if that folder exists, and the data built into the program if not.
- `--manage away|home|none` picks your seat as manager in the live game: the visiting club, the home club, or neither, with the computer managing both. The default is `home`. The club in your seat takes your orders from the bench line, described below. The computer manages the other club.
- `--bell` turns the terminal bell on for this game. It is off by default; the `a` key and the Options page turn it on for later games too, kept in `bell` in the config folder. The game sends only the bell character, and your terminal decides what that does: a tone, a flash, a mark on the tmux window, or nothing. It rings when the manager is wanted: the other club changes pitchers, your pitcher turns Tiring or Spent, a reliever you warmed is Ready, or the game ends. It rings at most once for each decision point and never while paused. With `--manage none` it rings only at the end of the game.
- `--nerd-fonts on|off` turns the Nerd Font icons on or off, and keeps the choice for later games. They are off until you turn them on, because a terminal cannot tell the game which font it has. With them off, every screen uses standard symbols that any font draws and a screen reader can say. With them on, the title row shows an icon for the radio, the webcast and the dugout, and the run marks, the bell and the pause take Nerd Font icons. The bases and the outs keep their standard diamonds and dots either way. The choice is kept in `nerd-fonts`, in `$XDG_CONFIG_HOME/nightgame/` or `~/.config/nightgame/`.
- `--colors 24bit|256` (or `--colours`) sets the colour depth of the radio screen, and keeps the choice for later games in `colours` in the same folder. Without it, the game uses the last choice, and with none it asks the terminal, as Ghost Boat does: `COLORTERM` set to `truecolor` or `24bit`, a `TERM` that names a 24-bit terminal, `LC_TERMINAL` set to `iTerm2`, or a known `TERM_PROGRAM` means 24-bit colour, and anything else means 256. SSH passes `COLORTERM` along only when both ends allow it, and mosh never does, so over either you may need `--colors 24bit` once. In 256 colours, each theme colour becomes its nearest xterm colour, with two exceptions: text that would fall below 3:1 against the background takes the nearest colour that does not, and the two clubs and the alarms never share a colour. The HTML cards keep their full colours.
- `--screen-reader` plays the live game in plain lines of text, with no screen drawn, for your own screen reader. See "The screen-reader mode" below.
- `--speak` turns speech on for this game: the computer's own voice says the call. See "Speech" below.
- `--voice-speed N` and `--voice-pitch N` set the voice's speed and pitch, each a whole number from -100 to 100, 0 being the computer's own. Each is kept for later games, in `voice-speed` and `voice-pitch` in the config folder.
- `--headless` prints the radio call and the box score of one game, instead of playing it on the radio screen. It always uses the standard symbols, as `--cards` and `--records` do, because it writes to a file or a pipe rather than a screen.
- `--survey N` plays `N` games from the seed (1 if `--seed` is not given) and prints the run environment they produced.
- `--season-survey N` plays the last seasons of both clubs in each of `N` games from the seed (1 if `--seed` is not given), and prints their totals beside MLB's.
- `--cards` prints every player's card for one game: both clubs' lineups, benches, rotations and bullpens. A card shows the player's details, the line from today's game and the last season.
- `--export DIR` plays a game and writes it as five CSV files in `DIR`, in the form the `mlb-game-report` skill writes, so that `mlb-announcer-1930s` can voice it.
- `--records DIR` plays a game and writes both clubs' records into `DIR`, which it creates if needed: `clubs.csv`, `players.csv`, `batting.csv` and `pitching.csv`, then `club-<abbr>.md`, `club-<abbr>.gmi` and `cards-<abbr>.html` for each club. The `.gmi` page is the Markdown page in gemtext, for a Gemini capsule, with each table as aligned columns. The HTML page holds one baseball card for each player, front beside back, and prints at card size. It needs no network. Night Game replaces only its own earlier files: a file it did not write stops the run, and nothing is written. A `.night-game` file in `DIR` lists the CSV files it wrote.
- `--theme NAME` picks a theme by name, in any case, for this run. It sets the colours of the HTML cards and the starting theme of the radio screen. Without it, the radio screen wears the theme last kept with `T` or the Options page, in `theme` in the config folder. An unknown name exits with code 2 and lists the names.
- `--help` prints the usage line.

Without `--headless`, `--survey`, `--season-survey`, `--cards`, `--export` or `--records`, the game plays live on the radio screen, pitch by pitch, one line of the call every 1.5 seconds. The game goes no faster than its call, and waits while the call is paused. The call reads as a scorebook log, and the design notes list the codes. The screen needs a terminal of 80×24 or larger. The title row shows the inning and the count, as in "game 7 · Top 1st · 1-0", so the game reads at a glance from another pane. The call stands in its own window, and beside it are two more:

- **Situation**: the inning, the outs and the count, and the diamond with each runner named beside it.
- **Matchup**: the batter against the pitcher, facts only. The batter bats from the left (L), the right (R) or both sides (S), with today's line and last season's average, on-base and slugging. The pitcher throws left or right, with the pitches so far and today's line. Beside the pitch count stands the pitching coach's word for the pitcher: Fresh, Tiring or Spent. The webcast's pitcher column shows it too.

On a small screen the windows give way in a set order: Matchup first, then Situation. All three fit at 80×24.

The keys are Ghost Boat's, as in every game on Ghost OS, so a player who knows one knows the others. There are no vim keys: the arrow keys move, and letters are commands. The key bar at the foot shows the keys that work now; when they do not all fit, the least needed give way, and `M` lists every one. The keys:

- `Space` pauses and resumes.
- `Enter` acts on what is chosen: on the box score it opens the chosen player's card. On the call, where nothing is chosen, it opens the bench line.
- `:` opens the bench line, where you type an order. `Enter` sends it and `Esc` closes the line. The left and right arrows move along the line, `Home` and `End` jump to its ends, `Backspace` takes back the letter before the cursor and `Delete` the one under it, and the up and down arrows bring back the orders you gave before. `Space` and `q` type their letters while the line is open.
- `l` opens the whole log over the screen: every line of the call heard so far, each with its time on the air, the newest at the foot. The arrow keys, Page Up, Page Down, Home and End scroll it, and `l` or `Esc` closes it.
- `M` opens a menu of every action that works now, each with its key. The arrow keys choose, and `Enter`, the row's number or a click does it. `Esc` closes it.
- `?` opens the help, which lists the orders and the keys. The up and down arrows scroll it, `h` opens the manual, and `Esc` or `?` closes it.
- `F1` opens the manual: this README, in a window. The arrow keys, Page Up and Page Down scroll it, `Tab` steps through its parts, and `Esc` closes it.
- `T` opens the theme menu over the screen. The arrow keys show each theme, Page Up and Page Down jump a group, and `Enter`, a number or a click keeps it, for later games too. `Esc` or `q` puts the old one back.
- `q` opens the menu: carry on, stop the game here, or the Options page. After the game, its second row leaves Night Game. `Esc` or `q` closes the menu. The call waits while this menu, the Options page, the `M` menu, the theme menu, the log or the manual is open. See "Options" below.
- `a` turns the terminal bell on or off, and keeps the choice for later games. While it is on, the title row shows the word `bell`. In the bench line, `a` types its letter.
- `n` turns the Nerd Font icons on or off on any page, says which on the hint line, and keeps the choice for later games, as `--nerd-fonts` does. In the bench line, `n` types its letter.
- `s` turns speech on or off, says which on the hint line, and keeps the choice for later games, in `speech` in the config folder.
- `F2` or `Ctrl-R` says the last thing again, when speech is on. Both work on any page and while an order is typed.
- `+` plays faster, `-` slower, and `=` goes back to `x1`.
- `b` shows the box score after the final out, or after the game is stopped, with a row chosen. The up and down arrows move the choice a row, and Page Up and Page Down a page. The left arrow moves it to the visiting club, and the right arrow to the home club. `b` or `Esc` goes back to the call.
- A card opens on its front. `f` flips it to the back, which holds today's line and last season, and back again. `Esc`, `Enter` or `b` goes back to the box score from either side.
- `c` takes the bench coach's suggestion into the bench line, to edit and send. The coach suggests only once the call has said what led to the decision point, and a `c` pressed before then takes the suggestion when it comes. With no suggestion standing, it does nothing.
- `v` switches between the radio view and the webcast view.
- `d` opens the dugout from the call page, during the game or after it. For each club it shows the pitcher with the pitch count and the coach's word, where the infield plays (normal, in, or at double-play depth), the bench with each player's number and position, the bullpen with each reliever's readiness (Cold, Warming or Ready) and the closer and setup relievers marked, and the players who have left the game. Your club comes first. `d` or `Esc` goes back to the call.
- `B` (Shift-B) confirms a pitching change. Any other key cancels it, and `q` cancels it and opens the menu.
- `Ctrl-C` leaves at once. `Esc` never quits.

The bench line takes these orders. A name is the player's family name, and `#27` names a player by uniform number when two share a name. The game refuses an order that does not stand, and says why in a sentence.

- `pinch 7 Ortega`: Ortega bats for the 7th place in the order. This is allowed only before a plate appearance.
- `run 2 Vargas`: Vargas runs for the runner on second.
- `field Ibarra ss`: Ibarra goes in at shortstop. The positions are `c`, `1b`, `2b`, `3b`, `ss`, `lf`, `cf`, `rf` and `dh`.
- `warm Haldane` and `sit Haldane`: a reliever starts warming up, or sits down.
- `bring Haldane`: Haldane takes the mound, once you press `B`.
- `ibb`: the batter is walked on purpose.
- `steal 1`: the runner on first goes on the next pitch. `steal 2` sends the runner on second.
- `bunt`: the batter lays down a sacrifice bunt on the next pitch. `bunt hit` bunts for a hit, and `squeeze` sends the runner on third as the batter bunts.
- `hit and run` (or `hitrun`): the runner on first goes on the next pitch, and the batter swings to protect the runner. It needs second base open.
- `hold on` and `hold off`: the runner is held, or let go.
- `infield in` and `infield normal`: the infield comes in to cut off the runner on third, or goes back. It needs a runner on third and fewer than two out.
- `depth dp` and `depth normal`: the infield plays at double-play depth, or goes back. It needs a runner on first and fewer than two out. Either depth stands until you change it or the runners no longer allow it, and every half starts at normal depth.

The bench line also takes the orders every game on Ghost OS shares, and a few of Night Game's own. Each is answered on the hint line.

- `pause` pauses the call, and `pause` again carries it on.
- `time 4` runs the call at `x4`. The rates are 1, 2, 4, 8 and 16. `faster` and `slower` step the pace as `+` and `-` do.
- `time` says the inning and how long the game has been on the air, and your own clock when it can be read.
- `look` says the situation: the inning and the outs, the bases, the batter and the count, and the pitcher with the pitch count and the coach's word. `score` (or `records`) says the score.
- `log Bunt them over.` writes your own line in the log. See "Your own log entries" below.
- `log` alone opens the whole log, as `l` does; `help` opens the help; `manual` opens the manual; `again` says the last thing again, as `F2` does; `hush` cuts the voice short; and `quit` opens the menu, as `q` does.

The bench line's grammar, with tested examples, is `docs/design/bench-grammar.md`.

## Options

The `q` menu's third row opens the Options page, as in Dog Watch: one row for each setting, with its value, and beside it a few lines on what it does. The settings are the theme, the Nerd Font icons, the bell, the colour depth (24-bit or 256), speech, and the voice's speed and pitch.

- The up and down arrows choose a row, stopping at the ends. `Home` and `End` jump to them.
- The left and right arrows change the setting: they turn a switch, step the voice by ten between -100 and +100, or wear the theme before or after.
- `Enter` or `Space` turns a switch, or steps the voice up by ten, round from +100 to -100. On the theme row it opens the theme menu, as `T` does.
- `Esc` or `q` goes back to the menu. `F1` opens the manual.

Each choice shows at once and is kept for later games, in the config folder (`$XDG_CONFIG_HOME/nightgame/` or `~/.config/nightgame/`), one small file for each: `theme`, `nerd-fonts`, `bell`, `colours`, `speech`, `voice-speed` and `voice-pitch`. These are the same files the flags and the keys keep, so they always agree. `--bell`, `--theme` and `--speak` are for one game and change no file. With speech on, the voice says the chosen row as it moves, as in "Voice pitch, minus 10. 7 of 7." The screen-reader mode has no Options page: set the voice there with `--voice-speed` and `--voice-pitch`.

## Your own log entries

`log` and your own words write a line of your own in the log, under the label MANAGER, where the call has got to: `log Bunt them over.` It shows on the call and in the whole log, and is never read out as part of the call. `log` with a number alone is not an entry: to log a number, add a word, as in `log 3 up, 3 down`.

Each entry is also kept in `logbook.md` in the data folder (`$XDG_DATA_HOME/nightgame/` or `~/.local/share/nightgame/`), plain Markdown that any editor reads. Each line is stamped with the date on your computer, the game and the inning, as in "2026-12-01 21:40 · game 7, CAL at MER · Top of the 3rd". The file grows; nothing in it is ever rewritten.

## Speech

Speech is off unless you ask for it: `s` turns it on and off, and `--speak` turns it on for one game. With it on, the computer's own voice (`spd-say` on Linux, `say` on a Mac) says each line of the call as it is heard, with the outs and the score, each answer on the hint line, and what is chosen as the choice moves: the box score's chosen row, the card open, and the chosen row of a menu, of the themes or of the Options page. It never reads the screen.

- Any key cuts the voice short. `F2` or `Ctrl-R` says the last thing again.
- The call never runs faster than the voice: while the voice speaks, the call waits, for ten seconds at most at a stretch. With speech off, the call keeps its pace.
- `--voice-speed` and `--voice-pitch` set the voice, as above, and so does the Options page.
- Speech plays where the game runs. Over SSH it speaks on the server, so play on your own computer to hear it. A computer with no speech command says so once on the hint line, and the game stays silent.

## The screen-reader mode

`--screen-reader` draws no screen. A full screen redraws, and a screen reader would read every character, so this mode prints lines of text only, for your own screen reader to read: each line of the call as it is heard, and a plain prompt for orders, `Order:`. Every line you type there is read as the bench line reads it, so every order above works, and a pitching change waits for a line holding a capital `B`. These work as well:

- `help` says the orders. `manual` says this README.
- `again` says the last thing again. `log` says the last five lines again, or as many as you give, as in `log 12`.
- `time`, `look` and `score` say the inning, the situation and the score.
- `quit` stops the game and ends the session. The end of input and `Ctrl-C` end it too.

## Challenges, themes and documents

You make no challenges. The batter and the catcher challenge a ball-strike call by their own eye, and you watch.

The themes are Ghost OS's shared palettes, the same looks under the same names in Ghost Boat, Dog Watch and Night Game. Night Game's own, Under the Lights, comes first, then Ghost Boat's house colours and the rest. They are built into the game; it no longer reads a themes file.

The colour reference, with every theme's contrast figures and its look to players with colour-vision deficiencies, is `docs/colour-reference.html`. `scripts/colour_reference.py` generates it and `docs/tokens.json` from Ghost OS's shared `palettes.ron`, read from the Ghost OS the build pins, so the reference cannot drift from the palettes the game wears; a test fails when either file is out of date.

An unknown option prints the usage line and exits with status 2. A data error exits with status 1.

The documents: the software design is `docs/design/sdd.md` (NG-SDD-001), the roadmap is `docs/roadmap.md`, the teaching notes are in `docs/teaching/`, and the mathematics behind the statistics, the pitch engine, the scorer and the random generator, with proofs, is in `docs/math/`. The design notes, with every survey and simplification, are `docs/design-notes.md`.

It is a sister project to Ghost Boat, and shares its workspace layout, its determinism rules and its British house spelling.
