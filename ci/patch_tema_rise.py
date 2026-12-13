#!/usr/bin/env python3
"""Menambah tema warna "Rise" ke salinan Khorne (kunci INI: [Interface] Theme = rise).

    python ci/patch_tema_rise.py upstream

Perubahan kecil di 2 berkas:
  app_native/settings_panel.cpp  (enum, daftar kunci, tema, pilihan menu)
  app_native/settings_locale.h   (nama tampilan)

Tiap penggantian harus cocok TEPAT satu kali. Kalau ada yang tidak cocok, skrip berhenti
tanpa mengubah apa pun, supaya tidak ada patch setengah jadi. Jalankan sekali.
"""
import pathlib
import re
import sys

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "upstream")
panel_path = root / "app_native/settings_panel.cpp"
locale_path = root / "app_native/settings_locale.h"

RISE = (
    "    static const Theme rise = {IM_COL32(20, 22, 28, 252),    IM_COL32(58, 63, 75, 255),    IM_COL32(201, 162, 74, 255),\n"
    "                               IM_COL32(242, 201, 76, 255),  IM_COL32(236, 230, 214, 255), IM_COL32(168, 162, 144, 255),\n"
    "                               IM_COL32(107, 104, 94, 255),  IM_COL32(224, 83, 60, 255),   IM_COL32(42, 46, 56, 255),\n"
    "                               IM_COL32(27, 30, 38, 252),    8.f,                          false};\n"
)
OLD_RETURN = "    return s.draft.theme == THEME_GOLD ? gold : s.draft.theme == THEME_BLUE ? blue : hunter;\n"
NEW_RETURN = RISE + (
    "    return s.draft.theme == THEME_GOLD   ? gold\n"
    "           : s.draft.theme == THEME_BLUE ? blue\n"
    "           : s.draft.theme == THEME_RISE ? rise\n"
    "                                         : hunter;\n"
)

panel = panel_path.read_text(encoding="utf-8")
locale = locale_path.read_text(encoding="utf-8")

if "THEME_RISE" in panel:
    print("Tema Rise sudah ada, tidak ada yang diubah.")
    sys.exit(0)


def replace_once(text, old, new, label):
    n = text.count(old)
    if n != 1:
        sys.exit(f"BERHENTI: '{label}' cocok {n} kali (harus 1). Tidak ada berkas yang diubah.")
    return text.replace(old, new)


panel = replace_once(panel,
                     "enum { THEME_HUNTER, THEME_GOLD, THEME_BLUE };",
                     "enum { THEME_HUNTER, THEME_GOLD, THEME_BLUE, THEME_RISE };", "enum tema")
panel = replace_once(panel,
                     'const char* const THEME_KEYS[] = {"hunter", "gold", "blue"};',
                     'const char* const THEME_KEYS[] = {"hunter", "gold", "blue", "rise"};', "THEME_KEYS")
panel = replace_once(panel, OLD_RETURN, NEW_RETURN, "return theme()")
panel = replace_once(panel,
                     '{tr("Hunter"), tr("Gold"), tr("Blue")}',
                     '{tr("Hunter"), tr("Gold"), tr("Blue"), tr("Rise")}', "pilihan menu")

pattern = re.compile(r'(?m)^([ \t]*)\{"Blue", "Azul"\},[ \t]*\n')
found = pattern.findall(locale)
if len(found) != 1:
    sys.exit(f"BERHENTI: entri locale 'Blue/Azul' cocok {len(found)} kali (harus 1). Tidak ada berkas yang diubah.")
locale = pattern.sub(lambda m: m.group(0) + m.group(1) + '{"Rise", "Rise"},\n', locale, count=1)

panel_path.write_text(panel, encoding="utf-8")
locale_path.write_text(locale, encoding="utf-8")
print("OK: tema Rise ditambahkan di", panel_path, "dan", locale_path)
