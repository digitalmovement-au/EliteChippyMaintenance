#!/usr/bin/env sh
# Copies the photos from the current live site into img/ (same file names and paths).
# Run once from the repo root:  sh tools/fetch-images.sh
set -e
BASE="https://www.elitechippymaintenance.com.au/img"
cd "$(dirname "$0")/../img"
mkdir -p jobs
for f in \
  jobs/entry-wall-before.webp jobs/entry-wall-after.webp jobs/skirting-repair-before.webp jobs/skirting-repair-after.webp \
  deck-shadesail.webp deck-shadesail-800.webp deck-verandah.webp deck-verandah-800.webp deck-boards-800.webp deck-cutting-800.webp \
  deck-coast-800.webp deck-patio-800.webp pergola-garden-800.webp pergola-beams-800.webp door-install.webp door-install-800.webp \
  doors-timber-800.webp door-frosted-800.webp doors-double-800.webp fitout-joinery.webp fitout-joinery-800.webp fitout-wardrobe-800.webp \
  fitout-cabinet-800.webp room-trim-800.webp repair-window.webp repair-window-800.webp drill.webp drill-800.webp tools-flatlay.webp \
  tools-flatlay-800.webp tool-belt-800.webp pencil-mark.webp pencil-mark-800.webp office-fitout.webp office-fitout-800.webp office-open-800.webp
do
  echo "  $f"; curl -fsSL "$BASE/$f" -o "$f"
done
echo "Done: $(ls -1 *.webp jobs/*.webp | wc -l) photos in img/"
