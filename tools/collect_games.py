#!/usr/bin/env python3
"""🟢 HOW IT WORKS: fetches the newest Vita games from their own (private) repositories, checks them, and writes their size and version into
store/projects.sql. The finished files go into a folder. .github/workflows/collect.yml then puts that folder on the branch "files", and the store
downloads the games from there. It never copies any code, only the finished .vpk.
Run:  STORE_KEY=... python3 tools/collect_games.py OUTPUT_FOLDER
🟣 BEGINNER TIP: a new game is a new row in GAMES. To take one out, delete its row, and its part in projects.sql. Its repository needs a branch "downloads" with the .vpk in it.
🔴 DEBUG: "can't be found" means that the key has run out, or that it is not allowed to read that repository. See docs/PRIVATE-GAMES.md."""
import json
import os
import pathlib
import re
import sys
import urllib.error
import urllib.request
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
OWNER = "Wonka15"
# The name in projects.sql, its repository, and its file. A third word is the branch, if it is not "downloads".
GAMES = {
    "gulch-knights": ("gultchknights1", "GulchKnights.vpk"),
    "gravity-bunny-blitz": ("Gravity-Bunny-Blitz-", "GravityBunnyBlitz.vpk"),
    "rainline": ("rainline", "Rainline.vpk"),
    "kickflip-bay": ("kickflip-bay", "KickflipBay.vpk"),
    "kickflip-bay-tides": ("kickflip-bay", "KickflipBayTides.vpk", "downloads-tides"),
    "midnight-claw": ("midnight-claw", "MidnightBoardwalk.vpk"),
    "scrapshore": ("scrapshore", "Scrapshore.vpk"),
    "quest-the-movie": ("quest-the-movie", "QuestTheMovie.vpk"),
}


def fetch(repository, file, branch="downloads"):
    """Downloads one finished game with the read-only key."""
    headers = {"Accept": "application/vnd.github.raw+json", "User-Agent": "WonkWorks"}
    key = os.environ.get("STORE_KEY", "").strip()
    if key:
        headers["Authorization"] = f"Bearer {key}"
    request = urllib.request.Request(f"https://api.github.com/repos/{OWNER}/{repository}/contents/{file}?ref={branch}", headers=headers)
    return urllib.request.urlopen(request, timeout=300).read()


def read_label(path):
    """Opens the package and reads its ID and version, the way the Vita does."""
    with zipfile.ZipFile(path) as package:
        if package.testzip():
            raise ValueError("the file is damaged")
        data = package.read("sce_sys/param.sfo")
    names, values, count = (int.from_bytes(data[i:i + 4], "little") for i in (8, 12, 16))
    label = {}
    for row in range(count):
        entry = data[20 + row * 16:36 + row * 16]
        name = data[names + int.from_bytes(entry[0:2], "little"):].split(b"\0", 1)[0].decode()
        start = values + int.from_bytes(entry[12:16], "little")
        label[name] = data[start:start + int.from_bytes(entry[4:8], "little")].rstrip(b"\0")
    return label["TITLE_ID"].decode(), label["APP_VER"].decode()


def nice(version):
    """"00.21" becomes "0.2.1", and "00.50" becomes "0.5"."""
    big, small = version.split(".")
    return f"{int(big)}.{small[0]}" + (f".{small[1]}" if small[1] != "0" else "")


def update_text(sql, slug, size, title_id, version):
    """Changes size and version of one game in the text of projects.sql. Everything else stays as it is."""
    row = re.search(rf"\('{slug}', 1, 'vpk', '([^']*?) [\d.]+', '([\d.]+)',\s*'[^']*',\s*'[^']*', (\d+), '(\w+)'", sql)
    if not row:
        raise ValueError("no download row in store/projects.sql")
    if row[4] != title_id:
        raise ValueError(f"the package says {title_id}, but projects.sql says {row[4]}")
    short = f"{int(version.split('.')[0])}.{version.split('.')[1]}"
    if (row[2], int(row[3])) == (short, size):
        return sql
    new = row[0].replace(re.search(r"'vpk', '[^']*', '[\d.]+'", row[0])[0], f"'vpk', '{row[1]} {nice(version)}', '{short}'").replace(f", {row[3]}, ", f", {size}, ")
    sql = sql.replace(row[0], new)
    # The small words on the card, such as "Test version 0.5".
    return re.sub(rf"(\('{slug}', '[^']*', 'games', '', '\w+',\s*'[^']*', '[^'\d]*)[\d.]+'", lambda m: m[1] + nice(version) + "'", sql, count=1)


def main():
    """Fetches every game. If one is missing, nothing at all is changed, so the store always stays complete."""
    out = pathlib.Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    text = ROOT / "store" / "projects.sql"
    sql, bad = text.read_text(), []
    for slug, (repository, file, *branch) in GAMES.items():
        try:
            path = out / file
            path.write_bytes(fetch(repository, file, *branch))
            title_id, version = read_label(path)
            sql = update_text(sql, slug, path.stat().st_size, title_id, version)
            print(f"{file}: {nice(version)}, {path.stat().st_size / 1e6:.0f} MB")
        except urllib.error.HTTPError as error:
            bad.append(f"{file}: can't be found ({error.code}). Is {repository} on the list of the key, and is the key still good?")
        except (ValueError, KeyError, zipfile.BadZipFile) as error:
            bad.append(f"{file}: {error}")
    if bad:
        sys.exit("Nothing was changed.\n" + "\n".join(bad))
    text.write_text(sql)


if __name__ == "__main__":
    main()
