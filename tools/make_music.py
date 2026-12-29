#!/usr/bin/env python3
"""🟢 HOW IT WORKS: writes five of the store's songs into data/music. Every note is in SONGS below, and every instrument
is made with math, so nothing is copied from anywhere. (The sixth song, Pixel Cafe, is played by src/audio.c.)
Run:  python3 tools/make_music.py  (needs numpy)

🟣 BEGINNER TIP: a song is easy to change. A bar has 8 places, or 6 in a waltz. A name such as G4 or F#5 plays a note,
- holds it, a dot is silence, and | starts the next bar. "speed" is in beats a minute. Two chords with a + share a bar.
🔴 DEBUG: the Vita keeps all songs in memory. Together they must stay under 10 MB, or some will be skipped. Its small
speakers can't play deep bass, so keep bass and kick quiet."""
import pathlib
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
RATE = 24000
NAMES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
# The notes above the lowest one. The bass plays the lowest one itself.
KINDS = {"maj9": (4, 7, 11, 14), "m9": (3, 7, 10, 14), "m7": (3, 7, 10), "13": (4, 10, 14, 21), "7b9": (4, 7, 10, 13),
         "m6": (3, 7, 9, 14), "dim7": (3, 6, 9, 12), "69": (4, 7, 9, 14)}

