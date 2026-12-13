#!/bin/sh
# Membuat kunci tanda tangan APK SEKALI, lalu menyimpannya sebagai GitHub Secrets.
# Jalankan di Termux. Butuh: keytool (pkg install openjdk-17), gh yang sudah login.
#
#   sh ci/make_keystore.sh [pemilik/repo]
#
# Kunci disimpan di ~/mh4u-rust-signing/ (DI LUAR repo). CADANGKAN folder itu:
# kalau kunci hilang, APK baru tidak bisa menimpa yang sudah terpasang.
# Sandi tidak pernah dicetak ke layar.
set -eu
REPO="${1:-isac12345/mh4u-rust}"
DIR="$HOME/mh4u-rust-signing"
KS="$DIR/mh4u-rust.keystore"
ALIAS=mh4urust

command -v keytool >/dev/null 2>&1 || { echo "keytool tidak ada: pkg install openjdk-17" >&2; exit 1; }
command -v gh >/dev/null 2>&1 || { echo "gh tidak ada" >&2; exit 1; }
if [ -e "$KS" ]; then
    echo "Kunci sudah ada di $DIR, tidak ditimpa." >&2
    exit 1
fi

mkdir -p "$DIR"
chmod 700 "$DIR"
PASS=$(head -c 48 /dev/urandom | base64 | tr -dc 'A-Za-z0-9' | head -c 24)
export MH4U_KS_PASS="$PASS"

keytool -genkeypair -storetype PKCS12 -keystore "$KS" -alias "$ALIAS" \
    -keyalg RSA -keysize 2048 -validity 10000 \
    -storepass:env MH4U_KS_PASS -keypass:env MH4U_KS_PASS \
    -dname "CN=MH4U Rust, O=isac12345"

# cadangan sandi, hanya terbaca pemilik
( umask 077; printf 'alias=%s\nsandi=%s\n' "$ALIAS" "$PASS" > "$DIR/sandi.txt" )

base64 -w0 "$KS" | gh secret set KEYSTORE_BASE64 -R "$REPO"
printf '%s' "$PASS" | gh secret set KEYSTORE_PASSWORD -R "$REPO"
printf '%s' "$PASS" | gh secret set KEY_PASSWORD -R "$REPO"
printf '%s' "$ALIAS" | gh secret set KEY_ALIAS -R "$REPO"

echo "Selesai. 4 secret terpasang di $REPO."
echo "CADANGKAN folder $DIR ke tempat aman (bukan ke repo)."
