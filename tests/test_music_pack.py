"""🟢 HOW IT WORKS: checks the store's songs: all there, not silent, and small enough for the Vita's memory."""
import array
import pathlib

FOLDER = pathlib.Path(__file__).resolve().parents[1] / "data/music"
total = 0
for name in ("morning", "afternoon", "night", "dawn", "darkness"):
    raw = (FOLDER / f"{name}.pcm").read_bytes()
    notes = array.array("h", raw)
    total += len(raw)
    assert 20 < len(notes) / 24000 < 80, f"{name} has a strange length"
    assert max(notes) > 6000, f"{name} is too quiet"
    assert len(raw) < 4 * 1024 * 1024, f"{name} is too big for the Vita"
    assert abs(notes[0] - notes[-1]) < 3000, f"{name} clicks when it starts again"
assert total < 10 * 1024 * 1024, "The songs are too big together"
print("ok")
