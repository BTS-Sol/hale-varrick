# Auftrag 02: Logos, Ganymed und mehr Tiefe

Für Claude Code. Vorbereitet von Claude im Chat, zusammen mit dem Inhaber.

`CLAUDE.md` gilt weiter. Englische Texte unten sind fertig, bitte wörtlich übernehmen. Arbeite in drei Schritten, zeige jeden Schritt lokal und pushe erst nach dem Ja des Inhabers.

Die Seite gefällt ihm schon sehr gut. Nichts umbauen, nur ergänzen.

## Schritt 1: Kleine Dinge mit großer Wirkung

### 1.1 Ganymed statt Ceres

Fest entschieden: Der Hauptsitz liegt jetzt auf Ganymed, dem größten Mond des Jupiter. Ceres kommt überall weg: `company.html` (auch in `description` und `og:description`), „At a glance“, `CLAUDE.md`, Kommentare in `render/`. Alte Aufträge in `briefings/` bleiben, wie sie sind.

> Our headquarters are on Ganymede, the largest moon in the solar system. Smaller ones were considered. Jupiter stands in the window, and its radiation saves us a good deal of testing equipment. Gravity is low. Things fall slowly here, which leaves time to take notes.

Der Absatz zur Prosperity bleibt. Das PDF erneuert Claude im Chat, sobald das neue Bild der Halle steht.

### 1.2 Partner mit Logo

Die Logos liegen fertig in `assets/logos/`, Schrift ist in Pfade umgewandelt, Farbe ist `currentColor`:

| Datei | Wofür |
| --- | --- |
| `tns.svg` | Tactical Negotiation Solutions |
| `stellar-shipyards.svg` | TNS, früher |
| `pale-meridian.svg` | Pale Meridian Expeditions |
| `eoos.svg` | Eurasian Office of Orbital Standards |
| `eoos-seal.svg` | Stempel derselben Behörde |

- Im Abschnitt „Partnerships“ auf `index.html` steht jedes Logo über dem Namen, beide gleich hoch und auf einer Linie. Direkt ins HTML schreiben, damit sie die Textfarbe annehmen.
- **Immer einfarbig.** Das Orange von TNS ist unserem zu ähnlich, und unseres ist für die Grenze reserviert.
- Darunter, durch eine Linie getrennt, das Logo der Behörde und dieser Satz:

> The Eurasian Office of Orbital Standards now tests according to our methods. We thank the Office for its confidence. It took some time.

### 1.3 TNS antippen

Ein Tipp auf das TNS-Logo verwandelt es in Stellar Shipyards und nach gut zwei Sekunden zurück. Beide Zeichen haben dieselbe Schräge: Die Streifen schieben sich auseinander und werden zu den Rumpfplatten, der Stern bleibt dazwischen frei. Ruhig und mechanisch, etwa 0,7 Sekunden, kein Federn.

- Es ist ein `<button>`, kein Link. Darunter erscheint so lange: „Formerly Stellar Shipyards. We knew them when they were smaller.“
- Der Platz bleibt gleich, nichts springt. Bei `prefers-reduced-motion` nur ein Wechsel ohne Bewegung.

### 1.4 Das alte Zertifikat

Auf `company.html` beim Absatz zur Prosperity. Ein Formular der Behörde, als echtes HTML gesetzt, leicht warmes Papier, blaugrüne Tinte (`#1F4E5F`), oben rechts `eoos.svg`, unten rechts `eoos-seal.svg` leicht schräg wie gestempelt. Entwurf: Tafel „Die Behörde“ auf der Logo-Leinwand des Inhabers.

Davor ein Satz:

> At the time, the Prosperity held a valid certificate. We have kept it.

**Certificate of orbital conformity**

| | |
| --- | --- |
| Vessel | Prosperity |
| Examined | From the pier |
| Hull | Present |
| Coating | As described by the manufacturer |
| Result | Conforms |
| Inspector | geschwärzt, mit derselben `cut`-Schaltfläche wie überall |

> This certificate remains valid until further notice. Further notice is issued on request.

Wer auf den geschwärzten Namen klickt, bekommt nur hier diese Antwort: „The inspector is no longer with the Office. He has done rather well.“ Wer das sein könnte, wird nirgends erklärt.

### 1.5 Ships under warranty

Auf `index.html` nach „From enquiry to delivery“, als ruhige Tabelle. Am Handy muss sie ohne seitliches Scrollen passen. Keine Jahreszahlen.

**Ships under warranty**

> Some of our deliveries are still in transit, together with the crew.

| Ship | Arrives in | Status |
| --- | --- | --- |
| Patience | 140 years | Still on its way |
| Reasonable Hope | 212 years | Still on its way |
| Second Opinion | 305 years | Still on its way. The destination was a misreading |
| Prior Arrangement | 388 years | Still on its way. Has been overtaken |
| (geschwärzt) | Not stated | Still on its way |

Direkt unter der Tabelle, als kurzer Absatz mit der Überschrift „Second Opinion“:

> She left some six hundred years ago with the best shielding of her time. It performs exactly as stated. Ninety years ago it emerged that the planet she is bound for does not exist. It was an error of observation, made by a company that prefers not to be named. Word has been sent and will reach the crew in about forty years. We are pleased to confirm that the shielding will last until they arrive.

Ganz zum Schluss:

> The warranty covers the entire voyage. Claims are accepted in person.

Die Zahlen passen zusammen, bitte nicht einzeln ändern: Das Schiff fliegt mit rund einem Fünftel der Lichtgeschwindigkeit, und die Nachricht muss es erst einholen.

„Has been overtaken“ spielt auf die Tunnel an, die erst nach der Abreise erschlossen wurden. Nicht erklären.

## Schritt 2: Die Karte zum Mitnehmen

Jedes der sechzehn Materialien bekommt eine kleine Karte als PDF zum Herunterladen, dazu jeder der vier Triads. Hochformat A6, zwei Seiten. Sie soll aussehen, als hinge sie am Werkzeugwagen eines Technikers.

- **Vorderseite:** Nummer, Name, Bild im Moment des Versagens, darunter groß die Grenze mit dem orangen Punkt. Sonst nichts.
- **Rückseite:** Was es ist (ein Satz), die Werte aus dem Katalog, die Kurve, und unten:

> Carry this card where the material is in use. Read it before, rather than after.

- Geschwärztes bleibt geschwärzt, auch im Text des PDF. Die Grenze steht immer da.
- Die Karten entstehen mit einem Skript aus den vorhandenen Daten (`render/cards.py`), nicht von Hand, und liegen in `downloads/cards/`. Ändert sich ein Wert, wird neu erzeugt. Das kommt auch in `CLAUDE.md`.
- Dazu ein PDF mit allen zwanzig Karten, vier auf einer A4-Seite, mit Schnittmarken. Vorder- und Rückseiten müssen beim beidseitigen Druck aufeinanderliegen.
- Im Katalog und auf den Triad-Seiten ein schlichter Link: „Take the limit card (PDF)“.

Zuerst nur `hv-101`, `hv-303` (geheim) und `bulwark` zeigen.

## Schritt 3: Neue Bilder

### 3.1 Die Halle auf Ganymed

`s_hall.py`: Im langen Fenster steht Jupiter, hinter einer Ebene aus Eis und dunklem Gestein. Von Ganymed aus ist er etwa 15-mal so breit wie der Mond von der Erde aus: groß, aber er füllt das Fenster nicht. Feine, blasse Bänder, auf einer Seite im Schatten. Die Prosperity bleibt die Hauptsache. Quer und hochkant.

### 3.2 Die Triads im Einsatz

Die Animation, in der sich die Schichten schließen, ist das Beste an der Seite und bleibt. Besser wird sie nicht durch mehr Glanz, sondern durch das, was danach kommt: Bisher sieht man die Triads nur auf- und zugehen. Man sieht sie nie arbeiten, und nie versagen. Dabei ist genau das der Slogan.

Auf jeder Triad-Seite folgt deshalb nach dem Öffnen eine zweite Szene, bedient wie der Prüfstand: halten, loslassen, Grenze.

| Triad | Was man sieht | Die Grenze |
| --- | --- | --- |
| Bulwark | Ein Schlag trifft, Flinch wird hart. Ein Sägeblatt kommt, Halter stoppt es. Relent knautscht zusammen. Das Ei dahinter bleibt ganz | Der zweite Schlag an derselben Stelle geht durch |
| Mirage | Der Strahl wird zurückgeworfen, Courier leitet die Wärme weg, Composure glüht ruhig | Ein Fingerabdruck auf dem Spiegel leuchtet auf, und dort brennt es durch |
| Hearth | Alles ist still und kalt, dann zwei Sekunden enormes Licht | Der kalte Nebel verschwindet, und der Supraleiter gibt auf |
| Vigil | Zeitraffer einer langen Reise: Strahlung wird dünner, das Zittern verschwindet, die Glasplatte füllt sich | Die Kabine dahinter wird dunkel. Die Platte ist unversehrt |

- Gleicher Raum, gleiche Kamera und gleiches Licht wie die vorhandene Animation, damit beide Szenen ineinander übergehen.
- Zuerst **nur Bulwark**, und davon nur Einzelbilder: Anfang, Treffer, Sägeblatt, Versagen. Erst nach dem Ja des Inhabers ganz rendern, danach die anderen drei.
- Ladezeit: Die zweite Folge lädt erst, wenn jemand sie berührt. Bis dahin steht ein Standbild da.

## Fertig, wenn

- nirgends auf der Website mehr Ceres steht
- `render/check_site.py` ohne Fehler durchläuft, mit den neuen Downloads
- alle Logos scharf und einfarbig sind und am Handy nebeneinander oder untereinander sauber stehen
- die Startseite nicht langsamer lädt als vorher
- `CLAUDE.md` die neuen Teile beschreibt: Ganymed, Logos, Zertifikat, Karten, zweite Szene der Triads
