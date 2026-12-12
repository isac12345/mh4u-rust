# Tes MH4U Pocket run18 - D-pad menu utama jalan, back HP tidak jalan

Tanggal: 11 Des 2026
Penguji: agent OpenCode (audit di HP, tanpa mengubah kode)
Build: CI run 48782934770 sukses, commit db0b9a9 (bar item vertikal),
di atas 3fadf67 (syarat D-pad dilonggarkan + layar kontrol kertas)
dan 8237e22 (lock-on klasik default aktif).
APK: MH4U-Pocket-0.0.6.apk, 50.178.902 byte, artifact run18.
SHA-256: 5ed44e241b21f5136ca24f754d3bbeb29177bec7a89ec81bfc610c2e842ee55a
Install: `pm install -r` sukses.

Timer tes: mulai 19:53:27, game ditutup paksa 20:06:56.
Catatan jujur: penutupan melewati batas 5 menit karena perintah
sleep di background selesai terlambat. Selama sisa waktu game hanya
idle di desa tanpa crash. Aturan 5 menit tetap dicatat sebagai
keterlambatan penguji, bukan bug game.

## Lulus
1. D-pad menu utama MUNCUL dan BERFUNGSI (perbaikan 3fadf67 terbukti).
   Menu Items dibuka: empat tombol segitiga di kiri bawah (r18-2).
   Ketuk bawah memindah pilihan Item Pouch ke Combine (r18-3).
   Jadi larangan PLATES tidak menghalangi menu utama ini di HP.
2. Panel setelan kertas sisi kanan tetap benar. Preset terbaca penuh.
   Tidak ada D-pad layar yang menutupi isi (r18-4).
3. Halaman Controls sekarang membuka dari ATAS: bagian LAYOUT dan
   baris Control type terlihat pertama (r18-5). Masalah ter-scroll
   di run15 tidak terulang pada percobaan ini.
4. Ketukan tembus panel tidak terulang: ketuk baris Controls membuka
   halaman Controls, bukan menembus ke game. Beda dengan run16.
5. Tombol "<" di kepala panel berfungsi: Controls kembali ke halaman
   utama Settings (r18-7).
6. Tombol X panel menutup panel kembali ke desa (r18-8).
7. Tidak ada FATAL EXCEPTION di logcat selama tes dan idle.

## Temuan bug

### 1. Tombol back HP tidak bereaksi di halaman Controls (prioritas)
Di halaman Controls, satu tekanan back HP tidak mengubah apa pun:
tetap di Controls (r18-6 sama dengan r18-5).
Tombol "<" di layar panel bekerja normal.
Di run15, back HP dari Controls justru menutup panel langsung.
Jadi perilaku back HP masih tidak konsisten antar halaman/build.
Saran Claude: samakan handled back panel di semua halaman
(satu back = satu naik halaman, di halaman utama = tutup).

### 2. Bar item vertikal baru tidak terlihat di desa (belum terbukti)
Commit db0b9a9 membuat bar item kolom vertikal di tepi kanan.
Di desa (r18-1, r18-8) tidak ada kolom atas/pakai/bawah di tepi kanan.
Kemungkinan hanya tampil saat berburu. Belum dites di perburuan
karena timer habis. Bukan disimpulkan rusak, hanya belum terbukti.

## Belum dites
- Papan quest: D-pad memang dikecualikan Claude (boardKeys) karena
  ada panah halaman sendiri. Sesuai keputusan desain, menunggu
  keputusan user kalau mau D-pad juga di sana.
- Lock-on klasik 8237e22: nilai lock_classic tidak ditemukan di
  mh4u.ini/mh4u-app.ini jalur yang dicek, dan perilaku kamera di
  arena/perburuan tidak sempat dites. Belum terbukti.
- Preset berubah dari Smooth (run16) ke Saver (run18) tanpa agent
  menyentuh preset pada sesi ini. Penyebab tidak jelas, kemungkinan
  sesi lain. Dicatat sebagai pengamatan, bukan tuduhan bug.
- Halaman Game/Data/More, layar kontrol kertas dari pintu Control
  type, dan sinkron save tidak sempat dites dalam timer.

## Kesimpulan
Perbaikan terbesar terbukti: D-pad menu utama muncul dan berfungsi,
halaman Controls membuka dari atas, ketukan tembus tidak terulang.
Sisa yang perlu Claude kerjakan: samakan perilaku back HP,
buktikan bar item vertikal di perburuan, dan tunjukkan lock-on
klasik bekerja. Layar game sudah ditutup paksa oleh penguji.
