#!/usr/bin/env python3
"""🟢 HOW IT WORKS: draws the store's own pictures and music: the logo, bubble art, start-up letters and five loops.
Run it only when you want to change them:  python3 tools/make_art.py   (needs Pillow and numpy)
🟣 BEGINNER TIP: GOLD and BROWN are the store's colors. LOGO is the little W-in-a-gear: each # is one dot."""
import math
import pathlib
import struct

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
GOLD, CREAM, BROWN, DARK = (244, 196, 48), (255, 240, 208), (74, 42, 22), (18, 10, 6)
LOGO = """
......#####......
......#####......
..##..#####..##..
.###############.
.###############.
..#############..
...#.#####.###...
####.##.##.######
####.##.##.######
####.##.##.######
####.#.#.#.######
...#..###..###...
..###.###.#####..
.###############.
.###############.
..##..#####..##..
......#####......
""".split()


def wrt(image, name):
    """Saves in the store's own picture format: WRT1, width, height, then the dots."""
    image = image.convert("RGBA")
    (ROOT / "data/tex" / name).write_bytes(b"WRT1" + struct.pack("<HH", *image.size) + image.tobytes())


def logo(dot, color):
    image = Image.new("RGBA", (17 * dot, 17 * dot))
    draw = ImageDraw.Draw(image)
    for y, row in enumerate(LOGO):
        for x, mark in enumerate(row):
            if mark == "#":
                draw.rectangle([x * dot, y * dot, x * dot + dot - 1, y * dot + dot - 1], fill=color)
    return image


def words(text, scale, color):
    """Writes in the store's pixel font, with hard edges."""
    font = ImageFont.truetype(str(ROOT / "assets/fonts/PressStart2P-Regular.ttf"), 8)
    mask = Image.new("1", (8 * len(text), 8))
    draw = ImageDraw.Draw(mask)
    draw.fontmode = "1"
    draw.text((0, 0), text, font=font, fill=1)
    image = Image.new("RGBA", mask.size)
    image.paste(color + (255,), (0, 0), mask)
    return image.resize((mask.width * scale, mask.height * scale), Image.NEAREST)


def background(w, h):
    image = Image.new("RGB", (w, h))
    draw = ImageDraw.Draw(image)
    for y in range(h):
        t = y / h
        draw.line([(0, y), (w, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip((46, 26, 14), DARK)))
    step = max(8, w // 30)  # A quiet chocolate-bar grid.
    for y in range(0, h, step):
        for x in range(0, w, step):
            draw.rectangle([x + 1, y + 1, x + step - 2, y + step - 2], outline=(56, 33, 18))
    return image


def save(image, *names):
    """Home screen pictures must be 8-bit palette PNGs, or the Vita refuses to install the VPK."""
    for name in names:
        path = ROOT / name
        path.parent.mkdir(parents=True, exist_ok=True)
        image.convert("RGB").quantize(256, dither=Image.Dither.NONE).save(path)


def bubble(w, h, dot, text="", scale=1):
    image = background(w, h).convert("RGBA")
    mark, extra = logo(dot, GOLD), (8 * scale + dot * 3 if text else 0)
    x, y = (w - mark.width) // 2, (h - mark.height - extra) // 2
    image.alpha_composite(logo(dot, DARK), (x + dot, y + dot))
    image.alpha_composite(mark, (x, y))
    if text:
        line = words(text, scale, CREAM)
        image.alpha_composite(line, ((w - line.width) // 2, y + mark.height + dot * 3))
    return image


def pictures():
    wrt(logo(4, GOLD), "paw4.wrt")
    # The three start-up layers fall into place on top of each other: shadow, middle, front.
    for number, color, shift in ((3, BROWN, 6), (2, (150, 96, 30), 3), (1, GOLD, 0)):
        layer, line = Image.new("RGBA", (393, 54)), words("WONKASINC", 5, color)
        layer.alpha_composite(line, ((393 - line.width) // 2 + shift - 3, 4 + shift))
        wrt(layer, f"startup_layer{number}.wrt")
    save(bubble(128, 128, 6), "assets/livearea/icon0.png", "sce_sys/icon0.png")
    save(bubble(840, 500, 12, "WONKASINC", 6), "assets/livearea/bg0.png", "sce_sys/livearea/contents/bg0.png")
    save(bubble(280, 158, 6, "OPEN", 2), "assets/livearea/startup.png", "sce_sys/livearea/contents/startup.png")
    save(bubble(128, 128, 5, "UPDATE", 1), "assets/livearea_autoupdater/icon0.png")
    save(bubble(840, 500, 12, "UPDATER", 6), "assets/livearea_autoupdater/bg0.png")
    save(bubble(280, 158, 6, "UPDATE", 2), "assets/livearea_autoupdater/startup.png")
    save(bubble(1024, 576, 18, "WELCOME", 7), "store/images/welcome.png")


RATE = 24000


def loop(name, beats_per_minute, chords, wave, gap):
    """One calm 8-bar loop: a soft bass, a slow pad and little plucked notes. It ends where it began."""
    beat = int(RATE * 60 / beats_per_minute)
    length = beat * 4 * len(chords)
    out = np.zeros(length)

    def note(start, seconds, midi, volume, sharp):
        n = int(seconds * RATE)
        t = np.arange(n) / RATE
        f = 440 * 2 ** ((midi - 69) / 12)
        tone = np.sin(math.tau * f * t) + sharp * np.sin(math.tau * f * 2 * t) / 2 + sharp * np.sin(math.tau * f * 3 * t) / 3
        shape = np.minimum(1, t / .012) * np.exp(-t * 3.2 / seconds)
        np.add.at(out, (start + np.arange(n)) % length, tone * shape * volume)  # Wraps around, so the loop has no seam.

    for bar, chord in enumerate(chords):
        at = bar * beat * 4
        note(at, 2.4, chord[0] - 12, .34, .3)
        note(at + beat * 2, 1.6, chord[0] - 12, .22, .3)
        for tone in chord:
            note(at, 3.2, tone, .08, .1)
        for step in range(8):
            if (step + bar) % gap:
                note(at + step * beat // 2, .8, chord[wave[(step + bar) % len(wave)] % len(chord)] + 12, .12, .5)
    out *= .55 / np.abs(out).max()
    (ROOT / "data/music" / f"{name}.pcm").write_bytes((out * 32767).astype("<i2").tobytes())


def music():
    major, minor = (0, 4, 7, 11), (0, 3, 7, 10)

    def chords(*pairs):
        return [[root + step for step in kind] for root, kind in pairs]

    loop("morning", 84, chords((60, major), (57, minor), (65, major), (67, major)) * 2, (0, 1, 2, 3, 2, 1), 4)
    loop("afternoon", 92, chords((62, major), (67, major), (59, minor), (69, major)) * 2, (0, 2, 1, 3), 5)
    loop("night", 66, chords((57, minor), (53, major), (60, major), (55, major)) * 2, (0, 1, 2, 1), 3)
    loop("dawn", 60, chords((53, major), (60, major), (62, minor), (58, major)) * 2, (0, 2, 3), 2)
    loop("darkness", 72, chords((52, minor), (60, major), (55, major), (59, minor)) * 2, (0, 2, 1, 2), 3)


if __name__ == "__main__":
    pictures()
    music()
