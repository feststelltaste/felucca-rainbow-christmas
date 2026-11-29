# Rainbow mode in German: what the screen says, the friends' and hats' names, and FOLLOW's songs. Same rules as pt.py.
# The notes are C D E F G A H, as German children learn them (SUBS: kid.c's note names with H for B).
DOREMI = False

SUBS = {'"A", "A#", "B"};': '"A", "A#", "H"};'}

PAGE = {   # its page on the site (web/make_lang_page.py)
    'lang': 'de',
    'title': 'Rainbow mode auf Deutsch',
    'lede': 'Ein Musikspielzeug für kleine Hände, jetzt auf Deutsch. Eine kostenlose Firmware, die den M-VAVE FM-1 Synthesizer in etwas verwandelt, das schon kleine Kinder spielen können.',
    'install': 'Auf den FM-1 spielen',
    'note': 'Kein FM-1? Man kann trotzdem spielen, mit den Tasten auf dem Bildschirm oder der Computertastatur. Der Installer und die Browserseite sind noch auf Englisch, aber das Spielzeug spricht Deutsch.',
    'inside': 'Was drin ist',
    'facts': ['Alles auf dem Bildschirm ist auf Deutsch, und die Noten heißen C D E F G A H, wie in der Schule. Jede Taste zeigt ihren Ton groß und in seiner Farbe.', '95 Freunde, jeder mit eigenem Bild, Klang, Himmel und Lieblingsbeat, alle mit deutschen Namen: EINHORN, SCHNEEMANN, SEEPFERDCHEN.', 'FOLGEN lässt die nächste Taste von Weihnachtsliedern leuchten, von Stille Nacht und O Tannenbaum bis Jingle Bells.', 'Für Erwachsene: HOME eine Sekunde halten, dann OCT- oder OCT+ für die Lautstärke, oder KNOB 1 nach links, um die Notenlinien auszublenden. HOME und SAVE 3 Sekunden zusammen halten führt zurück zum Felucca-Synth.'],
    'songs': 'Die Lieder',
    'source': 'Die Noten jedes Liedes stammen aus der Partitur im Wikipedia-Artikel darüber.',
    'footer': 'Kostenlos und quelloffen (GPL-3.0), gebaut auf Felucca von Leo Kuroshita und Hügelton Instruments. Ein Fanprojekt: M-VAVE hat es nicht gemacht und unterstützt es nicht.',
    'try': 'Im Browser ausprobieren',
}

