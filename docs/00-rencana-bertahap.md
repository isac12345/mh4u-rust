# Rencana bertahap MH4U Rust

Dokumen ini menggantikan rencana lama di README untuk urutan kerja. Laporan lama di `docs/`
tetap sebagai arsip (sebagian besar tentang proyek Zax/Pocket sebelumnya).

## Keputusan yang sudah diambil

- **Tujuan utama**: menulis lapisan aplikasi dengan Rust (milik sendiri, sambil belajar).
  Fitur tambahan (tombol skill gaya Zax, kulit Rise, modul performa Zax) masuk backlog.
- **Basis**: Khorne `4u-native`, tag `v1.0.2.7`, commit `5b5ed95` (lihat `UPSTREAM.md`).
- **Hybrid boleh** kalau memang ada kode yang mewajibkan bahasa lain. Tiap pengecualian dicatat
  di sini dengan alasannya.
- **HP target**: itel P65 (Unisoc, 8 GB RAM). Sudah pernah main Khorne dan Zax di sana, masing-masing 60 fps.
- **Build hanya lewat GitHub CI.** Agen di Termux yang push, memantau CI, dan melapor.
  Jangan push saat CI jalan.
- **Library game** (`libmh4u_code_native.so`) dibuat oleh aplikasi di HP dari salinan game milik
  sendiri (USA 1.3.0). Tidak pernah masuk repo.
- **Pengukuran**: quest biasa di map awal (tutorial), 15 menit, 3 kali per versi, HP dingin,
  kecerahan dan charger sama. Pakai counter fps dan suhu bawaan Khorne. Lembar uji: Sheet "Lembar uji Khorne vs Zax (itel P65)".

## Yang tetap bukan Rust (alasan)

| Bagian | Bahasa | Alasan |
|---|---|---|
| `android/` (Activity, Service, Gradle) | Java | Android mewajibkan; SDL juga memanggil Java |
| `mh4n/` (runtime game) | C++ | Mesin hasil recompile, kita hanya memanggilnya |
| SDL3, libadrenotools, backend ImGui, secp256k1 | C/C++ | Pustaka pihak ketiga |
| Lapisan jembatan `extern "C"` | C++ tipis | Rust tidak bisa memanggil C++ langsung |

Belum diputuskan: `settings_panel.cpp` (7.737 baris, ImGui). Ditulis ulang di Rust paling akhir,
atau dibiarkan C++ kalau terlalu berat.

## Tahap

**Tahap 0 - Persiapan (tanpa kode)**
- Salin upstream ke `upstream/` (`ci/vendor_upstream.sh`), pasang `.gitignore`, `NOTICE.md`, `UPSTREAM.md`.
- Buat kunci tanda tangan dan simpan sebagai GitHub Secrets (`ci/make_keystore.sh`).
- Selesai kalau: repo punya struktur di atas dan tidak ada berkas game di dalamnya.

**Tahap 1 - Basis polos lewat CI**
- Workflow `.github/workflows/build-apk.yml` membangun `upstream/` apa adanya (plus identitas fork).
- Selesai kalau: CI hijau, APK terpasang di P65 berdampingan dengan Khorne resmi, library game
  berhasil dibuat di HP, game jalan.
- Lalu ukur garis dasar (fps rata-rata, fps terendah, suhu, crash) di Sheet uji.

**Tahap 1.5 - Hello Rust**
- Satu crate Rust minimal dibangun CI (`cargo-ndk`) menjadi `.so` kecil yang ikut masuk APK dan
  mencetak satu baris log saat aplikasi mulai.
- Selesai kalau: baris log itu terlihat di HP. Tujuannya membuktikan toolchain, bukan fitur.

**Tahap 2 - Inventaris dan jembatan C**
- Dari survei: aplikasi memakai 12 header `mh4n` dan 39 simbol utama. Hanya `Runtime`, `Options`,
  `BootStep` yang jelas C++ murni.
- Tulis lapisan `extern "C"` tipis untuk simbol yang dibutuhkan modul pertama.

**Tahap 3 - Modul Rust pertama**
- `present_pacing` + `perfstats` (751 baris, sudah memakai `pacing_trace.h`).
- Selesai kalau: fps dan suhu di skenario uji tidak lebih buruk dari garis dasar (selisih dalam
  batas ulangan), dan tidak ada crash baru.

**Tahap 4 - Kerangka Rust menggantikan `android_main.cpp`** (1.720 baris)
- Rust memegang main loop, memuat library game lewat jembatan, menjalankan game.
- Modul C++ lain tetap ditautkan ke `libmain.so` yang sama dan dipindah satu per satu.

**Tahap 5 - Pindah modul satu per satu**
- Urutan: yang kecil dan jelas dulu (`display_vsync`, `thread_place`, `perf_hint`), sentuh dan
  setelan paling akhir (`touch.cpp` 5.746 baris, `settings_panel.cpp` 7.737 baris).
- Aturan: satu modul per langkah, ukur ulang, batalkan kalau memburuk.

## Aturan tetap

- Satu perubahan per build CI. Jangan push saat CI jalan.
- Nama kunci setelan dan format data pengguna tidak berubah.
- Tag git untuk tiap tahap yang berhasil (`tahap-1`, `tahap-3`, ...) supaya bisa kembali.
- Jangan bagikan APK ke orang lain sebelum `NOTICE.md` bagian "Sebelum APK dibagikan" dipenuhi.
- Upstream terus rilis. Setelah modul diganti Rust, perbaikan dari Khorne harus dibawa manual
  (`UPSTREAM.md`, bagian "Memperbarui").
