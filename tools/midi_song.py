#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""A Christmas mode song (assets/songs/*.txt, tools/gen_songs.py) from a score: its tune with the lengths, its meter
and upbeat, moved to fit the FM-1's keys (F3 .. G5) with the fewest black keys, and simple chords.

  tools/midi_song.py --wiki LANG "Article title" [--block N] OUT.txt      the article's <score> (LilyPond), as MIDI
  tools/midi_song.py --midi FILE.mid [--pickup 16THS] OUT.txt              a MIDI file (e.g. one from Wikimedia Commons)
  options: --title T --title-en T --bpm N --track N --source TEXT --verse BARS

The tune: the top note of the highest part (the track with the highest notes on average, or --track). A note held
across a bar line is cut at it (the toy has no ties). Chords: a bar's notes in every part (the tune alone if it is
the only one), weighed by how long they sound, matched against the key's own chords (I ii iii IV V vi, V7 and V7 of
V); a bar splits in two when its halves fit two chords much better. The upbeat comes from the score's \\partial; a
MIDI file has none, so give --pickup. Needs mido (pip install mido) and, for --wiki, lilypond (tools/wiki_song.py
renders the score). Only for adding songs: the build does not use it. Check every song by ear before it goes in."""
import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import mido

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
NAMES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
SHARP_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
BLACK = {1, 3, 6, 8, 10}
KEY_LO, KEY_HI = 53, 79
QUALITY = {"": (0, 4, 7), "m": (0, 3, 7), "7": (0, 4, 7, 10)}


def score_midi(lang, title, block):
    """the article's block-th <score> rendered to MIDI by lilypond; its \\partial in sixteenths"""
    import wiki_song
    text = wiki_song.wikitext(lang, title)
    scores = re.findall(r"<score([^>]*)>(.*?)</score>", text, re.S)
    if not scores:
        raise SystemExit(f"midi_song: no <score> in {lang}:{title}")
    attrs, body = scores[block]
    src = re.sub(r'\\version\s+"[^"]*"', "", wiki_song.lilypond(attrs, body))   # (any 2.2x reads it)
    m = re.search(r"\\partial\s+(\d+)(\.*)", body)
    pickup = 0
    if m:
        pickup = 16 // int(m[1])
        pickup += pickup // 2 if m[2] else 0
    tmp = Path(tempfile.mkdtemp())
    (tmp / "s.ly").write_text(src, encoding="utf-8")
    subprocess.run(["lilypond", "-s", "-o", str(tmp / "s"), str(tmp / "s.ly")], check=True)
    mids = sorted(tmp.glob("s*.mid*"))
    if not mids:
        raise SystemExit("midi_song: lilypond made no MIDI")
    return mids[0], pickup


def read(path):
    """MIDI -> (ticks a beat, meter (num, den), bpm, key name or None, [tracks: [(start, end, note)]])"""
    mf = mido.MidiFile(path)
    meter, bpm, key, tracks = None, None, None, []
    for tr in mf.tracks:
        t, on, notes = 0, {}, []
        for m in tr:
            t += m.time
            if m.type == "time_signature" and meter is None:
                meter = (m.numerator, m.denominator)
            elif m.type == "set_tempo" and bpm is None:
                bpm = round(mido.tempo2bpm(m.tempo))
            elif m.type == "key_signature" and key is None:
                key = m.key
            elif m.type == "note_on" and m.velocity:
                on.setdefault(m.note, []).append(t)
            elif m.type in ("note_off", "note_on") and on.get(m.note):
                notes.append((on[m.note].pop(0), t, m.note))
        if notes:
            tracks.append(sorted(notes))
    return mf.ticks_per_beat, meter or (4, 4), bpm or 100, key, tracks


def tune_of(tracks, which):
    if which is None:
        which = max((i for i, tr in enumerate(tracks) if len(tr) >= 8), key=lambda i: sum(n for _, _, n in tracks[i])
                    / len(tracks[i]))
    by_start = {}
    for s, e, n in tracks[which]:
        if n > by_start.get(s, (0, 0))[1]:
            by_start[s] = (e, n)
    return [(s, e, n) for s, (e, n) in sorted(by_start.items())]


