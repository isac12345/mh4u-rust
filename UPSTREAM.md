# Upstream

Basis proyek ini adalah **MH4U for Android (4u-native)** karya khorne-hub.

- Repo: https://github.com/khorne-hub/4u-native
- Tag terpin: `v1.0.2.7`
- Commit: `5b5ed956048a71607f10b8c42098897d3ee9228c` (9 Des 2026)
- Lokasi di repo ini: `upstream/` (salinan utuh tanpa riwayat git, dibuat oleh `ci/vendor_upstream.sh`)

## Perubahan dari upstream

Saat ini: tiga perubahan (tema warna "Rise", jembatan Rust, inti INI di Rust).

- Tahap 3: app_native/app_settings.cpp (tiga blok #ifdef MH4U_RUST yang memanggil rust/mh4u-bridge/src/ini_ffi.rs;
  kode asli tetap di cabang #else) dan CMakeLists.txt (target_compile_definitions MH4U_RUST=1).
- Tahap 1.5: app_native/CMakeLists.txt (blok MH4U_RUST_LIB setelah target_link_libraries(main PRIVATE adrenotools))
  dan app_native/rust_bridge.cpp (baru). Menautkan rust/mh4u-bridge bila MH4U_RUST_LIB diisi CI.
- Tahap 1b: tema warna "Rise" (settings_panel.cpp: enum, THEME_KEYS, struct Theme, pilihan menu;
  settings_locale.h: nama tampilan). Kunci INI baru: [Interface] Theme = rise.
  Alasan: perubahan uji jalur ubah/CI/pasang, dan awal tema Rise.

Saat build, CI menyesuaikan salinan kerja (bukan berkas yang di-commit):

- `ci/apply_fork_identity.py`: mengganti applicationId, versionName, authority provider log di manifest,
  nama aplikasi, serta dua literal di Java yang harus ikut id fork (authority `LogProvider` dan folder
  external files di `AppHome`). Sisa rujukan ke id upstream yang tidak dikenal menghentikan build.
  Satu rujukan sengaja dibiarkan: extra Intent `com.mh4u.native.PID` (`PhoenixActivity`).
  Tujuannya APK terpasang berdampingan dengan Khorne resmi dan jelas bertanda versi ubahan.
- `ci/patch_build_scripts.py`: `scripts/build_apk.sh` memanggil `sh ./gradlew`, padahal gradlew butuh bash
  (di Ubuntu `sh` adalah dash). Di salinan kerja diganti menjadi `bash ./gradlew`.

Setiap perubahan lain pada `upstream/` harus dicatat di sini (berkas, alasan, tahap).

## Memperbarui ke tag baru

1. Pilih tag baru, baca CHANGELOG upstream.
2. Ubah `TAG` dan `COMMIT` di `ci/vendor_upstream.sh`.
3. Salin ke folder kosong terpisah, bandingkan dengan `upstream/` (`diff -ru`), lalu gabungkan
   perubahan kita secara manual. Jangan menimpa `upstream/` begitu saja.
