# Keputusan UI user - tombol selalu tampil gaya Khorne, kulit Rise lebih dalam

Tanggal: 11 Des 2026
Sumber: pesan langsung user setelah tes run18. Ditulis agent OpenCode
untuk Claude. Agent tidak mengubah kode.

## Keputusan user
1. Tombol harus MUNCUL TERUS di semua scene, seperti Khorne.
   Tidak perlu tombol sentuh yang hilang-muncul otomatis per scene.
   Kalau user mau menyembunyikan, nanti disediakan tombol sendiri
   buat itu. Jadi sembunyi adalah pilihan manual, bukan otomatis.
2. UI sekarang menurut user "tidak ada bedanya, cuma berubah warna".
   Yang diminta tetap UI MH Rise, bukan sekadar latar baru.

## Bukti keadaan sekarang
- Visibilitas tombol per scene diatur ketat di ZaxMotorControls.java
  sekitar baris 1379-1468:
  cleanView (1386 hide berdasarkan flag dunia), keadaan senjata
  (1389-1392), combat/hunt/boardKeys/lobby/cinematic (1415-1468).
  Akibatnya tombol datang-pergi mengikuti konteks.
- Saklar sembunyi manual sudah ada: cleanView, default false
  (ZaxMotorControls.java:736-737), baris "Hide the controls"
  di PocketPanel.java:292-294. Artinya sekarang default-nya
  sembunyi otomatis per konteks, manual hide adalah tambahan.
- Kulit tombol sekarang: latar Style A (commit c903ccb) hanya cakram
  tinta + ring kertas DI BELAKANG gambar sprite lama. Ikonnya tetap
  dari folder gran-espada/ dan armas/<id>/ (ZaxMotorControls.java:898-923).
  Itu sebabnya user merasa hanya berubah warna.

## Yang diminta untuk dikerjakan Claude (kode milik Claude)
1. Mode tombol selalu tampil gaya Khorne:
   - Semua tombol inti terlihat di desa, perburuan, dan menu.
   - Sembunyi hanya saat cinematic/loading/layar depan, atau saat
     user sendiri menekan tombol sembunyi khusus yang disediakan.
   - Saklar lama cleanView dibalik maknanya menjadi pilihan manual:
     label jelas "Sembunyikan tombol" dengan tombol pentas sendiri
     di layar, default SEMUA TAMPIL.
   - Pengecualian papan quest tetap keputusan terpisah (sudah ada
     panah halaman sendiri). Di luar itu jangan sembunyikan per scene.
2. Kulit Rise yang lebih dalam dari sekadar warna:
   - Ganti glyph/ikon tombolnya sendiri dengan piktogram gaya Rise
     yang digambar ulang di kode (pedang, charge, evade, guard per
     senjata), bukan hanya latar cakram di belakang sprite lama.
   - Posisi mengikuti gambar acuan yang user download: tombol menempel
     di semua tepi layar, tengah kosong, bar tipis di pojok.
   - Folder sprite lama tidak lagi jadi sumber gambar utama. Boleh
     tetap dipakai sebagai cadangan lewat Button style (.zip).
3. Ruang lingkup tidak berubah: hanya tombol sentuh dan pengaturan
   milik APK. Id tombol, input, combo, dan timing tetap sama persis.

## Keputusan tambahan user (11 Des malam)
4. Touchscreen hapus untuk main. Semua aksi main harus lewat tombol.
   Touchscreen hanya boleh dipakai di layar pengaturan.
   Bukti sekarang: menu layar atas masih menjawab jari lewat
   ZaxBoxTouch (ZaxMotorControls.java:858-860, 1048, 1081-1084).
   Yang diminta: panel sentuh layar game dimatikan total di
   permainan (bukan cuma disembunyikan gambarnya), menu game hanya
   boleh digerakkan tombol dan D-pad menu. Layar pengaturan tetap
   sentuh seperti biasa.
5. Peta/minimap belum muncul, apalagi saat quest. Ini bug baru dari
   user. Pencarian nama "minimap" di Java dan header native tidak
   menemukan kunci setelan khusus. Peta adalah gambar game/engine.
   Perlu Claude telusuri flag tampil peta saat quest/field dan
   posisi default kanannya lewat editor tempat menu.
6. Dilema base Khorne vs Zax, jawaban audit:
   - Performa dan grafik menang Zax (HD masih 60 fps di HP user).
   - UI dan rasa main menang Khorne.
   - Tombol battle Zax sendiri sudah enak seperti MHO/mobile.
   - Ganti base ke Khorne lalu tempel kontrol Zax TIDAK disarankan:
     pohon native Khorne berbeda susunannya dari port Zax ini
     (hanya ada rujukan khorne di zax_capa.cpp dan zax_main.cpp),
     kontrol Zax menempel ke Java overlay plus flag dunia engine
     (worldFlags, boardKeys, hunt/combat) di port ini. Memindahkannya
     ke base lain itu kerja besar dan berisiko merusak input dan fps.
   - Jalan yang disarankan: tetap base Zax untuk mesin dan kontrol,
     impor PERILAKU UI Khorne ke dalamnya (tombol selalu tampil,
     peta kanan atas dan muncul saat quest, tombol battle enak).
     Hasil akhirnya rasa Khorne di atas performa Zax.
