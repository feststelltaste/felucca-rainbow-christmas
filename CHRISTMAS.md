# Christmas mode

Der Weihnachtsmodus macht aus Rainbow mode (`joshbartlettband-web/felucca-rainbow`, darunter `hugelton/Felucca`) ein
Lernspiel für Weihnachtslieder auf dem M-VAVE FM-1. Der Code steht in `firmware/src/kid.c` hinter `#if KID_XMAS`
(`KID_XMAS=0` baut wieder Rainbow mode), dazu MIDI-Noten aus `midi_control.c`. Diese Datei beschreibt, wie er sich
bedienen lässt, was der Bildschirm zeigt, wie Lieder und Anleitung entstehen und was beim Gerät zu beachten ist.

Sprachen: Deutsch (`--lang de`) und Englisch (der Build ohne `--lang`), jede als eigene Datei. Der englische Build
zeigt die Liedtitel aus `title_en` und sortiert nach ihnen; seine Schrift hat keine Umlaute. Die anderen Sprachen
von Rainbow mode sind für den Weihnachtsmodus nicht übersetzt, der Workflow baut nur Deutsch dazu (`LANGS: de`).

## Bedienung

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

## Instrumente

20 auf PRESETS (Engine, Preset, Lautstärke wie beim Rainbow-Freund mit demselben Preset): Klavier (SAMPLE PIANO),
E-Piano (FM6 TINE EP), Orgel (WHEEL FULL ORGAN), Gospel-Orgel (WHEEL GOSPEL), Streicher (ANALOG STRINGS), sanfte
Streicher (ANALOG PWM STR), Harfe (PHYS HARP), Chor (VOICE CHOIR AAH), Kinderchor (TRIO CHIP CHOIR), Flöte (SAMPLE
FLUTE), sanfte Flöte (WHEEL SOFT FLUTE), Trompete (PHASE BRASS), Bläser (ANALOG BRASS), Glocken (PHASE BELL), Celesta
(ANALOG SINE KEY), Glockenspiel (FM6 MARIMBA, eine Oktave höher), Marimba (PHYS MARIMBA), Kalimba (PHYS KALIMBA),
Glitzer (GRAIN SHIMMER), Winterwolke (GRAIN CLOUD PAD). Symbol links (Klaviatur, Pfeifen, Geige, Harfe, Gesicht,
Flöte, Trompete, Glocke, Klangstäbe, Schneeflocke); gleiche Symbole in eigenen Farben.

## Bildschirm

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

## Anleitung (PDF)

Zu jeder Änderung an Bedienung, Bildschirm oder Liedern gehört eine kindgerechte Anleitung in DIN A4, auf Deutsch und auf Englisch. Die Bilder kommen
aus dem Browser-Build der jeweiligen Sprache. Deutsch:

```
KID_LANG=de python3 -c "import sys; sys.path.insert(0, 'tools'); import build; build.generate()"
python3 tools/gen_kid_lang.py de build/gen/kid_lang.c
EMU_PREVIEW=0 EMU_CFLAGS=-DKID_LANG=1 sh web/emu/build.sh
python3 tools/manual/make_manual.py          # -> build/manual/Anleitung-Weihnachtsmodus.pdf
```

Englisch:

```
python3 -c "import sys; sys.path.insert(0, 'tools'); import build; build.generate()"
EMU_PREVIEW=0 sh web/emu/build.sh
python3 tools/manual/make_manual.py --lang en          # -> build/manual/Manual-Christmas-Mode.pdf
```

Der Text steht in `tools/manual/anleitung.html` (Englisch: `tools/manual/manual_en.html`), die Bildschirmfotos macht
`tools/manual/shots.mjs`, das PDF druckt Chrome oder Edge ohne Fenster.

`make_manual.py` legt das PDF und sechs Bildschirmfotos auch in die Website (`landing/` für Englisch, `landing/de/` für
Deutsch, dazu `landing/card.png`). Die Seiten selbst sind `landing/index.html` und `landing/de/index.html`.

## Versionen und Releases

Jeder Push auf `main` baut und veröffentlicht die Website mit der Browser-Version (Firmware `v1.1.5-xmas`). Eine
Version für alle wird erst ein Tag `xmas-N`:

```
git tag -a xmas-2 -m "Christmas mode 2: was neu ist"     # die Notiz wird der Text des Releases
git push origin xmas-2
```

Der Workflow baut dann die Firmware als `v1.1.5-xmasN` (so steht es unter ABOUT) und legt das GitHub-Release `xmas-N`
an: englisches und deutsches Paket und beide Anleitungen. Danach baut er die Website neu; ihre Installer bieten das
neueste Release an, nicht jeden Stand von `main`. Erst wenn es noch kein Release gibt, bieten sie den neuesten Build
an. `installer-pin.txt` geht weiterhin vor (eine Lauf-Nummer: genau diese Firmware).

## Gerät und Sicherheit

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
