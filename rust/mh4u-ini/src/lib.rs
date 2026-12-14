//! Inti `mh4u-app.ini`: dipindahkan dari `app_native/app_settings.cpp`
//! (khorne-hub/4u-native, tag v1.0.2.7, GPL-3.0-or-later dengan syarat tambahan; lihat NOTICE.md).
//!
//! Perilaku yang dijaga persis seperti versi C++ (diuji dengan `tests/diff`):
//! - file dibaca per baris; komentar, urutan, dan kunci tak dikenal tetap utuh saat ditulis ulang;
//! - nama bagian dan kunci tidak peka huruf besar-kecil (ASCII);
//! - kunci kembar: yang terakhir yang dipakai;
//! - nilai kosong dianggap tidak ada (kembali ke nilai cadangan);
//! - menyimpan = tulis berkas sementara, lalu rename menimpa.
//!
//! Semua data diperlakukan sebagai byte, bukan teks UTF-8, supaya berkas yang diubah tangan
//! (misalnya Latin-1) tidak rusak.

use std::fs;
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicU32, Ordering};
use std::sync::Mutex;

#[derive(Clone, Default, Debug, PartialEq, Eq)]
struct Line {
    text: Vec<u8>,
    section: Vec<u8>,
    key: Vec<u8>,
    value: Vec<u8>,
    header: bool,
}

fn trim(s: &[u8]) -> &[u8] {
    let (mut a, mut b) = (0, s.len());
    while a < b && (s[a] == b' ' || s[a] == b'\t') {
        a += 1;
    }
    while b > a && matches!(s[b - 1], b' ' | b'\t' | b'\r' | b'\n') {
        b -= 1;
    }
    &s[a..b]
}

fn same(a: &[u8], b: &[u8]) -> bool {
    a.eq_ignore_ascii_case(b)
}

/// Meniru `std::getline`: baris terakhir tanpa "\n" tetap satu baris,
/// dan "\n" penutup tidak menambah baris kosong.
fn split_lines(data: &[u8]) -> Vec<&[u8]> {
    if data.is_empty() {
        return Vec::new();
    }
    let mut v: Vec<&[u8]> = data.split(|&c| c == b'\n').collect();
    if data.last() == Some(&b'\n') {
        v.pop();
    }
    v
}

/// Isi satu berkas INI di memori.
#[derive(Clone, Default, Debug, PartialEq, Eq)]
pub struct Ini {
    lines: Vec<Line>,
}

impl Ini {
    pub fn parse(data: &[u8]) -> Ini {
        let mut lines = Vec::new();
        let mut section: Vec<u8> = Vec::new();
        for raw in split_lines(data) {
            let mut l = Line { text: raw.to_vec(), ..Line::default() };
            let t = trim(raw);
            if !t.is_empty() && t[0] == b'[' && t[t.len() - 1] == b']' {
                section = trim(&t[1..t.len() - 1]).to_vec();
                l.header = true;
                l.section = section.clone();
            } else if !t.is_empty() && t[0] != b'#' && t[0] != b';' {
                if let Some(eq) = t.iter().position(|&c| c == b'=') {
                    l.section = section.clone();
                    l.key = trim(&t[..eq]).to_vec();
                    l.value = trim(&t[eq + 1..]).to_vec();
                }
            }
            lines.push(l);
        }
        Ini { lines }
    }

    pub fn to_bytes(&self) -> Vec<u8> {
        let mut out = Vec::new();
        for l in &self.lines {
            out.extend_from_slice(&l.text);
            out.push(b'\n');
        }
        out
    }

    fn find(&self, section: &[u8], key: &[u8]) -> Option<&Line> {
        self.lines
            .iter()
            .rev()
            .find(|l| !l.key.is_empty() && same(&l.section, section) && same(&l.key, key))
    }

    /// Nilai kunci itu, atau `None` kalau kuncinya tidak ada atau nilainya kosong.
    pub fn get_nonempty(&self, section: &str, key: &str) -> Option<Vec<u8>> {
        match self.find(section.as_bytes(), key.as_bytes()) {
            Some(l) if !l.value.is_empty() => Some(l.value.clone()),
            _ => None,
        }
    }

    /// Nilai, atau `fallback` kalau kuncinya tidak ada atau nilainya kosong.
    pub fn value_or(&self, section: &str, key: &str, fallback: &[u8]) -> Vec<u8> {
        self.get_nonempty(section, key).unwrap_or_else(|| fallback.to_vec())
    }

    pub fn get_int(&self, section: &str, key: &str, fallback: i32) -> i32 {
        let v = self.value_or(section, key, b"");
        if v.is_empty() {
            return fallback;
        }
        match c_strtol(&v) {
            Some(n) => n as i32, // sama dengan static_cast<int>(long) di LP64
            None => fallback,
        }
    }

