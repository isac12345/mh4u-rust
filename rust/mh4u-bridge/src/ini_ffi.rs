//! Antarmuka C untuk inti INI (mh4u-ini). Dipanggil dari app_settings.cpp (Tahap 3).
//!
//! Satu penyimpanan global. Semua fungsi aman dipanggil dari banyak thread. Penunjuk NULL tidak
//! menyebabkan crash: fungsi diam saja (get mengembalikan 0 dan found = 0).

use mh4u_ini::Settings;
use std::ffi::CStr;
use std::os::raw::{c_char, c_int};
use std::sync::Mutex;

static STORE: Mutex<Option<Settings>> = Mutex::new(None);

fn store() -> std::sync::MutexGuard<'static, Option<Settings>> {
    STORE.lock().unwrap_or_else(|e| e.into_inner())
}

/// SAFETY: `p` harus NULL atau menunjuk string C berakhir NUL yang hidup selama pemanggilan.
unsafe fn cstr<'a>(p: *const c_char) -> Option<&'a CStr> {
    if p.is_null() {
        None
    } else {
        Some(CStr::from_ptr(p))
    }
}

unsafe fn text<'a>(p: *const c_char) -> Option<&'a str> {
    cstr(p)?.to_str().ok()
}

/// Membuka (atau membuka ulang) berkas dan membacanya. `app_name` dipakai untuk komentar di berkas baru.
#[no_mangle]
pub unsafe extern "C" fn mh4u_ini_open(path: *const c_char, app_name: *const c_char) {
    let (Some(path), Some(name)) = (text(path), text(app_name)) else { return };
    *store() = Some(Settings::open(path, name));
}

/// Membaca ulang berkas dari disk.
#[no_mangle]
pub extern "C" fn mh4u_ini_reload() {
    if let Some(s) = store().as_ref() {
        s.reload();
    }
}

/// Menyalin nilai ke `out` (paling banyak `cap` byte, tanpa NUL) dan mengembalikan PANJANG LENGKAP nilai.
/// `*found` = 1 bila kuncinya ada dan nilainya tidak kosong, selain itu 0 (dan hasilnya 0).
/// Bila panjang yang dikembalikan melebihi `cap`, panggil lagi dengan buffer yang lebih besar.
#[no_mangle]
pub unsafe extern "C" fn mh4u_ini_get(
    section: *const c_char,
    key: *const c_char,
    out: *mut c_char,
    cap: usize,
    found: *mut c_int,
) -> usize {
    if !found.is_null() {
        *found = 0;
    }
    let (Some(section), Some(key)) = (text(section), text(key)) else { return 0 };
    let guard = store();
    let Some(s) = guard.as_ref() else { return 0 };
    let Some(value) = s.get_nonempty(section, key) else { return 0 };
    if !found.is_null() {
        *found = 1;
    }
    if !out.is_null() && cap > 0 {
        let n = value.len().min(cap);
        std::ptr::copy_nonoverlapping(value.as_ptr(), out as *mut u8, n);
    }
    value.len()
}

#[no_mangle]
pub unsafe extern "C" fn mh4u_ini_set(section: *const c_char, key: *const c_char, value: *const c_char) {
    let (Some(section), Some(key), Some(value)) = (text(section), text(key), cstr(value)) else { return };
    if let Some(s) = store().as_ref() {
        s.set(section, key, value.to_bytes());
    }
}

#[no_mangle]
pub unsafe extern "C" fn mh4u_ini_remove(section: *const c_char, key: *const c_char) {
    let (Some(section), Some(key)) = (text(section), text(key)) else { return };
    if let Some(s) = store().as_ref() {
        s.remove(section, key);
    }
}

