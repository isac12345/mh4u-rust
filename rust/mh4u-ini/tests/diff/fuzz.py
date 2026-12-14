#!/usr/bin/env python3
"""Uji banding acak: C++ asli (oracle.cpp) lawan Rust (ini_cli).
Pakai:  python3 fuzz.py [jumlah_putaran] [seed]
Membuat berkas INI dan urutan operasi acak, menjalankan keduanya, lalu membandingkan
keluaran layar dan isi berkas akhir byte demi byte."""
import os
import random
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ORACLE = os.path.join(tempfile.gettempdir(), "mh4u_oracle")
CLI = os.path.join(ROOT, "target", "release", "ini_cli")

SECTIONS = ["Graphics", "graphics", "Audio", "Interface", "Network", "Colour", "", "Baru"]
KEYS = ["RenderScale", "renderscale", "LowEnd", "Volume", "Theme", "Nickname", "Preset1", "X", "Kunci Spasi"]
VALUES = ["", "100", "75", "on", "OFF", "toaster", "Shown", "hidden", "12abc", "-5", "+7", " 9", "0x10",
          "4294967297", "99999999999999999999", "a b c", "x=y", "1,2,3", "Jos\u00e9", "[tag]", "# bukan komentar"]


def rb(r):
    return r.choice([b"\n", b"\n", b"\n", b"\r\n"])


def make_ini(r):
    out = bytearray()
    for _ in range(r.randint(0, 14)):
        nl = rb(r)
        c = r.random()
        if c < 0.25:
            sec = r.choice(SECTIONS[:-1])
            out += r.choice([b"", b" ", b"\t"]) + b"[" + r.choice([b"", b" "]) + sec.encode() + r.choice([b"", b" "]) + b"]" + r.choice([b"", b"  "]) + nl
        elif c < 0.7:
            k = r.choice(KEYS).encode()
            v = r.choice(VALUES)
            v = v.encode("latin-1") if (v == "Jos\u00e9" and r.random() < 0.5) else v.encode()
            out += r.choice([b"", b"  ", b"\t"]) + k + r.choice([b"=", b" = ", b"\t=\t", b" ="]) + v + r.choice([b"", b" ", b"\t"]) + nl
        elif c < 0.8:
            out += r.choice([b"# catatan", b"; komentar", b"#k=v", b";x = 1"]) + nl
        elif c < 0.87:
            out += nl
        elif c < 0.93:
            out += r.choice([b"tanpa sama dengan", b"= nilai tanpa kunci", b"[", b"]", b"[]", b"  =  "]) + nl
        else:
            out += r.choice([b"key = a=b=c", b"[A][B]", b"x\t=\ty"]) + nl
    if out and r.random() < 0.3:
        out = out.rstrip(b"\r\n")  # tanpa baris baru di akhir
    return bytes(out)


def make_ops(r):
    ops = []
    for _ in range(r.randint(1, 25)):
        s, k = r.choice(SECTIONS), r.choice(KEYS)
        c = r.random()
        if c < 0.2:
            ops.append(f"get\t{s}\t{k}\t{r.choice(['fb', '', 'x y'])}")
        elif c < 0.3:
            ops.append(f"geti\t{s}\t{k}\t{r.choice(['0', '-1', '42'])}")
        elif c < 0.4:
            ops.append(f"getb\t{s}\t{k}\t{r.choice(['0', '1'])}")
        elif c < 0.7:
            ops.append(f"set\t{s}\t{k}\t{r.choice(VALUES)}")
        elif c < 0.8:
            ops.append(f"rm\t{s}\t{k}")
        elif c < 0.9:
            ops.append("save")
        elif c < 0.95:
            ops.append("reload")
        else:
            ops.append("version")
    if r.random() < 0.7:
        ops.append("save")
    ops.append("version")
    return ("\n".join(ops) + "\n").encode()


def run(cmd, ini_bytes, ops_bytes, work):
    shutil.rmtree(work, ignore_errors=True)
    os.makedirs(work)
    ini = os.path.join(work, "mh4u-app.ini")
    opsf = os.path.join(work, "ops.txt")
    if ini_bytes is not None:
        open(ini, "wb").write(ini_bytes)
    open(opsf, "wb").write(ops_bytes)
    p = subprocess.run([cmd, ini, opsf], capture_output=True)
    final = open(ini, "rb").read() if os.path.exists(ini) else None
    return p.returncode, p.stdout, final, os.path.exists(ini + ".tmp")


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    subprocess.check_call(["g++", "-std=c++20", "-O1", "-o", ORACLE, os.path.join(HERE, "oracle.cpp")])
    subprocess.check_call(["cargo", "build", "--release", "--offline", "-q", "--bin", "ini_cli"], cwd=ROOT)
    tmp = tempfile.mkdtemp(prefix="mh4u-diff-")
    bad = 0
    for i in range(n):
        r = random.Random(seed * 1000003 + i)
        ini = None if r.random() < 0.05 else make_ini(r)
        ops = make_ops(r)
        a = run(ORACLE, ini, ops, os.path.join(tmp, "a"))
        b = run(CLI, ini, ops, os.path.join(tmp, "b"))
        if a != b:
            bad += 1
            print(f"BEDA pada putaran {i} (seed {seed}):")
            print("  ini awal :", ini)
            print("  operasi  :", ops.decode().replace("\n", " | "))
            print("  C++      :", a)
            print("  Rust     :", b)
            if bad >= 3:
                break
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"{n if not bad else i + 1} putaran, {bad} beda")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
