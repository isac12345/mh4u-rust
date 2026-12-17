#!/usr/bin/env python3
"""Label kombo per senjata di touch.cpp (Tahap 4a).

    python ci/patch_combo_labels.py upstream

Perubahan pada app_native/touch.cpp (jalankan SEKALI, lalu commit):
  1. fungsi bantu combo_caption() tepat sebelum control_face(), di dalam #ifdef MH4U_RUST
  2. satu panggilan di awal control_face() untuk tombol kombo di luar mode editor

combo_caption() menanyakan label ke Rust (rust/mh4u-bridge/src/labels.rs, fungsi mh4u_combo_label) berdasarkan
senjata di tangan (g_game.weapon) dan teks kombo, lalu menggambarnya kecil di bawah tombol. Tanpa MH4U_RUST tidak
ada yang berubah. Penanda harus cocok tepat satu kali; kalau tidak, skrip berhenti tanpa mengubah apa pun.
"""
import pathlib
import sys

HELPER_BEGIN = "// MH4U Rust: begin combo_caption\n"
HELPER_END = "// MH4U Rust: end combo_caption\n"
HELPER = HELPER_BEGIN + r'''#ifdef MH4U_RUST
extern "C" const char *mh4u_combo_label(int weapon, const char *combo);  // rust/mh4u-bridge/src/labels.rs
// A combined button's move on the weapon in hand, small under the button (nothing when there is none)
void combo_caption(ImDrawList *dl, ImFont *font, const Geo &g, uint64_t mask, float a) {
    if (!mask || g_game.weapon < 0) return;
    const char *label = mh4u_combo_label(g_game.weapon, combo_text(mask).c_str());
    if (!label) return;
    float fs = std::max(g.r * .42f, 10.0f);
    ImVec2 ts = font->CalcTextSizeA(fs, FLT_MAX, 0, label);
    const float room = g.r * 3.4f;
    if (ts.x > room) fs *= room / ts.x, ts = font->CalcTextSizeA(fs, FLT_MAX, 0, label);
    const ImVec2 at(g.c.x - ts.x * .5f, g.c.y + g.r * 1.08f);
    dl->AddText(font, fs, ImVec2(at.x + fs * .05f, at.y + fs * .06f), fade(IM_COL32(0, 0, 0, 255), a * .8f), label);
    dl->AddText(font, fs, at, fade(INK, a), label);
}
#endif
''' + HELPER_END

HEAD = ("void control_face(ImDrawList *dl, ImFont *font, const Layout &l, int i, float w, float h, const State &s, float a) {\n"
        "    Geo g = place(l, i, w, h);\n")
HOOK = ("#ifdef MH4U_RUST\n"
        "    if (is_combo(i) && !s.edit) combo_caption(dl, font, g, g_pub_combo[i - C_COMBO], a);\n"
        "#endif\n")


def main():
    root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "upstream")
    path = root / "app_native/touch.cpp"
    text = path.read_text(encoding="utf-8")
    if "combo_caption" in text:
        print("Label kombo sudah terpasang, tidak ada yang diubah.")
        return
    if text.count(HEAD) != 1:
        sys.exit(f"BERHENTI: awal control_face() cocok {text.count(HEAD)} kali (harus 1). Tidak ada berkas yang diubah.")
    new_head = HELPER + HEAD + HOOK
    path.write_text(text.replace(HEAD, new_head), encoding="utf-8")
    print("OK: touch.cpp: combo_caption() ditambahkan dan dipanggil dari control_face()")


if __name__ == "__main__":
    main()
