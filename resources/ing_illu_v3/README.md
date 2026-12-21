# ing_illu_v3

One anime/manga illustration per Claude Code spinner verb, the 175 of `docs/spinner-verbs.md`.
`../ing_illu_v2` holds the drafts they replace.

- File: the verb lowercased, every char outside `[a-z0-9-]` removed (Flambéing → `flambing.svg`).
- Canvas: `width="600" height="600" viewBox="0 0 600 600"`, first element `<rect width="600" height="600" fill="#ffffff"/>`.
- White background: the scene is a vignette (subject, props, a floor patch or ground shadow), never a full-canvas sky or wall fill.
- Plain SVG: no `<text>`, CSS or `style`, gradients, filters, opacity or images.
- Ink `#1a1a1a`, line weights: main contour 6, secondary 4, detail 2.5.
- Show the verb's literal meaning happening, with accurate anatomy and objects.
- Characters in anime proportions: head about a fifth of the height, large eyes (white, iris, pupil, two highlights, thick upper lash),
  hair in locks with a highlight band, hands with fingers and thumb, clothes with folds.
- Cel shading: one darker tone per fill plus white highlights.
- Manga marks where they help: speed lines, impact ticks, sweat drops, sparkles, emotion marks.
- Colors: skin `#f7c8a0` / shade `#e8a87c`; hair `#4a3b32` / shade `#33281f` / highlight `#6b574a`;
  accents `#e07a3f #d94f4f #d94f6b #f2b134 #c98a3f #5aa45a #4f9dd3 #7fb3d3 #7a5fd3`.

`python -I check.py` checks every verb has a valid file and rebuilds `gallery.html`.
`motions.txt` says how each verb's picture moves, on a busy session's card and in `gallery.html`.
