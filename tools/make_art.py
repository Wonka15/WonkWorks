#!/usr/bin/env python3
"""🟢 HOW IT WORKS: draws the store's own pictures and music: the navy wallpaper, glass pieces, text, icons, logo,
home screen art. The songs are in tools/make_music.py. Run it only to change them:  python3 tools/make_art.py  (needs Pillow and numpy)
🟣 BEGINNER TIP: change LIGHTS to move or recolor the light behind the glass. ICE is the color of the logo.
🔴 DEBUG: the corner sizes here must match the numbers in src/glass.c."""
import math
import pathlib
import struct

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
ICE, WHITE, NAVY, DEEP = (190, 216, 255), (255, 255, 255), (10, 24, 62), (4, 10, 30)
BIG = 8  # Shapes are drawn 8 times larger and shrunk, so their edges are smooth.
#          x    y   size  color              strength
LIGHTS = ((.88, .04, .52, (52, 112, 235), .74), (.06, .46, .44, (28, 96, 190), .52), (.62, .98, .50, (78, 72, 214), .50),
          (.36, .02, .28, (70, 160, 235), .22))


def wrt(image, name):
    """Saves in the store's own picture format: WRT1, width, height, then the dots."""
    image = image.convert("RGBA")
    (ROOT / "data/tex" / name).write_bytes(b"WRT1" + struct.pack("<HH", *image.size) + image.tobytes())


def font(size, weight="SemiBold"):
    return ImageFont.truetype(str(ROOT / f"assets/fonts/Inter-{weight}.otf"), size)


def wallpaper(w, h):
    """Dark navy with a few big, soft lights. A pinch of noise hides the steps between similar blues."""
    y, x = np.mgrid[0:h, 0:w]
    x, y = x / w, y / h
    image = np.array(NAVY) * (1 - y[..., None]) + np.array(DEEP) * y[..., None]
    for lx, ly, size, color, strength in LIGHTS:
        away = ((x - lx) ** 2 + ((y - ly) * .7) ** 2) / size ** 2
        k = (strength * np.exp(-3.2 * away))[..., None]
        image = image * (1 - k) + np.array(color) * k
    band = np.exp(-((x * .5 + y - .74 + .07 * np.sin(x * 5)) / .05) ** 2)[..., None]  # One faint ribbon of light.
    image += np.array((40, 70, 130)) * band * .34
    image += np.random.default_rng(15).uniform(-1.2, 1.2, (h, w, 1))
    return Image.fromarray(np.clip(image + .5, 0, 255).astype(np.uint8))


def tint(mask, color=WHITE):
    image = Image.new("RGBA", mask.size, color + (0,))
    image.putalpha(mask)
    return image


def rounded(size, box, radius):
    mask = Image.new("L", (size * BIG, size * BIG))
    ImageDraw.Draw(mask).rounded_rectangle([v * BIG for v in box[:2]] + [v * BIG - 1 for v in box[2:]], radius * BIG, fill=255)
    return mask.resize((size, size), Image.LANCZOS)


def scaled(mask, factor):
    """factor is one number, or an array with one number for each dot."""
    return Image.fromarray(np.clip(np.asarray(mask, float) * factor, 0, 255).astype(np.uint8))


