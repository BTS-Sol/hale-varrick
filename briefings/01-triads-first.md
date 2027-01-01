# Auftrag 01: Die Triads nach vorn

Für Claude Code. Vorbereitet von Claude im Chat, zusammen mit dem Inhaber.

`CLAUDE.md` gilt weiter: Ton, Gestaltung, Regel für Orange, keine Jahreszahlen, `?v=` erhöhen, am Desktop und bei 390 px ansehen. Wo dieser Auftrag dem dort beschriebenen Aufbau widerspricht, gilt dieser Auftrag. Alle Texte unten sind fertig und auf Englisch, bitte wörtlich übernehmen.

Arbeite in zwei Schritten und zeige dem Inhaber Schritt 1 lokal, bevor du pushst. Jeder Push geht sofort live.

## Warum

Die Startseite wirkt wie ein Forschungsinstitut. Hale & Varrick ist heute aber vor allem ein Lieferant und verkauft fertige Systeme, die Triads. Die stehen zurzeit ganz am Ende von `catalogue.html`, erst nach allen sechzehn Materialien. Ihre Animation ist das Stärkste auf der ganzen Seite, und fast niemand scrollt bis dorthin.

Ein Besucher soll nach zehn Sekunden wissen: Diese Firma verkauft vier Systeme, und jedes hat eine Grenze.

## Neuer Aufbau

| Seite | Inhalt |
| --- | --- |
| `index.html` | Verkaufsseite von oben nach unten. Im Mittelpunkt die vier Triads |
| `bulwark.html`, `mirage.html`, `hearth.html`, `vigil.html` | Je eine eigene Seite pro Triad |
| `catalogue.html` | Forschungsbereich: Prüfstand und alle sechzehn Einzelmaterialien |
| `company.html` | Geschichte, Abteilungen, Hauptsitz, Lieferanten |

Navigation: Triads, Materials, Company, Partnerships, Contact.

Alte Links müssen weiter funktionieren: `catalogue.html#triads`, `catalogue.html#triad-…`, `index.html#history`, `index.html#divisions`. Die Anker `#hv-101` bis `#hv-403` bleiben, wo sie sind.

## Schritt 1: Umbau mit den vorhandenen Bildern

### Startseite, von oben nach unten

1. **Erstes Bild.** Ein Triad, dessen drei Schichten sich schließen, statt des Zugstabs. Slogan „Everything fails. We know when.“ bleibt. Die Schaltfläche für den Film bleibt. Hauptschaltfläche: „See the Triads“.
   - Der Zugstab mit „Hold to apply load“ zieht an den Anfang von `catalogue.html`.
   - Achtung: Der Film endet auf dem Bild, mit dem die Startseite beginnt (`js/film.js`). Diesen Übergang anpassen, etwa durch eine ruhige Überblendung.
2. **Ein Satz zur Firma.**
   > Hale & Varrick supplies complete protective and power systems. We also make everything they are made of, and we have tested all of it to the point of regret.
3. **Die vier Triads.** Jeder bekommt einen ganzen Bildschirm, die Schichten schließen sich beim Scrollen. Daneben nur Name, eine Zeile, die Grenze und der Link zur eigenen Seite. Mehr Text gehört auf die Triad-Seite.
   - **Am Handy** bleibt das Bild zurzeit nicht stehen, sondern scrollt weg, während es sich schließt. Es ist außerdem recht klein. Hier soll es ebenfalls stehen bleiben und deutlich größer werden.
   - Bei `prefers-reduced-motion` steht ein geschlossenes Standbild da.

   | Triad | Zeile |
   | --- | --- |
   | Bulwark | For the moment something arrives uninvited. |
   | Mirage | For light that means harm. |
   | Hearth | For a great deal of power, briefly. |
   | Vigil | For the long way out. |
4. **Forschung, kurz.** Ein Absatz mit Link zu `catalogue.html`. Die Liste der sechzehn Materialien kommt von der Startseite dorthin.
   > Every Triad is made of three materials, and every material began on a test bench. There are sixteen. You are welcome to break them yourself.
5. **Correspondence.** Drei der Briefe unten, mit Link auf alle.
6. **Common misconceptions.** Siehe unten.
7. **Partnerships, From enquiry to delivery, Contact.** Wie bisher.

### Die Triad-Seiten

Reihenfolge auf jeder Seite:

1. Große Animation mit Name und Zeile
2. Der vorhandene Text aus `catalogue.html`, unverändert, samt geschwärzter Stellen
3. Die Grenze, deutlich sichtbar, mit den drei Kurven
4. Die drei Einzelmaterialien mit Bild, Name und einem Satz. Jedes führt zu seinem Eintrag im Katalog (`catalogue.html#hv-…`)
5. Der passende Brief
6. Link zum Client Desk und zum nächsten Triad

Im Katalog bekommt jedes Material, das in einem Triad steckt, einen Link zurück: „Used in Triad Bulwark“.

### Correspondence

Vorschlag für die Gestaltung: schlichte Briefe, Kunde links, Antwort rechts eingerückt, viel Ruhe. Keine Sprechblasen, keine Sterne, keine Fotos. Der Name des Kunden ist immer ein schwarzer Balken, mit derselben `cut`-Schaltfläche wie überall. Alle Briefe stehen auf `company.html` unter der Überschrift „Correspondence“.

Einleitung:

