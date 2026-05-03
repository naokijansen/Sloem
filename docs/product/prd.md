# Sloem v1.0 — Product Requirements Document

**Target ship date: July 1st, 2026**
**Platform: Native iOS (SwiftUI)**

---

## Problem Statement

People who want to read more poetry have no good daily ritual for it. Existing poetry apps are either social media platforms disguised as reading tools, outdated and poorly designed, or deliver poems without any personalisation. The result is that most people who love literature end up not reading it — not because they don't want to, but because nothing makes it easy, beautiful, or personal enough to become a habit.

---

## Solution

Sloem delivers one carefully selected poem per day, chosen based on the reader's taste profile. There is no feed, no infinite scroll, no social layer. The experience is a ritual: open the app, read the poem, return tomorrow. The app grows with the reader — an archive of every poem they've received, a collection of poems they've kept. Widgets keep the poem ambient on the home screen and lock screen throughout the day, replacing the noise of notifications with something worth looking at.

---

## User Stories

### Onboarding

1. As a new user, I want to answer a short set of taste questions, so that my first poem feels personally chosen rather than random.
2. As a new user, I want the taste questions to feel like a ritual rather than a sign-up form, so that the onboarding sets the tone for the whole app.
3. As a new user, I want to see a smooth "finding your poem" transition after completing the taste questions, so that the algorithm feels like curation, not computation.
4. As a new user, I want my first poem to appear as the climax of onboarding, so that I experience the product's value before being asked for anything else.
5. As a new user, I want to be asked about notification timing after I've read my first poem, so that the request feels natural rather than premature.
6. As a new user, I want the onboarding to complete without requiring an account or email, so that I can experience the product immediately with no friction.

### Daily Poem

7. As a reader, I want to receive one new poem each day, so that reading poetry becomes a daily ritual rather than a browsing session.
8. As a reader, I want the poem to appear fullscreen with no distractions, so that I can give it my full attention.
9. As a reader, I want the poem to feel like it was chosen for me, so that each day feels personal rather than arbitrary.
10. As a reader, I want the poem to fit on one screen without scrolling, so that it can be read in a single sitting.
11. As a reader, I want to see the poem's title, author, and publication year, so that I can learn about the poem's context.
12. As a reader, I want to keep a poem to my collection with a single tap, so that I can save poems that resonate without leaving the reading experience.
13. As a reader, I want to share a poem via the native iOS share sheet, so that I can send a poem to someone without the app needing a social layer.

### Archive

14. As a returning reader, I want to scroll back through poems I've already received, so that I can revisit past readings.
15. As a free user, I want access to the last 7 days of my archive, so that I have a meaningful window of recent history.
16. As a free user, I want to understand clearly that my archive only goes back 7 days, so that the limitation doesn't feel like a surprise.
17. As a paid user, I want access to my full poem history from day one, so that the app becomes a permanent personal literary diary.
18. As a reader, I want the archive to grow backwards through time, so that the app feels like a record of my reading life rather than a library.

### Kept Poems

19. As a free user, I want to keep up to 5 poems in my collection, so that I can save my favourites within a clear free-tier limit.
20. As a free user, I want to see how many kept slots I have remaining, so that I can make intentional choices about what to save.
21. As a paid user, I want to keep unlimited poems, so that my collection can grow without restriction.
22. As a reader, I want a dedicated view of all my kept poems, so that I can browse my personal collection separately from the daily archive.

### Widgets

23. As a reader, I want a home screen medium widget that shows today's full poem, so that the poem is ambient throughout my day without opening the app.
24. As a reader, I want a lock screen widget that shows the poem title and first line, so that I see something beautiful every time I wake my phone.
25. As a reader, I want widgets to update daily with the new poem, so that the widget stays current without any manual action.
26. As a reader, I want widgets to open the full poem in the app when tapped, so that I can read the full text if the widget excerpt catches my interest.

### Notifications

27. As a reader, I want to choose what time I receive my daily poem notification, so that the ritual fits my routine.
28. As a free user, I want a sensible default notification time, so that the ritual starts immediately without requiring configuration.
29. As a paid user, I want to customise my notification time from settings, so that I can adjust the ritual as my schedule changes.
30. As a reader, I want the notification copy to feel unhurried and considered, so that it reinforces the app's tone rather than feeling like an alert.

### Subscriptions

31. As a new user, I want a 7-day free trial of the paid tier, so that I can experience the full product before committing.
32. As a user, I want to choose between a yearly subscription and a lifetime purchase, so that I can pick the option that matches how I think about the app.
33. As a user, I want to see a paywall that explains what I'm unlocking rather than just listing a price, so that the upgrade feels worthwhile.
34. As a user, I want to restore my purchases on a new device, so that I don't lose my paid access.
35. As a user, I want the free tier to remain genuinely useful, so that I don't feel punished for not paying.

