---
title: "Why Visitors Leave a Website: The Basics of UX"
slug: why-visitors-leave-a-website
date: 2026-12-28
updated: 2026-12-28
category: UX & design
description: "Why people leave websites, in plain English: slow pages, unclear messages, cramped mobile layouts, and missing trust, plus how UX teams measure and test."
keywords: why visitors leave a website, website bounce rate, engagement rate, user experience basics, what is UX, Core Web Vitals, usability testing, mobile website design
cover_alt: Line drawing of two overlapping screens with an orange cursor arrow, representing user experience design
related: services#ux
summary:
  - People commonly leave a website for one of four reasons, which are that it is slow, unclear, awkward on a phone, or hard to trust.
  - In July 2025 data from the HTTP Archive, 48% of mobile websites met Google's three Core Web Vitals targets for speed, responsiveness, and stability.
  - Contentsquare's 2026 benchmark found that 35.2% of website sessions were affected by some kind of friction, such as slow pages or rage clicks.
  - In Google Analytics 4, a bounce is a session that lasted 10 seconds or less, had no key event, and included fewer than two page views.
  - A bounce is not always a failure. Someone who finds a phone number in eight seconds and calls also counts as one.
faq:
  - q: What does UX stand for?
    a: UX stands for user experience. It covers how easy, clear, and pleasant something is to use, from the first glance at a page to the moment a person finishes what they came to do.
  - q: What is a good bounce rate?
    a: There is no single good number. Contentsquare puts the average for most websites anywhere from 26% to 70%, and the figure varies with the type of page, so many teams compare a page with its own past results.
  - q: What is a rage click?
    a: A rage click is a burst of clicks on the same spot, usually because nothing happened the first time. Contentsquare counts at least three clicks on an element in less than two seconds.
  - q: What is the difference between UX and UI?
    a: UI, or user interface, is what a person sees and touches, such as buttons, menus, and colors. UX is the whole experience of using those pieces to get something done.
---

Someone searches for a service, taps a result, and waits. The page is still loading. They tap back and choose the next name on the list. The whole visit took a few seconds, and the business never knew it happened.

Those quiet exits are what user experience work tries to understand. This guide covers the common reasons people leave a website, what bounce rate and engagement rate really measure, and how teams find out what went wrong.

## Why do people leave a website?

People usually leave a website because it is slow, unclear, hard to use on a phone, or difficult to trust. User experience, or UX, is the practice of designing around those moments so a visitor can do what they came to do.

Friction is common. Contentsquare, an analytics company, studied 99 billion sessions on more than 6,500 websites for its 2026 benchmark. A session is one visit, from arrival to exit. It found that 35.2% of sessions were affected by some kind of frustration, such as a slow page, a technical error, or a button clicked again and again.

Not every exit is a problem, though. Some people were never a fit, and some got their answer right away. The useful question is why a person who wanted to stay did not.

## How fast does a website need to load?

Google's guidance counts a page as fast when its main content appears within 2.5 seconds. That is one of three measurements Google calls Core Web Vitals:

- **Loading.** The largest item on the screen appears within 2.5 seconds. The technical name is Largest Contentful Paint.
- **Responsiveness.** The page reacts to a tap or click within 200 milliseconds, or one fifth of a second. This is Interaction to Next Paint.
- **Stability.** The layout stays put instead of jumping around as it loads. This is Cumulative Layout Shift, and a score of 0.1 or lower counts as good.

A site meets a target when at least 75% of its page views do. The HTTP Archive, a project that tracks how the web is built, reported that 48% of mobile websites met all three in July 2025. Loading was the most common weak spot.

![Bar chart of the share of mobile websites that meet each Core Web Vitals target](mobile-vitals.png "Share of mobile websites with a good score on each Core Web Vital. Source: HTTP Archive Web Almanac 2025, July 2025 data.")

Speed also lines up with staying. In an older study from 2020, Google's Chrome team analyzed millions of page visits. On sites that met the targets in use at the time, people were 24% less likely to leave before anything appeared on the screen. That is a pattern across many sites, not a promise about any single one.

## How quickly do visitors decide to stay?

Much of the decision happens in about the first 10 seconds. Nielsen Norman Group, a user experience research firm, reached that conclusion from a Microsoft Research analysis of more than 2 billion page visits. The article dates from 2011, so the exact timing may have shifted, but it is still a widely cited look at how attention behaves.

The pattern was not a steady trickle. The risk of leaving was highest at the start. People who made it to about half a minute had a fair chance of staying much longer.

That puts pressure on the top of the page. In those first seconds, a new visitor is generally trying to answer three questions:

1. **What is this?** The product or service, in ordinary words.
2. **Is it for me?** The location, situation, or type of customer it serves.
3. **What can I do here?** The next step, such as reading prices, booking, or calling.

Here is a made-up example. A headline that says "Solutions for modern living" answers none of the three. "Same-day plumbing repair in Garland" answers the first two in five words, and a visible phone number handles the third.

## What makes a website hard to use on a phone?

A website is hard to use on a phone when it was planned for a large screen and then squeezed to fit a small one. Text shrinks, menus hide, and buttons crowd together.

