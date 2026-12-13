# Upstream

Basis proyek ini adalah **MH4U for Android (4u-native)** karya khorne-hub.

- Repo: https://github.com/khorne-hub/4u-native
- Tag terpin: `v1.0.2.7`
- Commit: `5b5ed956048a71607f10b8c42098897d3ee9228c` (9 Des 2026)
- Lokasi di repo ini: `upstream/` (salinan utuh tanpa riwayat git, dibuat oleh `ci/vendor_upstream.sh`)

## Perubahan dari upstream

Saat ini: **tidak ada perubahan pada berkas di `upstream/`.**

Saat build, CI menjalankan `ci/apply_fork_identity.py` pada salinan kerja (bukan pada berkas yang
di-commit): mengganti applicationId, versionName, authority provider log, dan nama aplikasi supaya
APK ini terpasang berdampingan dengan Khorne resmi dan jelas bertanda versi ubahan.

Setiap perubahan lain pada `upstream/` harus dicatat di sini (berkas, alasan, tahap).

## Memperbarui ke tag baru

1. Pilih tag baru, baca CHANGELOG upstream.
2. Ubah `TAG` dan `COMMIT` di `ci/vendor_upstream.sh`.
3. Salin ke folder kosong terpisah, bandingkan dengan `upstream/` (`diff -ru`), lalu gabungkan
   perubahan kita secara manual. Jangan menimpa `upstream/` begitu saja.