WORDS = {
    # ALGORITHM
    "1 FRIEND": "1 FREUND", "3 FRIENDS": "3 FREUNDE", "STRUM": "HARFE", "ACCORDION": "AKKORDEON", "GUESS": "RATEN",
    "FOLLOW": "FOLGEN", "CHORDS": "AKKORDE", "COPY ME": "MACH NACH",
    # the cards (ALGORITHM turned): up to 3 lines of 17
    "EVERY KEY PLAYS\\nONE NOTE\\nTRY THE KNOBS TOO": "JEDE TASTE\\nSPIELT EINEN TON\\nDREH DIE KNÖPFE",
    "EVERY KEY PLAYS\\nA BIG CHORD\\nFIND MAGIC ONES": "JEDE TASTE\\nSPIELT AKKORDE\\nSUCH DIE ZAUBER",
    "BLACK KEY CHORDS\\nSWEEP THE WHITE\\nKEYS TO STRUM": "SCHWARZ GIBT DEN\\nAKKORD WEISS\\nSTREICHT IHN",
    "HOLD A BLACK KEY\\nPLAY A TUNE ON\\nTHE WHITE KEYS": "HALT SCHWARZ\\nSPIEL DIE MELODIE\\nAUF WEISS",
    "A FRIEND SINGS\\nFIND THE NOTE\\nPLAY HEARS AGAIN": "EIN FREUND SINGT\\nFINDE DEN TON\\nPLAY NOCHMAL",
    "PLAY THE KEY\\nTHAT LIGHTS UP\\nSEQ PICKS A SONG": "DRÜCK DIE TASTE\\nDIE LEUCHTET\\nSELECT NEUES LIED",
    "HOLD ALL THE KEYS\\nTHAT LIGHT UP\\nSEQ PICKS LESSONS": "HALT DIE TASTEN\\nDIE LEUCHTEN\\nSEQ WÄHLT ÜBUNG",
    "LISTEN TO THE\\nFRIEND\\nTHEN PLAY IT BACK": "HÖR GUT ZU\\nUND SPIEL ES NACH",
    # the top row's tricks
    "HICCUP": "SCHLUCKAUF", "BACKWARDS": "RÜCKWÄRTS", "SLEEPY": "MÜDE", "SQUEAKY": "PIEPSIG", "GIANT": "RIESE",
    "FREEZE": "EINFRIEREN",
    # the knobs
    "BIG": "GROSS", "SMALL": "KLEIN", "DAY": "TAG", "SUNSET": "ABEND", "NIGHT": "NACHT", "ECHO": "ECHO",
    "WIGGLE": "WACKELN", "SLOW": "LANGSAM", "WALK": "GEHEN", "FAST": "SCHNELL", "MEDIUM": "MITTEL",
    # the beats
    "DANCE": "TANZ", "MARCH": "MARSCH", "SPOOKY": "GRUSELIG", "TRAIN": "ZUG", "LULLABY": "SCHLAFLIED",
    "HOEDOWN": "COUNTRY", "POLKA": "POLKA", "NO BEAT": "KEIN BEAT",
    # games, secrets, the grown-ups' settings
    "YES!": "JA!", "TUNE": "MELODIE", "TUNE + BASS": "MELODIE + BASS",
    "TUNE + CHORD": "MELODIE + AKKORD", "BAND OFF": "BEGLEITUNG AUS", "VIOLINS": "STREICHER",
    "CHOIR": "CHOR", "PIPE ORGAN": "ORGEL", "BELLS": "GLOCKEN", "GRAND PIANO": "KLAVIER", "YOUR SOUND": "DEIN KLANG",
    "SHOW TIME": "AUFTRITT", "KEY CHORDS": "AKKORD-TASTEN",
    "NO KEY CHORDS": "OHNE AKKORDE", "BLINK ON": "BLINKEN AN", "BLINK OFF": "BLINKEN AUS", "LOOP ON": "ENDLOS AN", "E PIANO": "E-PIANO", "GOSPEL ORGAN": "GOSPEL-ORGEL",
    "SOFT STRINGS": "SANFTE STREICHER", "GOLDEN HARP": "HARFE", "KIDS CHOIR": "KINDERCHOR", "SILVER FLUTE": "FLÖTE",
    "WOOD FLUTE": "SANFTE FLÖTE", "TRUMPET": "TROMPETE", "HORNS": "BLÄSER", "CHURCH BELL": "KIRCHENGLOCKE",
    "WOOD BARS": "MARIMBA", "THUMB PIANO": "KALIMBA", "GLITTER": "GLITZER", "WINTER CLOUD": "WINTERWOLKE", "HALL": "HALL", "RELEASE": "AUSKLANG", "OCTAVE": "OKTAVE",
    "CLICK ON": "METRONOM AN", "CLICK OFF": "METRONOM AUS",
    "ENVELOPE": "HÜLLKURVE", "WOBBLE": "LFO", "ATTACK": "ANSCHLAG", "DECAY": "ABFALL", "SUSTAIN": "HALTEN",
    "LFO SPEED": "LFO TEMPO", "VIBRATO": "VIBRATO", "WAH": "WAH-WAH", "TREMOLO": "TREMOLO", "FX OFF": "EFFEKT AUS",
    "CHORUS": "CHORUS", "ECHO + CHORUS": "ECHO + CHORUS", "BAND VOLUME": "BEGLEITUNG",
    "LOOP OFF": "ENDLOS AUS", "TRY AGAIN": "NOCHMAL", "LISTEN": "HÖR ZU", "YOUR TURN": "DU BIST DRAN", "YAY!": "JUHU!",
    "STAR!": "STERN!", "NEW HAT!": "NEUER HUT!", "NEW FRIEND!": "NEUER FREUND!", "NEW SKY!": "NEUER HIMMEL!",
    "NEW SONG": "NEUES LIED", "NO HAT": "KEIN HUT", "STARS": "STERNE", "LOOK-ALIKES OFF": "DOUBLES AUS",
    "STAFF ON": "NOTEN AN", "STAFF OFF": "NOTEN AUS", "KEY": "TONART",
    "LOOK-ALIKES ON": "DOUBLES AN", "HI!": "HALLO!", "HI": "HALLO", "YOUR NAME": "DEIN NAME",
    "PRESETS  LETTER": "PRESETS  ABC", "ALGORITHM  NEXT": "ALGORITHM  WEITER", "SAVE  KEEP IT": "SAVE  BEHALTEN",
    "HOME  LEAVE IT": "HOME  ZURÜCK", "SPARKLE": "GLITZER", "SPARKLE TUNE": "GLITZER MELODIE", "SPARKLE ALL": "GLITZER ALLES",
    "WRITE": "KOMPONIEREN",
    # chords and lessons
    "MAJOR": "DUR", "MINOR": "MOLL", "SEVEN": "SEPTIME", "NINE": "NONE",
    "C_MAJOR=": "C_DUR=", "F_MAJOR=": "F_DUR=", "G_MAJOR=": "G_DUR=", "A_MINOR=": "A_MOLL=", "G_SEVEN=": "G_SEPTIME=",
    "FIRST CHORDS": "DIE ERSTEN", "POP FOUR": "VIER POP", "SEVENTHS": "SEPTIMEN",
    # the drums' names
    "KICK": "BASSDRUM", "SNARE": "SNARE", "CLAP": "KLATSCHEN", "HI-HAT": "HI-HAT", "OPEN HAT": "HI-HAT OFFEN",
    "RIM": "RAND", "COWBELL": "KUHGLOCKE", "CYMBAL": "BECKEN",
}