Fingers are part of the reason. Google's web.dev guidance describes a comfortable touch target as about 48 pixels wide and tall, which works out to around 9 millimeters, or roughly the size of a finger pad. It also suggests about 8 pixels of space between targets. The Web Content Accessibility Guidelines, the international standard for accessible websites, set a lower minimum of 24 by 24 pixels with some exceptions.

Common trouble spots on small screens include:

- Links stacked so closely that people tap the wrong one
- Pop-ups with a close button too small to hit
- Forms that ask for far more than the task needs
- Text that requires zooming in
- Phone numbers that are pictures instead of tappable links

Small targets affect some people more than others. The accessibility guidelines note that people with limited dexterity can find it difficult to hit small targets that sit close together.

## What makes visitors trust or doubt a website?

Visitors tend to doubt a website when something is hidden, broken, or surprising. Online stores offer some of the clearest evidence, because the moment of doubt can be measured at checkout.

Baymard Institute, which researches online shopping, asked U.S. shoppers why they had abandoned a purchase. Leaving out those who were only browsing, 40% pointed to extra costs that were too high, such as shipping, taxes, and fees. Another 19% did not trust the site with their card information, 18% were asked to create an account, and 17% ran into errors or a crash.

Service businesses do not always have a checkout, but similar doubts can appear in other forms. Outdated hours, a missing address, or a contact form that gives no confirmation all leave a visitor guessing. Accurate details also matter beyond the page itself, since they feed into [how AI assistants decide which local businesses to mention](/blog/how-ai-assistants-decide-which-businesses-to-mention).

## What do bounce rate and engagement rate mean?

Engagement rate is the share of visits that show some sign of interest, and bounce rate is the share that do not. In Google Analytics 4, the two always add up to 100%.

A session counts as engaged when it does at least one of these things:

- Lasts longer than 10 seconds
- Includes a key event, meaning an action the business has marked as important, such as a form submission
- Includes at least two page views

Everything else is a bounce. This differs from the older version of Google Analytics, where any single-page visit could count as a bounce, even a long one.

Context decides whether the number is good or bad. Contentsquare notes that news pages and blog posts tend to have higher bounce rates because people read what they came for and leave. A high bounce rate on a booking page tells a different story. The rate says that people left. It does not say why.

## How do UX teams find and test problems?

UX teams combine numbers, which show where people leave, with observation, which shows why. Most projects follow a loop like this one:

![Five-step diagram of how a UX team finds and tests a website problem](ux-test-loop.png "A simplified version of how teams investigate a website problem. Real projects vary.")

Observation usually means usability testing: watching real people try to complete a task, such as finding a price, without helping them. The groups can be small. In a well-known article from 2000, Nielsen Norman Group estimated that five participants reveal about 85% of the usability problems, provided they are similar people using the site in similar ways. It suggested several small rounds instead of one large one.

For the comparison step, larger sites often use an A/B test, which shows two versions to different visitors at the same time. That takes a lot of traffic to produce a reliable answer. Smaller sites more often compare results before and after a change, which is simpler but easier to misread, since seasons and advertising also move the numbers.

A website is only one stop in a longer story. Teams often place these findings on a [customer journey map](/blog/what-is-a-customer-journey-map) to see what happened before and after the visit. For how this kind of research fits with design work, see [UX and UI design](/services#ux).

## Sources

- [Contentsquare: How Frustration Impacts Digital Experiences in 2026](https://contentsquare.com/guides/digital-experience-benchmark/frustration/), April 2026
- [Contentsquare: Benchmark Statistics 2026](https://contentsquare.com/blog/digital-experience-benchmark-statistics-2026/), November 2026
- [Contentsquare: What Is Bounce Rate in Google Analytics?](https://contentsquare.com/guides/google-analytics-glossary/bounce-rate/), October 2025
- [HTTP Archive: Web Almanac 2025, Performance](https://almanac.httparchive.org/en/2025/performance), January 2026
- [Google web.dev: How the Core Web Vitals metrics thresholds were defined](https://web.dev/articles/defining-core-web-vitals-thresholds), May 2025
- [Chromium Blog: The Science Behind Web Vitals](https://blog.chromium.org/2020/05/the-science-behind-web-vitals.html), May 2020
- [Google Analytics Help: Engagement rate and bounce rate](https://support.google.com/analytics/answer/12195621?hl=en)
- [Baymard Institute: Cart Abandonment Rate Statistics](https://baymard.com/lists/cart-abandonment-rate), October 2026
- [Nielsen Norman Group: How Long Do Users Stay on Web Pages?](https://nngroup.com/articles/how-long-do-users-stay-on-web-pages/), September 2011
- [Nielsen Norman Group: Why You Only Need to Test with 5 Users](https://nngroup.com/articles/why-you-only-need-to-test-with-5-users/), March 2000
- [Google web.dev: Accessible tap targets](https://web.dev/articles/accessible-tap-targets), March 2020
- [W3C: Understanding Target Size (Minimum)](https://www.w3.org/WAI/WCAG22/understanding/target-size-minimum.html), November 2026