    pub fn get_bool(&self, section: &str, key: &str, fallback: bool) -> bool {
        let v = self.value_or(section, key, b"");
        for on in ["on", "1", "true", "yes", "shown"] {
            if same(&v, on.as_bytes()) {
                return true;
            }
        }
        for off in ["off", "0", "false", "no", "hidden"] {
            if same(&v, off.as_bytes()) {
                return false;
            }
        }
        fallback
    }

    /// Mengubah baris terakhir yang cocok; kalau tidak ada, menyisipkan di akhir bagiannya,
    /// kalau bagiannya tidak ada, membuat bagian baru di akhir berkas.
    /// `app_name` hanya dipakai untuk baris komentar kalau berkasnya masih kosong.
    pub fn set(&mut self, section: &str, key: &str, value: &[u8], app_name: &str) {
        let (sec, k) = (section.as_bytes(), key.as_bytes());
        for l in self.lines.iter_mut().rev() {
            if !l.key.is_empty() && same(&l.section, sec) && same(&l.key, k) {
                l.value = value.to_vec();
                let mut text = l.key.clone();
                text.extend_from_slice(b" = ");
                text.extend_from_slice(value);
                l.text = text;
                return;
            }
        }
        let mut text = k.to_vec();
        text.extend_from_slice(b" = ");
        text.extend_from_slice(value);
        let new_line = Line {
            text,
            section: sec.to_vec(),
            key: k.to_vec(),
            value: value.to_vec(),
            header: false,
        };
        let mut last: Option<usize> = None;
        for (i, l) in self.lines.iter().enumerate() {
            if same(&l.section, sec) && (l.header || !l.key.is_empty()) {
                last = Some(i);
            }
        }
        if let Some(i) = last {
            self.lines.insert(i + 1, new_line);
            return;
        }
        if self.lines.is_empty() {
            let note = format!(
                "# {app_name}: the app's own options (its settings menu writes them; the game's are in mh4u.ini)"
            );
            self.lines.push(Line { text: note.into_bytes(), ..Line::default() });
        }
        if !trim(&self.lines[self.lines.len() - 1].text).is_empty() {
            self.lines.push(Line::default());
        }
        let mut head = b"[".to_vec();
        head.extend_from_slice(sec);
        head.push(b']');
        self.lines.push(Line { text: head, section: sec.to_vec(), header: true, ..Line::default() });
        self.lines.push(new_line);
    }

    /// Membuang semua baris kunci itu.
    pub fn remove(&mut self, section: &str, key: &str) {
        let (sec, k) = (section.as_bytes(), key.as_bytes());
        self.lines
            .retain(|l| !(!l.key.is_empty() && same(&l.section, sec) && same(&l.key, k)));
    }
}

fn is_c_space(c: u8) -> bool {
    matches!(c, b' ' | b'\t' | b'\n' | 0x0b | 0x0c | b'\r')
}

/// Seperti `strtol(s, &end, 10)` di LP64: spasi di depan, tanda +/-, digit; berhenti di
/// karakter pertama yang bukan digit; meluap menjadi batas long. `None` = tak ada digit.
fn c_strtol(s: &[u8]) -> Option<i64> {
    let mut i = 0;
    while i < s.len() && is_c_space(s[i]) {
        i += 1;
    }
    let mut neg = false;
    if i < s.len() && (s[i] == b'+' || s[i] == b'-') {
        neg = s[i] == b'-';
        i += 1;
    }
    let start = i;
    let mut acc: i128 = 0;
    while i < s.len() && s[i].is_ascii_digit() {
        acc = (acc * 10 + i128::from(s[i] - b'0')).min(1i128 << 70);
        i += 1;
    }
    if i == start {
        return None;
    }
    let v = if neg { -acc } else { acc };
    Some(v.clamp(i128::from(i64::MIN), i128::from(i64::MAX)) as i64)
}

/// Membaca berkas. Berkas yang tidak ada atau tak terbaca sama dengan berkas kosong.
pub fn load(path: &Path) -> Ini {
    match fs::read(path) {
        Ok(data) => Ini::parse(&data),
        Err(_) => Ini::default(),
    }
}

/// Menulis ke `<path>.tmp` lalu rename menimpa. Kalau gagal, berkas sementara dibuang.
pub fn save_atomic(path: &Path, ini: &Ini) -> Result<(), String> {
    let mut tmp = path.as_os_str().to_owned();
    tmp.push(".tmp");
    let tmp = PathBuf::from(tmp);
    let fail = || format!("Could not write {}", path.display());
    if fs::write(&tmp, ini.to_bytes()).is_err() {
        let _ = fs::remove_file(&tmp);
        return Err(fail());
    }
    if fs::rename(&tmp, path).is_err() {
        let _ = fs::remove_file(&tmp);
        return Err(fail());
    }
    Ok(())
}

