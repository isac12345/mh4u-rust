// Pembanding: inti app_settings.cpp Khorne (tag v1.0.2.7) disalin apa adanya, hanya tanpa SDL,
// diag, dan fungsi di luar INI. Dipakai tests/diff/fuzz.py untuk membandingkan keluaran dengan Rust.
// Pemakaian: oracle <berkas.ini> <berkas-operasi>
#include <strings.h>

#include <algorithm>
#include <atomic>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <mutex>
#include <string>
#include <vector>

#define MH4U_APP_NAME "TESTAPP"

namespace {
struct Line {
    std::string text, section, key, value;
    bool header = false;
};
std::mutex g_mutex;
std::string g_path;
std::vector<Line> g_lines;
bool g_loaded = false;
std::atomic<unsigned> g_version{0};

std::string trim(const std::string& s) {
    size_t a = 0, b = s.size();
    while (a < b && (s[a] == ' ' || s[a] == '\t')) ++a;
    while (b > a && (s[b - 1] == ' ' || s[b - 1] == '\t' || s[b - 1] == '\r' || s[b - 1] == '\n')) --b;
    return s.substr(a, b - a);
}
bool same(const std::string& a, const char* b) { return !strcasecmp(a.c_str(), b); }

void read_locked() {
    g_lines.clear();
    g_loaded = true;
    std::ifstream in(g_path);
    std::string raw, section;
    while (std::getline(in, raw)) {
        Line l;
        l.text = raw;
        const std::string t = trim(raw);
        if (!t.empty() && t[0] == '[' && t.back() == ']') {
            section = trim(t.substr(1, t.size() - 2));
            l.header = true;
            l.section = section;
        } else if (!t.empty() && t[0] != '#' && t[0] != ';') {
            const size_t eq = t.find('=');
            if (eq != std::string::npos) {
                l.section = section;
                l.key = trim(t.substr(0, eq));
                l.value = trim(t.substr(eq + 1));
            }
        }
        g_lines.push_back(std::move(l));
    }
}
void load_locked() {
    if (!g_loaded) read_locked();
}
const Line* find_locked(const char* section, const char* key) {
    const Line* found = nullptr;
    for (const Line& l : g_lines)
        if (!l.key.empty() && same(l.section, section) && same(l.key, key)) found = &l;
    return found;
}
}  // namespace

std::string app_setting(const char* section, const char* key, const std::string& fallback = "") {
    std::lock_guard lock(g_mutex);
    load_locked();
    const Line* l = find_locked(section, key);
    return l && !l->value.empty() ? l->value : fallback;
}
int app_setting_int(const char* section, const char* key, int fallback) {
    const std::string v = app_setting(section, key);
    char* end = nullptr;
    const long n = v.empty() ? 0 : std::strtol(v.c_str(), &end, 10);
    return v.empty() || end == v.c_str() ? fallback : static_cast<int>(n);
}
bool app_setting_bool(const char* section, const char* key, bool fallback) {
    const std::string v = app_setting(section, key);
    for (const char* on : {"on", "1", "true", "yes", "shown"})
        if (same(v, on)) return true;
    for (const char* off : {"off", "0", "false", "no", "hidden"})
        if (same(v, off)) return false;
    return fallback;
}
void app_setting_set(const char* section, const char* key, const std::string& value) {
    std::lock_guard lock(g_mutex);
    load_locked();
    for (auto it = g_lines.rbegin(); it != g_lines.rend(); ++it)
        if (!it->key.empty() && same(it->section, section) && same(it->key, key)) {
            it->value = value;
            it->text = it->key + " = " + value;
            return;
        }
    Line l;
    l.section = section, l.key = key, l.value = value, l.text = std::string(key) + " = " + value;
    int last = -1;
    for (int i = 0; i < static_cast<int>(g_lines.size()); ++i)
        if (same(g_lines[i].section, section) && (g_lines[i].header || !g_lines[i].key.empty())) last = i;
    if (last >= 0) {
        g_lines.insert(g_lines.begin() + last + 1, std::move(l));
        return;
    }
    if (g_lines.empty()) {
        Line note;
        note.text = "# " MH4U_APP_NAME ": the app's own options (its settings menu writes them; the game's are in mh4u.ini)";
        g_lines.push_back(note);
    }
    if (!trim(g_lines.back().text).empty()) g_lines.push_back(Line{});
    Line head;
    head.text = std::string("[") + section + "]", head.section = section, head.header = true;
    g_lines.push_back(std::move(head));
    g_lines.push_back(std::move(l));
}
void app_setting_remove(const char* section, const char* key) {
    std::lock_guard lock(g_mutex);
    load_locked();
    for (auto it = g_lines.begin(); it != g_lines.end();)
        if (!it->key.empty() && same(it->section, section) && same(it->key, key))
            it = g_lines.erase(it);
        else
            ++it;
}
bool app_settings_save(std::string* error) {
    std::lock_guard lock(g_mutex);
    load_locked();
    const std::string tmp = g_path + ".tmp";
    {
        std::ofstream out(tmp, std::ios::trunc);
        for (const Line& l : g_lines) out << l.text << "\n";
        out.flush();
        if (!out) {
            if (error) *error = "Could not write " + g_path;
            std::remove(tmp.c_str());
            return false;
        }
    }
    if (std::rename(tmp.c_str(), g_path.c_str()) != 0) {
        if (error) *error = "Could not write " + g_path;
        std::remove(tmp.c_str());
        return false;
    }
    g_version.fetch_add(1);
    return true;
}

// ---- pelaksana operasi (hanya untuk uji banding)
static std::vector<std::string> fields(const std::string& s) {
    std::vector<std::string> v;
    size_t a = 0;
    for (;;) {
        const size_t b = s.find('\t', a);
        v.push_back(s.substr(a, b == std::string::npos ? b : b - a));
        if (b == std::string::npos) break;
        a = b + 1;
    }
    return v;
}
int main(int argc, char** argv) {
    if (argc != 3) return 2;
    g_path = argv[1];
    read_locked();
    std::ifstream ops(argv[2], std::ios::binary);
    std::string line;
    while (std::getline(ops, line)) {
        if (line.empty()) continue;
        const auto f = fields(line);
        if (f[0] == "get") {
            const std::string v = app_setting(f[1].c_str(), f[2].c_str(), f[3]);
            std::printf("get\t");
            std::fwrite(v.data(), 1, v.size(), stdout);
            std::printf("\n");
        } else if (f[0] == "geti") {
            std::printf("geti\t%d\n", app_setting_int(f[1].c_str(), f[2].c_str(), std::atoi(f[3].c_str())));
        } else if (f[0] == "getb") {
            std::printf("getb\t%d\n", app_setting_bool(f[1].c_str(), f[2].c_str(), f[3] == "1") ? 1 : 0);
        } else if (f[0] == "set") {
            app_setting_set(f[1].c_str(), f[2].c_str(), f[3]);
        } else if (f[0] == "rm") {
            app_setting_remove(f[1].c_str(), f[2].c_str());
        } else if (f[0] == "save") {
            std::string err;
            if (app_settings_save(&err)) std::printf("save\tok\n"); else std::printf("save\t%s\n", err.c_str());
        } else if (f[0] == "reload") {
            std::lock_guard lock(g_mutex);
            read_locked();
        } else if (f[0] == "version") {
            std::printf("version\t%u\n", g_version.load());
        }
    }
    return 0;
}
