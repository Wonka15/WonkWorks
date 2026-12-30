#!/usr/bin/env python3
"""🟢 HOW IT WORKS: compares the QR code that the app draws with the one from tools/qr.py, square by square. If OpenCV is installed, it also
   reads every code like a phone camera would, and checks that the right address comes out."""
import json
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import qr  # noqa: E402

TEST = r'''
#include "qr.h"
#include <stdio.h>
int main(int argc, char **argv) {
    static unsigned char dots[QR_PICTURE * QR_PICTURE * 4];
    int w = argc > 1 ? qr_picture(argv[1], dots) : 0;
    for (int i = 0; i < w * w; i++) { putchar(dots[i * 4] ? '.' : '#'); if (i % w == w - 1) putchar('\n'); }
    return w == 0;
}
'''
games = [p for p in json.loads((ROOT / "public/store.json").read_text())["posts"] if "qr" in p]
assert {"same-speed", "big-bang-chess"} <= {p["slug"] for p in games}
with tempfile.TemporaryDirectory() as folder:
    source, program = pathlib.Path(folder, "t.c"), pathlib.Path(folder, "t")
    source.write_text(TEST)
    subprocess.run(["cc", "-std=gnu99", "-Wall", "-Werror", "-I", ROOT / "src", source, ROOT / "src/qr.c", "-o", program], check=True)
    for p in games:
        shown = subprocess.run([program, p["qr"]], check=True, capture_output=True, text=True).stdout.splitlines()
        wide = len(shown)
        right = ["." * wide] * 4 + ["...." + "".join("#" if v else "." for v in row) + "...." for row in qr.matrix(p["qr_url"])] + ["." * wide] * 4
        assert shown == right, p["slug"]
        try:
            import cv2
            import numpy as np
        except ImportError:
            continue
        picture = np.kron(np.array([[255 * (c == ".") for c in row] for row in shown], np.uint8), np.ones((10, 10), np.uint8))
        assert cv2.QRCodeDetector().detectAndDecode(picture)[0] == p["qr_url"], p["slug"]
        print("a camera reads:", p["qr_url"])
    for wrong in ("", "hello", "29:", "29:zz", "99999:00", "-5:0"):
        assert subprocess.run([program, wrong], capture_output=True).returncode == 1, wrong
print("ok:", len(games), "QR codes")
