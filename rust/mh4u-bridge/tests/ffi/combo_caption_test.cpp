// Menguji combo_caption() (disalin dari ci/patch_combo_labels.py) dengan pengganti ImGui, ditautkan ke pustaka Rust.
#include <algorithm>
#include <cfloat>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>

#define MH4U_RUST 1
struct ImVec2 {
    float x, y;
    ImVec2(float x_ = 0, float y_ = 0) : x(x_), y(y_) {}
};
typedef unsigned ImU32;
#define IM_COL32(r, g, b, a) ((ImU32)(((a) << 24) | ((b) << 16) | ((g) << 8) | (r)))
struct ImFont {
    ImVec2 CalcTextSizeA(float fs, float, float, const char *t) const { return ImVec2(fs * .5f * strlen(t), fs); }
};
struct ImDrawList {
    std::vector<std::string> texts;
    void AddText(ImFont *, float, ImVec2, ImU32, const char *t) { texts.push_back(t); }
};
struct Geo { ImVec2 c; float r; };
struct { int weapon = -1; } g_game;
static ImU32 fade(ImU32 c, float) { return c; }
static const ImU32 INK = 0xffffffffu;
std::string combo_text(uint64_t m) {  // urutan dan bit seperti COMBO_NAMES di touch.cpp
    static const struct { const char *n; uint64_t b; } N[] = {{"A", 1}, {"B", 2}, {"X", 1u << 10}, {"Y", 1u << 11}, {"L", 1u << 9}, {"R", 1u << 8}};
    std::string t;
    for (const auto &n : N) if (m & n.b) t += (t.empty() ? "" : "+") + std::string(n.n);
    return t;
}

#include "helper_extracted.inc"

static int fails = 0;
static void expect(int weapon, uint64_t mask, const char *want) {
    g_game.weapon = weapon;
    ImDrawList dl;
    ImFont font;
    combo_caption(&dl, &font, Geo{ImVec2(100, 100), 40}, mask, 1.0f);
    const bool ok = want ? (dl.texts.size() == 2 && dl.texts[0] == want && dl.texts[1] == want) : dl.texts.empty();
    std::printf("%s weapon=%d combo=%s -> %s\n", ok ? "ok  " : "GAGAL", weapon, combo_text(mask).c_str(), dl.texts.empty() ? "(kosong)" : dl.texts[0].c_str());
    fails += !ok;
}
int main() {
    const uint64_t A = 1, B = 2, X = 1u << 10, R = 1u << 8;
    expect(0, A | X, "Rising");           // Great Sword
    expect(2, A | X, nullptr);            // Hammer: tanpa kombo
    expect(-1, A | X, nullptr);           // senjata belum diketahui
    expect(9, A | X | R, "Jump Smash");   // Gunlance, R+X+A
    expect(13, R | X, "Kinsect");         // Insect Glaive
    expect(13, B | R, "Vault");
    expect(3, A | R, "Counter");          // Lance
    expect(0, 0, nullptr);                // tombol kombo kosong
    return fails ? 1 : 0;
}
