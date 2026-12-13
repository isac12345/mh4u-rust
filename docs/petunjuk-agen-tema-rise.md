# Tahap 1b: tema warna Rise (perubahan uji)

Jalankan SETELAH Tahap 1 hijau, APK terpasang, dan garis dasar fps sudah diukur.
Tujuan: membuktikan jalur ubah kode, CI, pasang. Hasilnya langsung terlihat di menu setelan.

1. `python ci/patch_tema_rise.py upstream`
   Kalau mencetak "BERHENTI", kirim outputnya ke Claude dan JANGAN mengedit manual.
2. `git diff --stat` harus menunjukkan tepat 2 berkas:
   `upstream/app_native/settings_panel.cpp` dan `upstream/app_native/settings_locale.h`.
3. Tambahkan ke `UPSTREAM.md`, di bagian "Perubahan dari upstream":
   ```
   - Tahap 1b: tema warna "Rise" (settings_panel.cpp: enum, THEME_KEYS, struct Theme, pilihan menu;
     settings_locale.h: nama tampilan). Kunci INI baru: [Interface] Theme = rise.
     Alasan: perubahan uji jalur ubah/CI/pasang, dan awal tema Rise.
   ```
4. `git add -A && git commit -m "Tahap 1b: tema warna Rise" && git tag tahap-1b && git push origin main --tags`
5. Pantau CI seperti Tahap 1. Jangan push saat CI jalan. Laporkan hasil dengan format yang sama.
6. Setelah terpasang: Menu setelan, Interface, "Menu colours", pilih Rise. Foto layar menu dan tombol, kirim ke Claude.
