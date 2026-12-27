# ing_illu_v4

One animated scene per Claude Code spinner verb, the 187 of `docs/spinner-verbs.md`, and one for each of its
statuses "Waiting for API response" and "Compacting conversation" (`compact.svg` when `/compact` asked for it), staged
like a shot of an anime short: a full background with its own light, a cel-shaded character or creature acting the verb
out, and anime effects (speed and focus lines, cuts, impact flashes, sparkles).
cagentmon embeds this set (`build.rs`); `../ing_illu_v3` holds the one before, a flat character on white.

The SVGs are generated: edit the scenes, never the SVGs.

- `kit.py`: the drawing kit (motion, characters, props, creatures, backgrounds, effects).
- `scenes_*.py`: one function per verb, by first letter; `scenes_states.py` holds the `state-*.svg`, a badge for each
  thing the spinner says Claude is at ("still thinking"), which the app shows over the corner of any verb's scene.
- `scenes_activity.py` holds the `activity-*.svg`, what a session is at whatever its verb (reading, running a command,
  idle…): one operator plays them all.
- `actions.py`: the same activities as the character of any verb's scene does them, in place of its own gesture. `chara`
  draws all eleven beside that gesture, each a layer `<!--for reading--><g display="none">…</g><!--/-->`, which the app
  picks from (`pick` in `src/art.rs`); a viewer shows the gesture alone. A scene without `chara` gets two arms from
  below the canvas.
- `python -I draw.py [verb…]` redraws all the scenes or those named, checks each file and rebuilds `gallery.html`.

What cagentmon's renderer (`src/art.rs`) needs, checked by `draw.py`:

- File: the verb lowercased, every char outside `[a-z0-9-]` removed (Flambéing → `flambing.svg`).
- Motion only as `<g><animateTransform attributeName="transform" type="rotate|translate|scale" values="…" keyTimes="…"
  dur="…s" repeatCount="indefinite"/>…</g>`, linear, one `dur` per file, at most 4 s. Eased moves are baked as extra
  keyframes; blinks, cuts and flipbook frames move off the canvas and back.
- No `<text>`, CSS, `style`, filter, mask, image or opacity animation. Gradients, opacity and clip paths are fine.

Scenes fill the canvas, so they need no dark version; badges stand on nothing, and are drawn large to show small.
