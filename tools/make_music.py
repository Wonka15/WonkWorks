#!/usr/bin/env python3
"""🟢 HOW IT WORKS: writes the store's five songs into data/music. Every note is in the lists below, and every
instrument is made with math, so nothing is copied from anywhere.  Run:  python3 tools/make_music.py  (needs numpy)

🟣 BEGINNER TIP: a song is easy to change. One bar has 8 places. A name such as G4 or F#5 plays a note, - holds it,
a dot is silence, and | starts the next bar. Change "speed" to make a song faster or slower.
🔴 DEBUG: the Vita's speakers can't play deep bass, so keep bass and kick quiet. The Vita keeps all songs in memory. Together they must stay under 10 MB, or some will be skipped."""
import pathlib
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
RATE = 24000
NAMES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
KINDS = {"": (0, 4, 7), "m": (0, 3, 7), "maj7": (0, 4, 7, 11), "m7": (0, 3, 7, 10), "7": (0, 4, 7, 10)}

# speed is in beats a minute. swing makes every second place late. drums: soft, funk, drive or march.
SONGS = {
    "morning": dict(  # Candy Sunrise: bouncy and bright.
        speed=104, swing=.16, lead="bell", drums="soft", bass="bounce", chords="G Em C D G Bm C D Em C G D Am Bm C D",
        tune="""D5 . B4 D5 . E5 D5 . | B4 . G4 B4 . A4 - . | E5 . D5 C5 . B4 C5 . | A4 - . F#4 A4 - . . |
                D5 . B4 D5 . G5 F#5 . | D5 . B4 D5 . C5 - . | C5 B4 A4 G4 . E4 G4 . | A4 - - . D5 - . . |
                G5 - F#5 . E5 . B4 . | E5 - D5 . C5 . G4 . | B4 . D5 . G5 - D5 . | F#5 - E5 . D5 - . . |
                C5 . E5 . A4 . C5 . | D5 . F#5 . B4 . D5 . | E5 D5 C5 B4 C5 . E5 . | D5 - - . . . . ."""),
    "afternoon": dict(  # Conveyor Groove: a funky factory.
        speed=112, swing=.10, lead="pluck", drums="funk", bass="funk",
        chords="Dm7 G7 Dm7 G7 Fmaj7 Em7 Dm7 A7 Bbmaj7 C Am7 Dm7 Gm7 C7 Fmaj7 A7",
        tune="""D5 . . F5 . D5 C5 . | B4 . . . G4 . A4 . | D5 . . F5 . G5 F5 . | D5 . B4 . . . . . |
                A5 . G5 . E5 . C5 . | B4 . D5 . G5 - . . | F5 . D5 . A4 . C5 . | C#5 - . . E5 - . . |
                D5 - F5 - A5 - . . | G5 . E5 . C5 - . . | E5 - G5 - C5 - . . | F5 . E5 . D5 - . . |
                Bb4 . D5 . F5 . G5 . | E5 . G5 . Bb5 - . . | A5 . G5 . F5 . E5 . | C#5 - - . . . . ."""),
    "night": dict(  # Neon Vault: a night drive.
        speed=96, swing=0, lead="glow", drums="drive", bass="pulse", chords="F#m D A E F#m D A E Bm D F#m C#m7 Bm D E E",
        tune=""". . C#5 - - B4 A4 - | F#4 - - . . . A4 - | . . E5 - - C#5 B4 - | G#4 - - . . . B4 - |
                . . C#5 - - E5 F#5 - | D5 - - . A4 - . . | C#5 - B4 - A4 - E4 - | G#4 - - - . . . . |
                F#5 - - . D5 - B4 - | A4 - - . D5 - F#5 - | E5 - C#5 - A4 - - . | G#4 - - . E4 - G#4 - |
                B4 - - . D5 - F#5 - | A5 - - . F#5 - D5 - | E5 - - - D5 - B4 - | B4 - - - . . . ."""),
    "dawn": dict(  # Soft Launch: slow and sleepy.
        speed=80, swing=.14, lead="keys", drums="soft", bass="long",
        chords="Bbmaj7 Gm7 Ebmaj7 F7 Dm7 Gm7 Cm7 F7 Bbmaj7 Gm7 Ebmaj7 F7 Dm7 Gm7 Cm7 F7",
        tune="""F5 - - - D5 - - - | Bb4 - - . . . C5 - | D5 - - - G4 - - - | A4 - - - . . . . |
                F5 - - - A5 - - - | G5 - - . D5 - - - | Eb5 - - D5 C5 - - - | A4 - - - . . . . |
                . . D5 - F5 - A5 - | G5 - - - . . . . | . . Bb4 - D5 - G5 - | F5 - - - Eb5 - C5 - |
                D5 - - - . . . . | . . D5 - Bb4 - G4 - | C5 - - - Eb5 - - - | F5 - - - - - . ."""),
    "darkness": dict(  # The WonkWorks theme, the one you hear first.
        speed=108, swing=0, lead="glow", drums="march", bass="bounce", chords="Em C G D Em C Am B C D Em G Am C D B",
        tune="""E5 . G5 E5 . B4 D5 . | E5 - . C5 . G4 . . | D5 . G5 D5 . B4 A4 . | F#4 - . A4 . D5 . . |
                E5 . G5 E5 . B4 D5 . | E5 - . G5 . C5 . . | C5 B4 A4 . E4 . A4 . | B4 - . D#5 . F#5 . . |
                G5 - - E5 - - C5 - | A5 - - F#5 - - D5 - | B5 - A5 - G5 - E5 - | D5 - - - B4 - . . |
                C5 - - E5 - - A5 - | G5 - - E5 - - C5 - | F#5 - E5 - D5 - A4 - | B4 - - - D#5 - F#5 -"""),
}
# The drums, 16 places to a bar: K kick, S snare, h hat.
DRUMS = {
    "soft": ("K.......K.K.....", "....S.......S...", "..h...h...h...h."),
    "funk": ("K..K......K..K..", "....S..s....S..s", "h.hhh.h.h.hhh.h."),
    "drive": ("K...K...K...K...", "....S.......S...", "..h...h...h...hh"),
    "march": ("K...K..K..K.K...", "....S.......S.ss", "h.h.h.h.h.h.h.hh"),
}
# The bass: place in the bar out of 16, length, and steps above the chord's lowest note.
BASS = {
    "bounce": [(0, 3, 0), (4, 2, 12), (6, 2, 7), (8, 3, 0), (12, 2, 12), (14, 2, 7)],
    "funk": [(0, 2, 0), (3, 1, 0), (6, 2, 12), (8, 1, 0), (10, 2, 7), (13, 1, 10), (14, 2, 12)],
    "pulse": [(n, 2, 0) for n in range(0, 16, 2)],
    "long": [(0, 9, 0), (10, 5, 7)],
}


