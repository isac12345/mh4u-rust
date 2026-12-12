# SATU LAPORAN UNTUK CLAUDE - MH4U Pocket: selesaikan UI dalam 1x jalan

Tanggal: 11 Des 2026
Dari: agent OpenCode (audit HP, read-only, tanpa mengubah kode)
Untuk: Claude AI (semua coding milik Claude)
Sifat: laporan INI menggantikan laporan-laporan kecil sebelumnya soal
UI run16/run18, peta quest, dan keputusan UI. Kerjakan semua di bawah
dalam satu rangkaian commit, lalu satu build CI.

## Keadaan build sekarang
- Repo: isac12345/mh4u-simple, main = db0b9a9.
- CI run 48782934770 HIJAU (artifact run18, MH4U-Pocket-0.0.6.apk,
  50.178.902 byte, SHA-256 5ed44e241b21f5136ca24f754d3bbeb29177bec7a89ec81bfc610c2e842ee55a).
- Sudah terpasang dan dites agent di HP (bukan build kosong).

## Yang SUDAH terbukti jalan di HP (jangan diutak-atik fungsinya)
1. Panel setelan kertas sisi kanan, tanpa D-pad layar penutup. Preset
   terbaca penuh. (run16, run18)
2. Halaman Controls membuka dari ATAS (run18). Masalah ter-scroll
   run15 tidak terulang.
3. D-pad menu buatan sendiri MUNCUL DAN BERFUNGSI di menu utama:
   segitiga atas/bawah/kiri/kanan kiri bawah, ketuk bawah memindah
   pilihan Item Pouch ke Combine. (run18, r18-2/r18-3)
4. Latar tombol Style A: cakram tinta + ring kertas di Confirm/Back
   dan tombol lain. (run16, run18)
5. Bar item vertikal baru (db0b9a9) TERLIHAT di perburuan Arena:
   segitiga atas, slot potion, segitiga bawah di tepi kanan.
   Tidak terlihat di desa, kemungkinan memang khusus field/hunt.
6. Tombol "<" di kepala panel berfungsi naik satu halaman.
7. Tidak ada crash FATAL selama semua tes.

## Keputusan user yang WAJIB dikerjakan (inti laporan ini)
Ruang lingkup final (koreksi user): HANYA UI milik APK.
- Tombol sentuh in-game (kulit, posisi, tampil).
- Layar pengaturan APK (PocketPanel, editor, panel data APK).
Menu game, dialog, papan quest, art layar atas = data game engine.
Tidak digambar ulang. Hanya posisi/ukuran/tampil boleh diatur.

### A. Tombol selalu tampil gaya Khorne
- Semua tombol inti tampil terus di desa, perburuan, dan menu.
  Tidak hilang otomatis per scene.
- Sembunyi hanya saat cinematic/loading/layar depan, atau saat user
  menekan tombol sembunyi khusus yang disediakan.
- Saklar lama cleanView (ZaxMotorControls.java:736-737, default false,
  baris PocketPanel.java:292) dibalik maknanya: default SEMUA TAMPIL,
  label jelas "Sembunyikan tombol", dengan tombol pentasnya sendiri.
- Bukti sekarang: visibilitas per konteks di ZaxMotorControls.java
  sekitar 1379-1468 (cleanView, senjata, combat, boardKeys, lobby).

### B. Kulit tombol Rise lebih dalam dari sekadar warna
- Sekarang baru latar Style A di belakang sprite lama
  (gran-espada/, armas/<id>/ di ZaxMotorControls.java:898-923).
  Makanya user bilang "cuma berubah warna".
- Ganti glyph/ikonnya sendiri dengan piktogram gaya Rise digambar
  ulang di kode per senjata (serang, charge, evade, guard).
  Cakram+ring satu gaya, ikon beda per senjata.
- Posisi mengikuti gambar acuan HP user (images (8).jpeg, sudah di
  repo laporan folder monster-hunter/ui-referensi-run16/):
  tombol menempel di semua tepi layar, tengah kosong.
- Sprite lama boleh tetap sebagai cadangan lewat Button style (.zip).

### C. Touchscreen main dimatikan BERTAHAP (jangan global dulu)
- Keputusan user: aksi main lewat tombol semua, sentuh hanya di
  pengaturan.
- Bukti D-pad sekarang: terbukti di menu utama saja (run18).
  Papan quest sengaja dikecualikan (boardKeys, ada panah halaman
  sendiri). Peta dunia dan Guild Card belum dites.
- Jadi: matikan sentuh layar game HANYA di menu yang terbukti
  D-pad-nya (menu utama). Pertahankan sentuh di papan quest,
  peta dunia, Guild Card sampai masing-masing terbukti di HP.
- Bukti sentuh sekarang: ZaxBoxTouch, ZaxMotorControls.java:858-860,
  1048, 1081-1084. Menu layar atas menjawab jari di sana.

### D. Peta hilang saat quest - BUG, selesaikan di sini
Bukti lengkap dari HP user (files/motor/user/mh4u.ini + log.txt):
- `hud_hidden = 1056` = bit target (32) + signal (1024) saja dari
  urutan HudPartKey hooks.cpp:366. Bit map (16) TIDAK disembunyikan.
- `hud_map = -310 134 55` menyendiri dibanding bagian lain yang
  kecil (hud_bars = 3 14 82, hud_clock = 6 12 88).
