#!/usr/bin/env python3
"""Mengalihkan inti mh4u-app.ini di app_settings.cpp ke Rust (Tahap 3).

    python ci/patch_ini_rust.py upstream

Perubahan (jalankan SEKALI, lalu commit):
  app_native/app_settings.cpp  tiga blok dibungkus `#ifdef MH4U_RUST ... #else <asli> #endif`:
      init/path/reload/app_setting, set/remove, save.
  app_native/CMakeLists.txt    menambah `target_compile_definitions(main PRIVATE MH4U_RUST=1)` di blok MH4U_RUST_LIB.

Kode asli tetap ada di cabang #else, jadi tanpa MH4U_RUST (build PC, atau build tanpa Rust) tidak ada yang berubah.
Tanda tangan fungsi publik tidak berubah, jadi pemanggilnya (settings_panel.cpp dan lain-lain) tidak disentuh.
Tiap penanda harus cocok tepat satu kali; kalau tidak, skrip berhenti tanpa mengubah apa pun.
"""
import pathlib
import sys

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "upstream")
cpp_path = root / "app_native/app_settings.cpp"
cmake_path = root / "app_native/CMakeLists.txt"

RUST_A = r'''extern "C" {  // mh4u-ini, in Rust (rust/mh4u-bridge/src/ini_ffi.rs)
void mh4u_ini_open(const char* path, const char* app_name);
void mh4u_ini_reload(void);
size_t mh4u_ini_get(const char* section, const char* key, char* out, size_t cap, int* found);
void mh4u_ini_set(const char* section, const char* key, const char* value);
void mh4u_ini_remove(const char* section, const char* key);
int mh4u_ini_save(char* err, size_t cap);
}

namespace {
bool g_rust_open = false;  // (the file is in the Rust store)

void rust_open_locked() {
    if (g_path.empty()) {
#ifdef __ANDROID__
        const char* ext = SDL_GetAndroidExternalStoragePath();  // (none: the internal folder, as android_main.cpp's)
        if (ext == nullptr) ext = SDL_GetAndroidInternalStoragePath();
#else
        const char* ext = nullptr;  // (the PC's main gives the program's home first: pc_main.cpp)
#endif
        g_path = std::string(ext ? ext : ".") + "/mh4u-app.ini";
    }
    mh4u_ini_open(g_path.c_str(), MH4U_APP_NAME);
    g_rust_open = true;
}

void rust_ensure_locked() {
    if (!g_rust_open) rust_open_locked();
}
}  // namespace

void app_settings_init(const std::string& data_dir) {
    std::lock_guard lock(g_mutex);
    g_path = data_dir + "/mh4u-app.ini";
    rust_open_locked();
}

std::string app_settings_path() {
    std::lock_guard lock(g_mutex);
    rust_ensure_locked();
    return g_path;
}

void app_settings_reload() {
    std::lock_guard lock(g_mutex);
    if (!g_rust_open)
        rust_open_locked();
    else
        mh4u_ini_reload();
}

std::string app_setting(const char* section, const char* key, const std::string& fallback) {
    std::lock_guard lock(g_mutex);
    rust_ensure_locked();
    char buf[256];
    int found = 0;
    const size_t n = mh4u_ini_get(section, key, buf, sizeof buf, &found);
    if (!found) return fallback;
    if (n <= sizeof buf) return std::string(buf, n);
    std::string big(n, '\0');
    mh4u_ini_get(section, key, big.data(), big.size(), &found);
    return big;
}
'''

RUST_B = r'''void app_setting_set(const char* section, const char* key, const std::string& value) {
    std::lock_guard lock(g_mutex);
    rust_ensure_locked();
    mh4u_ini_set(section, key, value.c_str());
}

void app_setting_remove(const char* section, const char* key) {
    std::lock_guard lock(g_mutex);
    rust_ensure_locked();
    mh4u_ini_remove(section, key);
}
'''

RUST_C = r'''bool app_settings_save(std::string* error) {
    std::lock_guard lock(g_mutex);
    rust_ensure_locked();
    char err[512] = {0};
    if (mh4u_ini_save(err, sizeof err) != 0) {
        if (error) *error = err;
        return false;
    }
    g_version.fetch_add(1);
    std::fprintf(stderr, "[Info] App: settings saved (%s)\n", g_path.c_str());
    {  // (1.0.1, diag) what changed since the last save (or the start), with the session's time
        static std::map<std::string, std::string> last;
        static bool have_last = false;
        auto now = diag_read_ini(g_path);
        if (have_last) diag_log_changes("mh4u-app.ini", last, now);
        last = std::move(now);
        have_last = true;
    }
    return true;
}
'''

# (mulai, akhir-tidak-ikut, kode Rust)
BLOCKS = [
    ("void app_settings_init(const std::string& data_dir) {\n", "\nvoid app_colour(ColourAdjust* out) {", RUST_A),
    ("void app_setting_set(const char* section, const char* key, const std::string& value) {\n",
     "\nvoid app_setting_set_int(const char* section, const char* key, int value) {", RUST_B),
    ("bool app_settings_save(std::string* error) {\n", "\nunsigned app_settings_version() {", RUST_C),
]

cpp = cpp_path.read_text(encoding="utf-8")
cmake = cmake_path.read_text(encoding="utf-8")

if "MH4U_RUST" in cpp:
    print("app_settings.cpp sudah dialihkan ke Rust, tidak ada yang diubah.")
    sys.exit(0)

CM_ANCHOR = "  target_link_libraries(main PRIVATE mh4u_rust)\n"
if "MH4U_RUST_LIB" not in cmake or cmake.count(CM_ANCHOR) != 1:
    sys.exit("BERHENTI: blok MH4U_RUST_LIB (Tahap 1.5) belum ada di CMakeLists.txt. Jalankan ci/patch_rust_bridge.py dulu.")
if "MH4U_RUST=1" in cmake:
    sys.exit("BERHENTI: CMakeLists.txt sudah memuat MH4U_RUST=1 tetapi app_settings.cpp belum dialihkan.")

new_cpp = cpp
for start, end, rust in BLOCKS:
    if new_cpp.count(start) != 1 or new_cpp.count(end) != 1:
        sys.exit(f"BERHENTI: penanda '{start.strip()[:50]}...' atau akhirnya tidak cocok tepat satu kali. Tidak ada berkas yang diubah.")
    i = new_cpp.index(start)
    j = new_cpp.index(end)
    if j <= i:
        sys.exit("BERHENTI: urutan penanda tidak sesuai. Tidak ada berkas yang diubah.")
    original = new_cpp[i:j]
    if not original.endswith("\n"):
        original += "\n"
    new_cpp = new_cpp[:i] + "#ifdef MH4U_RUST\n" + rust + "#else\n" + original + "#endif  // MH4U_RUST\n" + new_cpp[j:]

cpp_path.write_text(new_cpp, encoding="utf-8")
cmake_path.write_text(cmake.replace(CM_ANCHOR, CM_ANCHOR + "  target_compile_definitions(main PRIVATE MH4U_RUST=1)\n"), encoding="utf-8")
print("OK: app_settings.cpp dialihkan ke Rust (3 blok) dan MH4U_RUST=1 ditambahkan di CMakeLists.txt")
