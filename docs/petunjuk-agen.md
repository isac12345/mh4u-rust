# Petunjuk untuk agen (Termux): Tahap 0 dan 1

Tugas: memasang berkas dari paket ini ke repo `isac12345/mh4u-rust`, push, memantau CI, dan melapor.
Jangan mengubah isi berkas paket kecuali disebut di sini. Jangan push saat CI sedang jalan.

## A. Persiapan
1. `pkg install openjdk-17` (untuk `keytool`) bila belum ada.
2. `cd ~ && gh repo clone isac12345/mh4u-rust && cd mh4u-rust && git pull` (atau masuk ke klon yang ada).
3. Pastikan ruang disk >= 1 GB: `df -h ~`.

## B. Pasang paket
4. Ekstrak zip ke akar repo: `unzip -o <lokasi>/mh4u-rust-tahap01.zip -d .`
   (hasilnya: `.github/`, `ci/`, `docs/`, `.gitignore`, `NOTICE.md`, `UPSTREAM.md`).
5. README.md milik repo: hapus baris yang bilang repo ini privat (`grep -n -i privat README.md`),
   lalu tambahkan di akhir:
   ```
   ## Lisensi dan asal
   Turunan dari 4u-native karya khorne-hub (GPLv3+ dengan syarat tambahan). Bukan versi resmi.
   Lihat NOTICE.md dan UPSTREAM.md.
   ```

## C. Kunci tanda tangan (sekali saja)
6. `sh ci/make_keystore.sh`
   Hasilnya 4 GitHub Secrets. Sandi tidak ditampilkan. Folder `~/mh4u-rust-signing/` harus
   dicadangkan user ke tempat aman. Jangan commit folder itu.
   Cek: `gh secret list -R isac12345/mh4u-rust` harus memuat KEYSTORE_BASE64, KEYSTORE_PASSWORD, KEY_ALIAS, KEY_PASSWORD.

## D. Salin upstream
7. `sh ci/vendor_upstream.sh`  (menolak jalan kalau commit tag tidak sama dengan yang dipin)
8. `sh ci/check_no_game_data.sh`  (harus mencetak OK)

## E. Commit dan push (satu kali push)
9. ```
   git add -A
   git add -f upstream
   git status --short | head -30      # pastikan tidak ada *.keystore, *.apk, *.so game
   git commit -m "Tahap 0-1: rencana bertahap, CI build APK, salinan upstream v1.0.2.7"
   git tag tahap-0
   git push origin main --tags
   ```
10. Jangan push apa pun lagi sampai CI selesai.

## F. Pantau CI
11. ```
    RUN=$(gh run list -R isac12345/mh4u-rust --workflow build-apk.yml -L 1 --json databaseId -q '.[0].databaseId')
    gh run watch "$RUN" -R isac12345/mh4u-rust --exit-status
    ```
12. Kalau gagal: `gh run view "$RUN" -R isac12345/mh4u-rust --log-failed | tail -n 200`
    Jangan memperbaiki sendiri. Kirim laporan ke Claude.
13. Kalau hijau: `gh run download "$RUN" -R isac12345/mh4u-rust -n mh4u-rust-apk -D ~/apk-tahap1`
    dan laporkan SHA-256 serta ukurannya. Biarkan user yang memasang APK.

## G. Format laporan ke Claude
```
Tahap: 0-1
Commit: <hash>   Run: <id>   Hasil: HIJAU / GAGAL
Langkah yang gagal: <nama step>
Log (200 baris terakhir bila gagal): ...
Bagian log "Identitas fork": tempelkan utuh, terutama daftar "Sisa rujukan ke com.mh4u.native".
Bila hijau: SHA-256 APK, ukuran, jenis tanda tangan (release/debug), waktu total run.
Peringatan CI (annotation) bila ada: ...
```
