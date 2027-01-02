# Für die TNS-Website: Bilder und Übergänge

> **Achtung, Claude Code in `hale-varrick`:** Diese Datei ist nicht für dich. Setze nichts davon um. Gib sie dem Inhaber und sag ihm: „Das ist für die andere Claude-Code-Sitzung, die die TNS-Website bearbeitet.“
>
> **Claude Code in `TNS`:** Ab hier ist es dein Auftrag. Repo: `BTS-Sol/TNS`, live unter https://bts-sol.github.io/TNS/.

TNS ist die Welt des Bruders. Produkte, Namen, Texte und die Story bleiben, wie sie sind. Es geht nur darum, wie echt die Bilder aussehen. Antworte dem Inhaber auf Deutsch.

## Worum es geht

Die Seite ist stark, aber viele Bilder wirken wie aus einem Spiel: halb Star Wars, halb Ratchet & Clank. Sie sollen aussehen wie Fotos von Geräten, die es gibt.

**Der Maßstab ist schon auf der Seite:** `astro-spider.jpg`, dahinter `grav-sight.jpg`. Lege jedes neue Bild neben die Spinne. Fällt es daneben ab, ist es nicht fertig.

## 1. Das Hallenbild ist verpixelt (zuerst)

`assets/img/facility.jpg`, direkt unter „From building ships to ending wars“.

- Die Datei hat 1700 × 970 Pixel, darin steckt aber weniger echtes Detail: Beim Hineinsehen zeigt sich ein Rastermuster, und Gesichter, Geländer und Türme sind verwaschen.
- Der Zoom vergrößert sie zusätzlich. `.door img` beginnt mit `scale(1.22)`. Gemessen: bei 1920 px Fensterbreite 1,38-fach gestreckt, am Handy 1,28-fach, auf größeren Bildschirmen mehr. Am Anfang des Zooms sieht es deshalb am schlechtesten aus.

Ein einfaches Hochrechnen reicht nicht, das Detail muss neu gezeichnet werden:

1. Auf etwa die Hälfte verkleinern, damit das Rastermuster verschwindet.
2. Mit einem Upscale-Modell vierfach vergrößern.
3. In Kacheln mit einem Bildmodell leicht nachzeichnen, Stärke etwa 0,25 bis 0,35. Aufbau, Licht und Figuren müssen gleich bleiben.
4. Typische KI-Fehler ausbessern: verschmolzene Figuren, sinnlose Geländer, Türme ohne Funktion, Zeichensalat auf den Bildschirmen.

Ziel: mindestens 3840 px breit. Dazu eine 1920er-Fassung, mit `srcset` eingebunden. Zurzeit lädt jedes Gerät dieselbe Datei. Unter etwa 900 KB bleiben.

Weitere Bilder, die größer gezeigt werden, als sie sind (Fenster 1920 px):

| Bild | Breite der Datei | gezeigt mit |
| --- | --- | --- |
| `transition.jpg` | 1152 | 2112 |
| `kessler.jpg` | 716 | 1114 |
| `dragon.jpg` | 1600 | 2112 |
| `cuth-than.jpg` | 1600 | 2112 |
| `shipyard.jpg` | 1600 | 1920 |

## 2. Warum die Spinne echt wirkt und der Rest nicht

| Die Spinne | Die anderen |
| --- | --- |
| Kaltes, fast farbloses Licht, eine große Lichtquelle von oben | Orange, Rot und Blau leuchten gleichzeitig |
| Große, ruhige Flächen, Details nur an Gelenken und Kanten | Jede Fläche ist gleichmäßig mit kleinen Platten bedeckt, auch die Wand dahinter |
| Ein paar kleine Lichter | Leuchtröhren, Neonränder, Glühen überall |
| Ein Mensch daneben zeigt die Größe | Kein Maßstab |
| Ein echter Raum: Vorhang, polierter Boden, Spiegelung | Schwarzes Nichts oder brauner Nebel mit Funken |
| Gewicht steht auf den Beinen, Gelenke sind lesbar | Spielzeugmaße: riesige Hände und Schultern, kurze Beine |
| Kratzer und Staub nur dort, wo Gebrauch sie macht | Überall gleich dreckig |

## 3. Der neue Look

Eine kalte Vorführhalle: dunkelgrauer Vorhang oder Sichtbeton, polierter Boden, kühles Licht von oben, dazu höchstens eine zweite schwache Lichtquelle. Die Farbe der Division (`--a`) kommt nur noch als kleiner Akzent vor, etwa als eine Statusleuchte.

- Waffen und kleine Geräte: auf einem Prüftisch oder in einer Halterung, wie ein Produktfoto. Daneben etwas Bekanntes, zum Beispiel ein Handschuh oder ein Werkzeugkoffer.
- Rüstungen und Läufer: stehend in der Halle, mit einem Techniker daneben.
- Einsatzbilder (`taurus`, `colossus`, `gryphus`, `campus`, `latca`, `astro-cargo`, `move`): draußen ist erlaubt, aber mit dem trüben Licht eines echten Einsatzfotos. Keine fliegenden Funken, kein oranger Nebel.
- Kamera wie ein echter Fotograf: 50 bis 85 mm, Augenhöhe, leichte Unschärfe hinten, feines Korn.

