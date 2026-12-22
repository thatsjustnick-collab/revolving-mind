# Case studies: how to add one

A case study appears on the site only when its file says `approved: true`. Nothing is published before the client agrees.

1. Send the client the request and questions below.
2. Create `content/case-studies/<slug>.yaml` using this shape:

```
approved: false            # change to true only after the client approves the final wording in writing
client: Business name
slug: business-name
service: Website design    # what we did
summary: One sentence.
challenge: Two or three sentences.
work: ["What we did", "What we did", "What we did"]
results:                   # only numbers the client supplied, with the dates they cover
  - ["Number", "What it measures, and the period"]
quote: ""                  # exact words, approved
quote_by: Name, title
image: ""                  # a screenshot in content/images/case-studies/
image_alt: ""
```

3. Build and push. The Work page and its footer link appear with the first approved case study.

## Request to send a client

Subject: Could we feature your project?

Hi [name],

We're adding a few client stories to our website, and your project came to mind first. It would be a short page: what you needed, what we built, and how it's going, with a link to your site.

Would you be open to it? If so, a few quick answers would help:

1. What was the main problem before we started?
2. What do you use or notice most now?
3. Are there any numbers you're comfortable sharing, and what dates do they cover?
4. May we show screenshots and use your name and logo?

You'll see the final page and approve it before anything goes live, and we'll take it down any time you ask.

Thank you,
[your name]
