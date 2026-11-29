# Christmas mode: Briefing für die Umsetzung

Arbeits-Repo: https://github.com/feststelltaste/felucca-rainbow-christmas (bereits geforkt, hier wird entwickelt).
Fork-Kette: `hugelton/Felucca` → `joshbartlettband-web/felucca-rainbow` (Rainbow mode) → dieses Repo.
Zielgerät: M-VAVE FM-1.
Ziel: Weihnachtslieder lernen und mitspielen. Die Lieder stehen im Mittelpunkt, nicht die Tiere.

Im Repo liegt bereits eine `CLAUDE.md`; dort auf dieses Briefing verweisen, statt Inhalte zu doppeln.

## Ausgangslage im Code

- Der Kindermodus liegt in `firmware/src/kid.c` (ca. 4.100 Zeilen), Einstieg über `felucca.c`.
- `KM_FOLLOW`: Lieder lernen. Die nächste Taste leuchtet, das Lied wartet auf den richtigen Ton.
  Lieder stehen in `KID_SONGS[]` als reine Tonfolge (ein Zeichen je Taste, keine Notenlängen).
- `KM_CHORDS`: Akkord-Lektionen (`KID_LESSONS[]`), genau die leuchtenden Tasten müssen gehalten werden.
- PLAY startet Beat und Bass über Feluccas Sequencer (4 Tracks, Drums auf Track 4).
- Tasten werden als Bitmaske ausgewertet: Taste k spielt MIDI 53 + k, also F3 bis G5 bei OCT 0 (27 Tasten).
- MIDI-In (USB und TRS) existiert in Felucca, erreicht aber die Spiel-Logik in `kid.c` nicht.
- Tests: `web/emu/kid_test.mjs` (Browser-Build per Emscripten), `tests/run_tests.sh`.
- `tools/wiki_song.py` liest Melodien aus Wikipedia-Scores, `tools/gen_kid_lang.py` erzeugt Sprachvarianten.

## Entscheidungen

1. **Lieder im Fokus.** Freunde, Himmel, Hüte, Sterne-Geheimnisse und WRITE entfallen oder werden ausgeblendet.
   Das Display zeigt Liedtitel, Stufe, nächsten Ton bzw. Akkord und eine Mini-Klaviatur.
2. **Mindestens 20 Lieder**, deutsch und international gemischt, alle gemeinfrei (Liste unten).
3. **Vier Stufen pro Lied**, aus denselben Daten erzeugt:
   1. Melodie, eine Taste
   2. Melodie plus Grundton des Akkords, zwei Tasten
   3. Akkorde links, Melodie rechts
   4. Akkorde in beiden Händen
4. **Zwei Betriebsarten:**
   - *Lernen*: wartet auf den richtigen Ton (wie FOLLOW heute).
   - *Play-Along*: Begleitung läuft mit. Zwei Spielmodi: **fortlaufend** in drei Tempi (langsam, mittel,
     Originaltempo) und **wartend** (Begleitung hält an, bis der nächste Ton kommt).
5. **Höchstens etwa 20 Instrumente**, weihnachtlich klingend, überwiegend aus den vorhandenen Freunde-Presets
   übernommen (Wunschliste unten, daraus die 20 besten).
6. **MIDI-Keyboard wird unterstützt.** Damit entfällt jede Anpassung der Tastenbelegung für Akkorde.
   Ohne MIDI-Keyboard werden die Griffe so eng wie möglich in F3 bis G5 gelegt.

## Song-Format (Vorschlag)

Quelle als Textdatei je Lied unter `assets/songs/`, daraus per neuem `tools/gen_songs.py` eine C-Tabelle.

```
title: Stille Nacht
title_en: Silent Night
meter: 6/8
key: C
bpm: 60
melody: G4:3 A4:1 G4:2 E4:6 | ...     # Ton:Dauer in Sechzehnteln, r = Pause
chords: C | C | G7 | C | ...           # ein Symbol je Takt, "C G7" = Wechsel im Takt
```

- Im Flash: 2 Bytes je Melodieton (MIDI-Note, Dauer), 1 Byte je Akkordwechsel plus Position.
- Der Generator prüft: Taktsummen stimmen, Tonumfang passt, jeder Akkord ist bekannt.
- Die vorhandenen vier Weihnachtslieder aus `KID_SONGS[]` werden ins neue Format übernommen.

## Lagen: weit und eng

- **Weit** (MIDI-Keyboard): Akkord links um C3, Melodie rechts in Originallage.
- **Eng** (eigene Tasten): alles in F3 bis G5. Akkord als enger Dreiklang direkt unter dem tiefsten
  Melodieton des Takts; falls kein Platz ist, Grundton plus Terz; falls auch das kollidiert, nur Grundton.
