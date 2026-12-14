# Tahap 3: inti mh4u-app.ini sekarang berjalan di Rust

Modul Rust pertama (`rust/mh4u-ini`) sekarang dipakai oleh aplikasi: `app_settings.cpp` memanggil Rust untuk
membaca, mengubah, dan menyimpan `mh4u-app.ini`. Tanda tangan fungsi publik tidak berubah, jadi pemanggilnya
(`settings_panel.cpp`, `android_main.cpp`, dan lain-lain) tidak disentuh.

## Yang berpindah ke Rust
Parser dan penyimpanan baris INI, pencarian kunci (tanpa peka huruf besar-kecil, kunci kembar: yang terakhir),
`set` dan `remove` (termasuk letak penyisipan), dan penyimpanan atomik (`.tmp` lalu rename).

## Yang tetap C++ (alasan)
- Menentukan folder bawaan lewat SDL (`SDL_GetAndroidExternalStoragePath`): butuh SDL.
- Pencatatan setelah simpan (`diag_read_ini`, `diag_log_changes`) dan nomor versi.
- `app_setting_int`, `app_setting_bool`, `render_scale_*`, `app_colour*`, `low_end_*`: memakai `app_setting` (yang sekarang Rust).

## Cara kode asli dipertahankan
Tiga blok di `app_settings.cpp` dibungkus `#ifdef MH4U_RUST ... #else <kode asli> #endif`. Makro `MH4U_RUST`
hanya didefinisikan oleh CMake bila CI mengisi `MH4U_RUST_LIB` (APK Android). Build lain memakai kode asli.

## Cara membuktikan hasilnya sama
`rust/mh4u-bridge/tests/ffi/fuzz_ffi.py`: mengompilasi `app_settings.cpp` dua kali dengan header pengganti
(`stubs/`): tanpa `MH4U_RUST` (kode asli) dan dengan `MH4U_RUST` (Rust, ditautkan dari `libmh4u_bridge.a`).
Keduanya dijalankan dengan berkas INI dan urutan operasi acak yang sama; layar dan berkas akhir dibandingkan.
Hasil lokal: 3000 putaran, 0 beda; uji mutasi (sengaja merusak Rust) tertangkap. CI menjalankannya di setiap push.

## Beda kecil yang diketahui
- Nilai yang memuat byte NUL terpotong di `app_setting_set` (kode asli menyimpannya utuh). Tidak terjadi pada setelan nyata.
- Di Windows (build PC) tetap kode asli.

## Cara memeriksa di HP
Buka Settings, ubah satu setelan (misalnya "Menu size"), Save, lalu tutup dan buka aplikasi: nilainya harus bertahan.
Berkas: `/sdcard/Android/data/com.mh4u.native.rustfork/files/mh4u-app.ini` harus berisi nilai yang sama.
