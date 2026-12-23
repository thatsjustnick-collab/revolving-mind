# Social kit rules

Every blog post gets a social kit: an Instagram carousel, a LinkedIn PDF of the same slides, a Story, an animated Reel, and captions. Write `content/social/<slug>.yaml`, then run `python3 tools/social.py <slug> <out-folder>`.

## What makes a kit good

- **One scene, not a summary.** Open on a moment a business owner recognizes (a ringing phone, a sticky note, a hot house). Never open with the article title or "Did you know."
- **The first slide has to stop someone.** 4 to 10 words. The picture finishes the thought.
- **One idea per slide.** 5 or 6 slides. If a slide needs a paragraph, cut it or split it.
- **Each kit looks different.** Use a different hook color and a different mix of slide kinds from the last two kits. Draw a new illustration for every hook.
- **End with a question people can answer in five words.** No sales pitch. "Full guide: link in bio" is the only prompt.
- **Captions add something.** They don't repeat the slides. The first line works alone, since the rest is hidden. LinkedIn is longer and opens with a finding or a scene. Facebook is two or three sentences and a question.
- 3 or 4 hashtags on Instagram, none on LinkedIn or Facebook.

## Rules that never bend

- Every number comes from the published post and carries its source and year on the slide.
- Made-up examples are labeled as made up. Educational, never advice, no promised results, no em-dashes, no emoji.
- No client names, real people, other companies' logos, or known characters.

## Slide kinds

`hook` (title, art, sub), `number` (before, number, after, source), `bars` (title, rows, highlight, unit, source), `chat` (title, lines as [ai or caller, text], sub), `list` (title, items as [bold, detail]), `compare` (title, two columns), `journey` (title, points as [stage, feeling, height 0 to 1]), `say` (title, sub, optional art), `end` (title, sub, button).

Every slide needs `alt`. Optional: `color` (navy, paper, orange, blue) and `seconds` for the Reel. Wrap words in *asterisks* to accent them.

`art` is an inline SVG about 900 by 600, drawn from simple solid shapes in navy #0A1530, #16295A, orange #F26A21, blue #2F5BFF, white, and #B9C5E3. Keep everything inside the viewBox. Give a group `class="ring"` to make it shake in the Reel.

## Sound

Needs numpy (`pip install numpy --break-system-packages` if it is missing) and ffmpeg.

Every Reel gets original music and effects from `tools/sound.py`. Nothing is sampled, so there is nothing to license. Scenes change on the beat.

- `music:` at the top of the file: `bright`, `cool`, `warm`, or `pulse`. Use a different one from last week.
- `sound:` on the hook: `ring` (phone), `paper` (notes slapping down), `powerdown` (a machine dying), `typing` (keys, then a reply), `knock`, `ding`, or `none`. If none fits the scene, add a new one to `hook()` in `tools/sound.py`.
- The Reel must still make sense with the sound off, since many people watch that way.

## Check before sending

Open every slide, the Story, and at least one Reel frame per scene. Look for overlaps, cut-off text, and anything that looks odd. The script stops if text doesn't fit.
