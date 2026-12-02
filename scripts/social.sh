#!/bin/sh
# social.sh: make assets/social.png, the picture a link to the site shows.
#
# Usage: scripts/social.sh      (after jekyll build, with Chromium about)
#
# 1200 by 630, the size link previews use: the top of the radio screen
# (_includes/screens/social.html, from scripts/screens.py) and the tagline
# from _config.yml, set in the site's own stylesheet, photographed by a
# headless Chromium. The built site is served on 127.0.0.1 only, for the
# few seconds the picture takes. CHROME names the browser; by default the
# first of chromium, chromium-browser, google-chrome, or Playwright's
# headless shell.

set -eu

site=$(cd "$(dirname "$0")/.." && pwd)
[ -f "$site/_site/assets/css/site.css" ] || {
	echo "social.sh: build the site first" >&2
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
	echo "social.sh: no Chromium found; set CHROME" >&2
	exit 1
}

tagline=$(sed -n 's/^description: //p' "$site/_config.yml")
page=$site/_site/_social.html
{
	cat <<EOF
<!DOCTYPE html><html lang="en-GB"><head><meta charset="utf-8">
<link rel="stylesheet" href="/assets/css/site.css">
<style>
  body { margin: 0; width: 1200px; height: 630px; display: flex; align-items: center; }
  .console { width: 1200px; max-width: none; padding: 0 64px; }
  .hero { margin: 0; }
  .tagline { font-size: 34px; margin-top: 36px; }
  .ready { font-size: 22px; }
</style></head><body><div class="console"><div class="hero">
EOF
	cat "$site/_includes/screens/social.html"
	printf '</div><p class="tagline">%s</p><p class="ready">night-game.org</p></div></body></html>\n' "$tagline"
} >"$page"

port=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
python3 -m http.server "$port" --bind 127.0.0.1 --directory "$site/_site" >/dev/null 2>&1 &
server=$!
trap 'kill $server 2>/dev/null; rm -f "$page"' EXIT
sleep 1
"$chrome" --headless --no-sandbox --hide-scrollbars --window-size=1200,630 \
	--screenshot="$site/assets/social.png" "http://127.0.0.1:$port/_social.html" >/dev/null 2>&1
echo "$site/assets/social.png"
