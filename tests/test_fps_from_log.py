#!/usr/bin/env python3
"""Uji kecil untuk tools/fps_from_log.py. Jalankan: python3 tests/test_fps_from_log.py"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "..", "tools", "fps_from_log.py")


def perf(frames, fps):
    return f"[perf] the last 60 s: {frames} game frames shown ({fps} FPS; limit 60 FPS: the game on every VBlank); the process 0.9 cores\n"


def run(text, *args):
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        f.write(text)
    try:
        return subprocess.run([sys.executable, TOOL, f.name, *args], capture_output=True, text=True).stdout
    finally:
        os.unlink(f.name)


log = "".join([
    "[mem] 4647 map entries\n",
    perf(1375, "22.9"), perf(3000, "50.0"), perf(3400, "56.7"), perf(3550, "59.1"),   # pemanasan 4
    perf(3500, "58.3"), perf(3510, "58.5"),
    "[app] 0:07:10: the game waits while the menu is open\n", perf(378, "6.3"),         # menu terbuka
    perf(3540, "59.0"), perf(3480, "58.0"),
])
out = run(log, "--baseline", "58.4")
assert "9 sampel" in out, out
assert "dihitung (4 sampel)" in out, out                    # 58.3 58.5 59.0 58.0
assert "rata 58.5" in out, out
assert "menu terbuka" in out and "pemanasan" in out, out
assert "SETARA" in out, out
assert "LEBIH BURUK" in run(perf(1, "1.0") * 6, "--skip", "0", "--baseline", "58.4"), "harus buruk"
assert "tidak ada sampel yang dihitung" in run(perf(3500, "58.3") * 3), "sesi pendek"
print("ok: 5 pemeriksaan lulus")
