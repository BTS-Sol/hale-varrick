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

- Light, cool and tidy, like a test laboratory. The counterpart to the near-black TNS site. Dark rooms are the exception: only where a material works with light, heat or radiation (`.dim`).
- The rendered pictures carry the pages: full-bleed, no frames, no shadows, no overlays on top of the specimen. The room around a picture takes its tone, and the picture fades into it.
- Orange (`--limit`) marks the limit of something. Do not use it for buttons, links or decoration.
- IBM Plex Sans Condensed for headings and names, IBM Plex Sans for text. Both are served from `assets/fonts/`.
- The logo is a load curve that ends in an orange point. Every material has its own curve in the same style.

## Code

- `js/curves.js`: limit curve per material. The small curves in `index.html` and the Triad curves in `catalogue.html` are written into the HTML and must be changed there too.
- `js/specimens.js`: one entry per material with button text, duration, `elastic` (load up to which it recovers), reading and replies.
- `js/reel.js`: plays a rendered sequence on a canvas. Streams the file, decodes a few frames ahead, keeps few in memory.
- `js/bench.js`: hold, release, recover, fail. The load picks the frame. Works with pointer, touch and keyboard, on desktop also by holding the picture itself. Without the sequence (for example opened as a file) it falls back to stills.
- `js/site.js`: menu, headline test, stage beside the index of materials, Triads that close while scrolling, rail in the catalogue, replies to clicks on removed passages, contact form.
- `js/film.js`: the film in `index.html` (`<dialog id="film">`). Loads nothing before the click, plays with sound, closes onto the same picture the page begins with. The caption track has ids: `seen-` marks words that already stand in the picture. Test it with `render/check_film.py`, because `python -m http.server` cannot jump inside a video.
- The contact form must never send or store what visitors type. `legal.html` promises this.
- `downloads/Hale-Varrick-Materials-and-Limits.pdf` is exported from a separate document (Claude Doc "Hale & Varrick: Materials and limits"). When texts or values on the site change, change them there too and export it again (PDF, A4). Then check the page count named beside the download links in `index.html` and `catalogue.html`.

## Renders

- `render/` holds the Blender scenes as Python (module `bpy`, Cycles). It is not loaded by the site.
- One scene per material: `s_hv_101.py` and so on, plus `s_hero.py` (landscape and `--portrait`) and `triads.py`. `hvlib.py` has the two rooms (`lab()` light, `chamber()` dark), materials and helpers. Each scene has `load` frames up to the limit and `fail` frames after it (30 per second).
- Look at single frames first: `python render.py hv-204 --frames 0,60,103 --res 640 --samples 40`. Then all: `python render.py hv-204 --skip --samples 40`. 40 samples are enough, the denoiser does the rest.
- Pack for the site: `python pack.py ../assets/renders hv-204`. This writes per scene `.hvp` (960 px), `-s.hvp` (720 px, phones), a first, a last (`-end`) and a key (`-key`) still.
- Pictures for the document: `python doc.py <folder>`. Each material twice, in use and at its limit. In the document a picture stands directly under the heading, so that both stay on one page, and every material keeps its own page.
- Orange in a render follows the same rule as on the page: it marks the limit. Heat may glow as heat does.

## Film

- `render/film/` cuts the film. Every time in it hangs on the spoken sentences: a new recording re-times picture, sound and captions. The eleven seconds between "eleven seconds" and the break are real.
- The recording is not in the repository. It lies beside it in `film/audio/`, the sentences cut from it in `film/audio/cut/` (one file per key of `lines.json`).
- Order: `split.py recording` (the times of the pauses in it belong to one recording), `shots.py`, then from `render/` `film.py <shots.json> <shot>` for each shot (cameras stand in `film.py`, 24 pictures per second, about 2 s each), `sound.py mix.wav`, `cut.py mix.wav master.mp4` with `FH=1080`, `captions.py ../../assets/film/film.vtt`.
- The film names values: sixteen materials, one part in a million and 99.9999 % (Retort), the limits of Permafrost, Flinch and Retort. When these change, the film changes too.
- If the length changes, correct `data-break`, the orange point and the seconds on the button in `index.html`.
