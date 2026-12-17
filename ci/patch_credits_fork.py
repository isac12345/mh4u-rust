#!/usr/bin/env python3
"""Penanda "versi ubahan, tidak resmi" di halaman Credits (syarat ADDITIONAL-TERMS).

    python ci/patch_credits_fork.py upstream

app_native/settings_panel.cpp (jalankan SEKALI, lalu commit):
  - rows_about_10: satu catatan baru setelah "Made by khorne-hub ..."
  - layar kredit (draw_credits): satu baris baru di akhir daftar (kotak dan loop 4 menjadi 5)
Tiap penanda harus cocok tepat satu kali; kalau tidak, skrip berhenti tanpa mengubah apa pun.
"""
import pathlib
import sys

NOTE_ANCHOR = 'note(r, "about.by", tr("Made by khorne-hub. Free and open source, under the GPL-3.0 with additional terms."));\n'
NOTE_NEW = NOTE_ANCHOR + ('    note(r, "about.fork", "MH4U Rust is an unofficial modified version of this app. It is not made or endorsed by '
                          'khorne-hub. Source: github.com/isac12345/mh4u-rust");\n')

EDITS = [
    (NOTE_ANCHOR, NOTE_NEW),
    ('        tr("Based on MH4UltimateDC by CompaLarios18"),\n    };\n',
     '        tr("Based on MH4UltimateDC by CompaLarios18"),\n        "MH4U Rust: unofficial modified version, not by khorne-hub",\n    };\n'),
    ("    const float h = tsz + gap * 3 + 4 * (f + gap) + gap + small * 2 + gap * .5f;\n",
     "    const float h = tsz + gap * 3 + 5 * (f + gap) + gap + small * 2 + gap * .5f;\n"),
    ("    for (int i = 0; i < 4; i++) {\n        ImVec2 ls = font->CalcTextSizeA(f, FLT_MAX, 0, lines[i].c_str());\n",
     "    for (int i = 0; i < 5; i++) {\n        ImVec2 ls = font->CalcTextSizeA(f, FLT_MAX, 0, lines[i].c_str());\n"),
]


def main():
    root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "upstream")
    path = root / "app_native/settings_panel.cpp"
    text = path.read_text(encoding="utf-8")
    if "about.fork" in text:
        print("Penanda versi ubahan sudah terpasang, tidak ada yang diubah.")
        return
    for old, _ in EDITS:
        if text.count(old) != 1:
            sys.exit(f"BERHENTI: penanda '{old.strip()[:60]}...' cocok {text.count(old)} kali (harus 1). Tidak ada berkas yang diubah.")
    for old, new in EDITS:
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")
    print("OK: penanda versi ubahan ditambahkan di rows_about_10 dan layar kredit")


if __name__ == "__main__":
    main()
