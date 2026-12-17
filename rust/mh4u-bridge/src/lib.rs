//! Jembatan Rust ke aplikasi (Tahap 1.5: Hello Rust).
//!
//! Dipanggil dari C++ lewat satu fungsi `extern "C"`. Tujuannya membuktikan rantai alat:
//! Rust dikompilasi CI untuk Android, ditautkan ke `libmain.so`, dan berjalan di HP.
//! Buktinya ada di dua tempat:
//!   1. logcat, tag `MH4U-Rust`
//!   2. berkas `/sdcard/Android/data/<paket>/files/rust_hello.txt`

use std::path::PathBuf;

pub mod ini_ffi;
pub mod labels;

pub const VERSION: &str = env!("CARGO_PKG_VERSION");

pub fn hello_text() -> String {
    format!("Hello from Rust: mh4u-bridge {VERSION}")
}

/// Nama paket dari isi /proc/self/cmdline ("com.contoh.app" atau "com.contoh.app:proses").
pub fn package_from_cmdline(cmdline: &[u8]) -> Option<String> {
    let first = cmdline.split(|&b| b == 0).next()?;
    let name = std::str::from_utf8(first).ok()?;
    let name = name.split(':').next()?;
    if name.is_empty() || name.contains('/') || name.contains("..") {
        return None;
    }
    Some(name.to_string())
}

fn proof_path() -> Option<PathBuf> {
    let cmdline = std::fs::read("/proc/self/cmdline").ok()?;
    let pkg = package_from_cmdline(&cmdline)?;
    Some(PathBuf::from(format!("/sdcard/Android/data/{pkg}/files/rust_hello.txt")))
}

#[cfg(target_os = "android")]
fn log_line(text: &str) {
    use std::ffi::CString;
    use std::os::raw::{c_char, c_int};
    extern "C" {
        fn __android_log_write(prio: c_int, tag: *const c_char, text: *const c_char) -> c_int;
    }
    const ANDROID_LOG_INFO: c_int = 4;
    if let (Ok(tag), Ok(msg)) = (CString::new("MH4U-Rust"), CString::new(text)) {
        // SAFETY: kedua penunjuk berakhir NUL dan hidup selama pemanggilan.
        unsafe {
            __android_log_write(ANDROID_LOG_INFO, tag.as_ptr(), msg.as_ptr());
        }
    }
}

#[cfg(not(target_os = "android"))]
fn log_line(text: &str) {
    eprintln!("MH4U-Rust: {text}");
}

/// Dipanggil sekali dari rust_bridge.cpp saat libmain.so dimuat. Tidak boleh panik atau gagal keras.
#[no_mangle]
pub extern "C" fn mh4u_rust_hello() {
    let text = hello_text();
    log_line(&text);
    if let Some(path) = proof_path() {
        let secs = std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .map(|d| d.as_secs())
            .unwrap_or(0);
        let _ = std::fs::write(path, format!("{text}\nunix_time={secs}\n"));
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn teks_memuat_versi() {
        assert!(hello_text().starts_with("Hello from Rust: mh4u-bridge 0."));
    }

    #[test]
    fn nama_paket_dari_cmdline() {
        assert_eq!(package_from_cmdline(b"com.mh4u.native.rustfork\0"), Some("com.mh4u.native.rustfork".into()));
        assert_eq!(package_from_cmdline(b"com.mh4u.native.rustfork:builder\0--x\0"), Some("com.mh4u.native.rustfork".into()));
        assert_eq!(package_from_cmdline(b"\0"), None);
        assert_eq!(package_from_cmdline(b"../../etc\0"), None);
        assert_eq!(package_from_cmdline(b"/system/bin/app_process\0"), None);
    }

    #[test]
    fn hello_tidak_panik_di_host() {
        mh4u_rust_hello();
    }
}
