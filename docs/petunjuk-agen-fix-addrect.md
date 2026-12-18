# Petunjuk agen: perbaikan AddRect untuk ImGui 1.92.8

Penyebab: ImGui 1.92.8 menukar urutan parameter `AddRect` menjadi (rounding, thickness, flags) dan membuang urutan lama.
Lima panggilan dari patch menu Rise memakai urutan lama. Perbaikannya membuang angka 0 (flags) di lima tempat itu.
Diuji terhadap ImGui v1.92.8 dengan `-DIMGUI_DISABLE_OBSOLETE_FUNCTIONS -Werror`: patch lama 5 error, setelah perbaikan 0 error.

1. `unzip -o mh4u-rust-fix-menu-addrect.zip -d ~/mh4u-rust`
   (menimpa `ci/patch_menu_rise.py`; menambah `ci/fix_menu_rise_addrect.py`, `docs/*`).
2. `python3 ci/fix_menu_rise_addrect.py upstream`
   Harus mencetak "OK: 5 panggilan AddRect diperbaiki". Kalau mencetak "BERHENTI", kirim outputnya ke Claude; JANGAN mengedit manual.
3. `git diff --stat` harus menunjukkan upstream/app_native/settings_panel.cpp (5 baris berubah), ci/patch_menu_rise.py,
   ci/fix_menu_rise_addrect.py, docs/*. Tidak ada yang lain.
4. `git add -A && git commit -m "Menu Rise: urutan AddRect untuk ImGui 1.92.8" && git tag tahap-4-fix1 && git push origin main --tags`
5. Pantau CI "Build APK" dan "Rust tests". Laporkan dengan format biasa. Kalau gagal lagi, kirim 200 baris log terakhir.
