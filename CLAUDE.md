# Working on Rainbow mode

Read `WRITING.md` before writing anything for Josh: the website, docs, captions, commits, PRs and chat replies.

# Christmas mode

This fork turns Rainbow mode into a Christmas-song learning game for the FM-1. The plan, its decisions and its order of
work are in `CHRISTMAS.md`.

## The manual (PDF)

Whenever a control, the screen or a song changes, update the children's manual too, in the same piece of work:
the text in `tools/manual/anleitung.html` (German, for children), the pictures in `tools/manual/shots.mjs`, and then
build the PDF with `tools/manual/make_manual.py` after the German browser build (the steps are in `CHRISTMAS.md`,
section "Anleitung (PDF)"). Hand over the path of the new PDF.
