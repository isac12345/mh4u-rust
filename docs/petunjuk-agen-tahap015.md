# Petunjuk agen: Tahap 1.5 (Hello Rust)

Syarat: Tahap 1 sudah ditandai (`tahap-1`). Jangan push saat CI jalan.

1. `unzip -o mh4u-rust-tahap015-hello-rust.zip -d ~/mh4u-rust`
   (menimpa `.github/workflows/build-apk.yml`, `rust/Cargo.toml`, `rust/Cargo.lock`; menambah
   `rust/mh4u-bridge/`, `ci/patch_rust_bridge.py`, `docs/`).
2. `python3 ci/patch_rust_bridge.py upstream`
   Kalau mencetak "BERHENTI", kirim outputnya ke Claude; JANGAN mengedit manual.
3. `git status --short` harus menunjukkan: workflow, rust/Cargo.*, rust/mh4u-bridge/, ci/patch_rust_bridge.py,
   docs/*, upstream/app_native/CMakeLists.txt, upstream/app_native/rust_bridge.cpp. Tidak ada yang lain.
4. Tambahkan ke `UPSTREAM.md`, bagian "Perubahan dari upstream":
   ```
   - Tahap 1.5: app_native/CMakeLists.txt (blok MH4U_RUST_LIB setelah target_link_libraries(main PRIVATE adrenotools))
     dan app_native/rust_bridge.cpp (baru). Menautkan rust/mh4u-bridge bila MH4U_RUST_LIB diisi CI.
   ```
5. `git add -A && git commit -m "Tahap 1.5: Hello Rust (mh4u-bridge ditautkan ke libmain.so)"
   git tag tahap-1.5 && git push origin main --tags`
6. Pantau CI "Build APK" dan "Rust tests". Laporkan dengan format biasa. Bila hijau:
   `gh run download <id> -n mh4u-rust-apk -D ~/apk-tahap15`, laporkan SHA-256 dan ukuran APK
   (bandingkan dengan APK Tahap 1: ukuran seharusnya naik sekitar 1 MB).
7. Setelah APK terpasang dan dijalankan SEKALI (sampai layar GAME FILES), periksa:
   `cat /sdcard/Android/data/com.mh4u.native.rustfork/files/rust_hello.txt`
   Laporkan isinya persis, atau "TIDAK ADA" bila berkas tidak ada, plus
   `logcat -d | grep MH4U-Rust` bila bisa.
