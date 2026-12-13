#!/bin/sh
# Gagal kalau ada berkas game atau library hasil recompile di pohon repo.
set -eu
cd "$(dirname "$0")/.."
BAD=$(find . -path ./.git -prune -o \( \
    -iname '*.3ds' -o -iname '*.cci' -o -iname '*.cia' -o -iname '*.cxi' \
    -o -name 'libmh4u_code*.so' -o -name 'libmh4u_code*.id' \) -print)
if [ -n "$BAD" ]; then
    echo "Berkas terlarang (data game atau hasil recompile):" >&2
    echo "$BAD" >&2
    exit 1
fi
echo "OK: tidak ada berkas game di repo."
