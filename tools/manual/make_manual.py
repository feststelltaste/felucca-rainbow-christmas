#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Christmas mode's manual, an A4 PDF for children, in German (tools/manual/anleitung.html) or English
(tools/manual/manual_en.html), with pictures of the browser build's screen (tools/manual/shots.mjs), printed by Chrome
or Edge without a window.

  tools/manual/make_manual.py [--lang de|en] [build/emu/felucca.wasm] [OUT.pdf]
      (default: German, build/manual/Anleitung-Weihnachtsmodus.pdf; English: build/manual/Manual-Christmas-Mode.pdf;
       without OUT, the PDF and pictures of the screen go to the site too: landing/ for English, landing/de/)

Needs node, Pillow, and Chrome or Edge (CHROME=path; on WSL the Windows one is found). Run after the browser build in
that language (German: web/emu/build.sh with KID_LANG=de, as DEVELOPING.md says; English: the plain build), so the
screen speaks the manual's language."""
import datetime
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import gen_songs  # noqa: E402

CANDIDATES = ["/mnt/c/Program Files/Google/Chrome/Application/chrome.exe",
              "/mnt/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
              "google-chrome", "chromium", "chromium-browser", "msedge"]


def browser():
    for c in [os.environ.get("CHROME")] + CANDIDATES:
        if c and (Path(c).exists() or shutil.which(c)):
            return c
    raise SystemExit("make_manual: no Chrome or Edge (set CHROME)")


def win_path(p, exe):                   # (a Windows browser on WSL wants Windows paths)
    if exe.startswith("/mnt/"):
        return subprocess.check_output(["wslpath", "-w", str(p)], text=True).strip()
    return str(p)


GROUPS = {   # the manual's groups of controls on the FM-1 (web/emu/index.html's wide layout, 1000 x 624), their colours
    "left": ((48, 30, 272, 248), (47, 111, 214)),       # MASTER SELECT PRESETS ALGORITHM
    "top": ((556, 30, 978, 132), (31, 154, 90)),        # KNOB 1 .. 4
    "row1": ((574, 166, 964, 228), (224, 123, 26)),     # FX SCL ENV LFO EDIT GLO
    "row2": ((574, 229, 964, 292), (138, 79, 200)),     # HOME SAVE ARP SEQ PLAY REC
    "oct": ((50, 250, 270, 300), (210, 59, 59)),        # OCT- OCT+
}


LANGS = {   # each manual: its page, its PDF, the song its pictures show, the date
    "de": ("anleitung.html", "Anleitung-Weihnachtsmodus.pdf", "STILLE NACHT", "%d.%m.%Y"),
    "en": ("manual_en.html", "Manual-Christmas-Mode.pdf", "SILENT NIGHT", "%d %B %Y"),
}


SITE_SHOTS = ["start", "hold", "level4", "sheet", "listen", "done"]   # (the site's pictures, landing/screens/)


def song_list(songs):
    """the songs by their full names, A to Z (umlauts as their vowels), as a list"""
    key = lambda n: n.lower().translate(str.maketrans({"ä": "a", "ö": "o", "ü": "u", "ß": "ss", "'": ""}))
    import html as h
    return ('<ul class="songs">' + "".join(f"<li>{h.escape(n)}</li>" for n in sorted((s["name"] for s in songs), key=key))
            + "</ul>")


def panel(work, exe, lang):
    """the FM-1 as the browser version draws it, each group of controls in its colour and the Christmas screen in its
    display: work/panel.png, and a copy in docs/manual/fm1_panel.png"""
    from PIL import ImageDraw
    page = work / "panel_page.html"
    html = (ROOT / "web" / "emu" / "index.html").read_text(encoding="utf-8")
    html = html.replace('"FX", "SCL", "ENV"', '"FX", "SEL", "ENV"')   # (the FM-1's own label on that key)
    page.write_text(html.replace("</head>", "<style>#start, .keys, footer { display: none !important; } "
                                 "body { background: #ffffff !important; }</style></head>", 1), encoding="utf-8")
    raw = work / "panel_raw.png"
    subprocess.run([exe, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=1200,760",
                    "--virtual-time-budget=3000", f"--screenshot={win_path(raw, exe)}",
                    "file:///" + win_path(page, exe).replace("\\", "/")], check=True, capture_output=True)
    im = Image.open(raw).convert("RGB")
    px = im.load()
    dark = [(x, y) for y in range(0, im.height, 2) for x in range(0, im.width, 2) if max(px[x, y]) < 60]
    x0, y0 = min(p[0] for p in dark), min(p[1] for p in dark)
    k = (max(p[0] for p in dark) - x0) / 1000.0           # (the device's drawing: 1000 wide)
    screen = Image.open(work / "start.png").convert("RGB").resize((round(256 * k), round(256 * k)))
    im.paste(screen, (round(x0 + 292 * k), round(y0 + 44 * k)))
    box = (max(0, x0 - 16), max(0, y0 - 16), min(im.width, round(x0 + 1016 * k)), min(im.height, round(y0 + 640 * k)))
    im.crop(box).save(work / "panel_plain.png")          # (the site's picture: no frames, the site does not explain them)
    d = ImageDraw.Draw(im)
    for (a, b, c, e), col in GROUPS.values():
        d.rounded_rectangle([x0 + a * k, y0 + b * k, x0 + c * k, y0 + e * k], radius=14, outline=col, width=6)
    im = im.crop(box)
    im.save(work / "panel.png")
    if lang == "de":                                      # (the repo's picture: the German screen)
        (ROOT / "docs" / "manual").mkdir(parents=True, exist_ok=True)
        im.save(ROOT / "docs" / "manual" / "fm1_panel.png")


