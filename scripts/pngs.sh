#!/bin/sh
# pngs.sh: photograph the site's screens as PNG pictures, for the game's README.
#
# Usage: scripts/pngs.sh OUTDIR NAME...   (after jekyll build, with Chromium about)
#
# Each NAME is a screen in _includes/screens/ (from scripts/screens.py).
# It is set alone in the site's own stylesheet, 15 px a cell's height
# (9 by 18 px cells, as Ghost Boat's README pictures), and photographed
# by a headless Chromium at twice that for sharp text: OUTDIR/NAME.png.
# A page on GitHub cannot show the site's HTML screens, so the README
# shows these; they are the same frames, drawn by the same CSS. The built
# site is served on 127.0.0.1 only, for the seconds the pictures take.
# CHROME names the browser, as for scripts/social.sh.

set -eu

prog=$(basename "$0")
site=$(cd "$(dirname "$0")/.." && pwd)
[ $# -ge 2 ] || {
	echo "usage: $prog OUTDIR NAME..." >&2
	exit 2
}
out=$(mkdir -p "$1" && cd "$1" && pwd)
shift
[ -f "$site/_site/assets/css/site.css" ] || {
	echo "$prog: build the site first" >&2
	exit 1
}
chrome=${CHROME:-}
if [ -z "$chrome" ]; then
	for c in chromium chromium-browser google-chrome; do
		command -v "$c" >/dev/null 2>&1 && chrome=$c && break
	done
fi
if [ -z "$chrome" ]; then
	chrome=$(ls -d "$HOME"/.cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell 2>/dev/null | tail -1)
fi
[ -n "$chrome" ] || {
	echo "$prog: no Chromium found; set CHROME" >&2
	exit 1
}

port=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
python3 -m http.server "$port" --bind 127.0.0.1 --directory "$site/_site" >/dev/null 2>&1 &
server=$!
trap 'kill $server 2>/dev/null; rm -f "$site"/_site/_png-*.html' EXIT
sleep 1

for name in "$@"; do
	screen=$site/_includes/screens/$name.html
	[ -f "$screen" ] || {
		echo "$prog: $name: no such screen" >&2
		exit 1
	}
	cols=$(sed -n 's/.*--cols:\([0-9]*\).*/\1/p' "$screen" | head -1)
	rows=$(grep -c '' "$screen")
	# 9 px a cell across, 18 down, and the screen's 1 px border all round.
	w=$((cols * 9 + 2))
	h=$((rows * 18 + 2))
	page=$site/_site/_png-$name.html
	{
		cat <<EOF
<!DOCTYPE html><html lang="en-GB"><head><meta charset="utf-8">
<link rel="stylesheet" href="/assets/css/site.css">
<style>
  html, body { margin: 0; padding: 0; width: ${w}px; height: ${h}px; overflow: hidden; }
  .screen { font-size: 15px; overflow: hidden; }
</style></head><body>
EOF
		cat "$screen"
		printf '</body></html>\n'
	} >"$page"
	"$chrome" --headless --no-sandbox --hide-scrollbars --force-device-scale-factor=2 \
		--window-size="$w,$h" --virtual-time-budget=2000 \
		--screenshot="$out/$name.png" "http://127.0.0.1:$port/_png-$name.html" >/dev/null 2>&1
	echo "$out/$name.png"
done
