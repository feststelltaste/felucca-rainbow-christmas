# Working on Rainbow mode

Read `WRITING.md` before writing anything for Josh: the website, docs, captions, commits, PRs and chat replies.

# Christmas mode

This fork turns Rainbow mode into a Christmas-song learning game for the FM-1. `DEVELOPING.md` is the developer's guide
(German, for the user): setup, building, the emulator, tests, songs, the manual, the site, releases, the device's safety
notes, and the controls and screen for reference. Read it first, and keep it current: its steps, "Offen", "Bedienung" and
"Bildschirm".

## How we work here

- This is the user's own fork: commit straight to `main`, no branches or pull requests. Ask before every push: a push
  to `main` runs the `rainbow` workflow, and that publishes the GitHub Pages site.
- Commit after every change, each on its own, as soon as it builds and its tests pass; don't let changes pile up.
- Talk to the user in German. The toy speaks German (`--lang de`) and English (the plain build); both are tested.
- Never put firmware on the user's FM-1 yourself: the user installs. It is a 2026 unit (logo under the display, UCUN
  UC25HQ80 flash); Christmas mode runs on it since 29.11.2026. Never offer it a build from before `87036bd`.
  Everything is tried in the browser emulator first. Christmas mode stays out of `firmware/loader/`,
  `fm1_flash_map.h`, `ota.c` and the USB setup.
- Each change ends in something the user can see in the emulator, with a screenshot, tests green, a commit, and
  the manual updated (below).
- Songs: only public-domain ones in the repo, read from a score with `tools/midi_song.py`, not written from memory.
  No protected songs, not even for a test; the user's own copies go in `assets/songs-private/`.

## Building and testing here

- Python: `build.sh` runs `python3` under `sh`, which may not be the Python that has Pillow and fontTools; point it at
  the right one with `PYTHON=/path/to/python3 ./build.sh` (here: the Anaconda one).
- Emscripten lives in `./emsdk` (ignored by git): `. emsdk/emsdk_env.sh` before `web/emu/build.sh`.
- The German browser build is the one to look at (the steps are in `DEVELOPING.md`, "Im Browser ausprobieren"); serve it
  with `python3 -m http.server -d build/emu 8790` and the user opens http://localhost:8790/.
- `web/emu/xmas_test.mjs` checks Christmas mode; `tests/run_tests.sh` also runs Rainbow mode's own tests on a
  `KID_XMAS=0` build. After every change to `kid.c`, build that one too (`EMU_CFLAGS=-DKID_XMAS=0 sh web/emu/build.sh`,
  then `node web/emu/kid_test.mjs build/emu/felucca.wasm`): anything of Christmas mode's outside `#if KID_XMAS` breaks it.

## The manual (PDF)

Whenever a control, the screen or a song changes, update the children's manual too, in the same piece of work:
the text in `tools/manual/anleitung.html` (German, for children) and `tools/manual/manual_en.html` (the same in
English), the pictures in `tools/manual/shots.mjs`, and then build both PDFs with `tools/manual/make_manual.py`, each
after the browser build in its language (`--lang en` after the plain build; the steps are in `DEVELOPING.md`, section
"Die Anleitung (PDF)"). Hand over the paths of the new PDFs.
