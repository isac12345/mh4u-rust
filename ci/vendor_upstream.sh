#!/bin/sh
# Salin snapshot khorne-hub/4u-native pada tag terpin ke upstream/ (tanpa .git).
# Jalankan SEKALI dari mana saja di dalam repo. Tidak menimpa upstream/ yang sudah ada.
set -eu
TAG=v1.0.2.7
COMMIT=5b5ed956048a71607f10b8c42098897d3ee9228c
URL=https://github.com/khorne-hub/4u-native

cd "$(dirname "$0")/.."
if [ -e upstream ]; then
    echo "upstream/ sudah ada, tidak ditimpa." >&2
    exit 1
fi
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
git clone --depth 1 --branch "$TAG" "$URL" "$TMP/src"
GOT=$(git -C "$TMP/src" rev-parse HEAD)
if [ "$GOT" != "$COMMIT" ]; then
    echo "Commit tag $TAG sekarang $GOT, yang dipin $COMMIT. Berhenti." >&2
    exit 1
fi
rm -rf "$TMP/src/.git"
mv "$TMP/src" upstream
echo "OK: upstream/ = $TAG ($COMMIT)"
