#!/usr/bin/env python3
"""Tampilan menu setelan untuk tema Rise (ImGui 1.92.8: AddRect(..., rounding, thickness, flags)): pelat dan tab bersudut membulat, bingkai emas halus.

    python ci/patch_menu_rise.py upstream

app_native/settings_panel.cpp (jalankan SEKALI, lalu commit; butuh patch tema Rise Tahap 1b):
  - rise_skin() + cabang Rise di plate()      (pelat tombol, kotak, baris: sudut membulat)
  - cabang Rise di blok tab aktif touch_panel (tab aktif membulat)
  - cabang Rise di draw_frame()               (garis emas halus di dalam jendela)
Hanya berlaku bila tema menu = Rise. Tema lain tidak berubah. Tiap penanda harus cocok tepat satu kali.
"""
import pathlib
import sys

PLATE_HEAD = ("void plate(ImDrawList* dl, const ImRect& r, float line, bool held, bool enabled) {\n"
              "    const Look k = touch_look();\n"
              "    float a = enabled ? 1.f : .45f, in = line * 1.8f;\n")
PLATE_RISE = '''    if (rise_skin()) {  // (MH4U Rust) the Rise theme's plates are rounded
        const float rd = std::min(r.GetHeight() * .3f, line * 9.f);
        dl->AddRectFilled(ImVec2(r.Min.x, r.Min.y + line), ImVec2(r.Max.x, r.Max.y + line), fade(IM_COL32(0, 0, 0, 110), a), rd);
        dl->AddRectFilled(r.Min, r.Max, fade(held ? k.lit : k.plate, a), rd);
        dl->AddRect(r.Min, r.Max, fade(k.edge, a), rd, line);
        dl->AddRect(ImVec2(r.Min.x + in, r.Min.y + in), ImVec2(r.Max.x - in, r.Max.y - in), fade(k.rule, a * .7f),
                    std::max(0.f, rd - in), std::max(1.f, line * .45f));
        if (held)
            dl->AddRect(ImVec2(r.Min.x - line, r.Min.y - line), ImVec2(r.Max.x + line, r.Max.y + line), fade(k.glow, .7f), rd + line, line);
        return;
    }
'''
PLATE_NEW = ("bool rise_skin() { return s.draft.theme == THEME_RISE; }  // (MH4U Rust) the Rise colour theme\n\n"
             + PLATE_HEAD + PLATE_RISE)

TAB_OLD = ("                dl->AddRectFilledMultiColor(r.Min, r.Max, k.bar0, k.bar1, k.bar1, k.bar0);\n"
           "                dl->AddRect(r.Min, r.Max, fade(k.glow, .9f), 0, line * .7f);\n")
TAB_NEW = ("                if (rise_skin()) {  // (MH4U Rust) the Rise theme's active tab is rounded\n"
           "                    const float rd = std::min(h * .3f, line * 9.f);\n"
           "                    dl->AddRectFilled(r.Min, r.Max, k.bar0, rd);\n"
           "                    dl->AddRect(r.Min, r.Max, fade(k.glow, .9f), rd, line * .7f);\n"
           "                } else {\n"
           "                    dl->AddRectFilledMultiColor(r.Min, r.Max, k.bar0, k.bar1, k.bar1, k.bar0);\n"
           "                    dl->AddRect(r.Min, r.Max, fade(k.glow, .9f), 0, line * .7f);\n"
           "                }\n")

FRAME_OLD = "void draw_frame(ImGuiWindow* w) {\n    if (!theme().game) return;\n"
FRAME_NEW = '''void draw_frame(ImGuiWindow* w) {
    if (rise_skin()) {  // (MH4U Rust) a fine gold line inside the window
        const float ln = std::max(1.5f, ImGui::GetFontSize() * .1f), m = ln * 2.5f;
        ImDrawList* dl = w->DrawList;
        dl->PushClipRectFullScreen();
        dl->AddRect(ImVec2(w->Pos.x + m, w->Pos.y + m), ImVec2(w->Pos.x + w->Size.x - m, w->Pos.y + w->Size.y - m),
                    fade(theme().accent, .55f), std::max(0.f, w->WindowRounding - m), ln * .7f);
        dl->PopClipRect();
        return;
    }
    if (!theme().game) return;
'''

EDITS = [(PLATE_HEAD, PLATE_NEW), (TAB_OLD, TAB_NEW), (FRAME_OLD, FRAME_NEW)]


def main():
    root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "upstream")
    path = root / "app_native/settings_panel.cpp"
    text = path.read_text(encoding="utf-8")
    if "rise_skin" in text:
        print("Menu Rise sudah terpasang, tidak ada yang diubah.")
        return
    if "THEME_RISE" not in text:
        sys.exit("BERHENTI: tema Rise (Tahap 1b, ci/patch_tema_rise.py) belum terpasang.")
    for old, _ in EDITS:
        if text.count(old) != 1:
            sys.exit(f"BERHENTI: penanda '{old.strip()[:60]}...' cocok {text.count(old)} kali (harus 1). Tidak ada berkas yang diubah.")
    for old, new in EDITS:
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")
    print("OK: menu Rise (plate, tab aktif, bingkai) terpasang di settings_panel.cpp")


if __name__ == "__main__":
    main()