### Taste Calibration

36. As a reader, I want my poem selections to improve over time as the algorithm learns my responses, so that the ritual becomes more personal the longer I use it.
37. As a reader, I want the algorithm to occasionally serve me something unexpected, so that the selection never feels mechanical or predictable.
38. As a reader, I want poems to never repeat, so that every day brings something new.

---

## Implementation Decisions

### Platform and infrastructure

- Native iOS SwiftUI — no React Native, no Expo, no cross-platform framework
- No backend for v1 — all data persisted locally via UserDefaults/App Groups
- Poems bundled as a static JSON file compiled into the app binary
- App updates serve as the mechanism for adding new poems post-launch
- Supabase deferred to v1.1 (cross-device sync, account persistence)

### Poem database

- Canonical database: the higher-confidence production DB (~7,000+ short poems)
- Poems tagged against all 6 taste axes using an AI tagging script (Claude/GPT) before export
- Exported to JSON and bundled with the app
- Legal basis: public domain (authors deceased before 1955; translations pre-1927 US / pre-1955 EU)

### Taste calibration system

- 6 axes: Solitude/Community, Melancholy/Vitality, Abstraction/Concreteness, Modern/Classical, Spiritual/Secular, Inward/Outward
- Each axis stored as a continuous value, not a binary
- Selection algorithm: exclude seen poems → score by axis similarity → randomise among top candidates
- Diversity boost deferred to v1.1

### Widgets

- Implemented via WidgetKit as a separate Xcode target
- App Groups used to share poem data between the main app and the widget extension
- Two widget types at launch: lock screen (small) and home screen (medium)
- Widgets update on a daily timeline schedule

### Subscriptions

- RevenueCat SDK for subscription management and entitlement checking
- StoreKit 2 products configured in App Store Connect
- Entitlements: `premium` unlocks full archive, unlimited kept poems, custom notification time
- 7-day free trial on yearly subscription
- Paywall shown at the natural friction point (hitting free-tier limits), not during onboarding

### Analytics

- PostHog Swift SDK
- Key events: `onboarding_completed`, `poem_viewed`, `poem_kept`, `poem_shared`, `widget_added`, `paywall_seen`, `subscription_started`
- No personally identifiable data collected

### Onboarding architecture

- Taste calibration questions presented before account creation (no account required)
- "Finding your poem" loading state bridges onboarding to first poem
- Notification permission requested after first poem is displayed, not before
- Onboarding state stored locally; no server round-trip required

---

## Testing Decisions

### What makes a good test for Sloem

Tests should verify observable user-facing behaviour, not internal implementation details. A good test for Sloem answers: "does the user get the right poem?", "does the free-tier limit enforce correctly?", "does the widget show the right content?" — not "does this function return this internal value?"

### Modules to test

- **Poem selection algorithm** — given a user taste profile and a corpus of tagged poems, assert that: excluded poems are never returned, top-scoring poems appear more frequently than low-scoring ones, no poem repeats across consecutive selections
- **Free-tier gating** — assert that archive access beyond 7 days is blocked for free users, that kept poems cap at 5 for free users, that custom notification time is unavailable for free users
- **Taste axis scoring** — given a poem's axis values and a user's axis values, assert correct similarity scores
- **Widget data sharing** — assert that the widget reads today's poem correctly from the shared App Group container

### Defer testing of

- UI layout and visual correctness — covered by manual device testing
- RevenueCat entitlement logic — RevenueCat's own sandbox environment is the test harness

---

## Out of Scope (v1.0)

- **Backend / Supabase** — no cloud sync, no accounts, no server
- **Personal notes** — deferred to v1.1
- **Re-doing taste calibration** — settings screen for this deferred to v1.1
- **Diversity/staleness boost** in selection algorithm — deferred to v1.1
- **Standby mode widget** — deferred to v1.1
- **Social features** — out of scope permanently for the v1 philosophy
- **Infinite scroll / explore mode** — contradicts the core single-poem ritual
- **Android / web app** — native iOS only
- **Sentry crash reporting** — deferred to v1.1
- **Weather / seasonal poem selection** — future idea, not v1
- **Calendar view** — future idea, not v1

---

## Further Notes

- Sloem is a **candy product** (desire/identity-driven, not solving an urgent pain). This means first impressions are the primary conversion lever. The quality of the first poem and the feeling of the onboarding matter more than feature completeness.
- The poem archive is the strongest paid-tier hook — not notes, not extra features. Someone on day 60 discovering their history is gone is the natural conversion moment. This should be surfaced clearly but not aggressively during onboarding.
- Poet diversity is a known gap in the current corpus (skews white/European). Addressed post-launch via additional curation.
- The web/PWA prototype (`apps/web/`) is a design reference only and is not a launch deliverable.
