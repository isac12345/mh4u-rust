# Perbaikan 1 untuk Tahap 1 (build gagal di Gradle)

Isi paket (timpa berkas yang sama di repo):
- .github/workflows/build-apk.yml  (langkah baru: "Patch skrip build")
- ci/apply_fork_identity.py        (tambah perbaikan literal Java, dan sisa rujukan yang tak dikenal menghentikan build)
- ci/patch_build_scripts.py        (baru: sh ./gradlew menjadi bash ./gradlew, hanya di salinan kerja CI)
- UPSTREAM.md                      (catatan penyesuaian saat build)

Langkah agen:
1. unzip -o mh4u-rust-tahap01-fix1.zip -d ~/mh4u-rust   (snapshot upstream/ TIDAK disentuh)
2. git add -A && git commit -m "CI: gradlew pakai bash, id fork juga di AppHome dan LogProvider"
   git tag tahap-1-fix1 && git push origin main --tags
3. Pantau CI. Laporkan dengan format yang sama. Bila gagal lagi, sertakan 200 baris log terakhir
   dan seluruh output langkah "Identitas fork" dan "Patch skrip build".
