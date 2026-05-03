# Sloem — Deployment Roadmap

**Ship date: July 1st, 2026**
**Target: App Store, native iOS, no backend**

---

## Decisions locked

| Decision | Choice |
|---|---|
| Platform | Native iOS, SwiftUI |
| Backend | None for v1 — poems bundled as local JSON |
| Subscriptions | RevenueCat + StoreKit 2 |
| Analytics | PostHog Swift SDK |
| Crash reporting | Defer to v1.1 |
| Widgets | Lock screen + home screen medium — v1 |
| Notes | Cut — v1.1 |
| Ship date | July 1st, 2026 |

---

## Free vs Paid

| | Free | Paid |
|---|---|---|
| Daily poem | ✓ | ✓ |
| Archive | Last 7 days | Full history |
| Kept poems | 5 max | Unlimited |
| Notification time | Default | Custom |
| Widgets | ✓ | ✓ |

---

## Week 1 — Foundation (May 3–9)

**Goal: unblock everything downstream**

- [ ] Apply for Apple Developer account ($99) — do this today
- [ ] Decide canonical poem database: 7209-poem DB (confidence 0.989) vs 713-poem DB (confidence 0.702) vs merged
- [ ] Reconcile DB count discrepancies in docs
- [ ] Write AI tagging script — score each poem against the 6 axes using Claude/GPT
- [ ] Run tagging on final DB, export to tagged JSON
- [ ] Commit all currently untracked code to git (web prototype + native app)

---

## Week 2–3 — Core Experience Polish (May 10–23)

**Goal: the first poem moment feels ceremonial**

- [ ] Onboarding redesign — ritual feel, not a form
  - Smooth animations between questions
  - Progress indicator that feels like anticipation, not a counter
  - "Finding your poem..." loading/reveal transition after final question
  - Notification permission ask moved to *after* first poem lands
- [ ] Wire real poems into native app — replace hardcoded poems with tagged JSON
- [ ] Daily poem fullscreen view — polish typography, spacing, transitions
- [ ] Archive view — 7-day free / full history paid, scroll behaviour
- [ ] Kept poems — 5 cap for free, unlimited for paid, UI finalised
- [ ] Dark mode pass

---

## Week 4–5 — Widgets + Subscriptions (May 24–June 6)

**Goal: retention infrastructure and monetisation working**

- [ ] WidgetKit target added to Xcode project
- [ ] App Groups configured — shared data between app and widgets
- [ ] Home screen medium widget — shows full poem, updates daily
- [ ] Lock screen widget — title + first line, minimal, beautiful
- [ ] RevenueCat SDK integrated
- [ ] StoreKit 2 products configured in App Store Connect
  - Monthly (optional), Yearly, Lifetime
  - 7-day free trial on subscription options
- [ ] Free/paid gating wired to RevenueCat entitlements (replace local toggle)
- [ ] PostHog Swift SDK integrated — key events: onboarding complete, poem viewed, kept, widget added, paywall seen, subscribed

---

## Week 6 — Polish + Real Device Testing (June 7–13)

**Goal: zero embarrassing bugs before App Store prep**

- [ ] Full onboarding → poem → archive → kept poems flow on real device
- [ ] Widget rendering tested on real device (simulator isn't enough)
- [ ] Edge cases: day 1, day 2, day 8 as free user (archive cutoff moment)
- [ ] Notification delivery tested at custom time
- [ ] Paywall flow tested end-to-end with RevenueCat sandbox
- [ ] App icon finalised (all required sizes)
- [ ] Widget designs finalised

---

## Week 7 — App Store Prep (June 14–20)

**Goal: everything App Store needs, ready to submit**

- [ ] App Store Connect — app record created, bundle ID, capabilities
- [ ] Screenshots — 6.7" iPhone Pro Max (required), 6.1" iPhone (recommended)
  - Key screens: onboarding question, "finding your poem" reveal, daily poem fullscreen, home screen widget, lock screen widget
- [ ] App name, subtitle (30 chars), description, keywords
- [ ] Privacy policy — simple hosted page (GitHub Pages or Notion public page is fine)
- [ ] Age rating questionnaire completed
- [ ] TestFlight internal build submitted and tested on personal device
- [ ] Review notes drafted (explain poem content, subscription model)

---

## Week 8 — Submit + Buffer (June 21–27)

**Goal: submitted before June 25th to hit July 1st**

- [ ] Final build submitted to App Store review
- [ ] App Store review typically 1–3 days, occasionally 7
- [ ] Fix any rejection issues fast
- [ ] Prepare launch: notify anyone who should know

**Submit no later than June 24th.**

---

## July 1st — Ship

---

## v1.1 (post-launch, based on real user feedback)

- Personal notes on poems
- Supabase backend + account + cross-device sync (migration: local → cloud export)
- Re-do taste calibration in settings
- Staleness/diversity boost in algorithm ("a poem that chose you")
- Standby mode widget
- Diversify poet list (currently skews white/European)
- Sentry crash reporting
- "On this day" re-surfacing for long-term users
- Calendar view

---

## What this is not

- A PWA or web launch — the web prototype is a design reference, not a product
- A backend-dependent product — v1 ships entirely offline-capable
- A soft launch or TestFlight beta — App Store day one, no waiting room
