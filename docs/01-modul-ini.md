# Modul Rust pertama: inti mh4u-app.ini

Lokasi: `rust/mh4u-ini/`. Port dari `app_native/app_settings.cpp` (Khorne v1.0.2.7).
Status: **sudah lulus tes di luar APK**. Belum ditautkan ke aplikasi (itu Tahap 2 dan 3).

## Yang sudah dipindahkan
Membaca dan menulis INI: urutan, komentar, dan kunci asing tetap utuh; nama bagian dan kunci tidak peka
huruf besar-kecil; kunci kembar ambil yang terakhir; nilai kosong dianggap tidak ada; `get_int`
meniru `strtol` (sisa teks diabaikan, meluap dipotong ke 32 bit); `get_bool` dengan daftar kata yang sama;
simpan = tulis `.tmp` lalu rename; nomor versi naik tiap simpan berhasil. Data diperlakukan sebagai byte.

## Yang sengaja tetap C++ (alasan)
| Bagian | Alasan |
|---|---|
| Menentukan folder bawaan lewat SDL (`SDL_GetAndroidExternalStoragePath`) | Butuh SDL; dilakukan sekali oleh pembungkus C++ |
| Log setelah simpan (`diag_read_ini`, `diag_log_changes`) | Fungsi C++ lain; dipanggil pembungkus setelah `save` sukses |
| `render_scale_*`, `app_colour*`, `low_end_*`, `app_adreno_fix` | Bergantung header lain (`first_run.h`, `colour_filter.h`); kandidat modul berikutnya |

## Cara membuktikan perilakunya sama
1. `cargo test`: 16 tes yang ditulis dari membaca kode C++.
2. `tests/diff/fuzz.py`: C++ asli (`oracle.cpp`, disalin apa adanya tanpa SDL/diag) dan Rust diberi berkas INI
   acak dan urutan operasi acak yang sama; layar dan isi berkas akhir dibandingkan byte demi byte.
   Hasil lokal: 3000 dan 5000 putaran, 0 beda. Uji mutasi (sengaja merusak Rust) memang tertangkap.
3. CI `rust-tests.yml` menjalankan keduanya di setiap push ke `rust/`.

## Rencana sambungan ke aplikasi (Tahap 3, setelah Hello Rust dan jembatan C)
Crate dibangun sebagai pustaka statis (`cargo-ndk`), dengan fungsi `extern "C"`:
```
void     mh4u_ini_open(const char* path);              // baca berkas
void     mh4u_ini_reload(void);
size_t   mh4u_ini_get(const char* sec, const char* key,
                      char* out, size_t cap, int* found); // salin nilai, kembalikan panjangnya
void     mh4u_ini_set(const char* sec, const char* key, const char* value);
void     mh4u_ini_remove(const char* sec, const char* key);
int      mh4u_ini_save(char* err, size_t cap);          // 0 = sukses
unsigned mh4u_ini_version(void);
```
`app_settings.cpp` tinggal pembungkus tipis di atas fungsi ini (tanda tangan `app_setting*` tidak berubah,
jadi pemanggilnya, termasuk `settings_panel.cpp`, tidak disentuh).

## Yang masih perlu dipastikan dari repo Khorne
- Nilai asli `MH4U_APP_NAME` (di `app_version.h`): dipakai untuk baris komentar di berkas INI yang baru.
  Uji memakai `TESTAPP`. Nilai asli harus sama persis supaya berkas yang dibuat Rust identik.
