#!/usr/bin/env python3
"""Memperbaiki patch menu Rise yang sudah terpasang: urutan parameter AddRect untuk ImGui 1.92.8.

    python ci/fix_menu_rise_addrect.py upstream

ImGui 1.92.8 menukar urutan: AddRect(p_min, p_max, col, rounding, thickness, flags). Lima panggilan dari patch_menu_rise.py
yang lama memakai (rounding, 0, thickness); angka 0 (flags) dibuang. Tiap penanda harus cocok tepat satu kali; kalau tidak,
skrip berhenti tanpa mengubah apa pun. Bila sudah diperbaiki, tidak ada yang diubah.
"""
import pathlib
import sys

PAIRS = [('dl->AddRect(r.Min, r.Max, fade(k.edge, a), rd, 0, line);', 'dl->AddRect(r.Min, r.Max, fade(k.edge, a), rd, line);'), ('                    std::max(0.f, rd - in), 0, std::max(1.f, line * .45f));', '                    std::max(0.f, rd - in), std::max(1.f, line * .45f));'), ('fade(k.glow, .7f), rd + line, 0, line);', 'fade(k.glow, .7f), rd + line, line);'), ('fade(theme().accent, .55f), std::max(0.f, w->WindowRounding - m), 0, ln * .7f);', 'fade(theme().accent, .55f), std::max(0.f, w->WindowRounding - m), ln * .7f);'), ('dl->AddRect(r.Min, r.Max, fade(k.glow, .9f), rd, 0, line * .7f);', 'dl->AddRect(r.Min, r.Max, fade(k.glow, .9f), rd, line * .7f);')]


def main():
    root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "upstream")
    path = root / "app_native/settings_panel.cpp"
    text = path.read_text(encoding="utf-8")
    if "rise_skin" not in text:
        sys.exit("BERHENTI: patch menu Rise belum terpasang (tidak ada rise_skin).")
    if all(new in text and old not in text for old, new in PAIRS):
        print("Urutan AddRect sudah benar, tidak ada yang diubah.")
        return
    for old, _ in PAIRS:
        if text.count(old) != 1:
            sys.exit(f"BERHENTI: '{old.strip()[:70]}' cocok {text.count(old)} kali (harus 1). Tidak ada berkas yang diubah.")
    for old, new in PAIRS:
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")
    print("OK: 5 panggilan AddRect diperbaiki untuk ImGui 1.92.8")


if __name__ == "__main__":
    main()
