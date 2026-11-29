#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""tools/gen_songs.py: the songs in assets/songs/ read, and a broken song stops the build with its bar."""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import gen_songs as g  # noqa: E402

fails = 0


def check(what, ok):
    global fails
    print(f"gen_songs: {what:<72} {'ok' if ok else 'FAIL'}")
    fails += not ok


def refused(text, words):
    try:
        g.parse(text, "t.txt")
    except g.SongError as e:
        return all(w in str(e) for w in words)
    return False


GOOD = """title: TEST
meter: 3/4
key: C
bpm: 90
pickup: 4
melody: G3:4 | C4:4 E4:4 G4:4 | C5:8 r:4 | G4:8
chords: - | C | F G7 | C
"""

songs = g.load(g.ROOT / "assets" / "songs")
check(f"assets/songs: {len(songs)} songs read", len(songs) >= 3)
titles = [s["title"].translate(str.maketrans("ÄÖÜ", "AOU")) for s in songs]
check("in the order the toy lists them: by title, A to Z", titles == sorted(titles))
en = g.load(g.ROOT / "assets" / "songs", english=True)
check("in English: the titles from title_en, A to Z, no umlaut (its font has none)",
      [s["title"] for s in en] == sorted(s["title"] for s in en) and not any(set("ÄÖÜ") & set(s["title"]) for s in en))
check("4/4, 3/4 and 6/8 among them", {"4/4", "3/4", "6/8"} <= {f"{s['num']}/{s['den']}" for s in songs})
s = g.parse(GOOD)
check("a pickup: the first bar 4, the last bar 8 (3/4)", s["pickup"] == 4 and s["notes"][-1] == (67, 8))
check("a rest is note 0", (0, 4) in s["notes"])
check("chords: none, then C at 4, F at 16, G7 at 22, C at 28",
      s["chords"] == [(0, 0xFF), (4, 0x00), (16, 0x50), (22, 0x72), (28, 0x00)])
check("a bar too long is refused, with its number",
      refused(GOOD.replace("C4:4 E4:4 G4:4", "C4:4 E4:4 G4:8"), ["bar 2", "16 sixteenths", "wants 12"]))
check("a note off the keys (A5) is refused", refused(GOOD.replace("C5:8", "A5:8"), ["bar 3", "off the keys"]))
check("an unknown chord is refused", refused(GOOD.replace("F G7", "F Gx9"), ["'Gx9'"]))
check("a chord line with a bar missing is refused", refused(GOOD.replace("| C\n", "\n"), ["3 bars", "has 4"]))
check("chords that do not split a bar evenly are refused",
      refused(GOOD.replace("F G7", "F G7 C7 D Am"), ["bar 3", "evenly"]))
check("a title over 18 letters is refused", refused(GOOD.replace("TEST", "A MUCH TOO LONG TITLE"), ["title"]))
t = g.parse(GOOD.replace("C5:8 r:4 | G4:8", "C5:8 G4:4~ | G4:8"))
check("a tie (G4:4~ | G4:8): one note of 12 over the bar line", t["notes"][-1] == (67, 12) and len(t["notes"]) == 6)
check("a tie to another note is refused", refused(GOOD.replace("C5:8 r:4 | G4:8", "C5:8 A4:4~ | G4:8"), ["tie"]))
check("F#4 and Bb3 read as notes", g.note_number("F#4") == 66 and g.note_number("Bb3") == 58)
with tempfile.TemporaryDirectory() as tmp:                 # assets/songs-private/: read too, in the A to Z order
    (Path(tmp) / "mine.txt").write_text(GOOD.replace("TEST", "AAA MINE"), encoding="utf-8")
    both = g.load(g.ROOT / "assets" / "songs", private=tmp)
    check("a private song (assets/songs-private/) is read too, in its place A to Z",
          len(both) == len(g.load(g.ROOT / "assets" / "songs", private="/nonexistent")) + 1 and both[0]["title"] == "AAA MINE")
check("the table builds", "XS_NSONGS 3u" in g.header(songs[:3]))
sys.exit(1 if fails else 0)
