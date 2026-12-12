# Rencana proyek baru full Rust - basis Khorne, performa Zax, tombol Zax

Tanggal: 12 Des 2026
Dari: permintaan user via agent OpenCode
Status: RENCANA keputusan user. Belum ada kode yang dikerjakan agent.
Semua coding tetap milik Claude.

## Permintaan user
Buat proyek BARU full Rust:
- Basis dari Khorne.
- Performa ambil punya Zax.
- Tombol skill serangan ambil punya Zax.
- Sisanya (UI dan rasa main) Khorne.

## Fakta bahan di HP (dicek 12 Des 2026)
- Folder Khorne di HP: ~/tmp/libcmp/khorne/
  Isinya HANYA libmain.so (13.198.256 byte, 10 Des). Tidak ada source.
- Source Zax ada lengkap di ~/tmp/mh4u-full
  (Project-ZAX-port/motor/app_native C++ dan app-android Java).
- Rust yang ada cuma proyek lain (CoopLedger core/Cargo.toml),
  bukan game ini.
Kesimpulan bahan: dari HP saja belum bisa mulai "full Rust basis
Khorne" karena source Khorne tidak ada di sini. Perlu source Khorne
asli dari repo asalnya, atau mulai dari source Zax yang ada lalu
perilaku/UI Khorne ditiru di atasnya.

## Jawaban kelayakan (jujur)
BISA sebagai proyek baru bertahap. TIDAK bisa sebagai tempel-tempel
file jadi. Alasannya:
1. Performa Zax bukan karena bahasanya saja. Yang bikin HD masih
   60 fps adalah renderer, upscale, pacing, dan hook native C++
   yang sudah disetel. Rust tidak otomatis secepat itu. Bagian
   performa harus dipindah hati-hati, atau tetap native lewat FFI.
2. Game aslinya adalah program 3DS yang di-hook. "Full Rust total"
   untuk seluruh engine berarti menulis ulang hook dan jembatan
   ke game asli. Itu proyek sangat besar, bukan rombakan UI.
3. Tombol skill serangan Zax bisa diambil perilakunya: mapping per
   senjata, keadaan tombol hidup (live buttons), dan timingnya.
   Itu yang ditulis ulang di Rust. Id dan timing tetap sama.

## Arsitektur realistis yang disarankan
Fase 0 - Bekukan perilaku: daftar tombol per senjata, timing,
   posisi, dan layar dari Zax sekarang + UI Khorne dari gambar acuan
   di repo laporan (folder monster-hunter/ui-referensi-run16/).
Fase 1 - Rust app layer di atas mesin Zax yang ada:
   setelan, mapping input, mesin keadaan tombol skill, save/sync.
   Jembatan JNI borongan, kirim snapshot, bukan per frame.
   Performa tetap exact dari native Zax.
Fase 2 - Overlay UI Rust: tombol selalu tampil gaya Khorne,
   kulit Rise per senjata, D-pad menu, peta kanan atas,
   pengaturan ramah awam. Mesin game tetap digambar engine.
Fase 3 - Hanya kalau source Khorne asli didapat: nilai menukar
   bagian native per bagian (bukan ganti total sekaligus),
   ukur fps HD di HP yang sama sebelum dan sesudah. Kalau turun,
   batalkan bagian itu. Jangan mulai dari biner libmain.so saja.

## Yang TIDAK boleh dijanjikan
- "Full Rust pasti 60 fps HD" tidak bisa dijanjikan sebelum diukur.
- "Tempel kontrol Zax ke Khorne" tidak sesederhana salin folder,
  karena kontrol Zax menempel ke overlay Java plus flag dunia
  engine port Zax (worldFlags, boardKeys, hunt/combat).
- Lisensi tetap perlu dicek user/Claude. Rencana ini tidak mengubah
  status hukum base yang dipakai.

## Keputusan yang perlu dari user sebelum Claude mulai
1. Source Khorne asli ada di mana (repo/link)? Tanpa itu Fase 3
   tidak mulai; Fase 0-2 jalan di atas source Zax yang ada.
2. Setuju urutan Fase 1 (Rust di atas Zax) dulu, bukan rombak total
   dari nol tanpa bukti fps?
3. Nama proyek baru dan folder kerjanya di HP.

## Kesimpulan
Arah user masuk akal: rasa dan UI Khorne, performa dan tombol
serangan Zax, ditulis ulang Rust. Tapi mulai yang benar dari
perilaku yang dibekukan di atas source Zax yang tersedia hari ini.
Full Rust total hanya sesudah source Khorne ada dan tiap bagian
terbukti tidak menurunkan fps. Agent hanya audit dan rencana ini.

