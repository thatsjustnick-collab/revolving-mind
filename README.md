# revolvingmindmedia.com

Static site for Revolving Mind Media, hosted on Netlify and deployed from this repository.

- `src/build.py` builds every page into `site/` (committed). Prices, packages, and pages live in that file.
- `content/posts/` holds blog posts (Markdown). A post goes live on its `date` (Central time).
- `content/calendar.yaml` is the 12-week topic plan. `EDITORIAL.md` is the writing rulebook.
- `tools/images.py` makes branded covers and figures. `tools/check.py` blocks a bad publish.
- `netlify/functions/submission-created.mjs` sends the branded form emails (needs RESEND_API_KEY in Netlify).

## Publish a change

    pip install markdown pyyaml pillow
    python3 src/build.py site
    python3 tools/check.py
    git add -A && git commit -m "Describe the change" && git push

Netlify deploys every push to `main` automatically.

## Weekly blog

A scheduled task runs every Monday morning (Central). It picks that Monday's topic from
`content/calendar.yaml`, researches it, writes the post by the rules in `EDITORIAL.md`, makes the images,
builds, runs the checks, and pushes. Netlify publishes it within a minute or two.
