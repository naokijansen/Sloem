# Sloem — Compact State

Last reviewed: 2026-05-03
Branch: `sloem-state`
GitHub: https://github.com/naokijansen/Sloem

## Identity

Sloem is a poetry ritual app: **one poem per day, no feed, no noise**. Candy product (desire/identity-driven). First impression is the primary conversion lever.

## Decisions locked (2026-05-03)

| Decision | Choice |
|---|---|
| Platform | Native iOS, SwiftUI only. Web prototype is design reference, not a product. |
| Backend | None for v1 — poems bundled as local JSON, UserDefaults persistence |
| Subscriptions | RevenueCat + StoreKit 2 (yearly + lifetime, 7-day free trial) |
| Analytics | PostHog Swift SDK |
| Crash reporting | Deferred to v1.1 |
| Widgets | Lock screen + home screen medium — both in v1 |
| Notes | Cut from v1, ship in v1.1 |
| Ship date | July 1st, 2026 |
| Poem tagging | AI script (Claude/GPT) scoring against 6 axes |

## Free vs paid

| | Free | Paid |
|---|---|---|
| Daily poem | ✓ | ✓ |
| Archive | Last 7 days | Full history |
| Kept poems | 5 max | Unlimited |
| Notification time | Default | Custom |
| Widgets | ✓ | ✓ |

## Key docs

- `docs/product/roadmap.md` — week-by-week plan to July 1st
- `docs/product/prd.md` — full PRD with user stories and implementation decisions
- `docs/product/poetry-app-brainstorm.md` — original vision and spec
- GitHub issues: https://github.com/naokijansen/Sloem/issues (19 issues, full roadmap)

## Current project layers

### 1. Native SwiftUI app (primary product)

- `apps/ios/Sloem.xcodeproj`
- `apps/ios/Sloem/SloemApp.swift` — monolithic, all logic in one file (fine for now)

Features built: onboarding taste calibration, daily poem selection algorithm, archive, kept poems, personal notes, free/paid gating, local notifications, share sheet, dark mode, UserDefaults persistence.

Build passes: `xcodebuild -project Sloem.xcodeproj -scheme Sloem -destination 'generic/platform=iOS Simulator' build`

### 2. Web/PWA prototype (design reference only)

- `apps/web/` — React-in-browser, hardcoded poems, LocalStorage
- Not a launch deliverable. Do not maintain in parallel with native app.

## Content pipeline

Two databases exist — decision needed (issue #2):

| DB | Poems | Authors | Confidence |
|---|---|---|---|
| `data/poetry/database/poems.db` | 713 | 26 | 0.702 |
| `data/poetry/XXREUT/poems_FINAL_PRODUCTION.db` | 7209 | 29 | 0.989 |

Recommendation: use the 7209-poem DB (higher confidence). Run AI axis-tagging script, export to JSON, bundle in app.

Legal basis: public domain (authors died before 1955, translations pre-1927 US / pre-1955 EU).

## Open issues (start these now)

Issues with no blockers — can run in parallel immediately:

- **#1** Commit all untracked code to git
- **#2** Pick canonical DB, run AI tagging, export JSON
- **#3** Apple Developer account ($99) — apply today
- **#4** PostHog Swift SDK integration
- **#5** App icon finalised
- **#6** Privacy policy written and hosted

Full dependency graph: see `docs/product/roadmap.md` or GitHub issues.
