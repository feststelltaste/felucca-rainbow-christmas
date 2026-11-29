# Entwickeln am Weihnachtsmodus

Was zu tun ist, um am Weihnachtsmodus weiterzuarbeiten: einrichten, bauen, im Browser ausprobieren, testen, Lieder
dazunehmen, die Anleitung bauen, veröffentlichen. Hinten stehen Bedienung und Bildschirm zum Nachschlagen.

## Worum es geht

Der Weihnachtsmodus macht aus Rainbow mode (`joshbartlettband-web/felucca-rainbow`, darunter `hugelton/Felucca`) ein
Lernspiel für Weihnachtslieder auf dem M-VAVE FM-1. Fast alles, was klingt, die Tasten liest und installiert, ist
Felucca und Rainbow mode; der Weihnachtsmodus sitzt obendrauf:

| Wo | Was |
| --- | --- |
| `firmware/src/kid.c` | das Spiel, hinter `#if KID_XMAS` (oben in der Datei `1`; `KID_XMAS=0` baut wieder Rainbow mode) |
| `firmware/src/midi_control.c` | MIDI-Noten eines Keyboards für das Spiel (`midi_in_down`, `midi_in_held`) |
| `assets/songs/*.txt` | die 20 Lieder; `tools/gen_songs.py` macht daraus `build/gen/xmas_songs.h` |
| `tools/lang/de.py` | die deutschen Wörter des Bildschirms (`WORDS`); Englisch steht direkt in `kid.c` |
| `web/emu/` | die Browser-Version; `xmas_test.mjs` testet den Weihnachtsmodus darin |
| `tools/manual/` | die Kinder-Anleitung (PDF), deutsch und englisch |
| `landing/` | die Website, englisch und unter `de/` deutsch |
| `web/index_pkg.html` | der Installer (englisch, deutsch, japanisch) |
| `.github/workflows/rainbow.yml` | baut, testet und veröffentlicht bei jedem Push |

Sprachen: Deutsch (`--lang de`) und Englisch (der Build ohne `--lang`), jede als eigene Firmware-Datei. Der englische
Build zeigt die Liedtitel aus `title_en`; seine Schrift hat keine Umlaute.

## Einmal einrichten

- **Firmware:** die JieLi-Toolchain (`tools/get_toolchain.sh`, landet in `~/.jieli/toolchain`) und das AC79-SDK
  (`~/fw-AC79_AIoT_SDK`, oder `AC79_SDK=...`). Einzelheiten in `BUILDING.md`.
- **Python** mit Pillow und fontTools. `build.sh` ruft `python3` auf; ist das nicht das richtige, mit
  `PYTHON=/pfad/zu/python3 ./build.sh` das richtige nehmen. Für `tools/midi_song.py` dazu `mido` und `lilypond`.
- **Browser-Version:** Emscripten 3.1.74 in `./emsdk` (von Git ignoriert):
  `git clone https://github.com/emscripten-core/emsdk.git && emsdk/emsdk install 3.1.74 && emsdk/emsdk activate 3.1.74`
- **Node** (für die Tests) und **Chrome oder Edge** (für das PDF der Anleitung).

## Bauen

```
./build.sh --lang de          # deutsche Firmware: build/felucca-de.fwsc
./build.sh                    # englische Firmware: build/felucca.fwsc
```

Die Firmware darf höchstens 581.564 Bytes groß werden (jetzt etwa 560.000); `build.sh` sagt es, wenn nicht.

## Im Browser ausprobieren

Deutsch:

```
KID_LANG=de python3 -c "import sys; sys.path.insert(0, 'tools'); import build; build.generate()"
python3 tools/gen_kid_lang.py de build/gen/kid_lang.c
. emsdk/emsdk_env.sh
EMU_PREVIEW=0 EMU_CFLAGS=-DKID_LANG=1 sh web/emu/build.sh
python3 -m http.server -d build/emu 8790              # dann http://localhost:8790/ öffnen
```

Englisch: `python3 -c "import sys; sys.path.insert(0, 'tools'); import build; build.generate()"`, dann
`EMU_PREVIEW=0 sh web/emu/build.sh`.

