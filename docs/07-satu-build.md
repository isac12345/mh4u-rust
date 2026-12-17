# Satu build, satu putaran uji

Paket ini menggabungkan semua perubahan tampilan supaya cukup satu build CI dan satu putaran uji di HP.

## Isi (dari yang paling mudah)
1. **Penanda versi ubahan** (`ci/patch_credits_fork.py`): halaman Credits & Licenses dan layar kredit memuat
   "MH4U Rust: unofficial modified version, not by khorne-hub". Ini syarat ADDITIONAL-TERMS sebelum APK dibagikan.
2. **Label kombo per senjata** (`ci/patch_combo_labels.py` + `rust/mh4u-bridge/src/labels.rs`).
3. **Menu setelan Rise** (`ci/patch_menu_rise.py`): pelat, tab aktif, dan bingkai bersudut membulat dengan garis emas,
   hanya saat Menu colours = Rise. Tema lain tidak berubah.
4. **Pengukur fps otomatis** (`tools/fps_from_log.py`): tidak ikut APK; membaca `log.txt`.

## Daftar uji di HP (urut, tandai hasilnya)
| # | Uji | Hasil yang benar |
|---|---|---|
| 1 | Settings, Credits & Licenses | Ada catatan "MH4U Rust is an unofficial modified version ..." |
| 2 | Layar kredit saat aplikasi dibuka | Ada baris "MH4U Rust: unofficial modified version, not by khorne-hub"; kotak tidak terpotong |
| 3 | Settings, Interface, Menu colours: Rise | Pelat/tombol/baris bersudut membulat; tab aktif membulat; garis emas tipis di dalam jendela |
| 4 | Menu colours: Hunter, lalu Gold, lalu Blue | Sama seperti sebelumnya (persegi, tanpa garis emas baru) |
| 5 | Profil Rise (profil 2 atau 4), quest dengan Great Sword | Di bawah tombol A+X muncul "Rising" |
| 6 | Quest dengan Insect Glaive | Di bawah kombo muncul "Kinsect" (R+X), "Recall" (A+R), "Vault" (B+R) |
| 7 | Quest dengan Hammer, atau di desa | Tidak ada keterangan di bawah kombo |
| 8 | Ubah satu setelan, Save, tutup lalu buka lagi | Nilai bertahan (inti INI di Rust) |
| 9 | Main 15 menit, lalu `python3 tools/fps_from_log.py log.txt --baseline 58.4` | "SETARA" (selisih dalam ±2 fps) |

Kalau ada yang tidak sesuai, foto layar plus nomor ujinya cukup untuk kuperbaiki.

## Yang sengaja belum
- Menu belum berstruktur ulang (tab di atas, kartu): hanya tampilan komponennya.
- Kombo yang tidak relevan untuk senjata itu belum disembunyikan.
- Parser `touch_layout.txt` di Rust (modul ketiga) belum tersambung ke aplikasi.
