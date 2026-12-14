#!/usr/bin/env python3
"""Menautkan crate Rust (rust/mh4u-bridge) ke libmain.so (Tahap 1.5: Hello Rust).

    python ci/patch_rust_bridge.py upstream

Perubahan pada salinan Khorne (jalankan SEKALI, lalu commit):
  app_native/CMakeLists.txt   blok `if(DEFINED ENV{MH4U_RUST_LIB})` setelah `target_link_libraries(main PRIVATE adrenotools)`
  app_native/rust_bridge.cpp  berkas baru: memanggil mh4u_rust_hello() sekali saat libmain.so dimuat

Tanpa variabel lingkungan MH4U_RUST_LIB, build berjalan persis seperti upstream. Tiap penggantian harus cocok
tepat satu kali; kalau tidak, skrip berhenti tanpa mengubah apa pun.
"""
import pathlib
import sys

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "upstream")
cmake_path = root / "app_native/CMakeLists.txt"
bridge_path = root / "app_native/rust_bridge.cpp"

ANCHOR = "target_link_libraries(main PRIVATE adrenotools)\n"
BLOCK = ANCHOR + """# MH4U Rust: when the build sets MH4U_RUST_LIB (the path of rust/mh4u-bridge's static library, built by CI), it is
# linked into libmain.so and rust_bridge.cpp calls into it once at load. Without it, nothing changes.
if(DEFINED ENV{MH4U_RUST_LIB})
  add_library(mh4u_rust STATIC IMPORTED)
  set_target_properties(mh4u_rust PROPERTIES IMPORTED_LOCATION "$ENV{MH4U_RUST_LIB}")
  target_sources(main PRIVATE rust_bridge.cpp)
  target_link_libraries(main PRIVATE mh4u_rust)
endif()
"""
BRIDGE = """// MH4U Rust: calls the Rust side (rust/mh4u-bridge) once, when libmain.so is loaded.
// Built only when the build sets MH4U_RUST_LIB (see CMakeLists.txt).
extern "C" void mh4u_rust_hello(void);

namespace {
struct RustHello {
    RustHello() { mh4u_rust_hello(); }
} g_rust_hello;
}  // namespace
"""

text = cmake_path.read_text(encoding="utf-8")
if "MH4U_RUST_LIB" in text:
    print("Jembatan Rust sudah terpasang, tidak ada yang diubah.")
    sys.exit(0)
if text.count(ANCHOR) != 1:
    sys.exit(f"BERHENTI: jangkar '{ANCHOR.strip()}' cocok {text.count(ANCHOR)} kali (harus 1). Tidak ada berkas yang diubah.")
if bridge_path.exists():
    sys.exit("BERHENTI: app_native/rust_bridge.cpp sudah ada. Tidak ada berkas yang diubah.")

cmake_path.write_text(text.replace(ANCHOR, BLOCK), encoding="utf-8")
bridge_path.write_text(BRIDGE, encoding="utf-8")
print("OK: CMakeLists.txt diubah dan rust_bridge.cpp dibuat di", root / "app_native")