struct Inner {
    path: PathBuf,
    ini: Ini,
}

/// Pembungkus aman antar-thread dengan satu kunci, seperti `app_settings_*` di C++.
/// Beda kecil: berkas dibaca saat `open`/`reload`, bukan pada pemanggilan pertama.
pub struct Settings {
    inner: Mutex<Inner>,
    version: AtomicU32,
    app_name: String,
}

impl Settings {
    pub fn open(path: impl Into<PathBuf>, app_name: &str) -> Settings {
        let path = path.into();
        let ini = load(&path);
        Settings {
            inner: Mutex::new(Inner { path, ini }),
            version: AtomicU32::new(0),
            app_name: app_name.to_string(),
        }
    }

    fn lock(&self) -> std::sync::MutexGuard<'_, Inner> {
        self.inner.lock().unwrap_or_else(|e| e.into_inner())
    }

    pub fn path(&self) -> PathBuf {
        self.lock().path.clone()
    }
    pub fn reload(&self) {
        let mut g = self.lock();
        g.ini = load(&g.path);
    }
    pub fn value_or(&self, section: &str, key: &str, fallback: &[u8]) -> Vec<u8> {
        self.lock().ini.value_or(section, key, fallback)
    }
    pub fn get_nonempty(&self, section: &str, key: &str) -> Option<Vec<u8>> {
        self.lock().ini.get_nonempty(section, key)
    }
    pub fn get_int(&self, section: &str, key: &str, fallback: i32) -> i32 {
        self.lock().ini.get_int(section, key, fallback)
    }
    pub fn get_bool(&self, section: &str, key: &str, fallback: bool) -> bool {
        self.lock().ini.get_bool(section, key, fallback)
    }
    pub fn set(&self, section: &str, key: &str, value: &[u8]) {
        self.lock().ini.set(section, key, value, &self.app_name);
    }
    pub fn set_int(&self, section: &str, key: &str, value: i32) {
        self.set(section, key, value.to_string().as_bytes());
    }
    pub fn remove(&self, section: &str, key: &str) {
        self.lock().ini.remove(section, key);
    }
    pub fn save(&self) -> Result<(), String> {
        let g = self.lock();
        save_atomic(&g.path, &g.ini)?;
        self.version.fetch_add(1, Ordering::SeqCst);
        Ok(())
    }
    /// Naik satu setiap berkas berhasil disimpan.
    pub fn version(&self) -> u32 {
        self.version.load(Ordering::SeqCst)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn ini(s: &str) -> Ini {
        Ini::parse(s.as_bytes())
    }
    fn txt(i: &Ini) -> String {
        String::from_utf8(i.to_bytes()).unwrap()
    }

    #[test]
    fn baca_nilai_tanpa_peka_huruf() {
        let i = ini("[Graphics]\nrenderscale = 75\n");
        assert_eq!(i.get_int("graphics", "RenderScale", 100), 75);
    }

    #[test]
    fn kunci_kembar_yang_terakhir_menang() {
        let i = ini("[A]\nk = 1\nk = 2\n");
        assert_eq!(i.get_int("A", "k", 0), 2);
    }

    #[test]
    fn get_nonempty_membedakan_ada_dan_kosong() {
        let i = ini("[A]\nk = 1\nkosong =\n");
        assert_eq!(i.get_nonempty("a", "K"), Some(b"1".to_vec()));
        assert_eq!(i.get_nonempty("A", "kosong"), None);
        assert_eq!(i.get_nonempty("A", "tidak-ada"), None);
    }

    #[test]
    fn nilai_kosong_dianggap_tidak_ada() {
        let i = ini("[A]\nk =\n");
        assert_eq!(i.value_or("A", "k", b"cadangan"), b"cadangan");
    }

    #[test]
    fn bool_dan_int_seperti_c() {
        let i = ini("[A]\nb = Shown\nc = hidden\nd = maybe\nn = 12abc\nm = abc\nx = 0x10\n");
        assert!(i.get_bool("A", "b", false));
        assert!(!i.get_bool("A", "c", true));
        assert!(i.get_bool("A", "d", true));
        assert_eq!(i.get_int("A", "n", -1), 12);
        assert_eq!(i.get_int("A", "m", -1), -1);
        assert_eq!(i.get_int("A", "x", -1), 0);
    }

    #[test]
    fn int_meluap_dan_memotong_ke_32_bit() {
        let i = ini("[A]\nbesar = 4294967297\nsangat = 99999999999999999999999\n");
        assert_eq!(i.get_int("A", "besar", 0), 1); // 2^32 + 1
        assert_eq!(i.get_int("A", "sangat", 0), -1); // LONG_MAX dipotong ke int
    }

    #[test]
    fn komentar_urutan_dan_kunci_asing_tetap_utuh() {
        let src = "# catatan\n[Graphics]\n; komentar\nRenderScale=100\nKunciAsing = x\n\n[Audio]\nVolume = 50\n";
        let mut i = ini(src);
        i.set("Audio", "Volume", b"80", "T");
        assert_eq!(
            txt(&i),
            "# catatan\n[Graphics]\n; komentar\nRenderScale=100\nKunciAsing = x\n\n[Audio]\nVolume = 80\n"
        );
    }

    #[test]
    fn ubah_memakai_huruf_kunci_yang_ada() {
        let mut i = ini("[A]\nRenderScale = 1\n");
        i.set("a", "renderscale", b"2", "T");
        assert_eq!(txt(&i), "[A]\nRenderScale = 2\n");
    }

    #[test]
    fn kunci_baru_masuk_di_akhir_bagiannya() {
        let mut i = ini("[A]\nx = 1\n\n[B]\ny = 2\n");
        i.set("A", "z", b"3", "T");
        assert_eq!(txt(&i), "[A]\nx = 1\nz = 3\n\n[B]\ny = 2\n");
    }

    #[test]
    fn bagian_baru_di_akhir_berkas() {
        let mut i = ini("[A]\nx = 1\n");
        i.set("B", "y", b"2", "T");
        assert_eq!(txt(&i), "[A]\nx = 1\n\n[B]\ny = 2\n");
    }

    #[test]
    fn berkas_kosong_dapat_baris_komentar() {
        let mut i = ini("");
        i.set("A", "x", b"1", "MH4U");
        assert_eq!(
            txt(&i),
            "# MH4U: the app's own options (its settings menu writes them; the game's are in mh4u.ini)\n\n[A]\nx = 1\n"
        );
    }

    #[test]
    fn hapus_membuang_semua_baris_kunci() {
        let mut i = ini("[A]\nk = 1\nj = 2\nk = 3\n");
        i.remove("a", "K");
        assert_eq!(txt(&i), "[A]\nj = 2\n");
    }

    #[test]
    fn crlf_dan_tanpa_baris_baru_di_akhir() {
        let i = ini("[A]\r\nk = 5\r\nz = 6");
        assert_eq!(i.get_int("A", "k", 0), 5);
        assert_eq!(i.to_bytes(), b"[A]\r\nk = 5\r\nz = 6\n".to_vec());
    }

    #[test]
    fn baris_aneh_tidak_dianggap_kunci() {
        let i = ini("[A]\n= nilai\ntanpa sama dengan\n[]\n");
        assert_eq!(i.value_or("A", "", b"f"), b"f");
        assert_eq!(i.to_bytes(), b"[A]\n= nilai\ntanpa sama dengan\n[]\n".to_vec());
    }

    #[test]
    fn byte_bukan_utf8_tidak_rusak() {
        let data = b"[A]\nNama = Jos\xe9\n".to_vec();
        let i = Ini::parse(&data);
        assert_eq!(i.value_or("A", "Nama", b""), b"Jos\xe9".to_vec());
        assert_eq!(i.to_bytes(), data);
    }

    #[test]
    fn simpan_atomik_dan_versi_naik() {
        let dir = std::env::temp_dir().join(format!("mh4u-ini-test-{}", std::process::id()));
        fs::create_dir_all(&dir).unwrap();
        let path = dir.join("mh4u-app.ini");
        let s = Settings::open(&path, "T");
        assert_eq!(s.version(), 0);
        s.set_int("Graphics", "RenderScale", 50);
        s.save().unwrap();
        assert_eq!(s.version(), 1);
        assert!(!dir.join("mh4u-app.ini.tmp").exists());
        let s2 = Settings::open(&path, "T");
        assert_eq!(s2.get_int("graphics", "renderscale", 0), 50);
        let _ = fs::remove_dir_all(&dir);
    }

    #[test]
    fn simpan_gagal_memberi_pesan_dan_versi_tetap() {
        let s = Settings::open("/tidak/ada/folder/mh4u-app.ini", "T");
        s.set("A", "x", b"1");
        assert_eq!(s.save(), Err("Could not write /tidak/ada/folder/mh4u-app.ini".to_string()));
        assert_eq!(s.version(), 0);
    }
}
