//! Label tombol kombo per senjata (Tahap 4a: tombol lebih hidup).
//!
//! Nomor senjata = `UiGameState.weapon` di Khorne (nomor uWeaponNN game): 0 Great Sword, 1 Sword & Shield, 2 Hammer,
//! 3 Lance, 4 Bowgun (Heavy dan Light digabung oleh pembacaan vtable), 7 Long Sword, 8 Switch Axe, 9 Gunlance,
//! 10 Bow, 11 Dual Blades, 12 Hunting Horn, 13 Insect Glaive, 14 Charge Blade; -1 tidak diketahui.
//!
//! Kombo ditulis dalam bentuk kanonik Khorne (`combo_text`): tombol urut A, B, X, Y, L, R, ZL, ZR ...,
//! jadi R+X+A menjadi "A+X+R" dan B+R tetap "B+R".
//!
//! Sumber arti gerakan: manual resmi Capcom MH4U (game.capcom.com/manual/MH4U/en/page-101 s.d. 113), dilengkapi
//! panduan GamesRadar (Charge Blade) dan SuperCheats (Insect Glaive). Label sengaja pendek (maksimal 11 huruf).
//! Beberapa label adalah ringkasan: Switch Axe dan Charge Blade punya arti berbeda per mode.

use std::os::raw::{c_char, c_int};

pub const GREAT_SWORD: i32 = 0;
pub const SWORD_SHIELD: i32 = 1;
pub const HAMMER: i32 = 2;
pub const LANCE: i32 = 3;
pub const BOWGUN: i32 = 4;
pub const LONG_SWORD: i32 = 7;
pub const SWITCH_AXE: i32 = 8;
pub const GUNLANCE: i32 = 9;
pub const BOW: i32 = 10;
pub const DUAL_BLADES: i32 = 11;
pub const HUNTING_HORN: i32 = 12;
pub const INSECT_GLAIVE: i32 = 13;
pub const CHARGE_BLADE: i32 = 14;

/// Tabel (senjata, kombo kanonik, label). NUL ditambahkan di akhir supaya bisa langsung diberikan ke C.
const TABLE: &[(i32, &str, &str)] = &[
    (GREAT_SWORD, "A+X", "Rising\0"),
    (SWORD_SHIELD, "A+X", "Forward\0"),
    (LANCE, "A+X", "Sweep\0"),
    (LANCE, "A+R", "Counter\0"),
    (BOWGUN, "A+X", "Crouch Fire\0"),
    (LONG_SWORD, "A+X", "Fade Slash\0"),
    (SWITCH_AXE, "A+X", "Rise/Elem\0"),
    (GUNLANCE, "A+X", "Rising\0"),
    (GUNLANCE, "A+X+R", "Jump Smash\0"),
    (BOW, "A+X", "Coating\0"),
    (DUAL_BLADES, "A+X", "Sweep\0"),
    (HUNTING_HORN, "A+X", "Note 3\0"),
    (INSECT_GLAIVE, "R+X", "Kinsect\0"),
    (INSECT_GLAIVE, "A+R", "Recall\0"),
    (INSECT_GLAIVE, "B+R", "Vault\0"),
    (CHARGE_BLADE, "A+X", "Fwd/Amped\0"),
    (CHARGE_BLADE, "A+R", "Charge\0"),
    (CHARGE_BLADE, "R+X", "Morph\0"),
];

/// Label (berakhir NUL) untuk kombo itu pada senjata itu, atau `None` bila tidak ada.
/// Kombo di sini dicocokkan tanpa peduli urutan huruf: "R+X+A", "A+X+R", dan "x+a+r" sama.
fn lookup(weapon: i32, combo: &str) -> Option<&'static str> {
    let key = canonical(combo)?;
    TABLE.iter().find(|(w, c, _)| *w == weapon && canonical(c).as_deref() == Some(key.as_str())).map(|(_, _, l)| *l)
}

/// Bentuk baku: nama tombol huruf besar, urut menurut daftar Khorne (A, B, X, Y, L, R, ZL, ZR, START, SELECT, ...).
fn canonical(combo: &str) -> Option<String> {
    const ORDER: [&str; 14] = ["A", "B", "X", "Y", "L", "R", "ZL", "ZR", "START", "SELECT", "UP", "DOWN", "LEFT", "RIGHT"];
    let mut have = [false; 14];
    for part in combo.split('+') {
        let up = part.trim().to_ascii_uppercase();
        let at = ORDER.iter().position(|n| *n == up)?;
        have[at] = true;
    }
    let names: Vec<&str> = ORDER.iter().zip(have).filter(|(_, h)| *h).map(|(n, _)| *n).collect();
    if names.is_empty() {
        None
    } else {
        Some(names.join("+"))
    }
}

