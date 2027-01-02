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

- Today the company is above all a supplier. Its main product are the four Triads: finished systems, each with a limit. Research comes second, and the single materials with it.
- Headquarters on Ganymede, the largest moon of Jupiter and of the solar system. Jupiter stands in the window. In the entrance hall lies the Prosperity, the first complete ship the company examined. She did not pass, and her owner later made a present of her.
- The Eurasian Office of Orbital Standards (EOOS) had certified the Prosperity, from the pier. Today it tests according to the methods of Hale & Varrick. Who the inspector was is removed, and where he works now is never explained.
- Ships under warranty are still on their way. The numbers about the Second Opinion belong together (a fifth of the speed of light, and the message has to catch up with her): never change one alone. Why the Prior Arrangement has been overtaken is not explained.
- Contracts with extraction and prospecting companies, who find the raw material. Hale & Varrick tells them what it is worth.
- History, in this order: two engineers, Edmund Hale and Konrad Varrick, found an independent assay company after failures in asteroid mining. They examine a complete ship, the Prosperity, and buy the ruined maker of her coating, Lindqvist Composites. Hale holds back their first own material (Relent) for a year, then it breaks exactly at the stated value: the origin of the slogan. Later the carriers of the Constancy class fail, their supplier Castellan Foundries is ruined and bought. Both founders leave the Board at a little over 100, which counts as very early: people live to about 170, even without cybernetic implants. Then colony ships (most are still on their way), then tunnels, settlers and pirates (Halter), then alliances and other species.
- Hale & Varrick is clearly older than TNS. TNS was founded as Stellar Shipyards when the age of the pirates ended, and only then became a client.
- Pale Meridian Expeditions came late. One of their samples is the pigment in Tithe, and its origin stays removed. Tithe itself is older.
- The Varrick family leads the company and owns most of it. Banks hold the rest and have no seat on the board.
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

## Pages

| Page | Content |
| --- | --- |
| `index.html` | Sells. First picture, one sentence, the four Triads (a screen each), research in short, three letters, misconceptions, partnerships with the logos, supply, ships under warranty, contact |
| `bulwark.html`, `mirage.html`, `hearth.html`, `vigil.html` | One per Triad: picture, text, limit with three curves, its three materials, its letter, the next Triad. All four are built alike: change them together |
| `catalogue.html` | Research: the test bar, the index of the sixteen materials, the test bench. The only page that lists the materials |
| `company.html` | Company, history, divisions, headquarters with the picture of the entrance hall and the old certificate, suppliers, all letters |

- On the first page a Triad gets its name, one line, its limit and a link. Every further word belongs on its own page.
- Navigation and footer stand in every page and must be changed in all eight.
- Addresses that have moved (`catalogue.html#triads`, `#triad-…`, `index.html#history`, `#divisions`, `#materials`) are passed on by one line of script in the head of `index.html` and `catalogue.html`. `#hv-101` to `#hv-403` stay where they are.
- Letters: the client on the left, the answer further in. No speech bubbles, stars or photographs. The name of the client is always a removed passage.
- Work orders from the owner lie in `briefings/`. When he says that there are new orders ("neue Befehle", "neue Aufträge", "check Hale & Varrick"), pull, read `briefings/README.md` and start with the first open one. Keep the state in that list up to date. Files in `briefings/for-tns/` are not for this site: never carry them out here. Hand them to the owner and tell him that they belong to the other Claude Code session, the one that works on the TNS site.

## Design

- Light, cool and tidy, like a test laboratory. The counterpart to the near-black TNS site. Dark rooms are the exception: only where a material works with light, heat or radiation (`.dim`).
- The rendered pictures carry the pages: full-bleed, no frames, no shadows, no overlays on top of the specimen. The room around a picture takes its tone, and the picture fades into it.
- Orange (`--limit`) marks the limit of something. Do not use it for buttons, links or decoration.
- Logos of others (`assets/logos/`, letters as paths, `currentColor`) are written into the HTML and always have the colour of the text, never their own: the orange of TNS is too close to ours. The one exception is the certificate of the Office on `company.html` (`.form`): warm paper, blue-green ink, its seal at a slight angle.
- IBM Plex Sans Condensed for headings and names, IBM Plex Sans for text. Both are served from `assets/fonts/`.
- The logo is a load curve that ends in an orange point. Every material has its own curve in the same style.

## Code