/// Menyimpan. Mengembalikan 0 bila berhasil. Bila gagal mengembalikan 1 dan menyalin pesan (berakhir NUL,
/// dipotong bila perlu) ke `err`.
#[no_mangle]
pub unsafe extern "C" fn mh4u_ini_save(err: *mut c_char, cap: usize) -> c_int {
    let guard = store();
    let Some(s) = guard.as_ref() else { return 0 };
    match s.save() {
        Ok(()) => 0,
        Err(msg) => {
            if !err.is_null() && cap > 0 {
                let bytes = msg.as_bytes();
                let n = bytes.len().min(cap - 1);
                std::ptr::copy_nonoverlapping(bytes.as_ptr(), err as *mut u8, n);
                *err.add(n) = 0;
            }
            1
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::ffi::CString;

    fn c(s: &str) -> CString {
        CString::new(s).unwrap()
    }

    // Satu tes saja yang menyentuh penyimpanan global, supaya tidak berebut dengan tes lain.
    #[test]
    fn alur_penuh_lewat_antarmuka_c() {
        let dir = std::env::temp_dir().join(format!("mh4u-ffi-test-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let path = dir.join("mh4u-app.ini");
        std::fs::write(&path, "[Graphics]\nRenderScale = 75\nkosong =\n").unwrap();
        unsafe {
            mh4u_ini_open(c(path.to_str().unwrap()).as_ptr(), c("T").as_ptr());
            let (sec, key) = (c("graphics"), c("RENDERSCALE"));
            let mut buf = [0 as c_char; 16];
            let mut found = 0;
            let n = mh4u_ini_get(sec.as_ptr(), key.as_ptr(), buf.as_mut_ptr(), buf.len(), &mut found);
            assert_eq!((n, found), (2, 1));
            assert_eq!(&buf[..2], &[b'7' as c_char, b'5' as c_char]);

            mh4u_ini_get(sec.as_ptr(), c("kosong").as_ptr(), buf.as_mut_ptr(), buf.len(), &mut found);
            assert_eq!(found, 0);

            // nilai lebih panjang dari buffer: panjang lengkap dikembalikan, isi dipotong
            mh4u_ini_set(c("A").as_ptr(), c("panjang").as_ptr(), c("0123456789abcdef0123").as_ptr());
            let mut small = [0 as c_char; 4];
            let n = mh4u_ini_get(c("A").as_ptr(), c("panjang").as_ptr(), small.as_mut_ptr(), small.len(), &mut found);
            assert_eq!((n, found), (20, 1));

            mh4u_ini_remove(sec.as_ptr(), key.as_ptr());
            mh4u_ini_get(sec.as_ptr(), key.as_ptr(), buf.as_mut_ptr(), buf.len(), &mut found);
            assert_eq!(found, 0);

            let mut err = [0 as c_char; 64];
            assert_eq!(mh4u_ini_save(err.as_mut_ptr(), err.len()), 0);
            let saved = std::fs::read_to_string(&path).unwrap();
            assert!(saved.contains("panjang = 0123456789abcdef0123"));
            assert!(!saved.to_lowercase().contains("renderscale"));

            // NULL tidak boleh membuat crash
            mh4u_ini_set(std::ptr::null(), std::ptr::null(), std::ptr::null());
            assert_eq!(mh4u_ini_get(std::ptr::null(), std::ptr::null(), std::ptr::null_mut(), 0, std::ptr::null_mut()), 0);

            // simpan gagal: pesan berakhir NUL dan dipotong ke buffer
            mh4u_ini_open(c("/tidak/ada/folder/x.ini").as_ptr(), c("T").as_ptr());
            mh4u_ini_set(c("A").as_ptr(), c("k").as_ptr(), c("v").as_ptr());
            let mut small_err = [0x7f as c_char; 12];
            assert_eq!(mh4u_ini_save(small_err.as_mut_ptr(), small_err.len()), 1);
            assert_eq!(small_err[11], 0);
            assert_eq!(&small_err[..5], &[b'C' as c_char, b'o' as c_char, b'u' as c_char, b'l' as c_char, b'd' as c_char]);
        }
        let _ = std::fs::remove_dir_all(&dir);
    }
}