NAMES = {   # the friends (and the look-alikes' stand-ins): one line of 13, or two words of 13 and 15 in all
    "DUCKY": "ENTCHEN", "PINK DUCKY": "ROSA ENTCHEN", "COOL DUCKY": "COOLE ENTE", "AXOLOTL": "AXOLOTL",
    "UNICORN": "EINHORN", "GIRAFFE": "GIRAFFE", "GOO": "GLIBBER", "GOOBERT": "GOOBERT", "BLUE PUP": "BLAUER WELPE",
    "RED MONSTER": "ROTES MONSTER", "BLUE MONSTER": "BLAUES MONSTER", "APRIL": "APRIL", "SCISSORS": "SCHERE",
    "GHOST": "GESPENST", "WEB HERO": "NETZHELD", "BUTTERFLY": "SCHMETTERLING", "KITTY": "KÄTZCHEN", "FROG": "FROSCH",
    "ROBOT": "ROBOTER", "RAINBOW": "REGENBOGEN", "PRINCESS DUCKY": "PRINZESSIN", "RED PUP": "ROTER WELPE",
    "YELLOW BIRD": "GELBER VOGEL", "SLIMY": "SCHLEIMI", "BUNNY": "HÄSCHEN", "PANDA": "PANDA", "PENGUIN": "PINGUIN",
    "OWL": "EULE", "BEE": "BIENE", "LADYBUG": "MARIENKÄFER", "DINO": "DINO", "WHALE": "WAL", "OCTOPUS": "KRAKE",
    "FISH": "FISCH", "TURTLE": "SCHILDKRÖTE", "ICE CREAM": "EIS", "CUPCAKE": "TÖRTCHEN", "ROCKET": "RAKETE",
    "STRAWBERRY": "ERDBEERE", "STAR": "STERN", "T-REX": "T-REX", "SKELETON": "SKELETT", "RANCHER": "FARMER",
    "RODEO": "COWBOY", "VACUUM": "STAUBSAUGER", "SPACE HERO": "ASTRONAUT", "BEAT BOT": "BEAT-ROBOTER",
    "TOY DRUM": "TROMMEL", "BONGO": "BONGO", "MONKEY": "AFFE", "ELEPHANT": "ELEFANT", "RACE CAR": "RENNAUTO",
    "JELLYFISH": "QUALLE", "BEAR": "BÄR", "SNOWMAN": "SCHNEEMANN", "CRAB": "KRABBE", "WOLF": "WOLF",
    "CAMEL": "KAMEL", "SCIENTIST": "FORSCHERIN", "FLYTRAP": "FLIEGENFALLE", "SUNFLOWER": "SONNENBLUME",
    "SPIDER MOM": "SPINNENMAMA", "DRAGON DUCK": "DRACHENENTE", "SPIDER GRANDMA": "SPINNENOMA",
    "NIGHT LIGHT": "NACHTLICHT", "GREEN QUEEN": "GRÜNE KÖNIGIN", "KING AXOLOTL": "KÖNIG AXOLOTL",
    "FAIRY MONSTER": "FEENMONSTER", "MORNING GLORY": "WINDE", "GROUCH": "GRIESGRAM", "TIGER CUB": "TIGERBABY",
    "RACCOON": "WASCHBÄR", "GOLDENROD": "GOLDRUTE", "PIANO PAL": "KLAVIER", "FLUTE BIRD": "FLÖTENVOGEL",
    "SAX CAT": "SAXOKATZE", "COW": "KUH", "PIG": "SCHWEINCHEN", "SHEEP": "SCHAF", "SHARK": "HAI",
    "SEAHORSE": "SEEPFERDCHEN", "STARFISH": "SEESTERN", "SNAIL": "SCHNECKE", "CATERPILLAR": "RAUPE",
    "FIREFLY": "GLÜHWÜRMCHEN", "TRICERATOPS": "TRICERATOPS", "STEGOSAURUS": "STEGOSAURUS", "PIZZA": "PIZZA",
    "DONUT": "DONUT", "BANANA": "BANANE", "TRAIN": "ZUG", "FIRE TRUCK": "FEUERWEHR", "SCHOOL BUS": "SCHULBUS",
    "HELICOPTER": "HUBSCHRAUBER", "GOLD DUCKY": "GOLDENTCHEN", "PEACOCK": "PFAU",
    "SPOTTY PUP": "FLECKENWELPE", "FOX": "FUCHS", "FUZZY": "FLAUSCHI", "BIG BLUE": "BLAUER RIESE", "SPIDER": "SPINNE",
    "PUMPKIN": "KÜRBIS", "CHICK": "KÜKEN", "BAT": "FLEDERMAUS", "HORSE": "PFERD", "CACTUS": "KAKTUS",
    "ALIEN": "MARSMENSCH", "RAINBOW MOM": "BUNTE MAMA", "GREEN GRANNY": "GRÜNE OMA", "PIXIE": "KOBOLD",
    "ALLEY CAT": "STRASSENKATZE", "LION CUB": "LÖWENBABY", "SQUIRREL": "EICHHÖRNCHEN",
}