> The Client Desk answers every letter. A selection is published here with the permission of those who could still be reached.

**Bulwark**

> **Client:** Bulwark stopped the first boarding. It did not stop the second, forty minutes later.
>
> **Client Desk:** Bulwark protects once, and thoroughly. We are pleased that you were able to confirm both. Replacement layers can reach you in nine days. Should there be a third boarding before then, please retain the fragments.

**Mirage**

> **Client:** The mirror plate failed after two seconds. Our engineer swears that he cleaned it.
>
> **Client Desk:** We have examined the plate and found a thumbprint. It is an excellent impression. We return it to you, as you may wish to identify the owner.

**Hearth**

> **Client:** We have learned that you delivered the same system to the opposing side in the same week. We demand an explanation.
>
> **Client Desk:** We deliver in the order of payment. Yours arrived second. We trust this explains it.

**Vigil**

> **Client:** You have asked for the Testament plates to be returned. Our crew was not. We would like to know what is on them.
>
> **Client Desk:** The plates arrived in perfect condition. Their contents are subject to an assessment period. We can confirm that the quality of the recording is outstanding.

**Four minutes**

> **Client:** Your plates held for exactly the time you stated. Our crew needed four minutes longer.
>
> **Client Desk:** Thank you for confirming the stated value. We are sorry to learn of your scheduling difficulties. A thicker plate is available. Please find the price list enclosed, addressed to your successor.

**Eighty-six**

> **Client:** Your sheet states 85 kilojoules per kilogram. We applied 86.
>
> **Client Desk:** We know.

**A cheaper offer**

> **Client:** Another supplier offers a comparable plate at half the price. It comes without a limit sheet.
>
> **Client Desk:** We are familiar with plates of this kind. A whole ship of them lies in our entrance hall. You are welcome to visit before you sign.

**A word of thanks**

> **Client:** Eleven years, and not one failure. We simply wanted to say thank you.
>
> **Client Desk:** You are most welcome. The certificate states twelve. We recommend that you order now.

### Common misconceptions

Überschrift, Einleitung, dann Behauptung und Antwort. Aufklappbar mit `<details>`, die ersten zwei offen.

> We are occasionally misunderstood. We have collected the more popular versions.

- **“Hale & Varrick is a research company.”** We conduct research. We are a supplier. The difference is on the invoice.
- **“You supply both sides.”** This suggests that there are only two.
- **“Your materials have failed.”** All of them, at the stated value. We would be concerned if they had not.
- **“You do not care what your materials are used for.”** We ask every client. The answers are kept in a room of their own.
- **“A stronger material would have saved them.”** It was on the same price list.
- **“You ruin your competitors.”** We publish their limits. What happens afterwards is a matter between them and arithmetic.

### Hauptsitz (auf `company.html`)

**Headquarters**

> Our headquarters are on Ceres, in the belt between Mars and Jupiter. This is where the trade began, and where most of its mistakes can still be found. Gravity is low. Things fall slowly here, which leaves time to take notes.

**The Prosperity**

> In the entrance hall lies the Prosperity, the first complete ship we were asked to examine. She did not pass. Her owner later made us a present of her, having seen what we replaced her with. Visitors are welcome to look closely, and are asked not to lean on her.

### Lieferanten (auf `company.html`)

**Where it comes from**

> We hold contracts with a number of extraction and prospecting companies. They find the raw material, and we tell them what it is worth. They are entitled to a second opinion. So far, no one has known where to get one.

## Schritt 2: Neue Bilder

Erst beginnen, wenn Schritt 1 abgenommen ist.

- **Triad für das erste Bild** in groß: quer mindestens 1600 px breit, dazu eine eigene Hochkant-Fassung fürs Handy. Die jetzigen Triad-Bilder sind nur 900 px groß.
- **Eingangshalle auf Ceres** mit der Prosperity. Ein helles, sehr aufgeräumtes Foyer, darin ein großes, sichtbar schlecht gebautes Schiff. Die Hülle ist aufgeplatzt, die Beschichtung blättert ab. Der Rest der Halle ist makellos. Keine Menschen, keine Schrift auf dem Schiff außer dem Namen.

## Bitte nicht anfassen

- Die Texte unter „Our history“ ziehen nur um. Die Geschichte wird gerade neu geschrieben und kommt als eigener Auftrag.
- Werte, Grenzen und geschwärzte Stellen der Materialien.
- Der Inhalt des Films.
- Das PDF. Es wird zusammen mit der neuen Geschichte erneuert.

## Fertig ist Schritt 1, wenn

- der erste Triad auf der Startseite ohne Scrollen zu sehen ist, am Desktop und am Handy
- jeder Triad mit einem Klick zu seiner Seite führt und von dort jedes seiner drei Materialien mit einem weiteren Klick erreichbar ist
- die sechzehn Materialien und ihr Prüfstand nur noch in `catalogue.html` stehen und wie bisher funktionieren
- der Film öffnet, läuft und sauber zur neuen Startseite zurückkehrt
- alle alten Links ankommen
- die Startseite am Handy spürbar schnell bleibt: Bildfolgen erst laden, wenn sie fast im Bild sind
- `CLAUDE.md` und `README.md` den neuen Aufbau beschreiben. In die „Fixed facts“ kommen: Hauptsitz auf Ceres, die Prosperity in der Eingangshalle, Verträge mit Förderunternehmen, die Triads als Hauptprodukt