def best_shift(notes):
    best = None
    for sh in range(-24, 25):
        ns = [n + sh for n in notes]
        if min(ns) < KEY_LO or max(ns) > KEY_HI:
            continue
        cost = (sum(n % 12 in BLACK for n in ns), abs(sh))
        if best is None or cost < best[0]:
            best = (cost, sh)
    if best is None:
        raise SystemExit(f"midi_song: the tune spans {max(notes) - min(notes)} semitones, more than F3 .. G5")
    return best[1]


def key_tonic(key, last):
    """the key's tonic (0 = C) from the file's key signature ("F", "Bb", "Gm"), else the tune's last note"""
    if key:
        k = key[:-1] if key.endswith("m") else key
        for table in (SHARP_NAMES, ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]):
            if k in table:
                return table.index(k)
    return last % 12


def chords_for(tonic, minor):
    """the key's own chords: (name, root pc, pitch classes, bias)"""
    steps = [(0, "m" if minor else ""), (2, "m"), (4, "m"), (5, ""), (7, ""), (9, "m"), (7, "7"), (2, "7")]
    if minor:
        steps = [(0, "m"), (3, ""), (5, "m"), (7, ""), (7, "7"), (8, ""), (10, "")]
    bias = {0: 0.6, 5: 0.35, 7: 0.4}
    out = []
    for st, q in steps:
        r = (tonic + st) % 12
        out.append((NAMES[r] + q, r, {(r + i) % 12 for i in QUALITY[q]}, bias.get(st, 0.0) + (0.1 if q == "7" else 0)))
    return out


def fit(weights, ch):
    _, _, pcs, bias = ch
    tot = sum(weights.values()) or 1.0
    return (sum(w for pc, w in weights.items() if pc in pcs) - 0.7 * sum(w for pc, w in weights.items()
                                                                         if pc not in pcs)) / tot + bias * 0.15


