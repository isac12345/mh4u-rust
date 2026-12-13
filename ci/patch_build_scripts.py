#!/usr/bin/env python3
"""Menyesuaikan skrip build Khorne untuk runner Ubuntu (hanya di salinan kerja CI).

    python ci/patch_build_scripts.py upstream

Masalah: scripts/build_apk.sh memanggil `sh ./gradlew`, padahal gradlew memakai fitur bash
(fungsi dan array). Di Ubuntu `sh` adalah dash, jadi gagal: "Syntax error: "(" unexpected".
Perbaikan: panggil `bash ./gradlew`. Snapshot upstream/ di repo tidak diubah.
"""
import pathlib
import re
import sys

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "upstream")
path = root / "scripts/build_apk.sh"
text = path.read_text(encoding="utf-8")

new, n = re.subn(r"(?<![\w/.-])sh(\s+\./gradlew\b)", r"bash\1", text)
if n == 0:
    if re.search(r"\bbash\s+\./gradlew\b", text):
        print("build_apk.sh sudah memakai bash untuk gradlew.")
        sys.exit(0)
    sys.exit("BERHENTI: tidak menemukan pemanggilan 'sh ./gradlew' di scripts/build_apk.sh")
path.write_text(new, encoding="utf-8")
print(f"build_apk.sh: {n} pemanggilan gradlew sekarang memakai bash")
