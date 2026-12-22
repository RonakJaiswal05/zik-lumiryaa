#!/bin/bash
# LUMIRYAA render kit: the four homepage product films, rendered with Blender on this Mac.
#   bash run_on_mac.sh test                 16 check frames (4 products x desktop/phone x 2 angles) + timings, about 5-15 min
#   bash run_on_mac.sh film                 all four films at final quality, Night Cream first
#   bash run_on_mac.sh film fast            the same at about half the render time (still clean)
#   bash run_on_mac.sh film fast serum spf  only the products named (night | cleanser | serum | spf)
# "film" can be stopped (Ctrl+C) and run again: finished frames are kept and skipped.
# Each product is laid on its approved background and encoded as soon as its frames are done
# (out/site/lumiryaa_<product>_<desk|phone>.mp4); the zip on the Desktop is refreshed after every
# product, so it can be sent at any time.
cd "$(dirname "$0")"
B="/Applications/Blender.app/Contents/MacOS/Blender"
MODE="${1:-test}"
Q="${2:-final}"
[ $# -gt 0 ] && shift
[ $# -gt 0 ] && shift
PRODUCTS="${*:-night cleanser serum spf}"
if [ ! -x "$B" ]; then
  echo "Blender is not in Applications. Install Blender 5.3 (macOS, Apple Silicon) from blender.org, then run this again."
  exit 1
fi
VER=$("$B" --version 2>/dev/null | head -1)
echo "Using $VER"
case "$VER" in
  "Blender 5."*) ;;
  *) echo "This kit needs Blender 5.x (5.3 recommended). Found: $VER"; exit 1 ;;
esac
mkdir -p out
LOG="out/${MODE}_log.txt"
echo "Started $(date)  mode=$MODE quality=$Q products=$PRODUCTS" >> "$LOG"
system_profiler SPHardwareDataType 2>/dev/null | grep -E "Model Name|Model Identifier|Chip|Memory" >> "$LOG"
SHOW="BLENDER|CYCLES_DEVICE|FRAMING|^FRAMES|^FRAME |FINISH|Error|Traceback|ALL_DONE"

if [ "$MODE" = "test" ]; then
  echo "Test: 4 products x desktop + phone x 2 angles = 16 frames, quality $Q. Keep the Mac plugged in, lid open."
  caffeinate -dims "$B" -b --factory-startup -P film.py -- "$PWD" test all both "$Q" 2>&1 | tee -a "$LOG" | grep -E "$SHOW"
  rm -f ~/Desktop/lumiryaa_test_out.zip
  (cd out && zip -qr ~/Desktop/lumiryaa_test_out.zip check test_log.txt)
  echo "Done $(date). Send back: ~/Desktop/lumiryaa_test_out.zip"
elif [ "$MODE" = "film" ]; then
  echo "Films, quality $Q, in this order: $PRODUCTS. Keep the Mac plugged in, lid open."
  for P in $PRODUCTS; do
    echo "=== $P  $(date)" | tee -a "$LOG"
    caffeinate -dims "$B" -b --factory-startup -P film.py -- "$PWD" film "$P" both "$Q" 2>&1 | tee -a "$LOG" | grep -E "$SHOW"
    caffeinate -dims "$B" -b --factory-startup -P film.py -- "$PWD" finish "$P" both 2>&1 | tee -a "$LOG" | grep -E "$SHOW"
    rm -f ~/Desktop/lumiryaa_film_out.zip
    (cd out && zip -q ~/Desktop/lumiryaa_film_out.zip site/*.mp4 film_log.txt)
    echo "=== $P finished $(date). ~/Desktop/lumiryaa_film_out.zip now has: $(cd out/site 2>/dev/null && ls *.mp4 | tr '\n' ' ')" | tee -a "$LOG"
  done
  echo "Done $(date). Send back: ~/Desktop/lumiryaa_film_out.zip"
else
  echo "Use: bash run_on_mac.sh test   |   bash run_on_mac.sh film   |   bash run_on_mac.sh film fast   |   bash run_on_mac.sh film fast serum spf"
fi
