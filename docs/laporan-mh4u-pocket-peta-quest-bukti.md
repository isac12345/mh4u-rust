# Bukti peta quest hilang - nilai ini HP dan log engine

Tanggal: 11 Des 2026
Pengumpul: agent OpenCode di HP (read-only, tanpa mengubah setelan)
Build terpasang: run18 db0b9a9. Game masuk Arena lawan Yian Kut-Ku.
Timer: mulai 20:19:12, ditutup paksa 20:25:00 (5 menit 48 detik,
kelewat 48 detik saat memeriksa log terakhir).

## 1. Isi files/motor/user/mh4u.ini (keperluan Claude)
```
hud_map = -310 134 55
hud_hidden = 1056
```
- quest_overlay: TIDAK ADA di berkas. Artinya default engine yang jalan.
- hud_map format editor tempat: {dx dy scale}. Nilai lain kecil,
  contoh hud_bars = 3 14 82, hud_clock = 6 12 88.
  Peta menyendiri: dx -310, dy 134, scale 55.
- hud_hidden 1056 terurai dari urutan HudPartKey di hooks.cpp:366
  (clock, bars, sharpness, party, map, target, items, weapon,
  frenzy, lock, signal):
  bit 5 = target dan bit 10 = signal saja.
  Bit peta (bit 4, nilai 16) TIDAK disembunyikan.
  Jadi penyebab bukan hud_hidden dan bukan quest_overlay mati.

## 2. Log engine files/motor/log.txt (bukan logcat)
Logcat untuk hud: dan quest_overlay = 0 baris.
Di log.txt ada 11 baris hud:, semua part berikut yang digambar:
clock, bars (x2), sharpness, frenzy, party (x2), items (x3),
lock (at 0.0, -172.0).
TIDAK ADA baris "part map". TIDAK ADA baris quest_overlay.
Artinya saat jendela log quest ini, peta memang tidak digambar
engine sama sekali, bukan cuma tertutup gambar lain.

## 3. Screenshot quest (q5, Arena Yian Kut-Ku)
- Bar HP monster di atas tengah ada. Bar pemain kiri atas ada.
- Minimap kotak seperti di desa TIDAK ada. Di pojok kiri atas hanya
  ikon bundar kecil terpotong tepi layar.
- Bar item vertikal baru TERLIHAT di tepi kanan: segitiga atas,
  slot potion, segitiga bawah. Berfungsi sebagai kolom vertikal
  sesuai commit db0b9a9.
- Tombol tempur GS muncul dengan label tindakan di kanan bawah.

## Dugaan terkuat untuk Claude
Peta tidak digambar saat quest karena kombinasi posisi hud_map
(-310, 134) terhadap jangkar peta di field, atau peta memang tidak
digambar engine pada mode quest ini (quest_overlay harusnya
menghidupkannya, tapi tidak ada baris log quest_overlay sama sekali).
Tes reset HUD yang Claude minta belum dilakukan agent karena itu
mengubah setelan user. Reset harus seizin user di HP-nya sendiri.

## Jawaban soal sentuhan: tunggu dulu, jangan matikan global
Bukti D-pad yang ada sekarang:
- Menu utama: terbukti jalan di run18 (muncul dan memindah pilihan).
- Papan quest: D-pad sengaja dikecualikan (boardKeys). Ada panah
  halaman sendiri, tapi belum dibuktikan di HP pada build ini.
- Peta dunia dan Guild Card: belum dites sama sekali.
Memmatikan sentuhan global sekarang berisiko membuat tiga menu itu
tidak terjangkau. Saran berurutan: matikan sentuhan hanya di menu
yang sudah terbukti D-pad-nya (menu utama), pertahankan sentuh di
papan quest, peta dunia, Guild Card sampai masing-masing terbukti.

## Kesimpulan
Peta hilang saat quest TERBUKTI di log: part map tidak digambar.
Penyebab bukan hud_hidden (peta tidak ikut disembunyikan) dan bukan
quest_overlay mati di ini (tidak ada barisnya, default jalan).
Tersangka utama: nilai hud_map -310 134 55 atau mode quest engine.
Game sudah ditutup paksa penguji. Bukti ini untuk Claude.