def glass():
    """Small squares that src/glass.c cuts in nine and stretches: corners stay round, sides and middle grow."""
    size, r = 56, 24
    solid, inside = rounded(size, (0, 0, size, size), r), rounded(size, (1.5, 1.5, size - 1.5, size - 1.5), r - 1.5)
    ring = ImageChops.subtract(solid, inside)
    y, x = np.mgrid[0:size, 0:size] / (size - 1)
    wrt(tint(solid), "glass_solid.wrt")
    # Glass is a little brighter near its top and bottom edge, like a thick polished pane.
    edge = np.clip(1 - y * size / r, 0, 1) ** 2 * .75 + np.clip(1 - (1 - y) * size / r, 0, 1) ** 2 * .28
    wrt(tint(scaled(solid, (.56 + edge * .44))), "glass_pane.wrt")
    # The polished rim catches light at the top left and the bottom right.
    light = np.clip(1 - (x + y) / .95, 0, 1) + np.clip((x + y - 1.12) / .88, 0, 1) * .75
    rim = np.asarray(ring, float) * (.16 + .84 * light)
    inner = ImageChops.subtract(solid, solid.filter(ImageFilter.GaussianBlur(3)))
    wrt(tint(Image.fromarray(np.clip(rim + np.asarray(inner, float) * .55 * light, 0, 255).astype(np.uint8))), "glass_rim.wrt")
    wrt(tint(ring), "glass_ring.wrt")
    for name, out, blur, hollow in (("glow16", 16, 6, 1), ("glow28", 28, 10, 1), ("shadow", 28, 11, 0)):
        full = size + out * 2
        shape = rounded(full, (out, out, full - out, full - out), r)
        soft = shape.filter(ImageFilter.GaussianBlur(blur))
        wrt(tint(scaled(ImageChops.subtract(soft, shape) if hollow else soft, 1.5 if hollow else 1)), f"glass_{name}.wrt")


