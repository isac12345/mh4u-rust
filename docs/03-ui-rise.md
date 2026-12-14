# Tampilan gaya Rise: catatan desain dan riset

## Temuan teknis dari kode Khorne v1.0.2.7
- Tombol di game digambar prosedural lewat ImGui DrawList di `touch.cpp` (warna literal, bukan dari tema menu).
- Menu setelan digerakkan data (`MENU_PAGE`, `MENU_ENTRY`) dan digambar di satu tempat: `touch_panel`
  (`settings_panel.cpp`, sekitar 570 baris). Merombak tampilan menu = mengubah kode gambar di situ.
- Khorne sudah mendukung gambar buatan pemain per tombol (`image <kunci> <berkas>` di profil layout; `.zip` impor/ekspor).
  Aturan pemuat: PNG/JPEG/BMP (WebP masuk zip tapi tidak termuat), sisi terpanjang otomatis diperkecil ke 256 px,
  nama berkas maksimal 43 karakter, tombol ditekan mengecil ke 0,92x dan menggelap 25%, gambar `mselect` tidak ikut
  diekspor. Folder gambar: `<files>/layout profiles/images`.
- Tombol serang gaya pill memakai satu gambar berasio 2,9:1; untuk dua tombol terpisah pakai `attack_style 1`
  dan pasang gambar di `heavy` dan `light`.
- Slot profil hanya 10, sedangkan senjata ada 14.

## Paket Rise v1 (data saja)
17 gambar PNG buatan kode (`tools/make_rise_pack.py`) dan profil nomor 2. Belum mencakup D-pad, tombol kombo,
tombol busur/bowgun.

## Kombo tombol per senjata (sumber: manual resmi Capcom MH4U, game.capcom.com/manual/MH4U/en/page-101 s.d. 113)
Hanya lima kombo yang dibutuhkan di semua senjata. Yang berbeda hanya arti gerakannya.

| Kombo | Dipakai | Arti per senjata |
|---|---|---|
| A+X | hampir semua | GS Rising Slash; LS Fade Slash; SnS Forward Slash; DB sapuan/Blade Dance; SA Rising Slash atau Element Discharge; Lance Sweep; GL Rising Slash; HH nada 3; HBG Crouching Fire; Bow pasang coating; CB Amped Discharge |
| R+A | Lance, CB, IG | Lance Counter Thrust (tahan R); CB isi phial; IG panggil kembali Kinsect |
| R+X | CB, IG | CB Morph Slash; IG lepas Kinsect |
| R+B | IG, umum | IG vault; saat dikejar monster: panic dive |
| R+X+A | GL | Jumping Overhead Smash (senjata disarungkan, di udara) |

Catatan lain: Hammer tidak punya kombo X+A (R untuk charge); LBG memakai tahan L untuk ganti amunisi (X atau B);
IG: X+A belum diverifikasi dari sumber primer; CB R+A dan R+X dari GamesRadar dan manual MH Generations (mekanisme sama).

## Rencana
- **Paket v2 (data)**: lima tombol kombo + D-pad bergaya Rise di profil Rise. Menunggu Survei 11 (format `combo <n> <mask>`,
  nilai bit kPad, cara menampilkan tombol).
- **Label per senjata (C++, lewat CI)**: Khorne sudah mendeteksi busur dan bowgun untuk mengganti tombol. Kalau deteksi itu
  bisa diperluas ke 14 jenis senjata, label kombo digambar oleh kode sesuai senjata yang dipegang, jadi cukup satu profil.
- **Rombak menu (C++)**: komponen dulu (plate, tab, header, kartu baris) di `touch_panel`, tanpa mengubah daftar baris.