## Testen

Nach jeder Änderung, bevor sie committet wird:

```
node web/emu/xmas_test.mjs build/emu/felucca.wasm     # der Weihnachtsmodus (im deutschen und im englischen Build)
python3 tests/gen_songs_test.py                       # das Lied-Format
EMU_CFLAGS=-DKID_XMAS=0 sh web/emu/build.sh && node web/emu/kid_test.mjs build/emu/felucca.wasm   # Rainbow mode
```

Der letzte Test ist nach jeder Änderung an `kid.c` dran: Alles vom Weihnachtsmodus, was außerhalb von
`#if KID_XMAS` landet, macht Rainbow mode kaputt. `tests/run_tests.sh` lässt alles von Felucca mitlaufen.

## Lieder

- Melodien nicht aus dem Kopf: aus der Partitur oder MIDI-Datei des Wikipedia-Artikels mit `tools/midi_song.py`
  (braucht `lilypond` und `mido`), dann jede Datei prüfen. Was von Hand korrigiert ist, steht in ihrer ersten Zeile.
- Nur gemeinfreie Lieder in `assets/songs/`. Geschützte Lieder (etwa Last Christmas, All I Want for Christmas Is
  You, Jingle Bell Rock) kommen nicht ins Repo, auch nicht zum Testen. Eigene Abschriften gehören in
  `assets/songs-private/` (von Git ignoriert, der Build liest sie mit).
- Format: `tools/gen_songs.py` (Takte, Auftakt, Haltebögen `~`, ein Akkord pro Takt).

Ein Lied ist eine Textdatei in `assets/songs/`; `tools/gen_songs.py` macht daraus beim Bauen die C-Tabelle
`build/gen/xmas_songs.h` und prüft Taktsummen, Tonumfang und Akkorde:

```
title: STILLE NACHT          (bis 18 Zeichen, so steht es auf dem Bildschirm)
title_en: SILENT NIGHT       (der Titel im englischen Build)
name: Stille Nacht, heilige Nacht   (der volle Name für die Liederliste in Anleitung und Website)
name_en: Silent Night
meter: 6/8
key: C
bpm: 60
pickup: 0                    (Auftakt in Sechzehnteln)
melody: G4:3 A4:1 G4:2 E4:6 | ...     Ton:Dauer in Sechzehnteln, r = Pause, ~ = Haltebogen
chords: C | C | G7 | C | ...           ein Akkord je Takt, "C G7" teilt den Takt
```

Im Gerät sind das 2 Bytes je Ton und 3 je Akkordwechsel. Sortiert wird nach dem Titel, den der Bildschirm zeigt.

## Die Anleitung (PDF)

Wenn sich ein Knopf, der Bildschirm oder ein Lied ändert, die Anleitung im selben Zug nachziehen: den Text in
`tools/manual/anleitung.html` (deutsch) und `tools/manual/manual_en.html` (englisch), die Bilder in
`tools/manual/shots.mjs`. Gebaut wird jede nach dem Browser-Build ihrer Sprache:

```
python3 tools/manual/make_manual.py               # nach dem deutschen Build: build/manual/Anleitung-Weihnachtsmodus.pdf
python3 tools/manual/make_manual.py --lang en     # nach dem englischen:      build/manual/Manual-Christmas-Mode.pdf
```

Jede Anleitung soll auf drei A4-Seiten passen; das Skript sagt, wie viele es sind. Es legt das PDF,
sechs Bildschirmfotos, die Liederliste und `landing/card.png` auch in die Website.

## Die Website

`landing/index.html` (englisch) und `landing/de/index.html` (deutsch) sind von Hand geschrieben; nur die Liederliste
zwischen `<!--SONGS-->` und `<!--/SONGS-->`, die Bilder und das PDF kommen von `make_manual.py`. Ansehen:
`python3 -m http.server -d landing 8791`. Der Workflow legt die Browser-Version (`webapp/try/`) und den Installer
(`webapp/installer/`) dazu, je Sprache.

## Veröffentlichen

