# Hale & Varrick

*Everything fails. We know when.*

The website of Hale & Varrick, supplier of advanced materials. Static pages, no build step: serve the folder with `python -m http.server`. Opened as a file, the test bench shows stills only.

| File | Purpose |
| --- | --- |
| `index.html` | Company, index of materials, history, divisions, partnerships, contact |
| `catalogue.html` | Test bench and entries for all 16 materials, the four Triads |
| `legal.html` | Privacy, hosting, licences |
| `js/curves.js` | The limit curve of each material |
| `js/specimens.js` | Button texts, readings and replies of the 16 materials |
| `js/reel.js` | Plays the rendered sequences |
| `js/bench.js` | Hold, release, recover, fail |
| `js/site.js` | Menu, headline test, index stage, Triads, removed passages, contact replies |
| `js/film.js` | The film on the first page: opens on a click, captions, controls |
| `css/site.css` | All styling. Orange marks a limit and is used for nothing else |
| `assets/renders/` | Rendered sequences (`.hvp`) and stills |
| `render/` | Blender scenes behind them, not loaded by the site |
| `assets/film/` | The film in two sizes and its caption track |
| `downloads/` | The catalogue as PDF |

Typefaces: IBM Plex Sans and IBM Plex Sans Condensed, SIL Open Font License (`assets/fonts/OFL-IBM-Plex.txt`).
