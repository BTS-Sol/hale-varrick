# Hale & Varrick website

Static site: plain HTML, CSS and JavaScript. No build step, no framework, no external requests.
Live at https://bts-sol.github.io/hale-varrick/ (GitHub Pages, branch `main`, root folder).

## Workflow

1. Before starting: `git pull`.
2. Make the change and look at it in a browser at desktop and phone width (390 px). Local server: `python -m http.server`.
3. If a file in `css/` or `js/` changed, raise its `?v=` number in every HTML page that loads it. Otherwise visitors keep the old version.
4. Commit with a short English message and push to `main`. Every push updates the live site after a minute or two.

The owner writes in German: answer in German. Everything on the site is in English (British spelling).

## Voice

- Polite, calm corporate language with a small, constant arrogance. Dry understatement, short sentences.
- The company considers itself reasonable, professional and responsible. It never exposes itself and never explains the joke.
- That it is mainly about money shows only between the lines.
- The site stays in character throughout. No notes that step outside it.
- No calendar years and no exact dates.
- Slogan: "Everything fails. We know when." Also: "We certify materials, not missions." "We do not take sides. We take specifications."

## Fixed facts

- Began as an independent assay office after failures in asteroid mining. A supplier lost its value through a Hale & Varrick report and was then acquired. Investment in exploration companies led to two materials, Halter and Relent, and those to the partnership with TNS.
- Divisions: Assay, Threshold Laboratories (closed test site: Proving Ground North), Quality Assurance, Operations, Client Desk. There is no "Sales".
- No armed forces. Supplies most sides of most questions.
- Partners: Tactical Negotiation Solutions (https://bts-sol.github.io/TNS/, division AEGIS Protection) and Pale Meridian Expeditions. The terms are confidential.
- Every material ships with a data sheet and a limit sheet.

## Materials

| No. | Name | What it is | Disclosure |
| --- | --- | --- | --- |
| HV-101 | Relent | Shock-absorbing alloy | Open |
| HV-102 | Halter | Seizing fibre | Restricted |
| HV-103 | Linger | Filament gel | Restricted |
| HV-104 | Verdict | Nanodiamond composite | Open |
| HV-105 | Rigor | Stiffening fabric | Classified |
| HV-106 | Flinch | Impact fluid | Open |
| HV-201 | Composure | High-temperature ceramic | Open |
| HV-202 | Courier | Diamond heat spreader | Open |
| HV-203 | Pallor | Radiative coating | Open |
| HV-204 | Retort | Laser mirror plate | Restricted |
| HV-301 | Permafrost | Cold-climate superconductor | Restricted |
| HV-302 | Tithe | Radiation capture laminate | Restricted |
| HV-303 | Burden | Structural energy store | Classified |
| HV-401 | Amends | Self-healing polymer | Open |
| HV-402 | Hush | Vibration lattice | Open |
| HV-403 | Testament | Memory glass | Restricted |

Triads: Bulwark (Relent, Halter, Flinch), Mirage (Composure, Courier, Retort), Hearth (Permafrost, Burden, Amends), Vigil (Tithe, Hush, Testament).

Rules for materials:

- Physically plausible, close to real research. Nothing is indestructible, and every material has a stated limit.
- Values may be removed (black bars). The limit itself is never removed, at any level.
- Trade names are single English words that sound like a trait of character, not like technology.

## Design

- Light, cool and tidy, like a test laboratory. The counterpart to the near-black TNS site.
- Orange (`--limit`) marks the limit of something. Do not use it for buttons, links or decoration.
- IBM Plex Sans Condensed for headings and names, IBM Plex Sans for text. Both are served from `assets/fonts/`.
- The logo is a load curve that ends in an orange point. Every material has its own curve in the same style.

## Code

- `js/curves.js`: limit curve per material. The small curves in `index.html` and the Triad curves in `catalogue.html` are written into the HTML and must be changed there too.
- `js/specimens.js`: one entry per material with button text, duration, `elastic` (load up to which it recovers), reading, replies and `draw()`.
- `js/bench.js`: hold, release, recover, fail. Works with pointer, touch and keyboard. With reduced motion there is no idle animation.
- `js/site.js`: menu, headline test, replies to clicks on removed passages, contact form.
- The contact form must never send or store what visitors type. `legal.html` promises this.
- `downloads/Hale-Varrick-Materials-and-Limits.pdf` is exported from a separate document. When texts or values on the site change, point out that the PDF is now out of date.
