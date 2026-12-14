#!/usr/bin/env bash
# Rebuild tests/fixtures/multilang.mkv from its raw sources (kept outside the repo).
#
# Usage:  tests/fixtures/make_multilang.sh SRC_DIR
#
# SRC_DIR must contain:
#   autumn-video.mp4                          silent video, metadata already stripped,
#                                             at least as long as the longest .wav
#   en.wav es.wav it.wav ru.wav fr.wav de.wav  the poem read in each language
#
# Track layout (see tests/fixtures/README.md for what each one tests):
#   a:0 eng "Original"   a:1 spa "Español"   a:2 (untagged) "Italiano"
#   a:3 rus "Русский"    a:4 fre "Français"  a:5 deu "Deutsch"
set -euo pipefail

SRC="${1:?usage: $0 SRC_DIR}"
OUT="$(cd "$(dirname "$0")" && pwd)/multilang.mkv"

ffmpeg -v error -y \
  -i "$SRC/autumn-video.mp4" \
  -i "$SRC/en.wav" -i "$SRC/es.wav" -i "$SRC/it.wav" \
  -i "$SRC/ru.wav" -i "$SRC/fr.wav" -i "$SRC/de.wav" \
  -map 0:v:0 -map 1:a -map 2:a -map 3:a -map 4:a -map 5:a -map 6:a \
  -map_metadata -1 -map_chapters -1 \
  -c:v copy \
  -c:a aac -ac 1 -ar 16000 -b:a 32k \
  -metadata:s:v:0 language=und \
  -metadata:s:a:0 language=eng -metadata:s:a:0 title="Original" \
  -metadata:s:a:1 language=spa -metadata:s:a:1 title="Español" \
  -metadata:s:a:2 language=und -metadata:s:a:2 title="Italiano" \
  -metadata:s:a:3 language=rus -metadata:s:a:3 title="Русский" \
  -metadata:s:a:4 language=fre -metadata:s:a:4 title="Français" \
  -metadata:s:a:5 language=deu -metadata:s:a:5 title="Deutsch" \
  "$OUT"

echo "wrote $OUT ($(wc -c < "$OUT" | tr -d ' ') bytes)"