def letters(name, size, cell, baseline, weight, left):
    """All 224 letters in a 16 x 14 table, and a file with how wide each one is."""
    face, (w, h) = font(size, weight), cell
    table, widths = Image.new("L", (w * 16, h * 14)), bytearray()
    for i in range(224):
        letter = bytes([i + 32]).decode("latin-1")
        if not letter.isprintable() and letter != "\xa0":
            letter = " "
        one = Image.new("L", cell)
        ImageDraw.Draw(one).text((left, baseline), letter, font=face, fill=255, anchor="ls")
        table.paste(one, (i % 16 * w, i // 16 * h))
        widths.append(round(face.getlength(letter)))
    wrt(tint(table), name + ".wrt")
    (ROOT / "data/tex" / (name + ".wid")).write_bytes(widths)


def icons():
    """The icons in ICONS order, 32 x 32 each, side by side. src/glass.h has the same list."""
    n, u = 32, BIG
    out = []

    def new():
        image = Image.new("L", (n * u, n * u))
        draw = ImageDraw.Draw(image)
        out.append(image)

        def line(points, width=3.2):
            points = [(x * u, y * u) for x, y in points]
            draw.line(points, fill=255, width=int(width * u), joint="curve")
            for x, y in points:
                k = width * u / 2
                draw.ellipse([x - k, y - k, x + k, y + k], fill=255)
        return draw, line

    def arc(line, x, y, r, a, b, width=3.2):
        line([(x + r * math.cos(math.radians(t)), y + r * math.sin(math.radians(t))) for t in range(a, b + 1, 6)], width)

    for turn in range(8):  # Sync, in eight positions, for the spinning.
        draw, line = new()
        a = turn * 45 // 2
        for side in (0, 180):
            arc(line, 16, 16, 10.5, a + side + 20, a + side + 152)
            end = math.radians(a + side + 158)
            tip = (16 + 10.5 * math.cos(end), 16 + 10.5 * math.sin(end))
            for bend in (-2.35, 2.35):
                line([tip, (tip[0] + 5.6 * math.cos(end + math.pi / 2 + bend), tip[1] + 5.6 * math.sin(end + math.pi / 2 + bend))])
    draw, line = new()  # Download.
    line([(16, 4), (16, 20)]), line([(9, 13.5), (16, 20.5), (23, 13.5)]), line([(5, 22), (5, 27.5), (27, 27.5), (27, 22)])
    for on in (1, 0):  # Sound on and off.
        draw, line = new()
        draw.polygon([(x * u, y * u) for x, y in ((3, 12), (8, 12), (16, 5), (16, 27), (8, 20), (3, 20))], fill=255)
        if on:
            arc(line, 15, 16, 6.5, -42, 42, 2.8), arc(line, 15, 16, 12, -46, 46, 2.8)
        else:
            line([(21, 12), (28, 20)], 2.8), line([(28, 12), (21, 20)], 2.8)
    out.append(gear(n * u, 8, .30))  # Settings.
    draw, line = new()  # Search.
    arc(line, 13.5, 13.5, 8.5, 0, 360), line([(20, 20), (27, 27)], 3.8)
    draw, line = new()  # Music note.
    line([(11, 24), (11, 7), (26, 4.5), (26, 21)], 2.8), line([(11, 11), (26, 8.5)], 2.8)
    for x, y in ((7.5, 24.5), (22.5, 21.5)):
        draw.ellipse([(x - 4.6) * u, (y - 3.8) * u, (x + 4.6) * u, (y + 3.8) * u], fill=255)
    draw, line = new()  # Sparkle.
    for x, y, r in ((13, 17, 12), (25, 7, 6)):
        points = []
        for i in range(48):
            a = math.tau * i / 48
            k = r * (.24 + .76 * abs(math.cos(2 * a)) ** 5)
            points.append(((x + k * math.cos(a)) * u, (y + k * math.sin(a)) * u))
        draw.polygon(points, fill=255)
    draw, line = new()  # Cross button.
    line([(7, 7), (25, 25)], 4.6), line([(25, 7), (7, 25)], 4.6)
    draw, line = new()  # Circle button.
    arc(line, 16, 16, 11, 0, 360, 4.6)
    draw, line = new()  # Triangle button.
    line([(16, 5), (27, 25), (5, 25), (16, 5), (27, 25)], 4.2)
    draw, line = new()  # Square button.
    line([(6, 6), (26, 6), (26, 26), (6, 26), (6, 6), (26, 6)], 4.2)
    draw, line = new()  # Direction pad.
    line([(16, 5), (16, 27)], 8), line([(5, 16), (27, 16)], 8)
    draw, line = new()  # Play.
    line([(11, 7), (25, 16), (11, 25), (11, 7), (25, 16)], 4)
    draw.polygon([(11 * u, 7 * u), (25 * u, 16 * u), (11 * u, 25 * u)], fill=255)
    for a, b in ((20, 12), (12, 20)):  # Left and right.
        draw, line = new()
        line([(a, 6), (b, 16), (a, 26)], 4)
    draw, line = new()  # Warning.
    line([(16, 5), (28, 26), (4, 26), (16, 5), (28, 26)], 5)
    draw.polygon([(16 * u, 5 * u), (28 * u, 26 * u), (4 * u, 26 * u)], fill=255)
    draw.rounded_rectangle([14.4 * u, 11 * u, 17.6 * u, 19.5 * u], 1.6 * u, fill=0)
    draw.ellipse([14.2 * u, 21.4 * u, 17.8 * u, 25 * u], fill=0)
    draw, line = new()  # Trophy.
    draw.rounded_rectangle([9 * u, 4 * u, 23 * u, 18 * u], 6 * u, fill=255), draw.rectangle([9 * u, 4 * u, 23 * u, 10 * u], fill=255)
    arc(line, 9, 9.5, 4.2, 60, 300, 2.4), arc(line, 23, 9.5, 4.2, -120, 120, 2.4)
    line([(16, 17), (16, 25)], 3.4), line([(10.5, 27), (21.5, 27)], 3.4)
    sheet = Image.new("L", (n * len(out), n))
    for i, image in enumerate(out):
        sheet.paste(image.resize((n, n), Image.LANCZOS), (i * n, 0))
    wrt(tint(sheet), "icons.wrt")


def gear(size, teeth, hole):
    """A smooth gear. hole is the size of the hole in the middle, from 0 to 1."""
    mask, points, c = Image.new("L", (size, size)), [], size / 2
    for i in range(720):
        a = math.tau * i / 720
        wave = max(-1, min(1, math.cos(a * teeth) * 2.6))
        r = c * (.845 + .115 * wave)
        points.append((c + r * math.sin(a), c - r * math.cos(a)))
    draw = ImageDraw.Draw(mask)
    draw.polygon(points, fill=255)
    if hole:
        draw.ellipse([c - c * hole * 1.15, c - c * hole * 1.15, c + c * hole * 1.15, c + c * hole * 1.15], fill=0)
    return mask


def logo(size):
    """The W in a gear, in polished ice white."""
    big = size * 4
    mask = gear(big, 8, 0)
    cut = Image.new("L", (big, big))
    ImageDraw.Draw(cut).text((big / 2, big * .505), "W", font=font(int(big * .5)), fill=255, anchor="mm", stroke_width=big // 90)
    mask = ImageChops.subtract(mask, cut).resize((size, size), Image.LANCZOS)
    shade = np.linspace(0, 1, size)[:, None, None]
    color = np.broadcast_to(np.array(WHITE) * (1 - shade) + np.array(ICE) * shade, (size, size, 3)).astype(np.uint8)
    image = Image.fromarray(color).convert("RGBA")
    image.putalpha(mask)
    return image


def words(text, size, color=WHITE):
    face = font(size)
    image = Image.new("RGBA", (int(face.getlength(text)) + 4, int(size * 1.3)), color + (0,))
    ImageDraw.Draw(image).text((2, size), text, font=face, fill=color + (255,), anchor="ls")
    return image


def save(image, *names):
    """Home screen pictures must be 8-bit palette PNGs, or the Vita refuses to install the VPK."""
    for name in names:
        path = ROOT / name
        path.parent.mkdir(parents=True, exist_ok=True)
        image.convert("RGB").quantize(256, dither=Image.Dither.FLOYDSTEINBERG).save(path)


def bubble(w, h, mark, text="", size=1):
    """The logo on a pane of glass, on the wallpaper."""
    image = wallpaper(w, h).convert("RGBA")
    pad, gap = mark * .28, size * .55 if text else 0
    line = words(text, size) if text else None
    if h == w and text:  # A small square icon has no room for the pane.
        pad, gap = 0, size * .8
    top = (h - mark - (gap + size * .8 if text else 0)) / 2
    box = [w / 2 - mark / 2 - pad, top - pad, w / 2 + mark / 2 + pad, top + mark + pad]
    if pad and box[1] > 2:
        pane, radius = Image.new("L", (w * 4, h * 4)), int(mark * .36) * 4
        ImageDraw.Draw(pane).rounded_rectangle([v * 4 for v in box], radius, fill=255)
        rim = Image.new("L", (w * 4, h * 4))
        ImageDraw.Draw(rim).rounded_rectangle([v * 4 for v in box], radius, outline=255, width=max(4, int(mark * .05)))
        pane, rim = pane.resize((w, h), Image.LANCZOS), rim.resize((w, h), Image.LANCZOS)
        y, x = np.mgrid[0:h, 0:w]
        across = ((x - box[0]) + (y - box[1])) / (box[2] - box[0] + box[3] - box[1])
        image.alpha_composite(tint(scaled(pane, .17)))
        image.alpha_composite(tint(scaled(rim, np.clip(.2 + np.abs(across - .5) * 1.7, 0, 1))))
    image.alpha_composite(logo(int(mark)), (int((w - mark) / 2), int(top)))
    if text:
        image.alpha_composite(line, ((w - line.width) // 2, int(top + mark + pad + gap * .6)))
    return image


def pictures():
    opening()
    wrt(wallpaper(480, 320), "wallpaper.wrt")
    glass()
    icons()
    for scale, size in ((1, 11), (2, 18), (4, 36)):
        letters(f"font_t{scale}", size, (size * 5 // 4, 13 * scale), int(10.5 * scale), "SemiBold", 1)
    letters("font_body", 17, (24, 24), 18, "Medium", 1)
    wrt(logo(68), "paw4.wrt")
    # The three start-up layers fall into place on top of each other: far glow, middle, front.
    for number, color, shift in ((3, (22, 52, 120), 5), (2, (84, 138, 224), 2), (1, WHITE, 0)):
        layer, line = Image.new("RGBA", (393, 54)), words("WonkWorks", 40, color)
        layer.alpha_composite(line, ((393 - line.width) // 2, shift))
        wrt(layer, f"startup_layer{number}.wrt")
    save(bubble(128, 128, 88), "assets/livearea/icon0.png", "sce_sys/icon0.png")
    save(bubble(840, 500, 170, "WonkWorks", 64), "assets/livearea/bg0.png", "sce_sys/livearea/contents/bg0.png")
    save(bubble(280, 158, 64, "Open", 24), "assets/livearea/startup.png", "sce_sys/livearea/contents/startup.png")
    save(bubble(128, 128, 64, "Update", 15), "assets/livearea_autoupdater/icon0.png")
    save(bubble(840, 500, 170, "Updater", 64), "assets/livearea_autoupdater/bg0.png")
    save(bubble(280, 158, 64, "Update", 24), "assets/livearea_autoupdater/startup.png")
    save(bubble(1024, 576, 200, "Welcome", 72), "store/images/welcome.png")
    save(bubble(840, 360, 130, "WonkWorks", 52), "docs/banner.png")


def opening():
    """The candy factory of the first screen, and a row of eight little things that fly out of its chimneys."""
    n = 3  # Drawn three times larger and shrunk, for smooth edges.
    w, h = 960, 300
    art = Image.new("RGBA", (w * n, h * n))
    d = ImageDraw.Draw(art)
    pink, mint, lemon, sky = (255, 138, 176), (126, 226, 196), (255, 214, 120), (132, 196, 255)

    def box(x, y, x2, y2, color, r=0):
        d.rounded_rectangle([v * n for v in (x, y, x2, y2)], r * n, fill=color)

    def tower(x, top, wide, color, stripe):
        """A chimney with candy stripes and a round rim."""
        box(x, top, x + wide, h, color)
        for y in range(top + 14, h, 34):
            d.polygon([(x * n, (y + 14) * n), ((x + wide) * n, y * n), ((x + wide) * n, (y + 14) * n), (x * n, (y + 28) * n)], fill=stripe)
        box(x - 6, top - 8, x + wide + 6, top + 8, stripe, 8)

    def house(x, top, wide, color, roof, lamps):
        """A building with a frosting roof that drips, and warm windows."""
        box(x, top, x + wide, h, color, 10)
        box(x - 8, top - 10, x + wide + 8, top + 12, roof, 11)
        for k, drip in enumerate(range(x + 4, x + wide - 14, 24)):
            box(drip, top, drip + 16, top + 20 + (k * 7) % 17, roof, 8)
        for row, line in enumerate(lamps):
            for col, lit in enumerate(line):
                at = x + 18 + col * 34
                box(at, top + 50 + row * 44, at + 20, top + 78 + row * 44, lemon if lit == "1" else (30, 52, 108), 9)

    dark, deep, white = (24, 44, 98), (18, 34, 80), (236, 243, 255)
    tower(58, 56, 38, (58, 78, 140), pink)
    tower(142, 104, 32, (58, 78, 140), mint)
    tower(868, 40, 40, (58, 78, 140), sky)
    tower(790, 112, 32, (58, 78, 140), pink)
    house(-14, 170, 262, dark, pink, ("1101101", "1011011"))
    house(724, 178, 262, dark, mint, ("1011011", "1101101"))
    house(236, 236, 176, deep, white, ("11011",))
    house(560, 240, 176, deep, white, ("10111",))
    # A pipe joins both halves, and gumdrop bushes stand in front.
    box(404, 262, 570, 280, (70, 96, 166), 9)
    for k, x in enumerate(range(8, 960, 47)):
        r = 15 + (k * 5) % 9
        color = (pink, mint, lemon, sky)[k % 4]
        dim = tuple(int(c * .62 + o * .38) for c, o in zip(color, (20, 38, 90)))
        d.ellipse([(x - r) * n, (h - r) * n, (x + r) * n, (h + r) * n], fill=dim)
        d.ellipse([(x - r * .5) * n, (h - r * .78) * n, (x - r * .1) * n, (h - r * .5) * n], fill=tuple(min(255, c + 60) for c in dim))
    art = art.resize((w, h), Image.LANCZOS)
    # Windows glow a little.
    glow = np.asarray(art, float)
    lit = np.all(np.abs(glow[..., :3] - lemon) < 12, -1) * 255.0
    halo = np.asarray(Image.fromarray(lit.astype(np.uint8)).filter(ImageFilter.GaussianBlur(9)), float)[..., None] / 255
    mixed = np.concatenate([glow[..., :3] * (1 - halo * .4) + np.array(lemon) * halo * .4, glow[..., 3:]], -1)
    wrt(Image.fromarray(np.clip(mixed, 0, 255).astype(np.uint8)), "opening.wrt")

    size, big = 64, 64 * 6
    sheet = Image.new("RGBA", (size * 8, size))
    for k in range(8):
        one = Image.new("RGBA", (big, big))
        d = ImageDraw.Draw(one)
        c, u = (pink, mint, lemon, sky, pink, mint, white, (178, 200, 240))[k], big / 64
        if k in (0, 3):  # A lollipop with a swirl.
            d.line([32 * u, 30 * u, 32 * u, 61 * u], fill=white, width=int(4 * u))
            d.ellipse([12 * u, 4 * u, 52 * u, 44 * u], fill=c)
            turn = [(32 * u + a * 1.02 * u * math.cos(a), 24 * u + a * 1.02 * u * math.sin(a)) for a in np.arange(0, 17, .1)]
            d.line(turn, fill=white, width=int(3.4 * u), joint="curve")
        elif k in (1, 4):  # A wrapped sweet.
            for side in (-1, 1):
                d.polygon([(32 * u + side * 12 * u, 32 * u), (32 * u + side * 29 * u, 20 * u), (32 * u + side * 25 * u, 32 * u), (32 * u + side * 29 * u, 44 * u)], fill=c)
            d.ellipse([16 * u, 17 * u, 48 * u, 47 * u], fill=c)
            for x in (24, 32, 40):
                d.line([x * u + 3 * u, 21 * u, x * u - 3 * u, 43 * u], fill=white, width=int(3 * u))
        elif k in (2, 5):  # A gumdrop with sugar.
            d.pieslice([14 * u, 12 * u, 50 * u, 64 * u], 180, 360, fill=c)
            d.rounded_rectangle([12 * u, 34 * u, 52 * u, 46 * u], 6 * u, fill=c)
            for x, y in ((24, 26), (34, 20), (40, 31), (29, 37), (20, 38), (44, 40)):
                d.ellipse([x * u - 1.8 * u, y * u - 1.8 * u, x * u + 1.8 * u, y * u + 1.8 * u], fill=white)
        elif k == 6:  # A star.
            d.polygon([((32 + (22 if a % 2 == 0 else 9.5) * math.sin(a * math.pi / 5)) * u, (32 - (22 if a % 2 == 0 else 9.5) * math.cos(a * math.pi / 5)) * u) for a in range(10)], fill=lemon)
        else:  # A gear.
            for a in range(8):
                x, y = math.cos(a * math.pi / 4), math.sin(a * math.pi / 4)
                d.line([(32 + x * 16) * u, (32 + y * 16) * u, (32 + x * 29) * u, (32 + y * 29) * u], fill=c, width=int(10 * u))
            d.ellipse([11 * u, 11 * u, 53 * u, 53 * u], fill=c)
            d.ellipse([23 * u, 23 * u, 41 * u, 41 * u], fill=(24, 44, 98))
        sheet.paste(one.resize((size, size), Image.LANCZOS), (k * size, 0))
    wrt(sheet, "candy.wrt")


if __name__ == "__main__":
    pictures()
