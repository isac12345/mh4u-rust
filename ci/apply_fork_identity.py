#!/usr/bin/env python3
"""Memberi APK identitas fork supaya terpasang berdampingan dengan Khorne resmi.

    python ci/apply_fork_identity.py upstream

Yang diubah (hanya di salinan kerja CI, bukan di berkas yang di-commit):
  - applicationId  com.mh4u.native -> com.mh4u.native.rustfork
  - versionName    ditambah -rust0
  - authority provider log di manifest -> ${applicationId}.logs
  - app_name       ditambah " (Rust fork)"  (syarat ADDITIONAL-TERMS: versi ubahan ditandai di namanya)

Setelah itu dicetak semua sisa "com.mh4u.native" di kode, supaya kelihatan kalau ada
jalur yang di-hardcode dan perlu ditangani.
"""
import pathlib
import re
import subprocess
import sys

OLD_ID = "com.mh4u.native"
NEW_ID = "com.mh4u.native.rustfork"
NAME_SUFFIX = " (Rust fork)"

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "upstream")


def edit(path, fn, what):
    text = path.read_text(encoding="utf-8")
    new = fn(text)
    if new == text:
        sys.exit(f"identitas fork: tidak ada yang berubah di {path} ({what}); polanya mungkin berubah di upstream")
    path.write_text(new, encoding="utf-8")
    print(f"ubah {path}: {what}")


gradle = root / "android/app/build.gradle"
edit(gradle,
     lambda t: re.sub(r'(applicationId\s+")' + re.escape(OLD_ID) + r'(")', r"\g<1>" + NEW_ID + r"\g<2>", t),
     "applicationId")
edit(gradle,
     lambda t: re.sub(r'(versionName\s+")([^"]+)(")', r"\g<1>\g<2>-rust0\g<3>", t),
     "versionName")

manifest = root / "android/app/src/main/AndroidManifest.xml"
edit(manifest,
     lambda t: t.replace('android:authorities="' + OLD_ID + '.logs"', 'android:authorities="${applicationId}.logs"'),
     "authority provider log")

changed = 0
for strings in sorted(root.glob("android/app/src/main/res/values*/strings.xml")):
    text = strings.read_text(encoding="utf-8")
    new = re.sub(r'(<string\s+name="app_name"[^>]*>)(.*?)(</string>)',
                 lambda m: m.group(1) + m.group(2) + NAME_SUFFIX + m.group(3), text, flags=re.S)
    if new != text:
        strings.write_text(new, encoding="utf-8")
        changed += 1
        print(f"ubah {strings}: app_name")
if changed == 0:
    sys.exit("identitas fork: string app_name tidak ditemukan di res/values*/strings.xml")

print("\nSisa rujukan ke", OLD_ID, "di kode (maks 60 baris):")
out = subprocess.run(
    ["grep", "-rnI", "--include=*.java", "--include=*.cpp", "--include=*.c", "--include=*.h",
     "--include=*.xml", "--include=*.gradle", "--include=*.sh", "--include=*.py", OLD_ID, str(root)],
    capture_output=True, text=True).stdout.splitlines()
out = [l for l in out if OLD_ID in l.replace(NEW_ID, "")]
for line in out[:60]:
    print(line)
print(f"(total {len(out)} baris)")
