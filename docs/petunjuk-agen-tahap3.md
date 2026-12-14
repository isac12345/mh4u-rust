# Petunjuk agen: Tahap 3 (inti INI di Rust)

Syarat: Tahap 1.5 sudah ditandai (`tahap-1.5`) dan CI-nya hijau. Jangan push saat CI jalan.

1. `unzip -o mh4u-rust-tahap3-ini-rust.zip -d ~/mh4u-rust`
   Menimpa: `rust/Cargo.toml`, `rust/Cargo.lock`, `rust/mh4u-ini/src/lib.rs`, `rust/mh4u-ini/tests/diff/fuzz.py`,
   `rust/mh4u-bridge/**`, `.github/workflows/rust-tests.yml`. Menambah: `ci/patch_ini_rust.py`, `docs/*`.
2. `python3 ci/patch_ini_rust.py upstream`
   Kalau mencetak "BERHENTI", kirim outputnya ke Claude; JANGAN mengedit manual.
3. `git status --short` harus menunjukkan: rust/*, ci/patch_ini_rust.py, docs/*, .github/workflows/rust-tests.yml,
   upstream/app_native/app_settings.cpp, upstream/app_native/CMakeLists.txt. Tidak ada yang lain.
4. Tambahkan ke `UPSTREAM.md`, bagian "Perubahan dari upstream":
   ```
   - Tahap 3: app_native/app_settings.cpp (tiga blok #ifdef MH4U_RUST yang memanggil rust/mh4u-bridge/src/ini_ffi.rs;
     kode asli tetap di cabang #else) dan CMakeLists.txt (target_compile_definitions MH4U_RUST=1).
   ```
5. `git add -A && git commit -m "Tahap 3: inti mh4u-app.ini berjalan di Rust" && git tag tahap-3 && git push origin main --tags`
6. Pantau CI "Rust tests" (termasuk uji banding) dan "Build APK". Laporkan dengan format biasa.
7. Setelah APK terpasang: jalankan aplikasi, ubah satu setelan di menu, Save, tutup, buka lagi. Laporkan apakah nilainya
   bertahan, dan tempel isi `mh4u-app.ini` (hapus Nickname/Password/Address bila ada).
