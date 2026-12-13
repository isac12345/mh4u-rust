# MH4U Rust (mulai dari 0)

Proyek baru buatan sendiri. Belum ada kode. Repo ini tempat rencana
dan gambar acuan dulu. Pengerjaan step by step langsung ke Claude.

## Arah proyek
- Basis: source Khorne, khorne-hub/4u-native (bukan emulator,
  kode game di-recompile jadi native, grafik Vulkan).
- Performa: ambil dari Zax (dynamic resolution, upscale FSR dan
  rekonstruksi tepi, modul pacing, penjaga panas/GPU, preset belajar).
- Tombol skill serangan: ambil perilaku Zax (mapping per senjata,
  tombol hidup, timing sama). Kulit digambar ulang gaya Rise.
- Sisanya Khorne: tombol selalu tampil, D-pad menu jempol kanan,
  peta kanan atas dan muncul saat quest, editor tekan lama gear,
  comforts (termasuk Move to skip the flex / hapus flexing pas heal),
  mabar hubs tanpa buka port.
- Lapisan aplikasi baru ditulis Rust. Library game hasil recompile
  (libmh4u_code_native.so) tetap native, disambung lewat FFI.

## Isi repo sekarang
- docs/: SATU LAPORAN CLAUDE, rencana full Rust, keputusan UI user,
  bukti peta quest, perintah singkat, tes run18, audit UI total.
- references/: 6 gambar acuan (HUD sekarang, panel, editor, UI mobile
  download user, sampul TikTok Rise mobile + potongan gameplay-nya).

## Urutan kerja buat Claude (step by step, tiap langkah diukur)
1. Ambil base Khorne pada commit terpin. Build APK polos.
   Ukur fps HD di HP target sebagai garis dasar.
2. Port modul performa Zax satu per satu. Ukur ulang tiap langkah.
   Bagian yang menurunkan fps dibatalkan.
3. Port tombol skill Zax ke lapisan Rust. Id dan timing tetap.
4. Fitur Khorne: comforts, hubs mabar, editor, peta kanan atas.
5. Satu build CI per tahap yang selesai. Jangan push saat CI jalan.

## Aturan
- Scope: tombol sentuh + pengaturan milik APK saja yang dirombak.
  Art menu game adalah data game, tidak digambar ulang.
- Nama kunci setelan dan format data user tidak diubah.
- Build hanya lewat CI. HP tidak dipakai compile.
- Gambar acuan adalah screenshot untuk referensi internal, bukan aset
  untuk dimasukkan ke game.

## Lisensi dan asal
Turunan dari 4u-native karya khorne-hub (GPLv3+ dengan syarat tambahan). Bukan versi resmi.
Lihat NOTICE.md dan UPSTREAM.md.
