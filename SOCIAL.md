# Social kit rules

Every blog post gets a **Reel with music**, plus a cover and captions. The Reel is the deliverable: Nick wants video, not images. The same Reel goes on Instagram, Facebook and LinkedIn. (The script also saves stills, for checking the design or if he asks.) The pictures do the work. Words are a headline on top.

## The look (keep it, it belongs to this brand only)

- **Staged 3D product photos.** Real objects on a seamless one-color set, with soft light and real shadows. Never flat drawings, icons, gradients, or a slide that is only text.
- **One orange thing.** In each picture the orange object is the point. Everything else is cream, black, glass, or wood. (Many small things can share the job, like four plungers.)
- **One set color per post,** different from the last two posts. Choices are in `WORLDS` in `tools/set3d.py`: pistachio, lilac, orchid, plum, stone, mint. Add muted new ones if needed.
- **Never use** navy sets, coral, sky blue, or sunshine yellow sets, highlighter boxes, or cartoon illustrations. Those belong to Nick's other brands (Next Play is navy and orange, That's Just Good is flat cartoons in coral, sky and yellow).
- **A visual joke or metaphor on every slide.** Plungers for plumbers. A toothbrush for habit. 2 + 2 = 5 wearing a first-place ribbon. A roller coaster for a customer's day. If the picture works without the headline, it's good. If it only decorates the headline, think again.
- **Charts are objects:** stacks of paper, pipes, filled glasses. Heights must match the numbers exactly.

## Words

- Headline of 4 to 10 words, two lines if possible. At most one short supporting line.
- Slide 1 opens on a moment a business owner recognizes, never the article title. The last slide asks a question people can answer in five words, with "Full guide: link in bio" in the corner. No sales pitch.
- 5 or 6 scenes, 20 to 26 seconds in all. Something in every scene must move: land, pop, pour, open, ring, roll. Captions add something and don't repeat the slides. LinkedIn is longer. 3 or 4 hashtags on Instagram, none on LinkedIn or Facebook.

## Rules that never bend

- Every number comes from the published post and shows its source and year on the slide.
- Made-up examples are labeled as made up. Educational, never advice, no promised results, no em-dashes, no emoji.
- No client names, real people, other companies' logos, or known characters or toys.

## How to make one

1. Write `content/social/<slug>.yaml`. Copy the newest one. Each slide has `title`, `sub`, `alt`, and optionally `source`, `corner` (small text at bottom right), `size` (headline size, 92 by default), `clear` (how far down the headline may reach before it meets the picture, 430 by default), `seconds` in the Reel, `fx` (`count` for numbers, `chat` for bubbles) and `hits` (seconds when something lands, so a sound plays).
2. Write `content/social/scenes/<slug>.py` with `WORLD`, `MOVE` (seconds of movement in each scene), and one function per slide: `s1(t)`, `s2(t)`... `t` is seconds into the scene, and `None` means the finished pose. At `t = MOVE` everything must be in the finished pose. Add `k1(t)` if a scene repeats a few poses, so fewer frames are rendered. The toolkit is `tools/set3d.py`: `box`, `cyl`, `ball`, `lathe`, `tube`, `mesh`, `words`, `note`, `place`, `handset`, `tubepack`, `pop`, `drop`, `step`, `studio`. Read two existing scene files first. Build new objects for each post; don't reuse last week's.
3. `python3 tools/social.py <slug> <out> --draft`, then open `draft.jpg`. Look for a headline touching the picture, objects cut off, sinking into the floor or floating by accident, unreadable labels, and anything dull. Fix and repeat until it looks like a real ad campaign. Expect several rounds.
4. `python3 tools/social.py <slug> <out> --no-reel`, then open every finished slide and the Story.
5. `python3 tools/social.py <slug> <out>` for the Reel. This takes 10 to 20 minutes, so run it in the background and check on it. If it stops, run it again: it continues where it left off. Look at 3 frames from every scene, including the last one. Check that nothing runs off the right edge, jumps backward at the end, or shows the wrong picture.

Needs `pip install --break-system-packages bpy soundfile numpy opencv-python-headless pyyaml pillow`, plus Playwright and ffmpeg.

## Sound

The music is played by real recorded instruments in `tools/band` (drum kit, electric and upright bass, piano, trumpet, trombone, marimba, glockenspiel, plucked strings), all public domain, so it is safe for business accounts and ads. `tools/sound.py` arranges it: a quiet opening so the first sound effect lands, the full band at scene 2, the melody halfway, and a big last chord. Never go back to computer-made tones for the music.

- `music:` at the top of the file: `bright` (upbeat soul), `cool` (sly after-hours swing), `warm` (playful plucked strings), `pulse` (driving brass). Use a different one from last week. After every four posts, write a new song in `SONGS` (4 bars of bass, chords, drums and two melodies, in one key, with melody notes that belong to each chord) so the Reels don't repeat.
- `sound:` on the first scene: `ring` (phone), `paper` (notes slapping down), `powerdown` (a machine dying), `typing` (keys, then a reply), `knock`, or `ding`. If none fits, add a new one to `hook()`, timed to the movement.
- `hits` must match the moments when things land in the scene file.
- The Reel must still make sense with the sound off.
