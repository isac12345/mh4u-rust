//! Alat uji: menjalankan urutan operasi dari berkas, untuk dibandingkan dengan versi C++
//! (tests/diff/oracle.cpp). Pemakaian: ini_cli <berkas.ini> <berkas-operasi>
//! Operasi (dipisah TAB): get S K F | geti S K F | getb S K 0/1 | set S K V | rm S K | save | reload | version
use mh4u_ini::Settings;
use std::io::Write;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    if args.len() != 3 {
        eprintln!("pakai: ini_cli <berkas.ini> <operasi>");
        std::process::exit(2);
    }
    let s = Settings::open(&args[1], "TESTAPP");
    let ops = std::fs::read(&args[2]).expect("operasi tak terbaca");
    let out = std::io::stdout();
    let mut out = out.lock();
    for line in ops.split(|&c| c == b'\n') {
        if line.is_empty() {
            continue;
        }
        let f: Vec<&[u8]> = line.split(|&c| c == b'\t').collect();
        let st = |i: usize| String::from_utf8_lossy(f[i]).to_string();
        match f[0] {
            b"get" => {
                let v = s.value_or(&st(1), &st(2), f[3]);
                out.write_all(b"get\t").unwrap();
                out.write_all(&v).unwrap();
                out.write_all(b"\n").unwrap();
            }
            b"geti" => {
                let fb: i32 = st(3).parse().unwrap();
                writeln!(out, "geti\t{}", s.get_int(&st(1), &st(2), fb)).unwrap();
            }
            b"getb" => {
                let fb = st(3) == "1";
                writeln!(out, "getb\t{}", i32::from(s.get_bool(&st(1), &st(2), fb))).unwrap();
            }
            b"set" => s.set(&st(1), &st(2), f[3]),
            b"rm" => s.remove(&st(1), &st(2)),
            b"save" => match s.save() {
                Ok(()) => writeln!(out, "save\tok").unwrap(),
                Err(e) => writeln!(out, "save\t{e}").unwrap(),
            },
            b"reload" => s.reload(),
            b"version" => writeln!(out, "version\t{}", s.version()).unwrap(),
            _ => panic!("operasi tak dikenal"),
        }
    }
}
