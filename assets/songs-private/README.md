# Eigene Lieder (privat)

Lieder in diesem Ordner liest der Build genauso wie die aus `assets/songs/` und sortiert sie mit ein (A bis Z).
Git ignoriert alles hier außer dieser Datei. Die Lieder landen also nicht auf GitHub und nicht auf der Seite, die
der Workflow veröffentlicht. Sie stecken nur in Firmware und Browser-Version, die du selbst baust.

Gedacht für Lieder, die du für dich selbst aus deinen eigenen Noten abschreibst. Eine Firmware mit geschützten
Liedern bitte nicht weitergeben.

Eine Datei pro Lied, Endung `.txt`, im selben Format wie in `assets/songs/` (Beispiele dort; alle Regeln stehen oben
in `tools/gen_songs.py`):

```
title: MEIN LIED              # höchstens 14 Zeichen, Großbuchstaben
title_en: MY SONG
meter: 4/4
key: C
bpm: 120
pickup: 4                     # nur bei Auftakt: seine Länge in Sechzehnteln
melody: G4:4 | C5:4 C5:2 D5:2 E5:8 | ...     # Ton:Länge in Sechzehnteln (r = Pause), | trennt Takte
chords: - | C | ...                          # ein Akkord pro Takt, "C G7" teilt den Takt
```

Töne von F3 bis G5 (die Tasten des FM-1). Läuft ein Takt nicht auf oder ist ein Akkord unbekannt, bricht der Build
ab und nennt Datei und Takt.
