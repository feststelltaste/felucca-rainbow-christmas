#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Christmas mode's songs: assets/songs/*.txt -> a C table (build/gen/xmas_songs.h).

  tools/gen_songs.py [OUT.h] [--songs DIR]

With the default folder, assets/songs-private/ is read too: songs of your own that stay out of git (its README.md).

A song is a text file of `key: value` lines; a line that starts with a space carries on the one before, and `#` starts
a comment (at the start of a line, or after a space).

  title: STILLE NACHT          what the screen shows (18 letters at most)
  title_en: SILENT NIGHT         the screen in the English build
  name: Stille Nacht, heilige Nacht      (optional) its full name, for the manual's and the site's list of songs
  name_en: Silent Night
  meter: 6/8                   2/4 3/4 4/4 6/8 9/8 12/8 ...
  key: C
  bpm: 60                      the song's own tempo (quarter notes; in 6/8, dotted quarters)
  pickup: 4                    (optional) the upbeat, in sixteenths: the first bar is that long, the last one a bar less
  melody: G4:3 A4:1 G4:2 E4:6 | ...     a note and its length in sixteenths (r: a rest), a bar between |;
                                        G4:4~ | G4:4 a tie: one note held over the bar line
  chords: C | C | G7 | C | ...          a chord a bar (- none); "C G7" splits the bar evenly

Checked: every bar adds up to the meter, every note is on the FM-1's keys at OCT 0 (F3 .. G5), every chord is known,
there is a chord entry for every bar. Any fault stops the build with the file and the bar.

In the table: 2 bytes a note (MIDI note, 0 a rest; length in sixteenths) and 3 bytes a chord change (where it starts,
in sixteenths from the song's start, 2 bytes; root << 4 | quality, XQ_*)."""
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KEY_LO, KEY_HI = 53, 79                     # F3 .. G5: the FM-1's 27 keys at OCT 0 (kid.c: key k plays MIDI 53 + k)
TITLE_MAX = 18                              # the title line at scale 2: 18 letters fit the screen's 240 px
LETTER = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11, "H": 11}
# chord qualities: name, symbol suffix, pitch classes above the root
QUALITIES = [("MAJ", "", (0, 4, 7)), ("MIN", "m", (0, 3, 7)), ("SEVEN", "7", (0, 4, 7, 10)),
             ("MAJ7", "maj7", (0, 4, 7, 11)), ("MIN7", "m7", (0, 3, 7, 10)), ("DIM", "dim", (0, 3, 6)),
             ("SUS4", "sus4", (0, 5, 7)), ("SUS2", "sus2", (0, 2, 7)), ("SIX", "6", (0, 4, 7, 9)),
             ("MIN6", "m6", (0, 3, 7, 9))]
SUFFIX = {s: i for i, (_, s, _) in enumerate(QUALITIES)}
NO_CHORD = 0xFF


class SongError(Exception):
    pass


def read_fields(text):
    fields, last = {}, None
    for raw in text.splitlines():
        line = re.sub(r"(^|\s)#.*", "", raw).rstrip()
        if not line.strip():
            continue
        if line[0].isspace():
            if last is None:
                raise SongError(f"a carried-on line with nothing before it: {raw.strip()!r}")
            fields[last] += " " + line.strip()
            continue
        m = re.fullmatch(r"([a-z_]+):\s*(.*)", line)
        if not m:
            raise SongError(f"not a `key: value` line: {raw.strip()!r}")
        last = m[1]
        if last in fields:
            raise SongError(f"{last}: given twice")
        fields[last] = m[2].strip()
    return fields


def note_number(tok):
    m = re.fullmatch(r"([A-G])(S|#|b)?(-?\d)", tok)
    if not m:
        raise SongError(f"{tok!r} is not a note (C4, FS3, F#3, Bb3)")
    return 12 * (int(m[3]) + 1) + LETTER[m[1]] + {"S": 1, "#": 1, "b": -1, None: 0}[m[2]]


def chord_byte(sym):
    m = re.fullmatch(r"([A-G])(#|b)?(.*)", sym)
    if not m or m[3] not in SUFFIX:
        known = " ".join("C" + s for _, s, _ in QUALITIES)
        raise SongError(f"{sym!r} is not a chord this table knows (the kinds: {known})")
    root = (LETTER[m[1]] + {"#": 1, "b": -1, None: 0}[m[2]]) % 12
    return root << 4 | SUFFIX[m[3]]