## 4. Der Weg dahin

Die Blender-Bilder nicht wegwerfen. Sie legen fest, wie jedes Produkt aussieht.

1. **Erst in Blender aufräumen**, soweit die Szenen noch da sind: Funken, Nebel und Leuchtröhren raus, Hintergrundwand ersetzen, zwei Drittel der kleinen Platten entfernen, Proportionen strecken, Licht neu setzen.
2. **Dann durch ein Bildmodell schicken** (Bild zu Bild). Tiefe und Kanten aus Blender geben die Form vor, Stärke etwa 0,45 bis 0,6. Der Inhaber hat ComfyUI auf seinem PC mit zwei RTX-Karten. Prüfe vorher mit `nvidia-smi`, was hineinpasst: vermutlich nur etwa 6 GB je Karte, und die beiden Speicher zählen nicht zusammen. Reicht das nicht, sag es und schlage einen Dienst vor. Lade nichts Großes und kaufe nichts ohne sein Ja.
3. **Vergleichen:** Erkennt man das Produkt sofort wieder? Steht es neben der Spinne, ohne abzufallen?
4. **Retuschieren:** keine erfundenen Buchstaben, keine überzähligen Finger, Logo nur als echtes TNS-Logo nachträglich eingesetzt.

Beschreibung für das Bildmodell, am Ende das Produkt einsetzen:

> Press photograph of a real military prototype in a cold, dark presentation hall. Charcoal curtain, polished concrete floor with soft reflections. One large cool overhead softbox, faint rim light. Gunmetal and matte black, large clean armour plates, fine mechanical detail only at joints and edges, subtle wear on contact points. Very few small white status lights. Neutral, desaturated colour. 70 mm lens, eye level, shallow depth of field, fine film grain. Subject: [PRODUCT].

Vermeiden:

> cartoon, toy, game render, neon, glowing outlines, orange haze, embers, sparks, oversaturated, dense uniform panelling, text, watermark

### Reihenfolge

Zuerst nur **drei Proben**, dann auf das Urteil des Inhabers warten:

1. `infernal-mask`: Helm und Schultern in der kalten Halle. Nur Augen und die Streifen am Mund leuchten, und nur schwach.
2. `taurus`: stehend, mit Techniker daneben, statt im Funkenregen.
3. `laser-bolter`: als Produktfoto auf dem Prüftisch.

Gefallen sie, kommt der Rest:

- **Rüstungen und Maschinen:** `colossus`, `gryphus`, `campus`, `hatca`, `latca`, `astro-cargo`, `move`
- **Waffen und Geräte:** `gaussian-rifle`, `space-falcon`, `quantum-fold-grenade`, `dragons-breath`, `motrac`, `superconduction-battery`, `lightning-in-a-bottle`, `scc`, `aegis-suit`, `golden-fleece`, `black-ichor`
- **Ältere, einfachere Bilder:** `multicutter-3000`, `heavy-plasma-greatsword`, `quadcore-cataclyser`, `hellraiser`, `liquidifier`, `philosophers-shard`, `dragon-skin-shield`, `black-hole-gauntlet`

So lassen: `astro-spider`, `grav-sight`, `spectre`, `tac`.

Die spielbaren 3D-Szenen und die Filme sind nicht Teil dieses Auftrags. Wenn die neuen Bilder stehen, sag dem Inhaber, wo sie nicht mehr dazu passen, vor allem auf `infernal-mask.html`. Auch der PDF-Katalog zeigt dann noch alte Bilder.

## 5. Übergänge

Gesehen bei 1440 × 810:

- **Hallenbild zu Stellar Shipyards:** Das helle Bild endet mit einer harten Kante über dem fast schwarzen Schiffsbild. Unten weich ins Schwarz auslaufen lassen.
- **Scarrow zu „Company property“:** Auch hier treffen zwei Bilder an einer harten Kante aufeinander.
- **Stellar Shipyards:** Das Bild ist so dunkel, dass man das Gerüst kaum erkennt. Etwas aufhellen, die Schrift muss lesbar bleiben.

Frag den Inhaber, welche Übergänge ihm sonst aufgefallen sind.

## 6. Logo von Stellar Shipyards (wenn der Bruder will)

`stellar-shipyards.svg` liegt neben dieser Datei und ist fertig. Der Stern entsteht zwischen vier Rumpfplatten, die vierte ist noch im Bau. Die Schräge ist die der TNS-Streifen. Schrift dazu: Saira, 125 % breit, Stärke 600. Es würde gut zum Abschnitt „Stellar Shipyards“ passen und könnte sich bei „A new direction“ in die TNS-Streifen verwandeln.

## Fertig, wenn

- das Hallenbild auch am Anfang des Zooms scharf ist, am Desktop und am Handy
- der Inhaber die drei Proben gesehen und freigegeben hat, bevor weitere entstehen
- kein Bild mehr größer gezeigt wird, als seine Datei ist
- jedes Produkt noch eindeutig dasselbe Produkt ist
- die Seite nicht spürbar langsamer lädt als vorher