- `js/curves.js`: limit curve per material. The small curves in the index of `catalogue.html` and the three curves on each Triad page are written into the HTML and must be changed there too.
- `js/specimens.js`: one entry per material with button text, duration, `elastic` (load up to which it recovers), reading and replies.
- `js/reel.js`: plays a rendered sequence on a canvas. Streams the file, decodes a few frames ahead, keeps few in memory.
- `js/bench.js`: hold, release, recover, fail. The load picks the frame. Works with pointer, touch and keyboard, on desktop also by holding the picture itself. Without the sequence (for example opened as a file) it falls back to stills.
- `js/site.js`: menu, the first picture of the home page (Triad Hearth in large, closes by itself, then its cells wake up; `front` landscape, `front-p` upright), the bar and headline that fail together at the top of the catalogue, stage beside the index of materials, Triads, rail in the catalogue, replies to clicks on removed passages (`data-answer` on the button gives one of them its own reply), the logo of TNS that turns into Stellar Shipyards for a moment, contact form.
- Triads: `.triad` is higher than the window, its `.pin` stays and the scroll position picks the frame, on phones as well. On the first page the layers close. On its own page (`.lone`) the closed block opens and names its layers. A sequence loads when its Triad is almost in the window. With `prefers-reduced-motion` the closed still (`-closed.webp`) stands there.
- The room beside a Triad takes its colours from the edge of the picture (`--air` in `css/site.css`, on upright screens the gradient behind `.stack`). New renders need new colours. On upright screens the size of the picture (`--s`) follows from the room left above the words, so that the whole Triad is always visible. The first picture fills the window instead: landscape it is cropped from the left, upright its size (`--w`) follows from the same room and its floor runs on under the words. `assets/img/grain.png` breaks up the steps in its soft gradients.
- `js/film.js`: the film in `index.html` (`<dialog id="film">`). Loads nothing before the click and plays with sound. It ends on the whole test bar, which dissolves slowly into the first picture of the page. The Triad there waits open under the film and closes afterwards (event `hv-film`). The caption track has ids: `seen-` marks words that already stand in the picture. Test it with `render/check_film.py`, because `python -m http.server` cannot jump inside a video.
- The contact form must never send or store what visitors type. `legal.html` promises this.
- `downloads/Hale-Varrick-Materials-and-Limits.pdf` is exported from a separate document (Claude Doc "Hale & Varrick: Materials and limits"). When texts or values on the site change, change them there too and export it again (PDF, A4). Then check the page count named beside the download links in `catalogue.html`.
- `render/check_site.py` checks links, moved addresses, the way to every material and what loads at first. `render/check.py` checks the test bench, `render/check_film.py` the film.

## Renders

- `render/` holds the Blender scenes as Python (module `bpy`, Cycles). It is not loaded by the site.
- One scene per material: `s_hv_101.py` and so on, plus `s_hero.py` and `s_front.py` (both landscape and `--portrait`), `triads.py` and `s_hall.py` (the entrance hall on Ganymede with the Prosperity, in its window Jupiter over a plain of ice and dark rock, one still, both formats). `hvlib.py` has the two rooms (`lab()` light, `chamber()` dark), materials and helpers. Each scene has `load` frames up to the limit and `fail` frames after it (30 per second).
- Look at single frames first: `python render.py hv-204 --frames 0,60,103 --res 640 --samples 40`. Then all: `python render.py hv-204 --skip --samples 40`. 40 samples are enough, the denoiser does the rest.
- Pack for the site: `python pack.py ../assets/renders hv-204`. This writes per scene `.hvp` (960 px), `-s.hvp` (720 px, phones), a first, a last (`-end`) and a key (`-key`) still, for a Triad the closed block (`-closed`).
- The first picture of the home page: `python render.py front --res 2160 --samples 48`, `python render.py front --portrait --res 1200 --samples 48`, then `python pack.py ../assets/renders front front-p`. The entrance hall: `python render.py hall --frames 0 --res 2400 --samples 320`, the same with `--portrait --res 1440`, then `python stills.py ../assets/renders hall`.
- Jupiter is about fifteen times as wide as the Moon seen from Earth (`outside()` in `s_hall.py`): large, but never filling the window. The ship stays the main thing.
- On the Prosperity stands her name and nothing else. Around her nothing is ever out of place.
- Pictures for the document: `python doc.py <folder>`. Each material twice, in use and at its limit. In the document a picture stands directly under the heading, so that both stay on one page, and every material keeps its own page.
- Orange in a render follows the same rule as on the page: it marks the limit. Heat may glow as heat does.

## Film

- `render/film/` cuts the film. Every time in it hangs on the spoken sentences: a new recording re-times picture, sound and captions. The eleven seconds between "eleven seconds" and the break are real.
- The recording is not in the repository. It lies beside it in `film/audio/`, the sentences cut from it in `film/audio/cut/` (one file per key of `lines.json`).
- Order: `split.py recording` (the times of the pauses in it belong to one recording), `shots.py`, then from `render/` `film.py <shots.json> <shot>` for each shot (cameras stand in `film.py`, 24 pictures per second, about 2 s each), `sound.py mix.wav`, `cut.py mix.wav master.mp4` with `FH=1080`, `captions.py ../../assets/film/film.vtt`.
- The film names values: sixteen materials, one part in a million and 99.9999 % (Retort), the limits of Permafrost, Flinch and Retort. When these change, the film changes too.
- If the length changes, correct `data-break`, the orange point and the seconds on the button in `index.html`.
