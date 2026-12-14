# Rencana bertahap MH4U Rust (diperbarui 13 Des 2026)

## Keputusan yang sudah diambil
- **Tujuan utama**: menulis lapisan aplikasi dengan Rust (milik sendiri, sambil belajar). Hybrid boleh bila ada kode
  yang mewajibkan bahasa lain; tiap pengecualian dicatat di sini.
- **Basis**: Khorne 4u-native, tag v1.0.2.7 (commit 5b5ed95), disalin ke `upstream/` (lihat `UPSTREAM.md`).
- **Build hanya lewat GitHub CI.** Agen di Termux yang push, memantau CI, dan melapor. Jangan push saat CI jalan.
- **HP target**: itel P65 (Unisoc T615, 8 GB). Garis dasar sementara: 58,4 fps (menit 5-19 dari 1 sesi), tag `tahap-1`.
- **Tampilan**: ingin rombak tombol dan menu ke gaya Rise. Tiga lapis yang bebas dikombinasikan: layout (Konsol atau
  Mobile Rise), skin tombol (Khorne atau Rise), tema warna menu. Semua tombol Khorne tetap ada.
- **Library game** dibuat oleh aplikasi di HP dari salinan game sendiri (USA 1.3.0). Tidak pernah masuk repo.
- **Repo publik**: tanpa data game, tanpa screenshot UI game orang lain (`references/` lokal saja).

## Status
| Tahap | Isi | Status |
|---|---|---|
| 0 | Repo, salinan upstream, lisensi, .gitignore | selesai |
| 1 | CI membangun APK, terpasang berdampingan, garis dasar | selesai (tag `tahap-1`) |
| 1b | Tema warna Rise di menu (perubahan uji C++) | selesai; tombol di game tidak ikut (warnanya literal di touch.cpp) |
| Modul 1 | Inti INI di Rust + uji banding dengan C++ asli | selesai, lulus CI (belum tersambung ke APK) |
| Paket Rise v1 | Gambar tombol + profil Mobile (Rise), data saja | dibuat, belum diuji di HP |
| 1.5 | Hello Rust masuk APK | paket siap, menunggu agen |
| UI | Kombo, D-pad, label per senjata, rombak menu | lihat `docs/03-ui-rise.md` |
| 2 | Jembatan C untuk modul Rust | belum |
| 3 | Modul INI tersambung ke aplikasi | belum |
| 4 | Kerangka Rust menggantikan `android_main.cpp` | belum |
| 5 | Pindah modul lain satu per satu (sentuh dan menu paling akhir) | belum |

## Urutan berikutnya
1. Tahap 1.5 (Hello Rust) dan pasang paket Rise v1 di HP, lalu foto layar.
2. Survei 11 (format kombo, deteksi senjata) lalu paket Rise v2 (kombo + D-pad).
3. Jalur B: rombak tampilan menu setelan lewat C++ (`touch_panel` di `settings_panel.cpp`).
4. Tahap 2 dan 3: jembatan C, modul INI di Rust tersambung.

## Aturan tetap
- Satu perubahan per build CI. Jangan push saat CI jalan.
- Nama kunci setelan dan format data pengguna tidak berubah.
- Tag git untuk tiap tahap yang berhasil.
- Jangan bagikan APK ke orang lain sebelum `NOTICE.md` bagian "Sebelum APK dibagikan" dipenuhi.