SONGS = {
    # A whimsical waltz: music box, soft strings, and chords that take surprising turns.
    "parade": dict(speed=138, bar=6, swing=0, lead="musicbox", second="flute", style="waltz", pad=.075,
        chords="""Cmaj9 C#dim7 Dm9 G13 Em7 A7b9 Dm9 G13 Fmaj9 Fm6 Em7 A7b9 D13 Dm9 Dbmaj9 G13
                  Abmaj9 Abmaj9 Gm9 C7b9 Fmaj9 F#dim7 Cmaj9 A7b9 Dm9 Em7 Fmaj9 Fm6 Cmaj9 Dbmaj9 Cmaj9 G13""",
        tune="""G5 . E5 . C5 D5 | E5 - - . G4 - | A5 . F5 . D5 E5 | F5 - - . B4 - | B5 . G5 . E5 F#5 | G5 - Bb5 - A5 - |
                F5 . A4 . D5 E5 | E5 - - - D5 - | C5 . E5 . G5 A5 | Ab5 - - . F5 D5 | G5 . D5 . B4 C5 | C#5 - - . E5 G5 |
                F#5 . A5 . B5 A5 | F5 - - - A5 - | Ab5 . F5 . Eb5 C5 | D5 - - . . . |
                C5 - Eb5 - G5 - | Bb5 - - - Ab5 G5 | F5 - D5 - Bb4 - | E5 - - - . . | A4 . C5 . E5 G5 | A5 - - . F#5 C5 |
                E5 . G5 . B5 - | C#5 - - . Bb4 - | A4 . D5 . F5 E5 | G4 . B4 . D5 B4 | C5 . E5 . A5 G5 | F5 - - . D5 Ab4 |
                G5 - E5 - D5 - | C5 - F5 - Ab5 - | G5 - - - - - | . . . . B4 D5"""),
    # Smooth jazz for choosing things: electric piano, sliding bass and soft drums.
    "garage": dict(speed=92, bar=8, swing=.10, lead="sax", second="sax", style="fusion", pad=.03,
        chords="""Ebmaj9 D7b9 Gm9 Bbm9+Eb13 Abmaj9 Dbmaj9 Cm9 F13 Dm7 Gm9 Cm9 F13 Bbmaj9 Am7+D7b9 Gm9 Fm9+Bb13""",
        tune=""". G4 Bb4 D5 F5 - D5 . | Eb5 - D5 C5 A4 - . F#4 | A4 - Bb4 D5 - - F5 G5 | F5 Db5 - . C5 Bb4 G4 . |
                C5 - - Eb5 G5 - Bb5 - | Ab5 - F5 Eb5 C5 - - . | . Eb5 D5 Bb4 G4 - Bb4 C5 | D5 - - - A4 - . . |
                F5 - A5 - C6 - A5 F5 | Bb5 - A5 F5 D5 - - . | Eb5 - G5 - Bb5 - G5 D5 | A5 - G5 Eb5 D5 - - . |
                . D5 F5 A5 C6 - A5 - | G5 - E5 C5 F#5 - Eb5 D5 | Bb4 - D5 - A5 - G5 - | Ab4 C5 Eb5 G5 F5 - D5 -"""),
    # Bossa nova: nylon guitar, flute, shaker and a wooden click.
    "bossa": dict(speed=132, bar=8, swing=0, lead="flute", second="flute", style="bossa", pad=.03,
        chords="""Gmaj9 Bbdim7 Am9 D13 Bm7 E7b9 Am9 D7b9 Dm9 G13 Cmaj9 Cm6 Bm7 Bbdim7 Am9 D13
                  Gmaj9 Bbdim7 Am9 Cm6 Bm7 E7b9 Am9+D13 Gmaj9""",
        tune="""D5 - - B4 - . A4 B4 | G4 - - - . E4 G4 - | C5 - - B4 - . G4 A4 | E4 - - - . . F#4 A4 |
                D5 - - F#5 - . E5 D5 | B4 - G#4 - . . B4 D5 | C5 - - E5 - - D5 C5 | A4 - - F#4 - . . . |
                F5 - - E5 - . D5 C5 | E5 - - B4 - . . . | B4 - D5 - - E5 - G5 | A5 - - G5 - . Eb5 C5 |
                D5 - - F#5 - - A5 - | G5 - - E5 - . C#5 - | B4 - C5 - - E5 - C5 | B4 - - - A4 - . . |
                D5 - - B4 - . A4 B4 | C#5 - - G4 - . E4 G4 | C5 - - B4 - . A4 G4 | Eb5 - - D5 - . C5 A4 |
                F#5 - - D5 - . B4 D5 | F5 - - E5 - D5 B4 G#4 | C5 - E5 - F#5 - E5 - | D5 - - - - . . ."""),
    # An 80s evening drive: glassy keys, round synth and a big snare.
    "sunset": dict(speed=104, bar=8, swing=0, lead="synth", second="synth", style="city", pad=.06,
        chords="""Dmaj9 E13 C#m7 F#m9 Bm9 E13 Amaj9 Em9+A13 Dmaj9 Dm6 C#m7 F#7b9 Bm9 C#m7 Dmaj9 E13""",
        tune="""F#5 - . E5 C#5 - . A4 | B4 - C#5 - . E5 - . | G#5 - . E5 B4 - . C#5 | A4 - - - . E5 F#5 - |
                D5 - . C#5 B4 - F#5 - | E5 - . D5 C#5 - B4 - | C#5 - E5 - G#5 - - B5 | G5 - F#5 D5 C#5 - - . |
                A5 - . F#5 E5 - C#5 - | B4 - D5 - F5 - A5 - | G#5 - . E5 C#5 - B4 - | A#4 - C#5 - G5 - E5 - |
                F#5 - . D5 C#5 - A4 - | B4 - E5 - G#5 - - . | A5 - G#5 - F#5 - E5 - | C#5 - - - B4 - - ."""),
    # Light and airy: little notes like glass, and lots of space.
    "cloud": dict(speed=90, bar=8, swing=0, lead="glass", second="glass", style="air", pad=.09,
        chords="""Gmaj9 A69 F#m7 Bm9 Gmaj9 A69 Dmaj9 D69 Em9 F#m7 Gmaj9 Gm6 Dmaj9 Bbmaj9 Em9 A13""",
        tune="""D5 - - - F#5 - - - | E5 - - - . . B4 - | A4 - - - C#5 - E5 - | D5 - - - - - . . |
                B4 - D5 - A5 - - - | F#5 - - - E5 - . . | F#5 - - - A5 - - - | E5 - - - . . . . |
                G5 - - - F#5 - D5 - | C#5 - - - A4 - - - | B4 - - D5 F#5 - - - | E5 - - - Bb4 - D5 - |
                A5 - - - F#5 - E5 - | D5 - - - F5 - - - | G5 - F#5 - D5 - B4 - | C#5 - - - - - . ."""),
}
# How each style is played. Places are sixteenths in a bar (a waltz has 12).
#   bass: place, length, steps above the chord's lowest note.   keys: the instrument, then place and length of its chords.
STYLES = {
    "waltz": dict(bass=[(0, 4, 0)], keys=("harp", [(4, 3), (8, 3)]), drums={"h": "....h...h...", "t": "............"}),
    "fusion": dict(bass=[(0, 5, 0), (6, 1, 7), (7, 3, 12), (10, 3, 7), (14, 2, 11)], keys=("epiano", [(0, 5), (7, 3), (12, 3)]),
                   drums={"K": "K.....K...K.....", "S": "....S..s....S..s", "h": "h.hhh.hhh.hhh.hh"}),
    "bossa": dict(bass=[(0, 5, 0), (6, 2, 7), (8, 5, 7), (14, 2, 0)], keys=("guitar", [(0, 2), (4, 2), (6, 3), (10, 2), (14, 2)]),
                  drums={"t": "t.....t.....t...", "h": "h.hhh.hhh.hhh.hh", "K": "K.....K.K.....K."}),
    "city": dict(bass=[(0, 3, 0), (3, 2, 0), (6, 2, 12), (8, 2, 0), (10, 2, 7), (13, 1, 10), (14, 2, 12)], keys=("epiano", [(0, 3), (6, 2), (10, 5)]),
                 drums={"K": "K.....K.K.......", "S": "....G.......G...", "h": "h.hhh.hhh.hhh.hh"}),
    "air": dict(bass=[(0, 14, 0)], keys=("glass", []), drums={"K": "K.........K.....", "t": "........t.......", "h": "....h.......h..."}),
}


