#!/usr/bin/env python3
"""🟢 HOW IT WORKS: checks that a new version of a game is written into projects.sql in the right places, and nowhere else."""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import collect_games as c

sql = (ROOT / "store/projects.sql").read_text()
assert c.nice("00.21") == "0.2.1" and c.nice("00.50") == "0.5" and c.nice("01.10") == "1.1"
for slug in c.GAMES:
    file = c.GAMES[slug][1]
    title_id, size = re.search(rf"'{re.escape(file)}', \d+, '(\w+)'", sql)[1], 123456
    new = c.update_text(sql, slug, size, title_id, "07.89")
    assert f"/raw/files/{file}'" in new, f"{slug} must come from the branch files"
    assert f"'{file}', {size}, '{title_id}'" in new and " 7.8.9', '7.89'" in new
    assert sum(a != b for a, b in zip(sql.split("\n"), new.split("\n"))) in (2, 3), slug
    try:
        c.update_text(sql, slug, size, "WRONG0000", "07.89")
        raise SystemExit("a package with a wrong ID was accepted")
    except ValueError:
        pass
print("ok:", len(c.GAMES), "games can be updated")
