#!/usr/bin/env python3
"""Uji banding Tahap 3: app_settings.cpp ASLI lawan yang sudah ditambal ke Rust.

    python3 fuzz_ffi.py <folder-upstream> [putaran] [seed]

Mengompilasi dua program dari berkas upstream/app_native/app_settings.cpp (dengan header pengganti di stubs/):
pembanding (kode asli) dan versi ditambal oleh ci/patch_ini_rust.py (inti di Rust, ditautkan dari libmh4u_bridge.a).
Keduanya diberi berkas INI dan urutan operasi acak yang sama; keluaran layar dan isi berkas akhir dibandingkan.
"""
import importlib.util
import os
import random
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CRATE = os.path.abspath(os.path.join(HERE, "..", ".."))
RUST = os.path.abspath(os.path.join(CRATE, ".."))
ROOT = os.path.abspath(os.path.join(RUST, ".."))

spec = importlib.util.spec_from_file_location("fuzz_ini", os.path.join(RUST, "mh4u-ini", "tests", "diff", "fuzz.py"))
fz = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fz)


def sh(cmd, **kw):
    subprocess.check_call(cmd, **kw)


def main():
    up = os.path.abspath(sys.argv[1])
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    tmp = tempfile.mkdtemp(prefix="mh4u-ffi-")
    # salinan kerja upstream: hanya yang dibutuhkan
    work = os.path.join(tmp, "upstream")
    os.makedirs(os.path.join(work, "app_native"))
    for name in ("app_settings.cpp", "app_settings.h", "CMakeLists.txt"):
        shutil.copy(os.path.join(up, "app_native", name), os.path.join(work, "app_native", name))
    orig_dir = os.path.join(tmp, "orig")
    shutil.copytree(os.path.join(work, "app_native"), orig_dir)
    # Bila app_settings.cpp di upstream sudah ditambal (memuat MH4U_RUST), kode asli ada di cabang #else:
    # pembanding cukup dikompilasi tanpa -DMH4U_RUST. Bila belum, tambal salinan kerja saja.
    already = "MH4U_RUST" in open(os.path.join(work, "app_native", "app_settings.cpp"), encoding="utf-8").read()
    # patch jembatan Tahap 1.5 (kalau belum) lalu patch INI pada salinan kerja
    cm = open(os.path.join(work, "app_native", "CMakeLists.txt"), encoding="utf-8").read()
    if "MH4U_RUST_LIB" not in cm and not already:
        sh([sys.executable, os.path.join(ROOT, "ci", "patch_rust_bridge.py"), work])
    if not already:
        sh([sys.executable, os.path.join(ROOT, "ci", "patch_ini_rust.py"), work])
    # Rust untuk host
    sh(["cargo", "build", "--release", "--offline", "-q", "-p", "mh4u-bridge"], cwd=RUST)
    lib = os.path.join(RUST, "target", "release", "libmh4u_bridge.a")
    stubs = os.path.join(HERE, "stubs")
    cxx = ["g++", "-std=c++20", "-O1", "-I", stubs]
    oracle = os.path.join(tmp, "oracle")
    patched = os.path.join(tmp, "patched")
    src_orig = work if already else orig_dir  # (sudah ditambal: cabang #else = kode asli)
    sh(cxx + ["-I", os.path.join(src_orig, "app_native") if already else orig_dir, os.path.join(HERE, "driver.cpp"),
              os.path.join(src_orig, "app_native", "app_settings.cpp") if already else os.path.join(orig_dir, "app_settings.cpp"), "-o", oracle])
    sh(cxx + ["-DMH4U_RUST=1", "-I", os.path.join(work, "app_native"), os.path.join(HERE, "driver.cpp"),
              os.path.join(work, "app_native", "app_settings.cpp"), lib, "-lpthread", "-ldl", "-o", patched])
    bad = 0
    for i in range(n):
        r = random.Random(seed * 1000003 + i)
        ini = None if r.random() < 0.05 else fz.make_ini(r)
        ops = fz.make_ops(r)
        a = fz.run(oracle, ini, ops, os.path.join(tmp, "a"))
        b = fz.run(patched, ini, ops, os.path.join(tmp, "b"))
        if a != b:
            bad += 1
            print(f"BEDA pada putaran {i} (seed {seed}):")
            print("  ini awal :", ini)
            print("  operasi  :", ops.decode().replace("\n", " | "))
            print("  asli     :", a)
            print("  Rust     :", b)
            if bad >= 3:
                break
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"{n if not bad else i + 1} putaran, {bad} beda")
    sys.exit(1 if bad else 0)


main()