/// Untuk uji dan pemakaian di Rust: label tanpa NUL.
pub fn combo_label(weapon: i32, combo: &str) -> Option<&'static str> {
    lookup(weapon, combo).map(|s| s.trim_end_matches('\0'))
}

/// Antarmuka C: penunjuk ke label statis berakhir NUL, atau NULL bila tidak ada label (atau argumen NULL/bukan UTF-8).
/// Penunjuk berlaku selamanya (data statis), tidak perlu dibebaskan.
///
/// # Safety
/// `combo` harus NULL atau menunjuk string C berakhir NUL.
#[no_mangle]
pub unsafe extern "C" fn mh4u_combo_label(weapon: c_int, combo: *const c_char) -> *const c_char {
    if combo.is_null() {
        return std::ptr::null();
    }
    let Ok(text) = std::ffi::CStr::from_ptr(combo).to_str() else { return std::ptr::null() };
    match lookup(weapon, text) {
        Some(label) => label.as_ptr() as *const c_char,
        None => std::ptr::null(),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::ffi::{CStr, CString};

    #[test]
    fn contoh_dari_manual_capcom() {
        assert_eq!(combo_label(GREAT_SWORD, "A+X"), Some("Rising"));
        assert_eq!(combo_label(LANCE, "A+R"), Some("Counter"));
        assert_eq!(combo_label(INSECT_GLAIVE, "R+X"), Some("Kinsect"));
        assert_eq!(combo_label(INSECT_GLAIVE, "B+R"), Some("Vault"));
        assert_eq!(combo_label(CHARGE_BLADE, "R+A"), Some("Charge"));
        assert_eq!(combo_label(GUNLANCE, "R+X+A"), Some("Jump Smash"));
    }

    #[test]
    fn urutan_dan_huruf_tidak_penting() {
        assert_eq!(combo_label(GUNLANCE, "A+X+R"), combo_label(GUNLANCE, "r+x+a"));
        assert_eq!(combo_label(GUNLANCE, "X + A + R"), Some("Jump Smash"));
        assert_eq!(combo_label(BOW, "x+a"), Some("Coating"));
    }

    #[test]
    fn tanpa_label_untuk_yang_tidak_ada() {
        assert_eq!(combo_label(HAMMER, "A+X"), None); // Hammer tidak punya kombo X+A
        assert_eq!(combo_label(GREAT_SWORD, "B+R"), None);
        assert_eq!(combo_label(-1, "A+X"), None); // senjata tidak diketahui
        assert_eq!(combo_label(5, "A+X"), None); // nomor kosong di game
        assert_eq!(combo_label(GREAT_SWORD, "A+Q"), None); // nama tombol salah
        assert_eq!(combo_label(GREAT_SWORD, ""), None);
    }

    #[test]
    fn semua_label_pendek_dan_kombonya_sah() {
        for (w, c, l) in TABLE {
            let text = l.trim_end_matches('\0');
            assert!(l.ends_with('\0'), "{w} {c}: label harus berakhir NUL");
            assert!(!text.is_empty() && text.len() <= 11, "{w} {c}: panjang label {}", text.len());
            assert!(canonical(c).is_some(), "{w} {c}: kombo tidak sah");
        }
    }

    #[test]
    fn tidak_ada_pasangan_kembar() {
        for (i, (w1, c1, _)) in TABLE.iter().enumerate() {
            for (w2, c2, _) in &TABLE[i + 1..] {
                assert!(!(w1 == w2 && canonical(c1) == canonical(c2)), "kembar: {w1} {c1}");
            }
        }
    }

    #[test]
    fn antarmuka_c_mengembalikan_penunjuk_statis() {
        let combo = CString::new("R+X+A").unwrap();
        unsafe {
            let p = mh4u_combo_label(GUNLANCE, combo.as_ptr());
            assert!(!p.is_null());
            assert_eq!(CStr::from_ptr(p).to_str().unwrap(), "Jump Smash");
            assert!(mh4u_combo_label(HAMMER, combo.as_ptr()).is_null());
            assert!(mh4u_combo_label(GUNLANCE, std::ptr::null()).is_null());
        }
    }
}
