# Audit UI total MH4U Pocket - rombakan total versi sendiri

Tanggal: 11 Des 2026
Auditor: agent OpenCode (read-only, tanpa mengubah kode)
Sumber: permintaan user (17:xx) + audit kode origin/main c903ccb di HP
Catatan web: pencarian "Monster Hunter Outlander / MHO mobile UI" gagal
(jaringan). Sesuai izin user, bagian itu dilewati. Acuan desain di bawah
dari konvensi UI mobile Rise/Wilds/World + posisi minimap Khorne yang
disebut user.

## Yang user mau (diringkas setia)
1. Rombak UI TOTAL, bukan tempelan. UI sekarang masih sangat Zax.
2. Alasannya: base-nya Zax, user tidak mau kena report. UI harus versi
   sendiri: tema gabungan Rise + Wilds + World versi mobile.
3. Tombol yang wajib selalu tampil tetap ada (d-pad menu, tombol pencet
   A/X, Confirm, Back yang sudah ada sekarang). Yang diganti hanya
   gambar/tampilannya, bukan fungsi, input, combo, dan timing.
4. Pengaturan yang UI-nya belum tersentuh ikut dirombak dan dirapikan.
5. Pengaturan sekarang terlalu banyak dan membingungkan orang awam.
   Harus simple, mudah, friendly. Fitur Zax kebanyakan tidak dipahami user.
6. Tombol pencet dirapikan dan menyesuaikan layar user, supaya atur
   posisinya gampang.
7. Peta/minimap maunya di pojok kanan atas, seperti versi Khorne.
   Sekarang minimap di kiri atas dan terlihat hilang/kelewat kecil.
8. Hasil akhir: pengalaman main seperti Rise/Wilds/World di HP, dengan
   darah, stamina, sharpness, senjata, dan tombol yang terbaca jelas.

## Keadaan sekarang (bukti kode)

### Jumlah permukaan UI
- 17 berkas UI/panel di paket pocket: PocketPanel, ZaxControlScreen,
  ZaxHudLayoutPanel, ZaxImagePanel, ZaxMenuTheme, ZaxMenuTree,
  ZaxModsPanel, ZaxNetworkPanel, ZaxPackPanel, ZaxPanel, ZaxRadial,
  ZaxSavePanel, ZaxScreen, ZaxTexturePacksPanel, ZaxTexturePanel,
  ZaxTreeScreen, ZaxGameListPanel.
- PocketPanel punya halaman utama + 6 halaman (graphics, controls,
  display, game, data, more) - PocketPanel.java:133-143, 161-458.
- Halaman Controls masih membuka layar lama Zax untuk 4 pintu:
  control_type, editor tombol (ZaxMotorControls.editarHud),
  button_style, custom_lab. Ini sisa UI Zax paling kentara.
- Ada 3 editor tata letak yang terpisah: ZaxControlScreen (lama),
  editor "Adjust buttons" (ZaxMotorControls), ZaxHudLayoutPanel,
  plus ZaxMenuPlaces untuk posisi menu game. User awam tidak akan paham
  bedanya.

### Kompleksitas pengaturan
- ZaxMenuTree memuat 72 baris .add (belum termasuk grup dan sub-menu).
- Total kunci setelan termasuk yang hanya ada di pohon menu lama
  berjumlah sekitar 99. Bagi orang awam ini terlalu banyak.
- Label masih teknis (render_scale, dynamic_scale, edge_rebuild).
  Panel baru sudah bahasa Inggris sederhana, tapi jumlahnya tetap besar
  dan tersebar di banyak layar.

### Tombol in-game
- 41 tombol HUD dibuat lewat key(...) di ZaxMotorControls.java.
- Gambar tombol dimuat dari folder sprite lama:
  `gran-espada/Materiales/` dan `gran-espada/portada/` (nama file zax-gs-*).
  Jadi selain fungsi, gambarnya pun masih aset lama.
- Dua langkah versi sendiri sudah mulai masuk dan terbukti jalan di run16:
  latar Style A (ink disc + paper ring) di commit c903ccb, dan menu pad
  ink-ring sendiri di commit c66510c. Tapi menu pad terbukti tidak muncul
  di menu Arena dan menu Items/Status pada tes run16 (lihat laporan run16).

### HUD yang digambar engine (bukan Java)
- Bar pemain (darah/stamina) dan sejenisnya di sisi native:
  Project-ZAX-port/motor/app_native/zax_vitals_bars.h.
- Minimap adalah gambar layar atas dari engine. Posisinya di kiri atas
  pada screenshot desa. Java hanya bisa menggeser lewat ZaxMenuPlaces
  (offsets {mode,dx,dy,scale} per blok, ZaxMenuPlaces.java:18-25).
- Art menu game (rotan/lembaran menu MH4U) juga gambar engine.
  Mengganti total art menu berarti kerja native, bukan sekadar Java.

