"""🟢 HOW IT WORKS: makes QR codes, the square pictures that a phone camera reads. No extra package needed.
   A QR code is a text turned into black and white squares, plus spare squares, so it still works when a part is dirty.
   matrix("https://...") gives back rows of True (black) and False (white).

🟣 BEGINNER TIP: you never need to touch this file. In store/projects.sql, a link with the label 'Play' gets a code by itself.
🔴 DEBUG: a phone can't read it? Shorter addresses make bigger squares. More than 106 letters don't fit at all.
   Try it:  python3 tools/qr.py https://example.com"""
import sys

# For each size: letters that fit, spare bytes in a block, number of blocks. This is quality level "M": 15% may be damaged.
SIZES = {1: (16, 10, 1), 2: (28, 16, 1), 3: (44, 26, 1), 4: (64, 18, 2), 5: (86, 24, 2), 6: (108, 16, 4)}

# Counting tables for the spare bytes.
EXP, LOG = [0] * 512, [0] * 256
value = 1
for power in range(255):
    EXP[power] = EXP[power + 255] = value
    LOG[value] = power
    value = value << 1 ^ (0x11D if value & 128 else 0)


def spare_bytes(data, many):
    """The extra bytes that let a phone repair a dirty code."""
    maker = [1]
    for i in range(many):
        longer = maker + [0]
        for k, m in enumerate(maker):
            longer[k + 1] ^= EXP[LOG[m] + i] if m else 0
        maker = longer
    rest = list(data) + [0] * many
    for i in range(len(data)):
        first = rest[i]
        if first:
            for k, m in enumerate(maker):
                rest[i + k] ^= EXP[LOG[m] + LOG[first]] if m else 0
    return rest[-many:]


def all_bits(text):
    """Text to zeros and ones, with the spare bytes mixed in. Also says which size of code is needed."""
    raw = text.encode()
    size = next((s for s, (room, _, _) in SIZES.items() if len(raw) + 2 <= room), None)
    if size is None:
        raise ValueError(f"too long for a QR code: {text}")
    room, spare, blocks = SIZES[size]
    bits = "0100" + f"{len(raw):08b}" + "".join(f"{b:08b}" for b in raw) + "0000"
    data = [int(bits[i:i + 8], 2) for i in range(0, len(bits), 8)]
    data += [(0xEC, 0x11)[i % 2] for i in range(room - len(data))]
    part = room // blocks
    parts = [data[i * part:(i + 1) * part] for i in range(blocks)]
    extra = [spare_bytes(p, spare) for p in parts]
    mixed = [p[i] for i in range(part) for p in parts] + [e[i] for i in range(spare) for e in extra]
    return size, "".join(f"{b:08b}" for b in mixed) + "0" * (7 if size > 1 else 0)


MASKS = [lambda x, y: (x + y) % 2 == 0, lambda x, y: y % 2 == 0, lambda x, y: x % 3 == 0, lambda x, y: (x + y) % 3 == 0,
         lambda x, y: (y // 2 + x // 3) % 2 == 0, lambda x, y: x * y % 2 + x * y % 3 == 0, lambda x, y: (x * y % 2 + x * y % 3) % 2 == 0,
         lambda x, y: ((x + y) % 2 + x * y % 3) % 2 == 0]


def draw(size, bits, mask):
    """Puts the bits onto the square, around the fixed marks that a camera looks for."""
    n = 17 + 4 * size
    grid = [[None] * n for _ in range(n)]
    for cx, cy in ((3, 3), (n - 4, 3), (3, n - 4)):  # The three big eyes in the corners.
        for y in range(max(cy - 4, 0), min(cy + 5, n)):
            for x in range(max(cx - 4, 0), min(cx + 5, n)):
                grid[y][x] = max(abs(x - cx), abs(y - cy)) not in (2, 4)
    if size > 1:  # The small eye.
        for y in range(n - 9, n - 4):
            for x in range(n - 9, n - 4):
                grid[y][x] = max(abs(x - n + 7), abs(y - n + 7)) != 1
    for i in range(8, n - 8):  # Two dotted lines.
        grid[6][i] = grid[i][6] = i % 2 == 0
    code = rest = mask  # Which pattern is used, written twice. Level "M" is 00, so only the mask is left.
    for _ in range(10):
        rest = rest << 1 ^ (rest >> 9) * 0x537
    code = (code << 10 | rest) ^ 0x5412
    for i in range(15):
        bit = bool(code >> i & 1)
        grid[i if i < 6 else i + 1 if i < 8 else n - 15 + i][8] = bit
        grid[8][n - 1 - i if i < 8 else 15 - i if i == 8 else 14 - i] = bit
    grid[n - 8][8] = True
    left, up, x = iter(bits), True, n - 1
    while x > 0:  # Snake through the free squares, two columns at a time.
        if x == 6:
            x -= 1
        for y in range(n - 1, -1, -1) if up else range(n):
            for column in (x, x - 1):
                if grid[y][column] is None:
                    grid[y][column] = (next(left) == "1") != MASKS[mask](column, y)
        up, x = not up, x - 2
    return grid


def ugly(grid):
    """How hard a code is to read: long runs, 2 by 2 blocks, false eyes, and too much of one color."""
    n, points = len(grid), 0
    for lines in (grid, list(zip(*grid))):
        for line in lines:
            text = "".join("1" if v else "0" for v in line)
            for color in "01":
                points += sum(len(run) - 2 for run in text.split("0" if color == "1" else "1") if len(run) >= 5)
            points += 40 * sum(text.startswith(p, i) for p in ("10111010000", "00001011101") for i in range(n))
    points += 3 * sum(grid[y][x] == grid[y][x + 1] == grid[y + 1][x] == grid[y + 1][x + 1] for y in range(n - 1) for x in range(n - 1))
    return points + 10 * int(abs(sum(map(sum, grid)) * 20 - n * n * 10) / (n * n))


def matrix(text):
    """The finished code, with the pattern that is easiest to read."""
    size, bits = all_bits(text)
    return min((draw(size, bits, mask) for mask in range(8)), key=ugly)


def short(text):
    """The code as one short word for the Vita app: how many squares wide, then four squares in every letter."""
    grid = matrix(text)
    bits = "".join("1" if v else "0" for row in grid for v in row)
    bits += "0" * (-len(bits) % 4)
    return f"{len(grid)}:" + "".join(f"{int(bits[i:i + 4], 2):x}" for i in range(0, len(bits), 4))


def svg(text):
    """The code as a drawing for the website."""
    grid = matrix(text)
    n = len(grid) + 8  # Four white squares on every side. Without them many phones see nothing.
    path = "".join(f"M{x + 4} {y + 4}h1v1h-1z" for y, row in enumerate(grid) for x, v in enumerate(row) if v)
    return f'<svg viewBox="0 0 {n} {n}" shape-rendering="crispEdges" role="img" aria-label="QR code"><path fill="#fff" d="M0 0h{n}v{n}H0z"/><path d="{path}"/></svg>'


if __name__ == "__main__":
    for line in matrix(sys.argv[1]):
        print("".join("##" if v else "  " for v in line))
