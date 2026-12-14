# Tahap 1.5: Hello Rust

Tujuan: membuktikan rantai alat. Rust dikompilasi oleh CI untuk Android, ditautkan ke `libmain.so`,
dan berjalan di HP. Belum ada fitur; hanya satu baris bukti.

## Cara kerjanya
1. `rust/mh4u-bridge` (crate `staticlib`) mengekspor `mh4u_rust_hello()`.
2. CI membangunnya dengan `cargo build --target aarch64-linux-android`, lalu mengisi variabel
   lingkungan `MH4U_RUST_LIB` dengan jalur `libmh4u_bridge.a`.
3. `app_native/CMakeLists.txt` (diubah oleh `ci/patch_rust_bridge.py`) menautkan pustaka itu hanya kalau
   `MH4U_RUST_LIB` ada, dan menambahkan `app_native/rust_bridge.cpp`.
4. `rust_bridge.cpp` punya satu objek global yang memanggil `mh4u_rust_hello()` saat `libmain.so` dimuat.
   Tidak ada berkas Khorne lain yang disentuh.

## Cara memeriksa di HP
- Berkas: `/sdcard/Android/data/com.mh4u.native.rustfork/files/rust_hello.txt`
  berisi `Hello from Rust: mh4u-bridge 0.1.0` dan waktu unix.
- logcat: `adb logcat -s MH4U-Rust` (atau `logcat -d | grep MH4U-Rust` di Termux bila diizinkan).

## Kalau gagal
- Langkah "Rust untuk Android" gagal: biasanya target belum terpasang atau versi cargo; kirim 100 baris log.
- Tautan gagal di "Build APK" (undefined reference / duplicate symbol): kirim 200 baris log terakhir.
  Pemeriksaan yang sudah dilakukan: di host Linux, pustaka Rust ditautkan ke pustaka bersama dan
  dimuat lewat dlopen, dan fungsinya terpanggil. Android belum dicoba sampai CI ini jalan.
- APK jalan tapi berkas tidak ada: Rust jalan di proses lain atau izin folder; cek logcat dulu.

## Dicatat di UPSTREAM.md
`app_native/CMakeLists.txt` (blok `MH4U_RUST_LIB`) dan `app_native/rust_bridge.cpp` (baru).
