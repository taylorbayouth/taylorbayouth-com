#!/bin/sh
# Rebuilds the press kit fact sheet PDF from factsheet.html and rebuilds the press kit ZIP.
#
#   tools/press-kit/build.sh
#
# Needs Google Chrome (or set CHROME=/path/to/chrome) and zip. If pdfinfo is installed, it also
# checks that the fact sheet still fits on 2 pages and refuses to update anything if it doesn't.
# The tools folder is listed in .vercelignore, so none of this is served on the site.
set -eu

here=$(cd "$(dirname "$0")" && pwd)
press=$(cd "$here/../../a-walk-in-the-park/press" && pwd)
name=A-Walk-in-the-Park-Press-Kit
pdf="$press/$name.pdf"
zip="$press/$name.zip"
pages=2

chrome=${CHROME:-}
if [ -z "$chrome" ]; then
  for c in "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" google-chrome chromium chromium-browser; do
    if [ -x "$c" ] || command -v "$c" >/dev/null 2>&1; then chrome=$c; break; fi
  done
fi
[ -n "$chrome" ] || { echo "Chrome not found. Set CHROME=/path/to/chrome." >&2; exit 1; }

stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT

"$chrome" --headless --disable-gpu --no-pdf-header-footer --allow-file-access-from-files \
  --print-to-pdf="$stage/out.pdf" "file://$here/factsheet.html" >/dev/null 2>&1 || true
[ -s "$stage/out.pdf" ] || { echo "Chrome did not produce a PDF." >&2; exit 1; }

if command -v pdfinfo >/dev/null 2>&1; then
  got=$(pdfinfo "$stage/out.pdf" | awk '/^Pages:/ {print $2}')
  if [ "$got" != "$pages" ]; then
    echo "The fact sheet came out $got pages and is designed to fit $pages. Trim some text in factsheet.html. Nothing was updated." >&2
    exit 1
  fi
fi

cp "$stage/out.pdf" "$pdf"
site=$(cd "$press/.." && pwd)
kit="$stage/$name"
mkdir "$kit" "$kit/story-art" "$kit/gameplay-clips"
cp "$pdf" "$press/A-Walk-in-the-Park-Key-Art.jpg" "$press/A-Walk-in-the-Park-Logo.png" \
  "$press/A-Walk-in-the-Park-Lem.png" "$press/A-Walk-in-the-Park-Lem-No-Key.png" "$kit/"
cp "$site/img/logo.svg" "$kit/A-Walk-in-the-Park-Logo.svg"
cp -R "$press/screenshots" "$press/backgrounds" "$press/blocks" "$kit/"
for w in park picnic quarry factory scrapyard canal canyon coast; do cp "$site/img/$w.jpg" "$kit/story-art/"; done
for c in rehearsal up-and-over lem-vs-cactus; do cp "$site/video/$c.mp4" "$kit/gameplay-clips/"; done
rm -f "$zip"
(cd "$stage" && zip -X -q -r "$zip" "$name" -x '*.DS_Store')

echo "Updated:"
echo "  $pdf"
echo "  $zip"
