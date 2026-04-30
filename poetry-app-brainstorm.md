# Poetry App - Brainstorm & Specification

## Quick Navigation

- [Vision](#vision)
- [Big Question](#big-question)
- [Roadmap](#roadmap)
- [Critical Reflection](#critical-reflection)
- [Tech Stack](#tech-stack)
- [Core Concept](#core-concept)
- [MVP Features](#mvp-features-launch)
- [Free vs Paid Tiers](#free-vs-paid-tiers)
- [Tagging & Selection Logic](#tagging--selection-logic)
- [Poem Supply](#poem-supply)
- [Mascot - The Raven](#mascot---the-raven)
- [Future Ideas](#future-ideas-not-for-launch)
- [Competitive Research](#competitive-research)

---

## Vision

A single poem per day, chosen for you, meant to slow you down.
Not a feed. Not content consumption. A ritual.

Find new meaning in little things with literature. Romanticise your life with poetry.

---

## Big Question

Who is this for? For people who want to feel more, not scroll more. Literature for people who miss reading.

---

## Critical Reflection

### What's Working Well

- **The restraint is the product.** Anti-feed approach, scarcity model, the one-poem limit.
- **The onboarding → tagging → selection pipeline.** People don't know what kind of poem they want - inferring it through axes they can actually navigate.
- **Monetisation is honest.** Not locking the core experience behind a paywall. Charging for more of what already works. 7-day archive limit for free users is good friction.

### Things to Reconsider

- **One screen constraint might be too rigid.** Some of the best poems are a tad longer and still preserve the quick-read ethos.
- **Poet list skews heavily white and European.** Needs diversifying.
- **Algorithm might need a staleness check.** Add a diversity boost - after 7-10 poems, ignore the profile and serve something orthogonal. Can be framed as "a poem that chose you" rather than "a poem for you."
- **Favourites needs a better name.** Consider: *kept*, *saved*, *held*, or even just *yours*.

### Execution Notes

- **Test notification copy obsessively.** "Would you like to set a certain time to read a poem?" could work, but consider: "When do you want to slow down tomorrow?" or "Pick a time to pause." Mornings are smart - might have to A/B test whether explicitly saying "morning" increases conversions vs. leaving it implicit.
- **7-day free trial archive needs clear communication.** Can't have someone discover on day 8 that yesterday's poem is gone. Surface this during onboarding: "Your archive keeps the last 7 days - upgrade to keep them all." Make it a feature, not a surprise.
- **Tag ontology will evolve.** Start with 6 axes but plan to add/refine as you see what actually clusters well. Spiritual/secular is hard to tag reliably without reading closely. Natural/urban or body/mind might be easier to operationalise.

### Structural Risk: Churn After Month One

The novelty of "one poem a day" is beautiful, but sustaining daily engagement is hard. The growing archive helps, but what keeps someone opening the app on day 45?

Some ideas:
- Subtle streaks (not gamified, just "you've read 30 poems" acknowledgment)
- Occasional "on this day last year" re-surfacing of old poems (if they've been a user that long)
- A very gentle prompt after 30 days: "Would you like to revisit your profile?" (in case their mood has shifted)

---

## Roadmap

### Lane 1: Content (the foundation - nothing works without poems)

Everything downstream depends on having real, tagged poems ready.

- [ ] Download `gutenberg-poetry.ndjson.gz` from Allison Parrish's repo
- [ ] Download Project Gutenberg poetry metadata
- [ ] Write Python script to reconstruct poems from lines
- [ ] Filter poems to fit one screen (under N words/lines)
- [ ] Join poems with author + publication year
- [ ] Verify legal status (author died before 1955, translations pre-1927 US / pre-1955 EU)
- [ ] Apply screen test: does it fit, does it stand alone?
- [ ] Select initial set of 500 poems
- [ ] Tag each poem across the 6 axes (solitude/community, melancholy/vitality, etc.)
- [ ] Export as CSV/JSON ready for Supabase import

### Lane 2: Design (do alongside Lane 1)

- [ ] Lock the raven mascot in ComfyUI (generate base → learn ComfyUI → create consistent pipeline)
- [ ] Produce multiple mascot poses/expressions from locked reference
- [ ] Finish Figma screens for core flows (onboarding, daily poem, archive, favourites)
- [ ] Nail the onboarding flow visually
- [ ] Define the full visual language (typography, colours, spacing, icon style)
- [ ] List specific anti-patterns from competitor review (TODO from research)

### Lane 3: Code (only after Lane 1 and 2 have momentum)

- [ ] Set up Supabase project (database schema, tables for poems/users/tags/history)
- [ ] Implement Supabase Auth + Apple Sign-In
- [ ] Build onboarding flow → store user tag profile
- [ ] Daily poem delivery logic + selection algorithm (exclude seen, score by similarity, randomise top X)
- [ ] Fullscreen poem view
- [ ] Archive scroll (growing backwards, day by day)
- [ ] Favourites folder (bookmark, folder view)
- [ ] Personal notes on poems
- [ ] Free/paid tier gating (archive depth, notes limit, favourites limit)

### Lane 4: Polish & Launch Prep (last)

- [ ] Push notifications via APNs (user-chosen delivery time)
- [ ] PostHog analytics integration
- [ ] Sentry crash reporting
- [ ] Privacy policy
- [ ] Subscription setup (7-day free trial, yearly + lifetime options)
- [ ] TestFlight distribution
- [ ] App Store listing prep

---

## Tech Stack

| Category | Tool |
|---|---|
| Database | Supabase |
| Authentication | Supabase Auth / Apple Sign-In |
| Crash Reporting | Sentry |
| Analytics | PostHog |
| Design | Figma |
| IDE | Windsurf |
| Distribution | Xcode + TestFlight |
| Push Notifications | APNs (Apple Push Notification Service) |
| Legal | Privacy Policy (required) |

---

## Core Concept

An app that delivers one daily poem. Just one. It fits on one screen and is read quickly. Poems are tied to onboarding questions - personality traits connect a person to specific poems.

Key principles:
- Made to slow you down
- One a day - keep the information stream down
- No likes, comments, or metrics
- Fullscreen, no scroll distractions

---

## MVP Features (Launch)

### 1. Onboarding

Forced-choice questions that map directly to tags (not personality types). A quiet calibration.

| Axis | Pole A | Pole B |
|---|---|---|
| 1 | Solitude | Community |
| 2 | Melancholy | Vitality |
| 3 | Abstraction | Concreteness |
| 4 | Modern | Classical (or by stylistic movement) |
| 5 | Spiritual | Secular |
| 6 | Inward | Outward |

These form 6-8 axes as continuous values, not binary categories.

### 2. Daily Poem Delivery

- One poem per day, delivered at a user-chosen time
- Fullscreen presentation, no scroll distractions
- Notification prompt: "Would you like to set a certain time to read a poem? We recommend the morning - take your time, it might stick with you for the rest of the day."

### 3. Growing Archive

- On day two the homepage becomes scrollable
- Opening the app shows today's new poem; scroll down to see previous days
- Cannot scroll ahead or browse everything
- Creates scarcity, personal history, and emotional attachment

### 4. Favourites Folder

- Bookmark icon to save poems
- A folder view for accessing saved favourites

---

## Free vs Paid Tiers

### Free Tier
- One new daily poem each day
- Archive limited to the last 7 days (no back-scrolling beyond that)
- Maximum of 3 personal notes
- Maximum of 5 favourites
- Single default notification time

### Paid Tier
- Full historical archive (your personal poem diary)
- Unlimited personal notes on any poem
- Unlimited favourites
- Custom notification times

### Monetisation
- Subscription model with a 7-day free trial
- Yearly purchase or lifetime purchase options

---

## Tagging & Selection Logic

### Poem Tags
- Each poem carries 2-5 strong tags across the same axes used in onboarding
- 6-8 axes, scored as continuous values

### Selection Algorithm
1. Exclude poems already shown to the user (never repeat a poem)
2. Score remaining poems by similarity to user's profile (3+ matching tags = green light)
3. Randomise among the top-scoring candidates so it doesn't feel deterministic

---

## Poem Supply

### Public Domain Sources
- Project Gutenberg (via Allison Parrish's `gutenberg-poetry.ndjson.gz`)
- Poetry Foundation (use carefully)
- Internet Archive
- Bartleby
- Wikisource

### Initial Poet List
- Emily Dickinson
- Christina Rossetti
- A. E. Housman
- William Blake
- Walt Whitman
- John Keats
- Percy Bysshe Shelley
- Rainer Maria Rilke

### Legal Clarity
- Public domain if author died more than 70 years ago
- Translations must also be old enough
- Safe thresholds: authors who died before 1955; translations published before 1927 (US) or 1955 (EU)

### Screen Test Criteria
- Does it fit on one screen?
- Does it stand alone (no required context)?

### Data Pipeline
1. Download `gutenberg-poetry.ndjson.gz` from Allison Parrish's repo + Project Gutenberg poetry metadata
2. Use metadata to get author names and approximate first publication years for each `gid`
3. Script (Python/R):
   - Reconstruct poems from lines using blank lines or structural markers as boundaries
   - Filter to poems under N words/lines
   - Join each poem with author and publication year
   - Randomly select 500 poems as a starting set
4. Export as CSV or JSON for import into Supabase

---

## Mascot - The Raven

### Concept
A minimalist raven - symbolic and meditative. A silent witness, not a companion or coach. Think Duolingo-level polish but subdued, restrained, serious.

### Plan
1. Generate base mascot with AI (current v1 prompt below)
2. Learn ComfyUI to lock the character - create a consistent pipeline
3. Produce multiple poses/expressions from the locked reference

### V1 Prompt
> A minimalist raven mascot on a plain white background.
> Flat vector illustration style with smooth, rounded geometric shapes. Clean corporate illustration, no texture, no feather detail, no outlines or sketch lines.
> The raven has a compact, egg-shaped body and a slightly oversized round head. Short legs, small tucked wings close to the body. Calm, stationary posture facing forward.
> Eyes are simple and half-lidded—quiet, observant, contemplative. Not expressive, not cute, not playful. Small, understated beak.
> Color palette: deep charcoal black with subtle warm undertones, with a slightly lighter belly for gentle contrast. Minimal soft shading only to suggest volume—no gradients, no lighting effects, no highlights.
> No smile, no exaggerated emotions, no cartoon exaggeration, no anthropomorphic gestures, no motion, no props, no accessories, no background elements.
> The character feels symbolic and meditative—a silent witness rather than a companion or coach. Designed to remain clear and legible at small app icon sizes.
> Style inspired by modern tech illustration systems (Duolingo-level polish, Stripe, fintech apps), but subdued, restrained, and serious. Gentle rounded geometry, calm proportions, quiet presence.

### Design Principles
- Legible at app icon size
- No anthropomorphic gestures or cartoon exaggeration
- Flat vector, no texture/gradients/highlights
- Deep charcoal black, warm undertones, lighter belly

---

## Future Ideas (Not for Launch)

- **Seasonal & weather integration** - connect poem selection to the user's local season and weather
- **Calendar view** - navigate to specific days and poems; label days with colours
- **Reading room** - premium infinite scroll / explore mode (unlocked after X days)
- **Monthly reflection** - turn the archive into a personal literary diary
- **Explore tab** - unlocked after a streak threshold

### What Not to Do Yet
- Infinite scroll = consumption (contradicts the core philosophy)
- Social features or metrics

---

## Competitive Research

### Tools
- Sensor Tower
- AppFigures
- AppStoreSpy
- Asodesk (Asolutics)

### Apps Reviewed
- Poetry Pocket - Daily Poems
- The Poetry Corner
- Poetry - Daily Poems & Quotes
- Poetizer (poetry writing/sharing app)
- Poemly Daily Poems

Screenshots of each app lined up in Figma for reference.

### Takeaways
- Several apps were severely outdated
- Some were more poem-sharing social media than daily delivery
- One had an onboarding that was way too long for what it offered - felt soulless but was closest to the concept
- Mostly learned what **not** to do - visual inspiration was limited
- **TODO**: List specific anti-patterns and lessons from competitor review
