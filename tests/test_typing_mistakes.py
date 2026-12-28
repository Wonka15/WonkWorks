#!/usr/bin/env python3
"""🟢 HOW IT WORKS: makes the usual mistakes in projects.sql on purpose, and checks that each one is explained with its line.
It also pastes the blocks from docs/EDIT-BY-HAND.md into the file, so the guide always works."""
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
GOOD = (ROOT / "store/projects.sql").read_text(encoding="utf-8")
LINES = GOOD.splitlines()


def build(sql):
    with tempfile.TemporaryDirectory() as folder:
        folder = pathlib.Path(folder)
        for name in ("store", "tools", "data"):
            shutil.copytree(ROOT / name, folder / name, ignore=shutil.ignore_patterns("music", "tex", "__pycache__"))
        (folder / "store/projects.sql").write_text(sql, encoding="utf-8")
        run = subprocess.run([sys.executable, "tools/store_db.py"], cwd=folder, capture_output=True, text=True)
        return run.returncode, run.stdout + run.stderr


def line_with(text):
    return next(i for i, line in enumerate(LINES) if text in line)


def mistake(text, old, new, words, shift=0):
    """Changes one line, and expects a message with these words and that line number."""
    at = line_with(text)
    assert old in LINES[at], (text, old)
    bad = LINES[:]
    bad[at] = bad[at].replace(old, new, 1)
    code, said = build("\n".join(bad) + "\n")
    assert code and "Traceback" not in said and words in said, (words, said)
    assert shift is None or f"line {at + 1 + shift}:" in said, (at + 1 + shift, said)


row = "('same-speed',     1, 'Play',"
mistake(row, "'Play'", "\u2018Play\u2019", "curly quote")
mistake(row, "'Play'", "'Play", "")
mistake(row, "/same-speed/')", "/same-speed/)", "never ends")
mistake(row, "'Play'", "'Let's play'", "")
mistake(row, "1, 'Play'", "1 'Play'", "comma is missing between")
mistake(row, "/'),", "/')", "comma is missing at the end")
mistake(row, "/'),", "/');", "Use a comma here")
mistake("('welcome',        0,", ");", "),", "must end with ;", None)
mistake(row, "('same-speed'", "('same-sped'", "no project called 'same-sped'")
mistake("('same-speed', 'Same Speed'", "'games'", "'gamez'", "no category called 'gamez'")
mistake("('same-speed',     0,", "same-speed.png", "nope.png", "'nope.png' is not in store/images")
mistake("('same-speed', 'Same Speed'", "'done'", "'finished'", "not allowed", None)
mistake(row, "1, 'Play'", "2, 'Play'", "same number", None)
mistake(row, "1, 'Play'", "1, 'x', 'Play'", "too many or too few", None)

blocks = re.findall(r"```sql\n(.*?)```", (ROOT / "docs/EDIT-BY-HAND.md").read_text(encoding="utf-8"), re.S)
assert len(blocks) == 2
code, said = build(GOOD + "\n" + "\n".join(blocks))
assert code == 0, said
code, said = build(GOOD)
assert code == 0, said
print("ok: every mistake is explained, and the blocks in the guide work")
