#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Christmas mode's manual, an A4 PDF for children (German): tools/manual/anleitung.html with pictures of the browser
build's screen (tools/manual/shots.mjs), printed by Chrome or Edge without a window.

  tools/manual/make_manual.py [build/emu/felucca.wasm] [OUT.pdf]      (default: build/manual/Anleitung-Weihnachtsmodus.pdf)

Needs node, Pillow, and Chrome or Edge (CHROME=path; on WSL the Windows one is found). Run after the German browser
build (web/emu/build.sh with KID_LANG=de, as CLAUDE.md's workflow does), so the screen speaks German."""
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


def main(argv):
    wasm = Path(argv[0]) if argv else ROOT / "build" / "emu" / "felucca.wasm"
    out = Path(argv[1]) if len(argv) > 1 else ROOT / "build" / "manual" / "Anleitung-Weihnachtsmodus.pdf"
    work = out.parent
    work.mkdir(parents=True, exist_ok=True)
    subprocess.run(["node", str(ROOT / "tools" / "manual" / "shots.mjs"), str(wasm), str(work)], check=True)
    for ppm in work.glob("*.ppm"):
        Image.open(ppm).resize((480, 480), Image.NEAREST).save(ppm.with_suffix(".png"))
        ppm.unlink()
    songs = gen_songs.load(ROOT / "assets" / "songs")
    commit = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True,
                            text=True).stdout.strip() or "?"
    html = (ROOT / "tools" / "manual" / "anleitung.html").read_text(encoding="utf-8")
    html = html.replace("@DATE@", datetime.date.today().strftime("%d.%m.%Y")).replace("@COMMIT@", commit)
    html = html.replace("@SONGS@", ", ".join(s["title"].title() for s in songs) + f" ({len(songs)} Lieder)")
    page = work / "anleitung.html"
    page.write_text(html, encoding="utf-8")
    exe = browser()
    pdf_arg = win_path(out, exe)
    url = "file:///" + win_path(page, exe).replace("\\", "/")
    subprocess.run([exe, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf_arg}",
                    url], check=True, capture_output=True)
    if not out.exists():
        raise SystemExit(f"make_manual: no PDF from {exe}")
    print(f"manual: {out} ({out.stat().st_size // 1024} KB, {len(re.findall(r'class=\"page', html))} pages)")


if __name__ == "__main__":
    main(sys.argv[1:])
