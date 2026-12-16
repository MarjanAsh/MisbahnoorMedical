#!/usr/bin/env bash
# Delivery encode: two-pass H.264 High @ 11.5 Mbps from the crf-16 master + the -14 LUFS AAC mix.
# ~86 MB for 58.6 s: above what Instagram/Facebook re-encode Reels to, and under GitHub's 100 MB file limit.
set -euo pipefail
MASTER=$1; MIX=$2; OUT=$3; LOG=$(dirname "$OUT")/x264pass
X="-c:v libx264 -preset slow -profile:v high -level:v 4.2 -pix_fmt yuv420p -b:v 10000k -maxrate 14000k -bufsize 20000k -g 60 -bf 2 -r 30"
ffmpeg -v error -y -i "$MASTER" $X -pass 1 -passlogfile "$LOG" -an -f mp4 /dev/null
ffmpeg -v error -y -i "$MASTER" -i "$MIX" $X -pass 2 -passlogfile "$LOG" -map 0:v:0 -map 1:a:0 -c:a copy \
  -movflags +faststart -metadata title="Misbah Noor Medical Complex - Patient Review - Weight Loss & PCOS" "$OUT"
rm -f "$LOG"*
ls -la "$OUT"