def number(name):
    """Turns a name such as F#5 into a note number."""
    return 12 * (int(name[-1]) + 1) + NAMES[name[0]] + name.count("#") - name.count("b")


def chord(name):
    """Turns a name such as Ebmaj9 into its lowest note, and the other notes placed close together in the middle."""
    size = 2 if name[1:2] in ("#", "b") else 1
    low = NAMES[name[0]] + name[:size].count("#") - name[:size].count("b")
    return low, sorted(55 + (low + step - 55) % 12 + (12 if i == 3 and (low + step - 55) % 12 < 5 else 0)
                       for i, step in enumerate(KINDS[name[size:]]))


def tone(kind, midi, seconds):
    """One note of one instrument."""
    hz = 440 * 2 ** ((midi - 69) / 12)
    tail = {"musicbox": .9, "glass": 1.2, "harp": .7, "guitar": .35, "epiano": .35, "strings": .5}.get(kind, .14)
    t = np.arange(int((seconds + tail) * RATE)) / RATE
    wave = lambda times, move=0: np.sin(2 * np.pi * hz * times * t + move) if hz * times < 10500 else 0 * t
    late = np.clip((t - .22) / .4, 0, 1)  # Players start a long note straight and let it swing later.
    swing = np.sin(2 * np.pi * 5.1 * t) * late
    rise = .004
    if kind == "musicbox":
        out = wave(1) * np.exp(-3 * t) + .45 * wave(3.0) * np.exp(-6 * t) + .22 * wave(5.4) * np.exp(-13 * t) + .25 * wave(2) * np.exp(-4 * t)
    elif kind == "glass":  # An 80s digital bell.
        out = wave(1, 1.6 * np.exp(-3.5 * t) * wave(3.5)) * np.exp(-1.6 * t) + .25 * wave(2.002) * np.exp(-2.5 * t)
    elif kind == "epiano":  # The 80s electric piano: a soft body and a short glassy tick.
        out = wave(1, .75 * np.exp(-3 * t) * wave(1)) * np.exp(-1.5 * t) + .30 * wave(1.003, .5 * np.exp(-9 * t) * wave(14)) * np.exp(-3 * t)
    elif kind in ("harp", "guitar"):  # A plucked string: high parts fade first. The guitar is plucked near the middle.
        near, fade = (.21, .55) if kind == "harp" else (.30, .95)
        out = sum(np.sin(np.pi * n * near) / n * wave(n * (1 + .00008 * n * n)) * np.exp(-t * (1.6 + fade * n)) for n in range(1, 15))
        out = out + (.06 * np.random.default_rng(midi).uniform(-1, 1, len(t)) * np.exp(-t * 160) if kind == "guitar" else 0)
    elif kind == "flute":
        breath = np.convolve(np.random.default_rng(midi).uniform(-1, 1, len(t)), np.ones(4) / 4, "same") * (.05 + .16 * np.exp(-t * 22))
        out = wave(1, .055 * hz / 440 * 3 * swing) + .26 * wave(2, .11 * swing) + .09 * wave(3) + breath
        rise = .045
    elif kind == "sax":  # A round reed: many parts that open a little after the start.
        open_ = 2.6 + 2.2 * np.minimum(t / .09, 1) - .8 * late
        out = sum(wave(n, n * .10 * swing) / n ** .8 * np.exp(-n / open_) for n in range(1, 13)) * 1.25
        rise = .03
    elif kind == "synth":  # Two buzzy waves, a little out of tune, with the high end closing slowly.
        out = sum(wave(n * (1 + off), n * .05 * swing) / n * np.exp(-n / (3 + 5 * np.exp(-t * 5))) for n in range(1, 16) for off in (-.003, .003)) * .75
        rise = .012
    elif kind == "strings":
        out = sum(wave(n * (1 + off), off * 900) / n * np.exp(-n / 3.4) for n in range(1, 11) for off in (-.0045, .0005, .005)) * .5
        rise = .18
    else:  # The bass: round, with a soft slide into the note.
        slide = -1.2 * np.exp(-t * 30)
        out = wave(1, slide) + .55 * wave(2, slide) + .28 * wave(3) * np.exp(-3 * t) + .14 * wave(4) * np.exp(-5 * t)
        out = out * np.exp(-1.1 * t)
    return out * np.minimum(t / rise, 1) * np.clip((seconds + tail - t) / tail, 0, 1) ** 2