- Der Generator berechnet beide Lagen und markiert je Lied, welche Stufen in der engen Lage voll spielbar sind.
- Umschaltung automatisch bei der ersten eingehenden MIDI-Note, zusätzlich fester Schalter im Menü.

## MIDI in der Spiel-Logik

- Treffererkennung von Tasten-Bitmaske auf MIDI-Notennummern umstellen, Quelle egal (Tasten, USB, TRS).
- Externe Eingabe oktav-tolerant prüfen: Melodieton nach Tonklasse, Akkorde nach Tonklassen-Menge.
- Die LEDs am FM-1 leuchten weiter mit; die Anzeige auf dem Display ist die verbindliche Vorgabe.

## Play-Along

- Begleitung über die Sequencer-Tracks: Bass (Grundton, Quinte), Akkordfläche, Schlagwerk mit Schellen.
- Muster für 4/4, 3/4 und 6/8 nötig (die vorhandenen Beats sind auf 4/4 ausgelegt, bitte prüfen).
- Fortlaufend: Einzähler, dann läuft das Lied durch; richtige Töne im Zeitfenster zählen als Treffer.
- Wartend: Transport hält am Ende jedes Melodietons an und läuft beim richtigen Ton weiter.
- Am Liedende eine kurze Auswertung (Treffer in Prozent) statt Konfetti-Party.

## Instrumente (höchstens etwa 20)

Rainbow hat 95 Freunde plus einen geheimen, jeder mit eigenem Klang (Presets auf Feluccas 13 Engines).
Vorgehen: alle Presets im Emulator durchhören, die etwa 20 passendsten übernehmen, Lücken neu einstellen.
Die Tierbilder entfallen; jedes Instrument bekommt einen Namen und ein kleines Symbol.
Das Symbol steht links im Display. Teilen sich mehrere Instrumente ein Symbol (etwa mehrere Glocken), haben sie
mindestens verschiedene Farben.

Wunschliste nach Gruppen (Engine als Anhaltspunkt):

| Gruppe | Instrumente | Engine |
| --- | --- | --- |
| Glocken | Glockenspiel, Celesta, Spieluhr, Röhrenglocken, Handglocken, Vibraphon, Xylophon, Kirchenglocke | FM6, PHYS (modal) |
| Tasten | Klavier, E-Piano, Cembalo, Kirchenorgel, Harmonium, Akkordeon | SAMPLE, FM6, WHEEL |
| Saiten | Harfe, Zither, Gitarre, Streicher, Pizzicato, Cello | PHYS (Saite), SAMPLE, ANALOG |
| Bläser | Blockflöte, Querflöte, Oboe, Klarinette, Trompete, Posaunenchor, Horn | ANALOG, FM6, TRIO |
| Stimmen | Chor „Ah", Chor „Oh", Kinderchor | VOICE |
| Schlagwerk | Schellen und Pauke (nur in der Begleitung, nicht als Melodieinstrument) | DRUM |