def weights_in(tracks, a, b, shift):
    w = {}
    for tr in tracks:
        for s, e, n in tr:
            o = min(e, b) - max(s, a)
            if o > 0:
                w[(n + shift) % 12] = w.get((n + shift) % 12, 0) + o * (1.5 if n < 60 else 1.0)   # (the bass more)
    return w


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--wiki", nargs=2, metavar=("LANG", "TITLE"))
    src.add_argument("--midi")
    ap.add_argument("out")
    ap.add_argument("--block", type=int, default=0)
    ap.add_argument("--pickup", type=int)
    ap.add_argument("--track", type=int)
    ap.add_argument("--title")
    ap.add_argument("--title-en")
    ap.add_argument("--bpm", type=int)
    ap.add_argument("--source", default="")
    ap.add_argument("--verse", type=int, help="keep only the first N bars (after the upbeat)")
    a = ap.parse_args(argv)
    if a.wiki:
        path, pickup = score_midi(a.wiki[0], a.wiki[1], a.block)
        source = a.source or f"the score in its {a.wiki[0]}.wikipedia.org article"
    else:
        path, pickup = Path(a.midi), 0
        source = a.source or f"the MIDI file {Path(a.midi).name}"
    if a.pickup is not None:
        pickup = a.pickup
    tpb, (num, den), bpm, key, tracks = read(path)
    q = tpb / 4                                           # (a sixteenth in ticks)
    tune = tune_of(tracks, a.track)
    t0 = tune[0][0]
    bar = num * 16 // den
    if a.verse:                                           # (the first verse only, before the key is chosen: later
        tune = [n for n in tune if n[0] < t0 + (pickup + a.verse * bar) * q]   #  verses may sit an octave up)
    sh = best_shift([n for _, _, n in tune])
    events = []                                           # (start, length, note or 0) in sixteenths, rests between
    for i, (s, e, n) in enumerate(tune):
        st = round((s - t0) / q)
        nxt = round((tune[i + 1][0] - t0) / q) if i + 1 < len(tune) else st + max(1, round((e - s) / q))
        ln = max(1, round((e - s) / q))
        if nxt - st - ln >= 2:                            # a rest of an eighth or more
            events += [(st, ln, n + sh), (st + ln, nxt - st - ln, 0)]
        else:
            events.append((st, max(1, nxt - st), n + sh))
    total = events[-1][0] + events[-1][1]
    starts = [0] + ([pickup] if pickup else [])
    while starts[-1] + bar < total:
        starts.append(starts[-1] + bar)
    if a.verse:                                           # (the upbeat, then the verse's bars; the last of them a
        starts = starts[:a.verse + (1 if pickup else 0)]  #  bar less the upbeat)
    bars = []
    for bi, b0 in enumerate(starts):
        b1 = starts[bi + 1] if bi + 1 < len(starts) else (b0 + (bar - pickup if pickup else bar))
        cells = []
        for st, ln, n in events:
            s, e = max(st, b0), min(st + ln, b1)
            if e > s:
                cells.append((s - b0, e - s, n, bool(n) and st + ln > b1))   # (held over the bar line: a tie)
        got = sum(c[1] for c in cells)
        if got < b1 - b0:
            cells.append((got, b1 - b0 - got, 0, False))
        merged = []                                       # (rests side by side: one)
        for c in cells:
            if merged and c[2] == 0 and merged[-1][2] == 0:
                merged[-1] = (merged[-1][0], merged[-1][1] + c[1], 0, False)
            else:
                merged.append(c)
        bars.append((b0, b1, merged))
    # the key: from the file, else the tune's last note
    minor = bool(key and key.endswith("m"))
    tonic = (key_tonic(key, [n for _, _, n in tune][-1]) + sh) % 12
    cands = chords_for(tonic, minor)
    all_tracks = [[(round((s - t0) / q), round((e - t0) / q), n) for s, e, n in tr] for tr in tracks]
    chords = []
    for bi, (b0, b1, _) in enumerate(bars):
        if pickup and bi == 0:
            chords.append("-")
            continue
        w = weights_in(all_tracks, b0, b1, sh)
        one = max(cands, key=lambda c: fit(w, c))
        name = one[0]
        if (b1 - b0) % 2 == 0 and b1 - b0 >= 8:
            m = b0 + (b1 - b0) // 2
            w1, w2 = weights_in(all_tracks, b0, m, sh), weights_in(all_tracks, m, b1, sh)
            c1, c2 = max(cands, key=lambda c: fit(w1, c)), max(cands, key=lambda c: fit(w2, c))
            if c1[0] != c2[0] and fit(w1, c1) + fit(w2, c2) > 2 * fit(w, one) + 0.5:
                name = f"{c1[0]} {c2[0]}"
        chords.append(name)
    if chords and chords[-1] != "-" and " " not in chords[-1]:
        chords[-1] = cands[0][0]                          # (it ends at home)
    if bpm and num % 3 == 0 and den == 8:
        bpm = round(bpm / 1.5)                            # (6/8, 9/8, 12/8: dotted quarters)
    note_name = lambda n: SHARP_NAMES[n % 12].replace("#", "S") + str(n // 12 - 1)
    if bars and bars[-1][2] and bars[-1][2][-1][3]:      # (no tie out of the last bar)
        c = bars[-1][2][-1]
        bars[-1][2][-1] = (c[0], c[1], c[2], False)
    mel = " | ".join(" ".join(f"{'r' if n == 0 else note_name(n)}:{ln}{'~' if tie else ''}" for _, ln, n, tie in cells)
                     for _, _, cells in bars)
    title = a.title or (a.wiki[1] if a.wiki else Path(a.midi).stem).upper()[:18]
    lines = [f"# {a.wiki[1] if a.wiki else title.title()} (public domain). The tune from {source}"
             + (f", moved {sh:+d} to fit the keys with the fewest black keys" if sh else "")
             + "; chords set by tools/midi_song.py.",
             f"title: {title}", f"title_en: {a.title_en or title}", f"meter: {num}/{den}",
             f"key: {NAMES[tonic]}{'m' if minor else ''}", f"bpm: {a.bpm or bpm}"]
    if pickup:
        lines.append(f"pickup: {pickup}")
    lines.append("melody: " + mel)
    lines.append("chords: " + " | ".join(chords))
    text = "\n".join(lines) + "\n"
    import gen_songs
    gen_songs.parse(text, Path(a.out).name)               # (the same checks as the build)
    Path(a.out).write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main(sys.argv[1:])