### Jujur soal "tidak kena report"
Mengganti UI dan aset menghilangkan penampilan Zax, tetapi base engine
tetap port Zax. Itu mengurangi jejak visual, bukan jaminan hukum.
Keputusan lisensi tetap milik user/Claude. Jangan jual janji "aman".

## Rencana target buat Claude (spesifikasi, bukan kode)

### Tema visual satu untuk semua permukaan
- Bahasa bentuk: cakram gelap transparan, ikon putih bersih, ring tipis
  terang, satu warna aksen per kelompok (serang=oranye, item=hijau,
  sistem=abu). Lanjut dari Style A c903ccb, bukan mulai dari nol.
- Semua ikon digambar bentuk vektor di kode (lingkaran, segitiga, huruf).
  Tidak ada lagi sprite folder lama di jalur utama.
- Panel setelan: satu tema kertas/gelap konsisten untuk panel utama,
  editor, dan semua panel data (saves, mods, network). Tidak ada lagi
  layar lama yang warnanya beda sendiri.
- Nama Zax hilang dari string UI. Nama aplikasi tetap MH4U Pocket.
  Kredit kecil di halaman More saja.

### Tata letak in-game (acuan layar 1200x540, disimpan sebagai pecahan layar)
- Kiri atas: bar pemain gabungan (darah bersegmen + stamina + ikon
  senjata dengan warna sharpness di bawahnya), kecil dan selalu terbaca.
- Kanan atas: minimap (posisi Khorne), ukuran punya 3 pilihan
  (Kecil/Sedang/Besar), tidak tertutup tombol Menu.
- Kanan bawah: klaster jempol untuk senjata aktif (serang, charge,
  evade, guard) mengikuti bentuk senjata seperti sekarang fungsinya.
- Kiri bawah: stick gerak. D-pad menu hanya muncul saat menu game
  terbuka, di kiri bawah dekat stick, seperti desain c66510c.
- Bawah kanan di atas klaster: bar item cepat (kiri/pakai/kanan, M1c).
- Pojok kanan atas kecil permanen: gear setelan, Home, Menu game.
- Aturan tampil: tombol wajib (stick, serang/evade sesuai konteks,
  interact, Confirm, Back, gear) SELALU terlihat. Yang boleh hilang
  konteks hanya tombol ekstra senjata dan item.
- Semua posisi disimpan sebagai pecahan 0-1 layar, jadi otomatis pas
  di layar 720p sampai 1440p tanpa atur ulang per resolusi.
  Ini menjawab "atur atur gampang" dan pindah HP.

### Pengaturan versi orang awam
- Depan: 4 kelompok besar saja dengan kata sehari-hari:
  1. "Rasa main" (kamera, stick, tombol, getar)
  2. "Layar & peta" (posisi minimap, bar, tombol, ukuran)
  3. "Gambar & lancar" (preset Ringan/Sedang/Bagus + FPS, tanpa angka teknis)
  4. "Data saya" (save, DLC/event, sinkron)
- Semua kunci ahli (72+ baris ZaxMenuTree) masuk laci "Lanjutan" yang
  tertutup default, dikelompokkan per efek, label bahasa biasa, satu
  penjelasan satu baris. Tidak ada kunci yang dihapus agar data lama aman.
- Tambah kotak cari di setelan. Orang awam cari "peta" langsung ketemu.
- Preset pakai kata: Ringan / Sedang / Bagus, bukan nama teknis.

### Satu editor untuk semua urusan posisi
- Gabung ZaxControlScreen + Adjust buttons + HudLayoutPanel +
  MenuPlaces menjadi satu layar "Atur tampilan": daftar elemen di kiri
  (peta, bar, tiap tombol), pratinjau hidup di kanan seperti game asli,
  ketuk elemen untuk memilih, slider Ukuran/Redup, geser langsung,
  panduan snap pojok/tengah, tombol "Atur ulang" per elemen.
- Editor lama dikosongkan dari alur menu (link lama di Controls diganti
  ke editor baru ini).

### Urutan kerja yang aman (input tidak boleh berubah)
Fase 1 (Java saja): kulit tombol vektor penuh, satu editor baru,
pengelompokan ulang setelan + laci Lanjutan, minimap pindah kanan atas
lewat offsets ZaxMenuPlaces yang sudah ada, nama UI dibersihkan.
Fase 2 (native HUD): gambar ulang bar darah/stamina/sharpness di
zax_vitals_bars.h dengan gaya Rise mobile (bersegmen, ikon senjata).
Fase 3 (opsional, tersulit): art menu game layar atas. Ini kerja native
paling besar. Kalau mahal, cukup bingkai dan posisi menu yang dirapikan,
art kayunya tetap. Tandai sebagai keputusan terpisah.