def main(argv):
    lang = "de"
    if argv[:1] == ["--lang"]:
        lang, argv = argv[1], argv[2:]
    if lang not in LANGS:
        raise SystemExit(f"make_manual: --lang {' or '.join(LANGS)}, not {lang}")
    src, pdf, song, date = LANGS[lang]
    wasm = Path(argv[0]) if argv else ROOT / "build" / "emu" / "felucca.wasm"
    out = Path(argv[1]) if len(argv) > 1 else ROOT / "build" / "manual" / pdf
    work = ROOT / "build" / "manual" / lang               # (the pictures and the page, a folder per language)
    work.mkdir(parents=True, exist_ok=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["node", str(ROOT / "tools" / "manual" / "shots.mjs"), str(wasm), str(work), song], check=True)
    for ppm in work.glob("*.ppm"):
        Image.open(ppm).resize((480, 480), Image.NEAREST).save(ppm.with_suffix(".png"))
        ppm.unlink()
    songs = gen_songs.load(ROOT / "assets" / "songs", english=lang == "en")
    commit = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True,
                            text=True).stdout.strip() or "?"
    html = (ROOT / "tools" / "manual" / src).read_text(encoding="utf-8")
    html = html.replace("@DATE@", datetime.date.today().strftime(date)).replace("@COMMIT@", commit)
    html = html.replace("@SONGS@", song_list(songs))
    page = work / src
    page.write_text(html, encoding="utf-8")
    exe = browser()
    panel(work, exe, lang)
    pdf_arg = win_path(out, exe)
    url = "file:///" + win_path(page, exe).replace("\\", "/")
    subprocess.run([exe, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf_arg}",
                    url], check=True, capture_output=True)
    if not out.exists():
        raise SystemExit(f"make_manual: no PDF from {exe}")
    if len(argv) < 2:                                     # (the site's copy: the PDF and pictures of the screen, landing/)
        site = ROOT / "landing" / ("" if lang == "en" else lang)
        (site / "screens").mkdir(parents=True, exist_ok=True)
        shutil.copyfile(out, site / pdf)
        index = site / "index.html"                      # (the site's list of songs, between <!--SONGS--> and <!--/SONGS-->)
        page_s = index.read_text(encoding="utf-8")
        page_s = re.sub(r"<!--SONGS-->.*?<!--/SONGS-->", lambda m: "<!--SONGS-->" + song_list(songs) + "<!--/SONGS-->",
                        page_s, flags=re.S)
        index.write_text(page_s, encoding="utf-8")
        for name in SITE_SHOTS:
            Image.open(work / f"{name}.png").save(site / "screens" / f"{name}.png", optimize=True)
        if lang == "en":                                  # (the link's preview card: the FM-1, 1200 x 630)
            card = Image.new("RGB", (1200, 630), (14, 22, 46))
            im = Image.open(work / "panel_plain.png").convert("RGB")
            im.thumbnail((1140, 590))
            card.paste(im, ((1200 - im.width) // 2, (630 - im.height) // 2))
            card.save(ROOT / "landing" / "card.png", optimize=True)
    pages = out.read_bytes().count(b"/Type /Page") - out.read_bytes().count(b"/Type /Pages")   # (the real pages)
    print(f"manual: {out} ({out.stat().st_size // 1024} KB, {pages} pages of A4)")


if __name__ == "__main__":
    main(sys.argv[1:])
