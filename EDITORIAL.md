# Blog editorial rules

Every post on revolvingmindmedia.com/blog follows these rules. The weekly task and anyone writing by hand use them.

## Voice and purpose

- **Educational, not salesy.** Explain how things work. No pitches, no "contact us today," no claims that Revolving Mind Media is best.
- **Not advice.** Describe what something is, how it generally works, and what research shows. Never tell the reader what they should do with their business, money, legal situation, health, or investments. Use "businesses commonly," "research suggests," "teams often." Avoid "you should," "you must," "we recommend."
- **Plain English.** Short sentences. Define every term of art the first time it appears.
- **No em-dashes** anywhere: title, body, captions, FAQ. Use commas, periods, or colons.
- Say "Revolving Mind Media" in full. Never mention clients by name unless the post is an approved case study.

## Facts and sources

- Every statistic, date, or quoted finding comes from a source that was opened and read for this post. A search snippet is not a source.
- Prefer primary research and official documentation (Google, platform help centers, government sites, established research firms) from the last 2 years.
- Use at least 2 sources. List them under a final `## Sources` heading as `[Title](url), Month Year`.
- Never invent numbers, examples, quotes, or studies. If a fact cannot be confirmed, leave it out.
- Legal or regulatory topics (privacy, NIL, CAN-SPAM, TCPA, ADA) are described only in general terms, with a line noting that rules vary and readers should consult a qualified professional.

## Structure (built for SEO and AI search)

- Title: 45 to 70 characters, contains the main search phrase, no clickbait.
- Front matter `description`: 140 to 160 characters, states what the reader learns.
- `summary`: 3 to 5 "Key takeaways," each a complete sentence that could be quoted on its own, with a specific fact where possible.
- Body: 1,000 to 1,600 words. Open with 2 short paragraphs that set up the question. Then 4 to 7 `##` sections whose headings are questions people actually search ("What is...?", "How does...?", "Why...?"). The first sentence under each heading answers it directly.
- `faq`: 3 to 5 questions with 1 to 3 sentence answers. Do not repeat a heading word for word.
- One natural internal link to the `related` page from the calendar, using a path like `/services#ai`. No other promotional links.
- `keywords`: 5 to 8 phrases a person would search.

## Images

- Every post gets a cover: `python3 tools/images.py cover <slug> "<title>" "<category>"`.
- Every post gets at least one figure that teaches something: a `bars` chart of sourced numbers (source line required) or a `steps` diagram of a process. Images are generated from brand templates only. No stock photos, no AI-generated photos of people, no logos of other companies.
- Alt text describes what the image shows. Captions (the quoted title in the markdown image) say what the figure means and name the source.

## File format

`content/posts/YYYY-MM-DD-<slug>.md`:

```
---
title: ...
slug: lowercase-words-with-hyphens
date: YYYY-MM-DD
updated: YYYY-MM-DD
category: (from the calendar)
description: ...
keywords: phrase one, phrase two, ...
cover_alt: ...
related: services#ai
summary:
  - ...
faq:
  - q: ...
    a: ...
---
Body in Markdown. Figures: ![Alt text](figure-name.png "Caption. Source: X, 2026.")
```

Every post page automatically shows the educational disclaimer and a link to the Terms of Use.
