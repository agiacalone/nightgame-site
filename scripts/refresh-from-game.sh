#!/bin/sh
# refresh-from-game.sh: bring the site's papers, screens and colours up to a
# build of the game.
#
# Usage: scripts/refresh-from-game.sh REF [GAME_REPO]
#
# REF is a branch or tag of the game's repository, such as 0.3.0 or v0.3.0.
# GAME_REPO defaults to ../dev beside this repository. It runs
# scripts/game-dump.sh REF (a scratch build; see there), then writes:
#
#   manual.md            the README, which the game shows as its manual (F1)
#   licence.md           LICENSE, the terms of issue
#   records/             the game of seed 2026 as --records writes it
#   _includes/screens/   every shot in _data/screens.json (scripts/screens.py)
#   _data/tokens.json    the shared palettes at the Ghost OS tag the game
#                        pins (scripts/tokens.py), if ../../ghost-os/dev is there
#
# The copies are cleaned for the public, as the site's rule asks: no
# version numbers, no dates and no attributions of who decided what. The
# game's repository is private, so a link into it keeps its words and
# loses its address. The first lines, on building from source, give way to
# the program's name.
#
# Not copied: roadmap.md and accessibility.md, written for players by
# hand from the game's roadmap and its README; check them against the game
# at each release (README.md).
#
# Review with git diff, then commit.

set -eu

prog=$(basename "$0")
site=$(cd "$(dirname "$0")/.." && pwd)

case "${1:-}" in
-h | --help)
	sed -n '2,28p' "$0" | sed 's/^# \{0,1\}//'
	exit 0
	;;
'')
	echo "usage: $prog REF [GAME_REPO]" >&2
	exit 2
	;;
esac

ref=$1
game=${2:-$site/../dev}
out=$("$site/scripts/game-dump.sh" "$ref" "$game")

# For the public: no "(Anthony, 2026-12-01: "...")", no release numbers, no
# addresses inside the private repository.
clean() {
	python3 -c '
import re, sys
s = sys.stdin.read()
s = re.sub(r" ?\((?:Anthony|Anthony\x27s call)[^()]*?\d{4}-\d{2}-\d{2}[^()]*?\)", "", s)
s = re.sub(r" ?\((?:roadmap )?rows? \d+(?:(?:,| and) \d+)*\)", "", s)
s = re.sub(r" (?:in|for|from|since) \d+\.\d+\.\d+\b", "", s)
s = s.replace("[LICENSE](../LICENSE)", "the [terms of issue](licence.html)")
s = s.replace("[LICENSE](LICENSE)", "the [terms of issue](licence.html)")
# A link into the repository: its words stay, in code if they were.
s = re.sub(r"\[([^\]]+)\]\((?:\.\./)*(?:docs|crates|scripts|data)/[^)]*\)", r"\1", s)
sys.stdout.write(s)
'
}

paper() { # TITLE SUMMARY
	printf -- '---\ntitle: "%s"\nsummary: "%s"\n---\n\n' "$1" "$2"
}

{
	paper "The manual" "Every flag, key and order in Night Game: the manual the game shows on F1."
	git -C "$game" show "$ref:README.md" | python3 -c '
import re, sys
s = sys.stdin.read()
s = s.replace("# Night Game (working title)", "# Night Game", 1)
# The README goes from its title straight to third-level headings; on the
# site they are the sections of the page.
if not re.search(r"^## ", s, re.M):
    s = re.sub(r"^### ", "## ", s, flags=re.M)
s = re.sub(r"Run it with `cargo run[^`]*`\. The program is `nightgame`",
           "The program is `nightgame`", s, count=1)
sys.stdout.write(s)
' | clean
} >"$site/manual.md"

{
	paper "Terms of issue" "What you may do with Night Game: the licence."
	printf '# Terms of issue\n\n*Night Game is source-available, not open source. These are its terms, as they come with the game.*\n\n```text\n'
	git -C "$game" show "$ref:LICENSE"
	printf '```\n'
} >"$site/licence.md"

rm -rf "$site/records"
mkdir -p "$site/records"
for f in cards-cal.html cards-mer.html club-cal.md club-mer.md club-cal.gmi club-mer.gmi \
	clubs.csv players.csv batting.csv pitching.csv; do
	cp "$out/records/$f" "$site/records/$f"
done

python3 "$site/scripts/screens.py" "$out"

ghost=$site/../../ghost-os/dev
pin=$(git -C "$game" show "$ref:crates/tui/Cargo.toml" | sed -n 's/^ghost-ui = .*tag = "\([^"]*\)".*/\1/p')
if [ -n "$pin" ] && git -C "$ghost" rev-parse --verify --quiet "$pin^{commit}" >/dev/null 2>&1; then
	python3 "$site/scripts/tokens.py" --ref "$pin" "$ghost"
else
	echo "$prog: colours not refreshed: no Ghost OS ${pin:-tag} in $ghost" >&2
fi