def number(name):
    """Turns a name such as F#5 into a note number."""
    bend = name.count("#") - name.count("b")
    return 12 * (int(name[-1]) + 1) + NAMES[name[0]] + bend


def chord(name):
    """Turns a name such as Ebmaj7 into its lowest note and its shape."""
    size = 2 if name[1:2] in ("#", "b") else 1
    return NAMES[name[0]] + name[:size].count("#") - name[:size].count("b"), KINDS[name[size:]]


def tone(kind, midi, seconds):
    """One note of one instrument, built from plain sine waves."""
    hz = 440 * 2 ** ((midi - 69) / 12)
    tail = {"bell": .5, "keys": .45, "glow": .18, "pluck": .12, "pad": .3, "bass": .05}[kind]
    t = np.arange(int((seconds + tail) * RATE)) / RATE
    out = np.zeros(len(t))
    top = 9500  # No sine above this, or it would sound harsh.
    if kind == "bell":
        for times, loud, fade in ((1, 1, 3.5), (2, .35, 5), (3, .16, 8), (4.2, .10, 14)):
            if hz * times < top:
                out += loud * np.sin(2 * np.pi * hz * times * t) * np.exp(-fade * t)
    elif kind == "keys":
        out = np.sin(2 * np.pi * hz * t + 1.1 * np.exp(-4 * t) * np.sin(2 * np.pi * hz * t)) * np.exp(-1.5 * t)
        out *= 1 + .12 * np.sin(2 * np.pi * 4.6 * t)
    else:
        # A buzzy wave: many sines, the high ones quieter. Two of them, a little out of tune, sound wide.
        soft, fade, spread = {"glow": (10, 0, .004), "pluck": (9, 6, .002), "pad": (3.2, 0, .006), "bass": (9, 2.2, 0)}[kind]
        wobble = .004 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(t / .35, 1) if kind == "glow" else 0
        for off in ((-spread, spread) if spread else (0,)):
            for n in range(1, 24):
                if hz * n > top:
                    break
                closing = np.exp(-t * n * (1.1 if kind == "pluck" else .18))
                out += np.sin(2 * np.pi * hz * n * (1 + off) * t + n * wobble * 6) / n * np.exp(-n / soft) * closing
        out *= np.exp(-fade * t)
    rise = {"pad": .12, "glow": .02}.get(kind, .004)
    out *= np.minimum(t / rise, 1) * np.clip((seconds + tail - t) / tail, 0, 1) ** 2
    return out