def parse(text, name="song"):
    """a song's text -> dict(title, title_en, num, den, bar, pickup, bpm, key, notes [(midi, len)], chords [(at, byte)])"""
    try:
        f = read_fields(text)
        for k in ("title", "meter", "key", "bpm", "melody", "chords"):
            if k not in f:
                raise SongError(f"{k}: missing")
        unknown = set(f) - {"title", "title_en", "name", "name_en", "meter", "key", "bpm", "pickup", "melody", "chords"}
        if unknown:
            raise SongError(f"unknown fields: {', '.join(sorted(unknown))}")
        title = f["title"]
        if len(title) > TITLE_MAX or not re.fullmatch(r"[A-ZÄÖÜ0-9 ,.!'-]+", title):
            raise SongError(f"title {title!r}: capitals, at most {TITLE_MAX} letters")
        m = re.fullmatch(r"(\d+)/(2|4|8|16)", f["meter"])
        if not m:
            raise SongError(f"meter {f['meter']!r}: like 3/4 or 6/8")
        num, den = int(m[1]), int(m[2])
        bar = num * 16 // den
        bpm = int(f["bpm"])
        if not 30 <= bpm <= 240:
            raise SongError(f"bpm {bpm}: 30 .. 240")
        pickup = int(f.get("pickup", "0"))
        if not 0 <= pickup < bar:
            raise SongError(f"pickup {pickup}: shorter than a bar ({bar})")
        chord_byte(f["key"])                                    # (a key is written as its chord: C, Am)

        bars = [b.split() for b in f["melody"].split("|")]
        if bars and not bars[-1]:
            bars.pop()
        notes, at, tie = [], 0, None
        for i, toks in enumerate(bars, 1):
            want = pickup if (i == 1 and pickup) else (bar - pickup if (i == len(bars) and pickup) else bar)
            got = 0
            for t in toks:
                tied = t.endswith("~")
                p, _, d = t.rstrip("~").partition(":")
                if not d.isdigit() or not 1 <= int(d) <= 255:
                    raise SongError(f"bar {i}: {t!r} needs a length in sixteenths (G4:4)")
                n = 0 if p == "r" else note_number(p)
                if n and not KEY_LO <= n <= KEY_HI:
                    raise SongError(f"bar {i}: {p} is off the keys (F3 .. G5)")
                if tie is not None:                          # (the note a tie carries on: one longer note)
                    if n != tie:
                        raise SongError(f"bar {i}: a tie to {p}, not the same note")
                    notes[-1] = (n, notes[-1][1] + int(d))
                    if notes[-1][1] > 255:
                        raise SongError(f"bar {i}: a tied note over 255 sixteenths")
                else:
                    notes.append((n, int(d)))
                tie = n if tied else None
                if tied and not n:
                    raise SongError(f"bar {i}: a rest cannot be tied")
                got += int(d)
            if got != want:
                raise SongError(f"bar {i}: {got} sixteenths, the bar wants {want} ({f['meter']}"
                                + (f", pickup {pickup})" if pickup else ")"))
        if tie is not None:
            raise SongError("melody: it ends on a tie")
        if not any(n for n, _ in notes):
            raise SongError("melody: no notes")

        cbars = [c.split() for c in f["chords"].split("|")]
        if len(cbars) != len(bars):
            raise SongError(f"chords: {len(cbars)} bars, the melody has {len(bars)}")
        chords, start = [], 0
        for i, toks in enumerate(cbars, 1):
            length = pickup if (i == 1 and pickup) else (bar - pickup if (i == len(bars) and pickup) else bar)
            if not toks or length % len(toks):
                raise SongError(f"chords, bar {i}: {len(toks)} chords do not split {length} sixteenths evenly")
            for j, sym in enumerate(toks):
                b = NO_CHORD if sym == "-" else chord_byte(sym)
                if not chords or chords[-1][1] != b:
                    chords.append((start + j * length // len(toks), b))
            start += length
        return {"title": title, "title_en": f.get("title_en", title), "name": f.get("name", title.title()),
                "name_en": f.get("name_en", f.get("title_en", title).title()), "num": num, "den": den, "bar": bar,
                "pickup": pickup, "bpm": bpm, "key": f["key"], "notes": notes, "chords": chords}
    except SongError as e:
        raise SongError(f"{name}: {e}") from None


FONT_BYTE = {"Ä": 0x96, "Ö": 0x97, "Ü": 0x95}          # (kid.c KID_FONT: the umlauts of a translated build)


def c_str(s):
    s = "".join(chr(FONT_BYTE.get(c, ord(c))) for c in s)
    return '"' + "".join(c if 32 <= ord(c) < 127 and c not in '"\\' else "\\%03o" % ord(c) for c in s) + '"'


def c_bytes(vals, per=16):
    rows = [", ".join(str(v) for v in vals[i:i + per]) for i in range(0, len(vals), per)]
    return "\n    " + ",\n    ".join(rows) + "\n"


def header(songs):
    out = ["/* generated by tools/gen_songs.py from assets/songs/*.txt: do not edit */",
           "#ifndef XMAS_SONGS_H", "#define XMAS_SONGS_H", "#include <stdint.h>", "",
           "enum { " + ", ".join(f"XQ_{q}" for q, _, _ in QUALITIES) + ", XQ_COUNT };",
           "#define XQ_NONE 0xFFu                                  /* no chord */",
           "/* each quality's pitch classes above its root, a bit each (bit 0: the root) */",
           "static const uint16_t XQ_PCS[XQ_COUNT] = {"
           + ", ".join("0x%03X" % sum(1 << p for p in pcs) for _, _, pcs in QUALITIES) + "};",
           "static const char *const XQ_NAME[XQ_COUNT] = {"
           + ", ".join(c_str(q) for q, _, _ in QUALITIES) + "};", "",
           "typedef struct {",
           "    const char *title, *title_en;",
           "    uint8_t num, den, bar, pickup, bpm;          /* meter; a bar and the upbeat in sixteenths; tempo */",
           "    uint8_t key;                                  /* its key: root << 4 | XQ_MAJ or XQ_MIN */",
           "    uint16_t n_notes, n_chords;",
           "    const uint8_t *notes;                         /* n_notes x (MIDI note or 0 a rest, length in 16ths) */",
           "    const uint8_t *chords;                        /* n_chords x (start lo, start hi, root << 4 | XQ_*) */",
           "} xs_song_t;", ""]
    for i, s in enumerate(songs):
        out.append(f"static const uint8_t XS_NOTES_{i}[] = {{{c_bytes([v for nd in s['notes'] for v in nd])}}};")
        out.append(f"static const uint8_t XS_CHORDS_{i}[] = {{"
                   f"{c_bytes([v for at, b in s['chords'] for v in (at & 255, at >> 8, b)])}}};")
    out.append("static const xs_song_t XS_SONGS[] = {")
    for i, s in enumerate(songs):
        out.append(f"    {{{c_str(s['title'])}, {c_str(s['title_en'])}, {s['num']}, {s['den']}, {s['bar']}, "
                   f"{s['pickup']}, {s['bpm']}, {chord_byte(s['key'])}, {len(s['notes'])}, {len(s['chords'])}, "
                   f"XS_NOTES_{i}, XS_CHORDS_{i}}},")
    out += ["};", f"#define XS_NSONGS {len(songs)}u", "#endif", ""]
    return "\n".join(out)


PRIVATE = ROOT / "assets" / "songs-private"            # (your own songs: read too, kept out of git, see its README.md)


def load(folder, private=None, english=False):
    """the songs, sorted by the title the toy shows: title (German), or title_en in English (english=True, the
    build without --lang: its font has no umlauts)"""
    files = sorted(Path(folder).glob("*.txt"))
    if private is None and Path(folder).resolve() == (ROOT / "assets" / "songs").resolve():
        private = PRIVATE
    if private and Path(private).is_dir():
        files += sorted(Path(private).glob("*.txt"))
    if not files:
        raise SongError(f"no songs in {folder}")
    songs = [parse(p.read_text(encoding="utf-8"), p.name) for p in files]
    if english:
        for s in songs:
            s["title"], s["title_en"] = s["title_en"], s["title"]
            s["name"], s["name_en"] = s["name_en"], s["name"]
    order = sorted(range(len(songs)), key=lambda i: songs[i]["title"].translate(str.maketrans("ÄÖÜ", "AOU")))
    files, songs = [files[i] for i in order], [songs[i] for i in order]   # (the toy lists them by title, A to Z)
    seen = {}
    for p, s in zip(files, songs):
        if s["title"] in seen:
            raise SongError(f"{p.name}: the title {s['title']!r} is {seen[s['title']]}'s too")
        seen[s["title"]] = p.name
    return songs


def main(argv):
    args, folder = [], ROOT / "assets" / "songs"
    it = iter(argv)
    for a in it:
        if a == "--songs":
            folder = Path(next(it))
        else:
            args.append(a)
    out = Path(args[0]) if args else ROOT / "build" / "gen" / "xmas_songs.h"
    try:
        songs = load(folder, english=os.environ.get("KID_LANG", "en") in ("", "en"))   # (build.py: --lang)
    except SongError as e:
        raise SystemExit(f"gen_songs: {e}")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(header(songs), encoding="utf-8")
    size = sum(2 * len(s["notes"]) + 3 * len(s["chords"]) for s in songs)
    print(f"songs: {len(songs)} ({', '.join(s['title'] for s in songs)}), "
          f"{sum(len(s['notes']) for s in songs)} notes, {size} B of note and chord data -> {out}")


if __name__ == "__main__":
    main(sys.argv[1:])
