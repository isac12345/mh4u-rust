#!/bin/sh
# Menerapkan semua patch tampilan sekaligus ke upstream/ (urutan dari yang paling mudah). Jalankan SEKALI dari akar repo.
# Tiap patch idempoten: yang sudah terpasang dilewati. Berhenti di patch pertama yang gagal (pesan "BERHENTI").
set -eu
cd "$(dirname "$0")/.."
for p in patch_credits_fork patch_combo_labels patch_menu_rise; do
    echo "== $p"
    python3 "ci/$p.py" upstream
done
echo "Semua patch tampilan terpasang. Lanjut: commit dan push SEKALI."