- Jeder Push auf `main` baut alles, testet es und veröffentlicht die Website mit der Browser-Version. Die Firmware
  davon heißt `v1.1.5-xmas`. Ein roter Test veröffentlicht nichts.
- Eine Version für alle wird erst ein Release:

  ```
  tools/release.sh "Was neu ist"
  ```

  Das Skript setzt auf den aktuellen Commit den Tag `xmas-JJJJ-MM-TT-SHA` (das heutige Datum und die Kurz-SHA, etwa
  `xmas-2026-11-29-4f98777`) mit der Notiz und pusht `main` und den Tag. Der Workflow legt daraus das GitHub-Release
  an (englisches und deutsches Paket, beide Anleitungen) und baut die Website neu. Ihre Installer bieten immer das
  neueste Release an, nicht jeden Stand von `main`. Auf dem FM-1 steht unter ABOUT `v1.1.5-xmas` und daneben das
  Baudatum.
- `installer-pin.txt`: eine Lauf-Nummer darin, und die Installer bieten genau diese Firmware an (zum Zurückrollen).

## Das Gerät

- Basis ist Joshs `main` (`ea66197`, 26.11.2026, Felucca 1.1.5 im „field testing“), kein Release.
- Geprüft am 29.11.2026: Der Update-Lader ist Byte für Byte der des Originals (SHA-256 `d71d1b7c…`); der
  Weihnachtsmodus ändert nur `kid.c` und `midi_control.c` und schreibt nirgends in den Flash; die Tests für
  Flash-Chip, Update-Einstieg, Lader, Installer und Speicher sind grün. Christmas mode bleibt aus `firmware/loader/`,
  `fm1_flash_map.h`, `ota.c` und dem USB-Teil heraus.
- **Auf ein FM-1 mit dem Logo unter dem Display (UC25HQ80) nie einen Stand vor `87036bd` (08.11.2026) spielen**: ohne
  die Chip-Korrektur speichert es nichts mehr und nimmt keine Updates mehr an. Joshs früher angepinnter Stand
  `2539ec9` und jede ältere Felucca- oder Rainbow-Version sind deshalb tabu. M-VAVEs Original-Firmware kennt den Chip.
- 29.11.2026: Der deutsche Weihnachtsmodus (`4825ead`, Paket `77919049…`) ist auf ein FM-1 von 2026 aufgespielt und
  läuft. Der Rückweg zur Original-Firmware ist auf so einem Gerät noch nicht ausprobiert; M-VAVEs Paket und
  M-UPGRADE bereithalten.
- Zurück zum vollen Felucca: HOME + SAVE 3 s.

## Offen

- Was die Begleitung bei MELODIE + AKKORD spielt (bisher nichts).
- MIDI-Keyboard: die weite Lage für Akkorde (MIDI-Noten zählen schon, in jeder Oktave).
- Weitere Sprachen; Rainbow-Ballast aus der Firmware nehmen (etwa 60 KB).
- Reservelied: Herbei, o ihr Gläubigen.

## Zum Nachschlagen

### Bedienung

| Regler | normal | ENV-Seite offen | LFO-Seite offen |
| --- | --- | --- | --- |
| SELECT | Lied, A bis Z | | |
| ALGORITHM | MELODIE, MELODIE + BASS, MELODIE + AKKORD, AKKORDE (das Lied beginnt von vorn) | | |
| PRESETS | Instrument (20); der Name 2 s in der Stufenzeile | | |
| KNOB 1 | Tempo 25–150 % (zeigt BPM) | ANSCHLAG | LFO TEMPO |
| KNOB 2 | Lautstärke der Begleitung (−5 … +5) | ABFALL | VIBRATO |
| KNOB 3 | HALL 0–10 | HALTEN | WAH-WAH |
| KNOB 4 | AUSKLANG 0–10 | AUSKLANG (Grundwert) | TREMOLO |
| MASTER | Lautstärke | | |

