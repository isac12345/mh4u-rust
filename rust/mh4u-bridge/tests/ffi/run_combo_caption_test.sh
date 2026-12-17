#!/bin/sh
# Menguji combo_caption() (dari ci/patch_combo_labels.py) dengan pengganti ImGui, ditautkan ke pustaka Rust.
# Jalankan dari akar repo atau dari folder rust/. Butuh g++, cargo, python3.
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"
RUST="$(cd "$HERE/../../.." && pwd)"
ROOT="$(cd "$RUST/.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
python3 - "$ROOT/ci/patch_combo_labels.py" "$TMP/helper_extracted.inc" <<'PY'
import re, sys, pathlib
src = pathlib.Path(sys.argv[1]).read_text()
m = re.search(r"HELPER = HELPER_BEGIN \+ r'''(.*?)''' \+ HELPER_END", src, re.S)
pathlib.Path(sys.argv[2]).write_text(m.group(1))
PY
(cd "$RUST" && cargo build -q -p mh4u-bridge)
cp "$HERE/combo_caption_test.cpp" "$TMP/"
g++ -std=c++20 -Wall -Wextra -I "$TMP" -o "$TMP/test" "$TMP/combo_caption_test.cpp" "$RUST/target/debug/libmh4u_bridge.a" -lpthread -ldl
"$TMP/test"