### Merah yang tidak boleh disentuh
- Id tombol, mapping input, combo, timing, dan data setelan lama.
  Rombak ini murni kulit, posisi, dan pengelompokan layar.
- Biaya gambar per frame tetap kecil: bentuk sederhana, tanpa bitmap besar.

## Kesimpulan
Yang diminta user jelas: UI total versi sendiri ala Rise/Wilds/World
mobile, setelan ramah awam, tombol rapi mengikuti layar, minimap kanan
atas. Fondasinya sudah separuh mulai (Style A + menu pad sendiri).
Pekerjaan besarnya ada di penggabungan editor, pengelompokan ulang
setelan, dan HUD native fase 2. Agent hanya audit dan menulis rencana
ini. Eksekusi kode milik Claude.

## Lampiran gambar acuan (screenshot asli run16, bukan konsep AI)
Generator gambar AI tidak bisa dipakai: saldo OpenCode kosong dan kredit
OpenRouter tidak ada. Kuota gratis OpenRouter juga sudah habis hari ini.
Sebagai gantinya, screenshot asli dari HP dipakai sebagai bahan lihat.
Folder: monster-hunter/ui-referensi-run16/

- 01-hud-desa-sekarang.png: HUD desa sekarang. Peta di kiri atas,
  tombol Confirm/Back kanan bawah sudah bergaya cakram tinta.
  Acuan perubahan: peta pindah kanan atas, bar pemain kiri atas.
- 02-panel-setelan-kertas.png: panel setelan kertas sisi kanan
  (setelah perbaikan Claude), preset terbaca, tanpa D-pad layar.
- 03-editor-tombol.png: editor Adjust buttons sekarang (panel kanan,
  slider Size/Opacity). Acuan editor baru: satu layar untuk semua elemen.

## Diagram tata letak target (acuan 1200x540, pecahan layar)
Kiri atas: [bar darah bersegmen] [stamina] [ikon senjata + sharpness]
Kanan atas: [minimap bulat] [gear]
Kiri bawah: [stick] dan saat menu terbuka [D-pad menu]
Kanan bawah: [klaster serang/evade/guard sesuai senjata]
Kanan bawah di atas klaster: [bar item: kiri | pakai | kanan]
Tengah bawah: [prompt konteks: ambil, bicara, panen]
Aturan: tombol wajib selalu tampil. Posisi disimpan pecahan 0-1,
otomatis pas di semua ukuran layar.

## Gambar download user (11 Des 19:01)
04-referensi-ui-mobile.jpeg: screenshot game MH mobile dari internet,
download user di /sdcard/Download/images (8).jpeg.
Isi: hunter lawan Rathalos, UI sentuh di semua tepi layar.
- Bar tipis kiri atas (darah hijau, stamina kuning, sharpness).
- Minimap vertikal di kiri tengah-bawah.
- Klaster tombol bundar transparan di kiri atas-bawah dan kanan atas-bawah.
- Ikon menu kecil di semua pojok.
Dipakai sebagai bukti bahwa UI mobile MH yang bagus itu: tombol di tepi,
tengah layar kosong, bar tipis di pojok. Bukan buat disalin gambarnya.
File index di /sdcard/Download/images (8).jpeg (54 KB, 11 Des 19:01).

## Daftar layar lengkap APK (buat set UI utuh)
User akan minta Gemini membuat versi Rise untuk semua layar ini.
Prompt siap pakai ada di PROMPT-GEMINI.txt di HP user (folder ui-ref-mh4u).
1. HUD desa, 2. HUD berburu + bar HP monster, 3. Menu utama
(Items/Equipment/Status), 4. Tas item, 5. Dialog interaksi dan papan
event/quest, 6. Peta besar, 7. Menu jeda, 8. Setelan sederhana,
9. Editor tombol, 10. Roda item melingkar.
Bagian yang belum ada gambar acuan sama sekali: dialog pilihan dan
papan event (Prompt 4 di berkas prompt user).

## Koreksi ruang lingkup (perintah user terakhir)
Koreksi penting dari user: yang dirombak HANYA dua bagian milik APK.
1. UI tombol sentuh in-game (kulit tombol, D-pad menu, tombol live per
   senjata, editor posisinya).
2. UI pengaturan APK (PocketPanel, editor, panel data milik APK).
Menu game, dialog, papan quest, dan art layar atas lainnya memakai data
game dari engine. Itu TIDAK digambar ulang. Yang bisa diatur dari APK
hanya posisi, ukuran, dan tampil/sembunyi lewat editor tempat menu
yang sudah ada.
Bagian Fase 2 (gambar ulang bar native) dan Fase 3 (art menu game) di
rencana awal DIHAPUS oleh koreksi ini. Prompt 4 dan 5 di berkas prompt
user hanya sebagai acuan tata letak posisi, bukan target gambar ulang.
