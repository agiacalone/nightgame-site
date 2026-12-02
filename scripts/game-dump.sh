#!/bin/sh
# game-dump.sh: draw the site's screens from the game.
#
# Usage: scripts/game-dump.sh REF [GAME_REPO]
#
# REF is a branch or tag of the game's repository, such as 0.3.0 or v0.3.0.
# GAME_REPO defaults to ../dev beside this repository. The game's tree at
# REF is exported (git archive) to a scratch folder, never checked out in
# the game's own repository. There, scripts/dump.rs is added to the tui
# crate as a test-only module, and the scenes in scripts/scenes/ are
# played (see dump.rs for their steps). Out, in $NG_WORK/out (default
# ${TMPDIR:-/tmp}/nightgame-site-work/out):
#
#   NAME.json   each shot's cells: symbol, colours, bold and the rest
#   NAME.txt    each shot as plain text, to read when choosing a moment
#   SCENE.log   what each scene did
#   records/    the game of seed 2026 as --records writes it: CSV, Markdown,
#               gemtext and the printable HTML cards
#   reader.txt  the start of that game in --screen-reader, with `time 16`
#               typed at once and `look` after four seconds
#
# HOME, XDG_DATA_HOME, XDG_CONFIG_HOME, XDG_STATE_HOME and TMPDIR all point
# into the scratch folder before anything runs, so nothing reads or writes
# a player's own logbook or settings. Cargo builds offline from the cache
# in CARGO_HOME (default ~/.cargo); set NG_ONLINE=1 to let it fetch.
#
# Then scripts/screens.py turns the frames into HTML.

set -eu

prog=$(basename "$0")
site=$(cd "$(dirname "$0")/.." && pwd)

case "${1:-}" in
-h | --help)
	sed -n '2,24p' "$0" | sed 's/^# \{0,1\}//'
	exit 0
	;;
'')
	echo "usage: $prog REF [GAME_REPO]" >&2
	exit 2
	;;
esac

ref=$1
game=${2:-$site/../dev}
work=${NG_WORK:-${TMPDIR:-/tmp}/nightgame-site-work}
case "$(basename "$work")" in
*nightgame-site*) ;;
*)
	echo "$prog: NG_WORK must name a folder with 'nightgame-site' in its name" >&2
	exit 2
	;;
esac

if ! git -C "$game" rev-parse --verify --quiet "$ref^{commit}" >/dev/null; then
	echo "$prog: $ref: no such branch or tag in $game" >&2
	exit 1
fi

real_home=$HOME
rm -rf "$work/src" "$work/out" "$work/home" "$work/tmp"
mkdir -p "$work/src" "$work/out" "$work/home/data" "$work/home/config" "$work/home/state" "$work/tmp"
git -C "$game" archive "$ref" | tar -x -C "$work/src"
echo "$prog: $ref is $(git -C "$game" rev-parse --short "$ref^{commit}")" >&2

tui=$work/src/crates/tui/src
cp "$site/scripts/dump.rs" "$tui/site_dump.rs"
printf '\n#[cfg(test)]\nmod site_dump;\n' >>"$tui/main.rs"

offline=--offline
[ "${NG_ONLINE:-}" = 1 ] && offline=
cd "$work/src"
env HOME="$work/home" \
	XDG_DATA_HOME="$work/home/data" \
	XDG_CONFIG_HOME="$work/home/config" \
	XDG_STATE_HOME="$work/home/state" \
	TMPDIR="$work/tmp" \
	CARGO_HOME="${CARGO_HOME:-$real_home/.cargo}" \
	RUSTUP_HOME="${RUSTUP_HOME:-$real_home/.rustup}" \
	CARGO_TARGET_DIR="${NG_TARGET:-$work/target}" \
	NG_SCENES="$site/scripts/scenes" \
	NG_OUT="$work/out" \
	cargo test $offline -q -p tui site_dump::site_dump -- --exact >&2

# The game itself, run as a player runs it, in the scratch home.
env CARGO_HOME="${CARGO_HOME:-$real_home/.cargo}" \
	RUSTUP_HOME="${RUSTUP_HOME:-$real_home/.rustup}" \
	CARGO_TARGET_DIR="${NG_TARGET:-$work/target}" \
	cargo build $offline -q --release -p tui >&2
bin=${NG_TARGET:-$work/target}/release/nightgame
run() {
	env HOME="$work/home" XDG_DATA_HOME="$work/home/data" \
		XDG_CONFIG_HOME="$work/home/config" XDG_STATE_HOME="$work/home/state" \
		TMPDIR="$work/tmp" "$bin" "$@"
}
run --records "$work/out/records" --seed 2026 >&2
(
	sleep 0.5
	echo "time 16"
	sleep 4
	echo look
	sleep 1
	echo quit
) | run --screen-reader --seed 2026 >"$work/out/reader.txt"
echo "$work/out"