Auswahl am Gerät mit PRESETS. Lautheit wie im Rainbow mode angleichen (siehe RAINBOW.md, Abschnitt
„How loud everything is"). Flash-Bedarf im Blick behalten, besonders bei SAMPLE-Instrumenten.

## Liedliste (Auswahl, mindestens 20 umsetzen)

Deutsch: Stille Nacht · O Tannenbaum · O du fröhliche · Ihr Kinderlein kommet · Alle Jahre wieder ·
Kling, Glöckchen, klingelingeling · Leise rieselt der Schnee · Süßer die Glocken nie klingen ·
Morgen kommt der Weihnachtsmann · Lasst uns froh und munter sein · Morgen, Kinder, wird's was geben ·
Am Weihnachtsbaume die Lichter brennen · Es ist ein Ros entsprungen · Vom Himmel hoch ·
Schneeflöckchen, Weißröckchen · Tochter Zion

International: Jingle Bells · We Wish You a Merry Christmas · Joy to the World · Deck the Halls ·
The First Noel · O Come, All Ye Faithful · Hark! The Herald Angels Sing · Away in a Manger ·
God Rest Ye Merry, Gentlemen · Good King Wenceslas · Angels We Have Heard on High · Il est né, le divin enfant

Melodien sind nach heutigem Stand gemeinfrei; vor einem Release je Lied Komponist und Sterbejahr prüfen.
Harmonisierung selbst setzen (einfache Stufenakkorde), keine fremden Arrangements übernehmen.
Nicht aufnehmen: geschützte Titel wie „In der Weihnachtsbäckerei", „Rudolph", „Feliz Navidad", „Last Christmas".

## Rahmenbedingungen

- Lizenz bleibt GPL-3.0-only; CREDITS.md und LICENSING.md um den neuen Fork ergänzen.
- Build laut BUILDING.md: JieLi-Toolchain (`tools/get_toolchain.sh`), AC79-SDK von Gitee, Linux x86-64 nativ
  oder Docker. Flash-Größe nach jedem Schritt prüfen (`tools/size_fns.py`).
- Rückweg zum vollen Felucca (HOME + SAVE 3 s) und zur Original-Firmware bleibt erhalten.

## Reihenfolge

1. Song-Format, `gen_songs.py`, Validierung, drei Lieder (4/4, 3/4, 6/8) als Probe.
2. Lernmodus Stufe 1 auf das neue Format, Treffererkennung über MIDI-Noten, Test im Emulator.
3. MIDI-In in die Spiel-Logik, weite und enge Lage, Stufen 2 bis 4.
4. Play-Along: Begleitmuster, fortlaufend und wartend, Tempi.
5. Instrumente (Presets sichten, etwa 20 auswählen) und Lautheit, UI ohne Tiere.
6. Restliche Lieder, Tests in `kid_test.mjs` erweitern, Build fürs Gerät.

## Stand und Plan (29.11.2026)

Jeder Meilenstein endet mit etwas, das man im Emulator sieht. Abweichend von der Reihenfolge oben kam der
Bildschirm zuerst.

1. **Weihnachts-Bildschirm** – fertig.
2. **Stufen 2 bis 4** – fertig, dazu Tempo, Vorhören, Notenblatt und Blinken (siehe „Bedienung“).
3. **Begleitung:** SEQ schaltet sie ein; bei jedem richtigen Ton spielt sie den Akkord (sechs Klänge) und ein Bass den
   Grundton, gehalten bis zum nächsten Akkord – fertig für MELODIE und MELODIE + BASS. AUFTRITT auf REC: das Lied
   läuft mit Begleitung im Takt, in Schleife – fertig. Offen: was die Begleitung bei
   MELODIE + AKKORD und AKKORDE macht. Zurückgestellt (vom Nutzer anders gewünscht): ein Play-Along im Takt mit
   Schlagwerk, wartend oder fortlaufend, mit Trefferquote.
4. **Instrumente** – fertig: 20 auf PRESETS (Engine, Preset, Lautstärke wie beim Freund mit demselben Preset):
   Klavier (SAMPLE PIANO), E-Piano (FM6 TINE EP), Orgel (WHEEL FULL ORGAN), Gospel-Orgel (WHEEL GOSPEL), Streicher
   (ANALOG STRINGS), sanfte Streicher (ANALOG PWM STR), Harfe (PHYS HARP), Chor (VOICE CHOIR AAH), Kinderchor (TRIO
   CHIP CHOIR), Flöte (SAMPLE FLUTE), sanfte Flöte (WHEEL SOFT FLUTE), Trompete (PHASE BRASS), Bläser (ANALOG BRASS),
   Glocken (PHASE BELL), Celesta (ANALOG SINE KEY), Glockenspiel (FM6 MARIMBA, eine Oktave höher), Marimba (PHYS MARIMBA), Kalimba
   (PHYS KALIMBA), Glitzer (GRAIN SHIMMER), Winterwolke (GRAIN CLOUD PAD). Symbol links (Klaviatur, Pfeifen, Geige,
   Harfe, Gesicht, Flöte, Trompete, Glocke, Klangstäbe, Schneeflocke); gleiche Symbole in eigenen Farben.
5. **Lieder** – fertig: 20 (A bis Z sortiert), alle aus Partituren oder MIDI-Dateien gelesen oder damit geprüft. Reserve: Herbei o ihr Gläubigen.
6. **MIDI-Keyboard:** MIDI-Noten zählen schon im Spiel (jede Oktave). Offen: die weite Lage für Akkorde.
7. **Fürs Gerät:** deutsche Firmware, alle Tests grün, Sicherheits-Checkliste fürs FM-1 v2. Aufgespielt wird
   erst, wenn der Rettungsweg bereitliegt.
   - Basis ist Joshs `main` (`ea66197`, 26.11.2026), kein Release: es gibt keine Tags, Felucca darunter ist v1.1.5 im
     „field testing“.
   - Geprüft am 29.11.2026: der Update-Lader ist Byte für Byte der des Originals (SHA-256 `d71d1b7c…`); der
     Weihnachtsmodus ändert nur `kid.c` und `midi_control.c` und schreibt nirgends in den Flash; die Tests für
     Flash-Chip, Update-Einstieg, Lader, Installer und Speicher sind grün.
   - **Auf ein FM-1 mit dem Logo unter dem Display (UC25HQ80) nie einen Stand vor `87036bd` (08.11.2026) spielen**:
     ohne die Chip-Korrektur speichert es nichts mehr und nimmt keine Updates mehr an. Joshs früher angepinnter Stand
     `2539ec9` und jede ältere Felucca- oder Rainbow-Version sind deshalb tabu. M-VAVEs Original-Firmware kennt den
     Chip.
   - 29.11.2026: der deutsche Weihnachtsmodus (`2a235c1`, Paket `77919049…`) ist auf das FM-1 v2 des Nutzers
     aufgespielt und läuft. Noch offen: der Rückweg zur Original-Firmware auf diesem Gerät.

Sprache: Deutsch (`--lang de`) und Englisch (der Build ohne `--lang`), jede als eigene Datei. Der englische Build
zeigt die Liedtitel aus `title_en` und sortiert nach ihnen (`tools/gen_songs.py`); seine Schrift hat keine Umlaute.
Die anderen Sprachen sind noch nicht übersetzt, der Workflow baut nur Deutsch dazu (`LANGS: de`).

## Bedienung (Stand jetzt)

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
| SCL (am FM-1 „SEL“) | Buchstaben oder Notenblatt |
| ENV / LFO | Hüllkurven- bzw. LFO-Seite für KNOB 1–4 auf/zu |
| EDIT | ENDLOS: am Liedende kein JA!, sofort wieder von vorn |
| GLO | Metronom (Holzblock auf jedem Schlag, der erste im Takt höher) |
| HOME | kurz: Überraschungs-Instrument; 1 s: Erwachsenen-Menü; mit SAVE 3 s: das volle Felucca |
| SAVE | Blinken im Rhythmus an/aus (kein Rainbow-WRITE) |
| ARP | AKKORD-TASTEN: jede Taste ihr Dreiklang in der Tonart des Lieds |
| SEQ | Begleitung: STREICHER, CHOR, ORGEL, GLOCKEN, KLAVIER, DEIN KLANG, AUS. Bei MELODIE und MELODIE + BASS spielt sie die Akkorde, bei AKKORDE die Melodie, bei MELODIE + AKKORD nichts |
| PLAY | Lied vorhören (mit Begleitung, wenn sie an ist) |
| REC | AUFTRITT: einzählen, dann läuft das Lied mit Begleitung im Takt, in Schleife bis REC |
| OCT− / OCT+ | Instrument bis zwei Oktaven tiefer/höher |

## Bildschirm (Stand jetzt)

- Oben der Liedtitel (bis 18 Zeichen), darunter der Name der Stufe (MELODIE … AKKORDE).
- Unten rechts, was an ist: roter Punkt (AUFTRITT), kleine Klaviatur (Begleitung), gelber Punkt (ARP-Blinken).
- Ab MELODIE + BASS steht der Akkord unter dem Instrument: groß der Grundton, klein DUR, MOLL oder SEPTIME.
- Links das Instrument als Symbol in seiner Farbe, in der Mitte der Ton zum Spielen groß in seiner Farbe, rechts die
  nächsten zwei. Der Notenbereich steht 4 px unter der Zeile mit der Stufe.
- Unter jedem Ton ein Balken in seiner Farbe, so lang wie der Ton (ohne Lücken), links daneben eine folgende Pause als
  grauer Rahmen. Der Balken läuft von rechts nach links ab: erst der Ton (beim Halten, im Tempo), dann die Pause;
  der leere Teil bleibt als Umriss. Während der Pause leuchtet keine Taste, danach der nächste Ton. Nach dem
  letzten Ton keine Pause.
- Notenblatt (SCL): Violinschlüssel, ein Takt auf einmal, Noten an ihrer Stelle im Takt, gespielte blass, die zu
  spielende farbig; umgeblättert wird am Taktende.
- Unten Fortschritt und die 27 Tasten (F3 bis G5): zu spielende Tasten in ihrer Notenfarbe, gehaltene grau. Ist der
  nächste Ton dieselbe Taste, geht sie 180 ms aus, damit man sieht, dass man nochmal drückt.

## Lieder hinzufügen

- Melodien nicht aus dem Kopf: aus der Partitur oder MIDI-Datei des Wikipedia-Artikels mit `tools/midi_song.py`
  (braucht `lilypond` und `mido`), dann jede Datei prüfen. Was von Hand korrigiert ist, steht in ihrer ersten Zeile.
- Nur gemeinfreie Lieder in `assets/songs/`. Geschützte Lieder (etwa Last Christmas, All I Want for Christmas Is
  You, Jingle Bell Rock) kommen nicht ins Repo, auch nicht zum Testen. Eigene Abschriften gehören in
  `assets/songs-private/` (von Git ignoriert, der Build liest sie mit).
- Format: `tools/gen_songs.py` (Takte, Auftakt, Haltebögen `~`, ein Akkord pro Takt).

## Anleitung (PDF)

Zu jedem Meilenstein gibt es eine kindgerechte Anleitung in DIN A4, auf Deutsch und auf Englisch. Die Bilder kommen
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