- `quest_overlay` tidak ada di ini (default engine jalan).
- Log engine log.txt saat quest: part yang digambar clock, bars,
  sharpness, frenzy, party, items, lock. TIDAK ADA part map.
  TIDAK ADA baris quest_overlay.
- Screenshot Arena: bar pemain dan HP monster ada, minimap kotak
  desa tidak ada.
Tugas Claude: telusuri kenapa part map tidak digambar saat quest
(nilai hud_map -310 134 55 terhadap jangkar field, atau mode quest
engine), lalu peta tampil lagi DAN bisa dipindah ke kanan atas
(posisi Khorne yang user minta) lewat editor tempat yang ada.

### E. Back HP tidak konsisten - samakan
- Halaman Controls: back HP tidak bereaksi sama sekali (run18 r18-6).
- Run15: back HP dari Controls langsung menutup panel.
- Tombol "<" layar selalu benar.
Tugas: satu back HP = satu naik halaman di semua halaman panel,
di halaman utama = tutup panel. Samakan dengan tombol "<".

### F. Pengaturan ramah awam (pengelompokan ulang, kunci tidak dihapus)
- Depan: 4 kelompok kata sehari-hari: Rasa main; Layar dan peta;
  Gambar dan lancar; Data saya.
- Semua kunci ahli (72 baris ZaxMenuTree) masuk laci Lanjutan
  tertutup default, label bahasa biasa, penjelasan satu baris.
- Tambah kotak cari. Preset pakai kata Ringan/Sedang/Bagus.
- Kunci setelan TIDAK diganti namanya agar data lama aman.
  Yang berubah hanya pengelompokan dan label tampilan.

### G. Satu editor gabungan
- Gabung ZaxControlScreen (sekarang sudah kertas di 3fadf67),
  editor Adjust buttons, ZaxHudLayoutPanel, ZaxMenuPlaces menjadi
  satu layar "Atur tampilan": daftar elemen, pratinjau hidup,
  ketuk elemen, slider Ukuran/Redup, geser langsung, snap pojok,
  atur ulang per elemen.
- Posisi disimpan pecahan 0-1 layar agar pas di semua resolusi.
- Link lama di halaman Controls diarahkan ke editor baru ini.

## Yang belum terbukti (jangan klaim selesai tanpa tes HP)
1. D-pad di papan quest (dikecualikan desain), peta dunia, Guild Card.
2. Bar item vertikal di desa memang hilang by design atau bug.
3. Lock-on klasik 8237e22: lock_classic tidak ditemukan di ini
   jalur yang dicek agent, perilaku kamera di arena belum dibuktikan.
4. Preset berubah Smooth (run16) ke Saver (run18) tanpa agent
   menyentuh preset di sesi run18. Penyebab belum jelas.
5. Reset HUD untuk peta belum dilakukan (mengubah setelan user,
   harus seizin user).

## Batasan mutlak untuk semua pekerjaan
- Id tombol, mapping input, combo, timing, TIDAK berubah.
- Kunci setelan dan data save user tidak berubah nama/format.
- Semua perubahan UI di Java/native APK saja. Art menu game dan
  data game tidak digambar ulang.
- Build hanya lewat CI. Jangan push saat CI jalan (concurrency
  membatalkan run). Satu rangkaian commit, satu build, lalu lapor.

## Urutan eksekusi yang diminta (1x jalan)
1. Perbaiki peta quest (D) + peta kanan atas.
2. Samakan back HP (E).
3. Tombol selalu tampil (A) + sentuh bertahap (C).
4. Kulit glyph Rise per senjata (B).
5. Editor gabungan (G) + pengelompokan pengaturan (F).
6. Satu build CI. Agent tes ulang di HP minimal 5 menit:
   menu utama, papan quest, peta saat quest, Controls dari atas,
   back HP, bar item vertikal di desa dan perburuan, lock-on.

## Lampiran di GitHub (baca langsung, folder monster-hunter/ui-referensi-run16/)
- 04-referensi-ui-mobile.jpeg: gambar UI mobile yang user download
  (/sdcard/Download/images (8).jpeg). Ini acuan utama tata letak tombol.
- 01-hud-desa-sekarang.png, 02-panel-setelan-kertas.png,
  03-editor-tombol.png: screenshot asli run16 (keadaan sekarang).
Prompt Gemini diabaikan sesuai perintah user terakhir. Acuan resmi
untuk Claude cukup gambar-gambar di folder ini di GitHub.
- 05-tiktok-rise-mobile-ui.jpg: sampul video TikTok dari user
  (Monster Hunter Rise mobile Netflix, kredit gameplay @luifanet).
- 05b-rise-mobile-gameplay-crop.jpg: potongan gameplay dari sampul
  di atas. Elemen yang terlihat dan diminta user sebagai acuan Rise:
  kompas/minimap belah ketupat kiri atas, bar tipis hijau/kuning/merah
  di bawah nama pemain, peta kecil vertikal di tengah saat mulai,
  banner Time limit di tengah, tombol menu hamburger kanan atas,
  widget item belah ketupat kanan atas (potion 10), ikon wirebug
  oranye dan lingkaran wirebug hijau bersegmen di kanan, tombol
  dash biru, tombol tangan Recovery di tengah bawah, item Ration
  belah ketupat kuning, tombol wirebug di kanan bawah, joystick
  lingkaran tipis kiri bawah. Tombol menempel di tepi, tengah kosong.

Selesai. Agent hanya audit dan menulis laporan ini. Kode milik Claude.