def drum(kind, dice):
    """One hit: K kick, S snare, s quiet snare, G big 80s snare, h shaker, t wooden click."""
    t = np.arange(int(.34 * RATE)) / RATE
    noise = dice.uniform(-1, 1, len(t))
    if kind == "K":
        return (np.sin(2 * np.pi * (52 * t + 2.4 * (1 - np.exp(-t * 34)))) * np.exp(-t * 14)) * .26
    if kind == "h":
        return np.diff(noise, prepend=0) * np.minimum(t / .008, 1) * np.exp(-t * 60) * .045
    if kind == "t":
        return (np.sin(2 * np.pi * 1720 * t) + .6 * np.sin(2 * np.pi * 2480 * t)) * np.exp(-t * 95) * .10
    hit = np.convolve(noise, np.ones(3) / 3, "same") * np.exp(-t * 24) * .7 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30) * .4
    if kind == "G":  # The room keeps ringing, then stops at once.
        room = np.convolve(noise, np.ones(4) / 4, "same") * np.where(t < .19, .42, .42 * np.exp(-(t - .19) * 120))
        return (hit + room) * .20
    return hit * (.045 if kind == "s" else .14)


def make(name, song):
    """Plays one song into a list of numbers. What rings past the end goes to the start, so the loop has no gap."""
    dice, style, steps = np.random.default_rng(7), STYLES[song["style"]], song["bar"] * 2
    place = 60 / song["speed"] / 4  # Seconds in one sixteenth.
    bars = song["chords"].split()
    dry = np.zeros(round(len(bars) * steps * place * RATE))
    wet = np.zeros_like(dry)  # Everything in here also goes to the echo and the room.

    def put(track, step, sound, loud):
        """Adds a sound. Small differences in time and loudness make it sound played, not typed."""
        late = song["swing"] * 2 if step % 2 else 0
        at = int((step + late) * place * RATE + dice.uniform(0, .006) * RATE)
        np.add.at(track, (at + np.arange(len(sound))) % len(track), sound * loud * dice.uniform(.88, 1.06))

    for bar, text in enumerate(bars):
        halves = [chord(one) for one in text.split("+")]
        for at, size, step in style["bass"]:
            low = halves[at * len(halves) // steps][0]
            put(dry, bar * steps + at, tone("bass", 33 + (low - 9) % 12 + step, size * place * .95), .13)
        kind, comp = style["keys"]
        for at, size in comp:
            for i, midi in enumerate(halves[at * len(halves) // steps][1]):
                put(wet, bar * steps + at + i * (.10 if kind == "guitar" else .05), tone(kind, midi, size * place), .075 if at else .09)
        for half, (low, notes) in enumerate(halves):
            for midi in notes:
                put(wet, bar * steps + half * steps // 2, tone("strings", midi, steps / len(halves) * place * .96), song["pad"] * .55)
            if song["style"] in ("air", "city", "waltz"):  # Little notes that run up and down the chord.
                run = notes + [n + 12 for n in notes[:2]] + notes[:0:-1]
                every = 4 if song["style"] == "waltz" else 2
                for n in range(steps // len(halves) // every):
                    quiet = .028 if song["style"] == "city" else .05
                    put(wet, bar * steps + half * steps // 2 + n * every + (every // 2 if song["style"] == "waltz" else 0),
                        tone("harp" if song["style"] == "waltz" else "glass", run[(n + bar) % len(run)] + 12, place * 1.5), quiet)
        for line in style["drums"].values():
            for at, mark in enumerate(line):
                if mark != ".":
                    put(wet if mark == "G" else dry, bar * steps + at, drum(mark, dice), 1 if at % 4 == 0 else .7)
    places = song["tune"].replace("|", " ").split()
    assert len(places) == len(bars) * song["bar"], f"{name}: {len(places)} places for {len(bars)} bars"
    for at, word in enumerate(places):
        if word not in ".-":
            size = 1
            while at + size < len(places) and places[at + size] == "-":
                size += 1
            voice = song["lead"] if at < len(places) / 2 else song["second"]
            loud = {"musicbox": .25, "glass": .20, "flute": .17, "sax": .15, "synth": .15}[voice]
            put(wet, at * 2, tone(voice, number(word), size * 2 * place * .96), loud)
    # An echo in time with the song, then a small room: many short copies that get quieter and darker.
    echo = sum(np.roll(wet, int(n * 6 * place * RATE)) * .24 ** n for n in range(1, 4))
    room, soft = np.zeros_like(wet), np.convolve(np.concatenate([wet[-8:], wet]), np.ones(4) / 4, "same")[8:]
    for gap in (.0297, .0371, .0411, .0437, .0533, .0617, .0711, .0797):
        for n in range(1, 9):
            room += np.roll(soft, int(gap * n * RATE)) * .72 ** n * (1 if n % 2 else -1)
    out = dry + wet + echo + room * .10
    out = np.tanh(out / np.abs(out).max() * 1.35)
    out *= .10 / np.sqrt((out ** 2).mean())  # Every song is equally loud.
    return np.clip(out, -.95, .95)


if __name__ == "__main__":
    for title, notes in SONGS.items():
        data = (make(title, notes) * 32767).astype("<i2").tobytes()
        (ROOT / "data/music" / f"{title}.pcm").write_bytes(data)
        print(f"{title}: {len(data) / 2 / RATE:.0f} seconds, {len(data) / 1e6:.2f} MB")