| Taste | Funktion (LED an, solange es an ist) |
| --- | --- |
| FX | Effekt: ECHO, CHORUS, ECHO + CHORUS, AUS |
| SEL | Buchstaben oder Notenblatt |
| ENV / LFO | Hüllkurven- bzw. LFO-Seite für KNOB 1–4 auf/zu |
| EDIT | ENDLOS: am Liedende kein JA!, sofort wieder von vorn |
| GLO | Metronom (Holzblock auf jedem Schlag, der erste im Takt höher) |
| HOME | kurz: Überraschungs-Instrument; 1 s: Erwachsenen-Menü; mit SAVE 3 s: das volle Felucca |
| SAVE | Blinken im Rhythmus an/aus (kein Rainbow-WRITE) |
| ARP | AKKORD-TASTEN: jede Taste ihr Dreiklang in der Tonart des Lieds |
| SEQ | Begleitung: STREICHER, CHOR, ORGEL, GLOCKEN, KLAVIER, DEIN KLANG, AUS. Bei MELODIE und MELODIE + BASS spielt sie die Akkorde, bei AKKORDE die Melodie, bei MELODIE + AKKORD nichts. Streicher, Chor und Orgel klingen durchgehend und sind darum 14 dB leiser |
| PLAY | Lied vorhören (mit Begleitung, wenn sie an ist) |
| REC | AUFTRITT: einzählen, dann läuft das Lied mit Begleitung im Takt, in Schleife bis REC |
| OCT− / OCT+ | Instrument bis zwei Oktaven tiefer/höher |

### Instrumente

20 auf PRESETS (Engine, Preset, Lautstärke wie beim Rainbow-Freund mit demselben Preset): Klavier (SAMPLE PIANO),
E-Piano (FM6 TINE EP), Orgel (WHEEL FULL ORGAN), Gospel-Orgel (WHEEL GOSPEL), Streicher (ANALOG STRINGS), sanfte
Streicher (ANALOG PWM STR), Harfe (PHYS HARP), Chor (VOICE CHOIR AAH), Kinderchor (TRIO CHIP CHOIR), Flöte (SAMPLE
FLUTE), sanfte Flöte (WHEEL SOFT FLUTE), Trompete (PHASE BRASS), Bläser (ANALOG BRASS), Glocken (PHASE BELL), Celesta
(ANALOG SINE KEY), Glockenspiel (FM6 MARIMBA, eine Oktave höher), Marimba (PHYS MARIMBA), Kalimba (PHYS KALIMBA),
Glitzer (GRAIN SHIMMER), Winterwolke (GRAIN CLOUD PAD). Symbol links (Klaviatur, Pfeifen, Geige, Harfe, Gesicht,
Flöte, Trompete, Glocke, Klangstäbe, Schneeflocke); gleiche Symbole in eigenen Farben.

### Bildschirm

- Oben der Liedtitel (bis 18 Zeichen), darunter der Name der Stufe (MELODIE … AKKORDE).
- Unten rechts, was an ist: roter Punkt (AUFTRITT), kleine Klaviatur (Begleitung), gelber Punkt (ARP-Blinken).
- Ab MELODIE + BASS steht der Akkord unter dem Instrument: groß der Grundton, klein DUR, MOLL oder SEPTIME.
- Links das Instrument als Symbol in seiner Farbe, in der Mitte der Ton zum Spielen groß in seiner Farbe, rechts die
  nächsten zwei. Der Notenbereich steht 4 px unter der Zeile mit der Stufe.
- Unter jedem Ton ein Balken in seiner Farbe, so lang wie der Ton (ohne Lücken), links daneben eine folgende Pause als
  grauer Rahmen. Der Balken läuft von rechts nach links ab: erst der Ton (beim Halten, im Tempo), dann die Pause;
  der leere Teil bleibt als Umriss. Während der Pause leuchtet keine Taste, danach der nächste Ton. Nach dem
  letzten Ton keine Pause.
- Notenblatt (SEL): Violinschlüssel, ein Takt auf einmal, Noten an ihrer Stelle im Takt, gespielte blass, die zu
  spielende farbig; umgeblättert wird am Taktende.
- Unten Fortschritt und die 27 Tasten (F3 bis G5): zu spielende Tasten in ihrer Notenfarbe, gehaltene grau. Ist der
  nächste Ton dieselbe Taste, geht sie 180 ms aus, damit man sieht, dass man nochmal drückt.