def drum(kind, dice):
    """One hit of a drum."""
    t = np.arange(int(.28 * RATE)) / RATE
    if kind == "K":
        return np.sin(2 * np.pi * (48 * t + 9 * (1 - np.exp(-t * 32)) / 3.2)) * np.exp(-t * 13)
    noise = dice.uniform(-1, 1, len(t))
    if kind == "h":
        return np.diff(noise, prepend=0) * np.exp(-t * 75) * .30
    hit = np.convolve(noise, np.ones(3) / 3, "same") * np.exp(-t * 20) * .7 + np.sin(2 * np.pi * 185 * t) * np.exp(-t * 28) * .45
    return hit * (.35 if kind == "s" else 1)


def make(name, song):
    """Plays one song into a list of numbers. What rings past the end goes to the start, so the loop has no gap."""
    dice = np.random.default_rng(7)
    place = 60 / song["speed"] / 4  # Seconds in one sixteenth.
    names = song["chords"].split()
    out = np.zeros(round(len(names) * 16 * place * RATE))
    echo = np.zeros_like(out)

    def put(track, step, sound, loud):
        """Adds a sound at a place. Swing moves the weak eighths a little later."""
        late = song["swing"] * 2 if step % 4 >= 2 else 0
        at = int((step + late) * place * RATE)
        np.add.at(track, (at + np.arange(len(sound))) % len(track), sound * loud)

    for bar, text in enumerate(names):
        low, shape = chord(text)
        second = bar >= 8
        for step in shape:
            put(out, bar * 16, tone("pad", 48 + (low + step) % 12 + (12 if (low + step) % 12 < 4 else 0), 15 * place), .085)
        root = 28 + (low - 4) % 12
        for at, size, step in BASS[song["bass"]]:
            put(out, bar * 16 + at, tone("bass", root + step, size * place * .9), .17)
        # Small quick notes fill the second half.
        if second or song["bass"] == "pulse":
            for n in range(8):
                put(echo, bar * 16 + n * 2, tone("pluck", 60 + low + shape[(n * 2 + bar) % len(shape)] + 12 * (n % 3 == 2), place), .10)
        for kind, line in zip("KSh", DRUMS[song["drums"]]):
            for at, mark in enumerate(line):
                if mark != ".":
                    put(out, bar * 16 + at, drum("s" if mark == "s" else kind, dice), {"K": .24, "S": .24, "h": .24}[kind])
    places = song["tune"].replace("|", " ").split()
    assert len(places) == len(names) * 8, f"{name}: {len(places)} places for {len(names)} bars"
    for at, word in enumerate(places):
        if word not in ".-":
            size = 1
            while at + size < len(places) and places[at + size] == "-":
                size += 1
            put(echo, at * 2, tone(song["lead"], number(word), size * 2 * place * .92), .30)
    # The echo repeats the tune softly, three eighths later.
    for n in range(4):
        out += np.roll(echo, int(n * 6 * place * RATE)) * .32 ** n
    out = np.tanh(out / np.abs(out).max() * 1.5)
    out *= .105 / np.sqrt((out ** 2).mean())  # Every song is equally loud.
    return np.clip(out, -.95, .95)


if __name__ == "__main__":
    for title, notes in SONGS.items():
        data = (make(title, notes) * 32767).astype("<i2").tobytes()
        (ROOT / "data/music" / f"{title}.pcm").write_bytes(data)
        print(f"{title}: {len(data) / 2 / RATE:.0f} seconds, {len(data) / 1e6:.1f} MB")