## Koreksi bahan (12 Des 2026, repo Khorne dibaca)
- Source Khorne ADA di GitHub: khorne-hub/4u-native
  ("Monster Hunter 4 Ultimate recompiled to native code for Android.
  Bring your own copy of the game."). Folder: android/, app_native/,
  mh4n/, scripts/. Jadi bahan local HP (libmain.so saja) bukan
  batasan. Source bisa diambil dari repo itu.
- Cara port Khorne (README repo):
  bukan emulator. Kode game di-recompile ahead-of-time jadi native
  untuk perangkat, jalan di runtime sendiri, grafik lewat Vulkan.
  Kode game dibangun dari salinan game milik pemain sendiri
  (.3ds/.cci + update 1.3.0), bisa di PC atau di HP, jadi dua file
  library. Repo tidak menyediakan game, ROM, atau kunci.
- Perilaku UI Khorne yang diminta user (README, Touch controls):
  * Menu game terbuka: tombol sentuh memudar, D-pad kecil muncul
    di bawah jempol kanan, tombol halaman L/R di atasnya, stick dan
    drag juga menggerakkan kursor, A/B tetap. Bisa disembunyikan
    di Controls > Buttons on the screen > Menu pad.
  * Editor tata letak: tekan lama gear. Geser/ubah ukuran semua
    tombol DAN HUD game (jam, bar darah/stamina, sharpness, nama,
    peta area, target camera, bar item).
  * Tombol peta di tepi kiri saat berburu untuk tampil/sembunyi
    peta di layar utama. Peta di layar utama butuh Map dikeluarkan
    dari panels di Customize Panels (menu quest).
  * Move the HUD for touch: di HP layar tinggi, peta game pindah
    ke kiri tombol kanan atas, bukan di bawahnya.
  * Sembunyikan kontrol: tahan satu jari di tempat kosong sesaat,
    semua sentuh hilang termasuk gear; ulangi untuk memunculkan.
    Default aktif, bisa dimatikan.
  * Serangan bentuk pill, dua tombol, atau band di pojok.
- Implikasi ke rencana full Rust: basis Khorne sekarang PUNYA
  source. Urutan berubah: (1) baca dan bekukan perilaku Khorne
  dari repo itu, (2) bandingkan fps Khorne vs Zax di HP yang sama
  pada setelan HD, (3) baru putuskan bagian mana yang ditulis
  ulang Rust dan bagian mana tetap native. Jangan klaim source
  Khorne tidak ada lagi.

## Cara compile file game ke native (dari repo Khorne, dibaca 12 Des)
Pipeline resmi ada di mh4n/tools/build_game.py dan mh4n/tools/recomp/build.py:
1. Sumbernya dump game milik pemain sendiri: game .3ds/.cci +
   update 1.3.0 .cia. Repo tidak menyediakan game.
2. Builder mengekstrak exheader + kode ExeFS, lalu memeriksa versi
   terhadap config/versions.json (USA 1.3.0, atau EUR 1.1.0 dengan
   shifts-nya). Alamat fungsi diambil dari tabel versi itu.
3. Code mod dari folder user Azahar (code.bin/.ips/.bps) diterapkan
   dulu, supaya library sama persis dengan yang akan jalan.
4. Kode ARM itu di-recompile jadi C. Hasil C-nya di folder build,
   tidak dibagikan.
5. C itu dikompilasi clang+lld (atau Zig/llvm-mingw) jadi shared
   library. Untuk runtime native: libmh4u_code_native.so
   (memori flat, titik yield/preemption). Ada varian deterministic.
   Di sampingnya ada file .id berisi hash, dicek app sebelum jalan.
6. Opsi romfs: shader geometri dari romfs game dikompilasi masuk
   library supaya jalur vertex CPU memakainya, bukan menafsirkan.
7. APK/runtime dimuat terpisah. App memeriksa id library, lalu
   memuat libmh4u_code_native.so dari folder game. Data game
   (romfs) dibaca saat jalan, tidak ditanam di APK.

### Terjemahan ke rencana full Rust
- Langkah 1-6 TIDAK berubah dan TIDAK ditulis Rust. Itu hasil
  recompile dari kode game yang sudah ada sebagai C. Rust tidak
  mengcompile ROM.
- Yang ditulis Rust hanya lapisan kita: runtime aplikasi, jendela,
  input, UI tombol/setelan, save, dan jaringan. Build CI
  mengompilasi Rust itu ke arm64 (cargo + NDK/CMake), lalu me-link
  ke runtime mh4n dan libmh4u_code_native.so lewat FFI.
- Library game dibangun terpisah dari dump milik user (di PC oleh
  builder, atau di HP dari aplikasi seperti Khorne Step 3).
  CI tidak pernah memegang file game. CI hanya membangun APK.
- "Full Rust" yang jujur artinya semua kode tulisan baru di Rust.
  Library game hasil recompile dan sisa runtime C++ tetap native
  sampai tiap bagian terbukti aman dipindah dan fps tidak turun.

## Bisakah hasil recompile game langsung jadi Rust?
Jawaban: secara teori bisa, secara praktik tidak layak jadi langkah awal.
- Builder Khorne menghasilkan C (mh4n/tools/build_game.py langkah 4),
  lalu clang mengompilasi C itu. Tidak ada backend Rust di tools itu.
- Hasil recompile memakai memori flat, pointer mentah ke memori game,
  state global, dan titik yield. Model itu berlawanan dengan
  ownership Rust, jadi hasil transpilasi C-ke-Rust (c2rust dan
  sejenisnya) tetap penuh unsafe dan sulit dirawat.
- Jalan Rust yang masuk akal tetap: library game hasil recompile
  tetap C native, semua kode tulisan baru (aplikasi, UI, input,
  setelan) Rust dan disambung lewat FFI.
- Menulis backend recompiler baru yang outputnya Rust adalah
  proyek raksasa terpisah dengan risiko fps dan kebenaran jalan.
  Jangan mulai dari situ.

## Keputusan gabungan user (12 Des malam)
User mengunci arsitektur proyek baru:
- BASE: source Khorne (khorne-hub/4u-native) untuk APK buatan sendiri.
- PERFORMA: ambil dari Zax (dynamic resolution, upscale FSR/rebuild,
  pacing, heat/gpu, preset belajar, cap gambar overlay).
- TOMBOL SKILL SERANGAN: ambil dari Zax (mapping per senjata,
  tombol hidup, timing). Kulitnya tetap digambar ulang gaya Rise.
- SISANYA: Khorne. Fitur in-game yang diminta spesifik:
  * Hapus flexing pas heal: di Khorne namanya "Move to skip the flex"
    (README Comforts): setelah minum potion/ration, bergerak atau
    rolling membatalkan flex; diam saja flex jalan penuh.
  * Comforts lain: Hold A untuk gather berulang, B batalkan
    sharpening, reward tanpa batas waktu, Skip scenes with A,
    Eat and drink faster (+ Faster still).
  * Mabar: hubs online tanpa buka port (server komunitas default
    meoli.viewdns.net, bisa Custom atau Off), buat/gabung hub,
    lalu Local Play di Gathering Hall. Region dan versi harus sama.
  * Menu pad jempol kanan saat menu game terbuka, tombol sentuh
    memudar, A/B tetap (README Touch controls).
  * Editor tekan lama gear: geser semua tombol DAN HUD game
    termasuk peta. Tombol peta di tepi kiri saat berburu.
  * Sembunyikan kontrol dengan tekan lama tempat kosong
    (adaptasi: default selalu tampil, ini jadi tombol manual user).
Urutan kerja Claude yang disarankan laporan ini:
1. Clone base Khorne pada commit terpin, build APK polos, ukur fps
   HD di HP user sebagai garis dasar.
2. Port modul performa Zax satu per satu, ukur ulang tiap langkah.
   Yang menurunkan fps dibatalkan.
3. Port tombol skill Zax. 4. Fitur Khorne di atas.
Agent tes tiap tahap maksimal 5 menit lalu tutup dan lapor.

## Kenapa Zax fps dan grafiknya terasa lebih enak (dari source)
Dibaca dari repo mh4u-simple di GitHub (folder lokal sudah dihapus,
isi tidak berubah):
1. Resolusi dalam adaptif (dynamic_min/max/fps di ZaxGraphicsPreset):
   gambar digambar lebih kecil lalu dibesarkan, beban GPU turun,
   telepon lebih adem, fps dikejar ke target.
2. Upscale tajam bawaan (zax_upscale.h): FSR1 EASU+RCAS dua pass,
   plus rekonstruksi tepi GL buatan sendiri. Hasilnya tepi tetap
   tegas walau resolusi dalam rendah. Ini yang terlihat "HD".
3. Modul pacing khusus (zax_pace.h): jam layar Choreographer untuk
   VBlank dan present, cap waktu presentasi per buffer, peran dan
   prioritas thread game/render/present, sesi performa sistem.
   Hasilnya frame datang rata, bukan cuma angka fps rata-rata.
4. Penjaga panas dan GPU (zax_heat, zax_gpu): status termal dipantau,
   driver GPU bisa dipilih, throttle dibuat halus bukan mendadak.
5. Preset Auto belajar dari perangkat (ZaxGraphicsPreset):
   skala render, bayangan, antialiasing dipilih per kelas HP.
6. Overlay sentuh digambar paling banyak 60 kali per detik
   (FRAME_MS di ZaxMotorControls), tidak merebut RenderThread game.
Untuk rencana Rust: keenakan ini datang dari poin 1-4, bukan dari
bahasa. Bagian itu yang wajib dipindah/dipertahankan dulu,
baru kulit dan UI. Mengganti bahasa tanpa memindah keempatnya
justru akan terasa lebih buruk.
