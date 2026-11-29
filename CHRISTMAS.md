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

Fertig: Build, Tests und Emulator laufen lokal. Song-Format (`assets/songs/`), `tools/gen_songs.py` mit Prüfung,
6 Lieder; FOLGEN spielt sie und zählt Treffer über die MIDI-Note.

Jeder Meilenstein endet mit etwas, das man im Emulator sieht. Abweichend von der Reihenfolge oben kommt der
Bildschirm zuerst und das MIDI-Keyboard später.

1. **Weihnachts-Bildschirm:** beim Einschalten sofort das Lernspiel. Liedtitel, Stufe, nächster Ton groß,
   Mini-Klaviatur mit leuchtender Taste, Fortschritt. Keine Tiere, kein Himmel. SELECT wählt das Lied,
   ALGORITHM die Stufe.
2. **Stufen 2 bis 4:** Melodie plus Grundton, Akkord links plus Melodie, Akkorde beidhändig. Das Display zeigt
   den Akkordnamen.
3. **Play-Along:** PLAY startet die Begleitung (Bass, Akkorde, Schellen), wartend oder fortlaufend in drei Tempi.
   Am Ende die Trefferquote.
4. **Instrumente:** etwa 20 weihnachtliche Klänge auf PRESETS, mit Namen.
5. **20 und mehr Lieder:** die ganze Liste, gegen Partituren geprüft, sinnvoll sortiert.
6. **MIDI-Keyboard:** externe Eingabe, weite Lage.
7. **Fürs Gerät:** deutsche Firmware, alle Tests grün, Sicherheits-Checkliste fürs FM-1 v2. Aufgespielt wird
   erst, wenn der Rettungsweg bereitliegt.

Sprache: erst Deutsch (`--lang de`). Englisch kommt später dazu; die Lieder haben schon `title_en`.

Bekannte Altfehler (schon in `ea66197`, nicht vom Christmas mode): `tests/run_tests.sh` meldet
`fm1_alnk0_irq` 25 % über dem Budget in `tests/target_budget.txt`, und `emu_test.mjs` findet den Emulator
ab dem ersten Sample anders als den nativen Build (hier gcc 13 statt clang). Beide stehen noch offen.

## Anleitung (PDF)

Zu jedem Meilenstein gibt es eine kindgerechte Anleitung in DIN A4. Die Bilder kommen aus dem deutschen Browser-Build:

```
KID_LANG=de python3 -c "import sys; sys.path.insert(0, 'tools'); import build; build.generate()"
python3 tools/gen_kid_lang.py de build/gen/kid_lang.c
EMU_PREVIEW=0 EMU_CFLAGS=-DKID_LANG=1 sh web/emu/build.sh
python3 tools/manual/make_manual.py          # -> build/manual/Anleitung-Weihnachtsmodus.pdf
```

Der Text steht in `tools/manual/anleitung.html`, die Bildschirmfotos macht `tools/manual/shots.mjs`, das PDF druckt
Chrome oder Edge ohne Fenster.
