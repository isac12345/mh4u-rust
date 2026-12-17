#!/usr/bin/env python3
"""Menghitung fps dari log.txt aplikasi (satu sampel per menit), tanpa perlu mencatat manual.

    python3 tools/fps_from_log.py log.txt [log_prev.txt ...] [--skip 4] [--min-fps 15] [--baseline 58.4] [--csv hasil.csv]

Yang dibaca:
  [perf] the last 60 s: N game frames shown (X FPS; ...     satu sampel per menit
  [app] H:MM:SS: the game waits while the menu is open      menit itu menu terbuka (game berhenti): tidak dihitung
  [app] H:MM:SS: the game goes on                           game jalan lagi

Aturan hitung (sama dengan garis dasar Tahap 1): buang SKIP sampel pertama (pemanasan, bawaan 4), buang sampel yang
menunya terbuka, dan sampel di bawah --min-fps (bawaan 0 = tidak membuang). Tidak ada data suhu di log.
"""
import argparse
import math
import re
import sys

SAMPLE = re.compile(r"\[perf\] the last 60 s: (\d+) game frames shown \(([\d.]+) FPS")
PAUSE = re.compile(r"\[app\] [\d:]+: the game waits while the menu is open")


def parse(path):
    """Mengembalikan daftar sampel [(fps, frames, menu_terbuka)] untuk satu berkas."""
    samples, paused = [], False
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if PAUSE.search(line):
                paused = True
                continue
            m = SAMPLE.search(line)
            if m:
                samples.append((float(m.group(2)), int(m.group(1)), paused))
                paused = False
    return samples


def stats(values):
    n = len(values)
    if n == 0:
        return None
    mean = sum(values) / n
    sd = math.sqrt(sum((v - mean) ** 2 for v in values) / n) if n > 1 else 0.0
    return {"n": n, "mean": mean, "min": min(values), "max": max(values), "sd": sd}


def summarize(samples, skip, min_fps):
    kept = [s for i, s in enumerate(samples) if i >= skip and not s[2] and s[0] >= min_fps]
    return stats([s[0] for s in kept]), stats([s[0] for s in samples])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("logs", nargs="+")
    ap.add_argument("--skip", type=int, default=4, help="sampel pemanasan yang dibuang (bawaan 4)")
    ap.add_argument("--min-fps", type=float, default=0.0, help="buang sampel di bawah angka ini (bawaan 0)")
    ap.add_argument("--baseline", type=float, help="fps garis dasar untuk dibandingkan")
    ap.add_argument("--tolerance", type=float, default=2.0, help="batas selisih dari garis dasar (bawaan 2 fps)")
    ap.add_argument("--csv", help="tulis semua sampel ke berkas CSV")
    a = ap.parse_args()

    rows = []
    for path in a.logs:
        samples = parse(path)
        kept, whole = summarize(samples, a.skip, a.min_fps)
        print(f"== {path}: {len(samples)} sampel")
        for i, (fps, frames, menu) in enumerate(samples, 1):
            tag = "pemanasan" if i <= a.skip else ("menu terbuka" if menu else ("di bawah batas" if fps < a.min_fps else ""))
            print(f"  {i:2d}. {fps:5.1f} fps ({frames} frame) {tag}")
            rows.append((path, i, fps, frames, int(menu), tag))
        if whole:
            print(f"  semua sampel     : rata {whole['mean']:.1f}, terendah {whole['min']:.1f}, tertinggi {whole['max']:.1f}")
        if kept:
            print(f"  dihitung ({kept['n']} sampel): rata {kept['mean']:.1f}, terendah {kept['min']:.1f}, "
                  f"tertinggi {kept['max']:.1f}, simpangan {kept['sd']:.1f}")
            if a.baseline is not None:
                d = kept["mean"] - a.baseline
                verdict = "SETARA" if abs(d) <= a.tolerance else ("LEBIH BAIK" if d > 0 else "LEBIH BURUK")
                print(f"  vs garis dasar {a.baseline:.1f}: selisih {d:+.1f} fps -> {verdict} (batas ±{a.tolerance:.1f})")
        else:
            print("  tidak ada sampel yang dihitung (sesi terlalu pendek atau semuanya terbuang)")
    if a.csv:
        with open(a.csv, "w", encoding="utf-8") as f:
            f.write("berkas,no,fps,frame,menu_terbuka,catatan\n")
            for r in rows:
                f.write(",".join(str(x) for x in r) + "\n")


if __name__ == "__main__":
    sys.exit(main())
