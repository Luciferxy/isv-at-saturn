#!/bin/zsh
# Builds the site and publishes it, music included (the site owner confirmed permission for the song on 28 December 2026).   Usage: ./publish.sh "what changed"
#   ./publish.sh crew   publishes the crew server only (cloudflare/crew, https://saturn-crew.at-christmas.workers.dev); needed when server/room.js or cloudflare/crew changes, before the site
#   https://saturn.at-christmas.workers.dev/   (Cloudflare; if it says "Not logged in", run: npx cf auth login)
# In two steps, like the Shibuya site: first the new files, while everybody still gets the old page; then, once they all answer, the new page.
set -e -o pipefail
cd "${0:A:h}"; if [ "$1" = crew ]; then cd cloudflare/crew; [ -d node_modules ] || npm ci; npx cf deploy --message "Crew server" 2>&1 | grep -E 'workers.dev|complete|rror'; exit; fi
npm run -s build | grep -E 'built'; URL=https://saturn.at-christmas.workers.dev; SITE=cloudflare/site; WHAT="${1:-Update the site}"
[ -s dist/music/theme.mp3 ] && [ -s dist/music/film.mp3 ] || { echo 'The song is missing from the build. Stopped.'; exit 1; }
send() { (cd cloudflare; npx cf deploy site --message "$1" 2>&1 | grep -E 'workers.dev|complete|rror') }
first=0; [ -f $SITE/index.html ] || first=1; mkdir -p $SITE
rsync -a --exclude .DS_Store --exclude /index.html dist/ $SITE/; cp cloudflare/_headers $SITE/_headers; [ $first = 0 ] || cp dist/index.html $SITE/
echo '1. the files'; send "$WHAT (files)"
for try in {1..40}; do
  bad=$( (cd dist; find . -type f ! -name .DS_Store ! -name index.html | sed 's|^\./||') | xargs -P 12 -I@@ curl -s -m 30 -o /dev/null -r 0-0 -w '%{http_code}\n' "$URL/@@" | grep -vcE '^20[06]$' || true); echo "   not there yet: $bad"
  if [ "$bad" = 0 ]; then ok=$((${ok:-0} + 1)); [ $ok -ge 2 ] && break; else ok=0; fi; sleep 3
done
[ ${ok:-0} -ge 2 ] || { echo 'The new files did not arrive. The old page is still up.'; exit 1; }
if [ $first = 0 ]; then cp dist/index.html $SITE/index.html; echo '2. the page'; send "$WHAT"; fi
# files that no longer belong to the site go next time round, so pages that are open now keep working
echo "live: $URL/"
