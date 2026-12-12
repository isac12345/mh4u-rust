# Perintah singkat untuk Claude - kelarin semua UI MH4U Pocket

Tanggal: 12 Des 2026
Dari: user via agent OpenCode
Sumber lengkap: monster-hunter/laporan-mh4u-pocket-SATU-LAPORAN-CLAUDE.md
Gambar acuan: monster-hunter/ui-referensi-run16/ di repo laporan ini

## Perintah (copy-paste ke Claude)

```
KELARIN SEMUA KERJAAN DI laporan-mh4u-pocket-SATU-LAPORAN-CLAUDE.md
DALAM 1x JALAN. Jangan tanya persetujuan lagi, keputusan user sudah
final di laporan itu. Kerjakan urutan D-E-A-B-C-F-G dalam satu
rangkaian commit, lalu SATU build CI. Jangan push saat CI jalan.

Inti perintah:
1. Peta quest perbaiki sampai muncul (bukti ini: hud_map=-310 134 55,
   hud_hidden=1056 hanya target+signal, part map tidak ada di log
   saat quest). Peta default kanan atas, bisa dipindah dari editor.
2. Back HP samakan dengan tombol "<" panel: satu back = satu naik
   halaman, di halaman utama = tutup.
3. Tombol selalu tampil semua scene gaya Khorne. Sembunyi hanya
   cinematic/loading/layar depan atau tombol sembunyi khusus user.
   cleanView dibalik: default semua tampil.
4. Kulit tombol Rise sungguhan: ganti glyph per senjata digambar
   ulang di kode, bukan cuma latar Style A di belakang sprite lama.
   Acuan gambar di folder ui-referensi-run16 repo laporan.
5. Sentuh main dimatikan BERTAHAP: hanya menu yang D-pad-nya terbukti
   (menu utama). Papan quest, peta dunia, Guild Card tetap sentuh
   sampai terbukti di HP. Pengaturan tetap sentuh penuh.
6. Pengaturan dikelompokkan ulang ramah awam: 4 kelompok depan
   (Rasa main, Layar dan peta, Gambar dan lancar, Data saya),
   semua kunci ahli masuk laci Lanjutan, tambah kotak cari.
   Nama kunci setelan TIDAK diganti.
7. Satu editor gabungan "Atur tampilan" untuk tombol, HUD, dan
   posisi menu. Posisi pecahan 0-1 layar.

Batasan mutlak: id tombol, input, combo, timing, nama kunci
setelan, dan format data user TIDAK berubah. Scope hanya UI tombol
+ pengaturan milik APK. Art menu game/data game tidak digambar ulang.

Sesudah CI hijau, berhenti. Agent akan tes di HP minimal 5 menit
(menu utama, papan quest, peta saat quest, back HP, bar item
vertikal desa/perburuan, lock-on) lalu lapor hasil tesnya.
```

## Catatan agent
- Build terakhir db0b9a9, CI run 48782934770 hijau.
- Belum ada commit setelah db0b9a9 saat file ini dibuat.
- Keputusan user yang sudah final ada di SATU LAPORAN bagian A-G.
- Jangan kerjakan prompt Gemini. Acuan cukup gambar di GitHub.