HATS = {"PARTY": "PARTY", "CROWN": "KRONE", "TOP HAT": "ZYLINDER", "BUCKET": "FISCHERHUT", "WIZARD": "ZAUBERER",
        "BEANIE": "MÜTZE", "WESTERN": "COWBOY", "CHEF": "KOCH", "PROPELLER": "PROPELLER", "FLOWERS": "BLUMEN",
        "STAR": "STERN"}

# FOLLOW's songs: Christmas songs (CHRISTMAS.md). O TANNENBAUM and STILLE NACHT are taken note for note from the score in
# their Wikipedia articles (the article's LilyPond rendered to MIDI and its tune read back, tools/wiki_song.py), moved,
# where it says, to fit the keys at OCT 0 (F3 .. G5) with the fewest black keys. The others are written down from the
# tune as it is sung, in C, and still to be checked by ear and against a score.
# FOLLOW's songs' pictures: a friend each (gen_kid_art.py FRIENDS), shown beside the song's name and while it plays,
# so a child who can't read yet knows which song it is (u/jrej); no two the same
SONG_PICS = {
    'STILLE NACHT': 'NIGHT LIGHT',
    'O TANNENBAUM': 'PENGUIN',
    'JINGLE BELLS': 'SNOWMAN',
    'WEIHNACHTSMANN': 'STAR',
    'WE WISH YOU': 'CUPCAKE',
    'JOY TO WORLD': 'GOLD DUCKY',
    'DECK THE HALLS': 'FIREFLY',
}

