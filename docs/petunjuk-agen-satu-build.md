# Petunjuk agen: paket satu-build (tampilan)

Syarat: Tahap 1b (tema Rise), Tahap 1.5, dan Tahap 3 sudah terpasang dan CI-nya hijau. Jangan push saat CI jalan.

1. `unzip -o mh4u-rust-satu-build.zip -d ~/mh4u-rust`
   (menimpa `rust/mh4u-bridge/src/lib.rs` dan `.github/workflows/rust-tests.yml` bila ada; menambah `labels.rs`, patch, alat, docs).
2. `sh ci/apply_ui_patches.sh`
   Menerapkan tiga patch berurutan. Kalau salah satunya mencetak "BERHENTI", kirim outputnya ke Claude dan JANGAN mengedit manual.
3. `git status --short` harus menunjukkan: rust/mh4u-bridge/src/{lib.rs,labels.rs}, rust/mh4u-bridge/tests/ffi/*, ci/*, tools/*,
   tests/*, docs/*, upstream/app_native/settings_panel.cpp, upstream/app_native/touch.cpp. Tidak ada yang lain.
4. Tambahkan ke `UPSTREAM.md`, bagian "Perubahan dari upstream":
   ```
   - Tampilan: settings_panel.cpp (catatan dan baris kredit versi ubahan; rise_skin() dan cabang Rise di plate(),
     tab aktif touch_panel, draw_frame()), touch.cpp (combo_caption() dan satu pemanggilan di control_face(), di #ifdef MH4U_RUST).
   ```
5. `git add -A && git commit -m "Tampilan: kredit versi ubahan, label kombo per senjata, menu Rise" && git tag tahap-4 && git push origin main --tags`
6. Pantau CI "Rust tests" dan "Build APK". Laporkan dengan format biasa. Bila "Build APK" gagal di settings_panel.cpp atau touch.cpp,
   kirim 200 baris log terakhir (jangan perbaiki sendiri).
7. Setelah hijau: `gh run download <id> -n mh4u-rust-apk -D ~/apk-tahap4`, laporkan SHA-256, ukuran. User yang memasang dan menjalankan
   daftar uji di `docs/07-satu-build.md`. Setelah user selesai main 15 menit, jalankan:
   `python3 tools/fps_from_log.py <log.txt dari HP> --baseline 58.4` dan laporkan hasilnya persis.