SOLFA_SONGS = []
SONGS = [
    # Stille Nacht, heilige Nacht (de.wikipedia.org, its score, moved -2)
    ("STILLE NACHT", "G4 A4 G4 E4 G4 A4 G4 E4 D5 CS5 D5 B4 C5 B4 C5 G4 A4 A4 C5 B4 A4 G4 A4 G4 E4 A4 A4 C5 B4 A4 G4 A4 G4 E4 B4 B4 B4 D5 C5 B4 C5 E5 C5 G4 E4 G4 F4 D4 C4"),
    # O Tannenbaum (de.wikipedia.org, its score, moved -7)
    ("O TANNENBAUM", "G3 C4 C4 C4 D4 E4 E4 E4 E4 D4 E4 F4 B3 D4 C4 G4 G4 E4 A4 G4 G4 F4 F4 F4 F4 D4 G4 F4 F4 E4 E4 G3 C4 C4 C4 D4 E4 E4 E4 E4 D4 E4 F4 B3 D4 C4"),
    # Jingle Bells, the chorus (written down, in C)
    ("JINGLE BELLS", "E4 E4 E4 E4 E4 E4 E4 G4 C4 D4 E4 F4 F4 F4 F4 F4 E4 E4 E4 E4 E4 D4 D4 E4 D4 G4 E4 E4 E4 E4 E4 E4 E4 G4 C4 D4 E4 F4 F4 F4 F4 F4 E4 E4 E4 E4 G4 G4 F4 D4 C4"),
    # Morgen kommt der Weihnachtsmann (the tune of Twinkle, Twinkle, written down, in C)
    ("WEIHNACHTSMANN", "C4 C4 G4 G4 A4 A4 G4 F4 F4 E4 E4 D4 D4 C4 G4 G4 F4 F4 E4 E4 D4 G4 G4 F4 F4 E4 E4 D4 C4 C4 G4 G4 A4 A4 G4 F4 F4 E4 E4 D4 D4 C4"),
    # We Wish You a Merry Christmas (the same notes as kid.c's English list)
    ("WE WISH YOU", "G4 C5 C5 D5 C5 B4 A4 A4 A4 D5 D5 E5 D5 C5 B4 G4 G4 E5 E5 F5 E5 D5 C5 A4 G4 G4 A4 D5 B4 C5"),
    # Joy to the World (written down, in C)
    ("JOY TO WORLD", "C5 B4 A4 G4 F4 E4 D4 C4 G4 A4 A4 B4 B4 C5 C5 C5 B4 A4 G4 G4 F4 E4 E4 E4 E4 E4 E4 F4 G4 F4 E4 D4 D4 D4 D4 E4 F4 E4 D4 C4 C5 A4 G4 F4 E4 F4 E4 D4 C4"),
    # Deck the Halls (written down, in C)
    ("DECK THE HALLS", "G4 F4 E4 D4 C4 D4 E4 C4 D4 E4 F4 D4 E4 D4 C4 B3 C4 G4 F4 E4 D4 C4 D4 E4 C4 D4 E4 F4 D4 E4 D4 C4 B3 C4 D4 E4 F4 D4 E4 F4 G4 D4 E4 FS4 G4 A4 B4 C5 B4 A4 G4 G4 F4 E4 D4 C4 D4 E4 C4 A4 A4 A4 A4 G4 F4 E4 D4 C4"),
]
