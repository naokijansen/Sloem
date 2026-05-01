# Sloem — Compact State

Last reviewed: 2026-05-01
Branch: `sloem-state`

## Identity

Sloem is a poetry ritual app: **one poem per day, no feed, no noise**. It is designed around slowness, scarcity, taste calibration, personal archive, kept poems, and gentle notification timing.

## Product thesis

- One carefully selected poem every morning.
- No infinite browsing.
- Archive grows backward through actual reading history.
- Free tier gives the core ritual; paid tier expands memory/ownership:
  - full archive
  - unlimited notes
  - unlimited kept poems
  - richer notification controls

Main product/spec doc: `docs/product/poetry-app-brainstorm.md`.

## Current project layers

### 1. Spec / roadmap / content thinking

- `docs/product/poetry-app-brainstorm.md` defines vision, MVP, free/paid tiers, tagging axes, selection logic, content sourcing, mascot, roadmap.

### 2. Web/PWA prototype

Entry:

- `apps/web/index.html`

React-in-browser prototype files:

- `apps/web/src/app.jsx`
- `apps/web/src/data.jsx`
- `apps/web/src/onboarding.jsx`
- `apps/web/src/daily-poem.jsx`
- `apps/web/src/screens.jsx`
- `apps/web/src/theme.jsx`
- `apps/web/src/tabbar.jsx`
- `apps/web/src/ios-frame.jsx`
- `apps/web/src/tweaks-panel.jsx`
- `apps/web/manifest.webmanifest`
- `apps/web/sw.js`

Current prototype features:

- iPhone-frame staged design.
- Onboarding/taste calibration.
- Daily poem view.
- Recent poem home feed.
- Calendar/archive view.
- Kept poems.
- Profile/settings.
- Notes with free limit.
- Paid/free toggle via tweak panel.
- Dark mode.
- LocalStorage persistence.

No real backend yet. No Supabase/auth yet. Prototype uses hardcoded poems in `data.jsx`.

### 3. Native SwiftUI app

Path:

- `apps/ios/`
- Xcode project: `apps/ios/Sloem.xcodeproj`
- Main implementation: `apps/ios/Sloem/SloemApp.swift`

Native app includes:

- SwiftUI lifecycle.
- Onboarding taste calibration.
- Daily poem selection algorithm.
- Recent archive.
- Kept poems.
- Personal notes.
- Free vs unlimited gating.
- Notification time preference + local notification scheduling.
- Native share sheet.
- Dark reading mode.
- Persistence via `UserDefaults`.

Build check passed:

```bash
cd apps/ios
xcodebuild -project Sloem.xcodeproj -scheme Sloem -destination 'generic/platform=iOS Simulator' build
# BUILD SUCCEEDED
```

## Content pipeline

Main current DB:

- `data/poetry/database/poems.db`

Actual queried stats:

- 713 poems
- 26 distinct poem authors
- avg extraction confidence: 0.702
- all rows have `poem_tier = short`

Top authors include Shakespeare, Edward Lear, Robert Louis Stevenson, Edwin Arlington Robinson, Joseph Rodman Drake, Amy Lowell, Oscar Wilde, Sidney Lanier, Joyce Kilmer.

Older/alternate production DB:

- `data/poetry/XXREUT/poems_FINAL_PRODUCTION.db`

Actual queried stats:

- 7209 poems
- 29 authors
- avg extraction confidence: 0.989

Docs mention older counts such as 11,106; this conflicts with actual queried DB counts and needs reconciliation.

Pipeline documentation:

- `data/poetry/COMPLETE_SESSION_RECORD_2026-02-15.md`
- `data/poetry/XXREUT/PRODUCTION_READY.md`
- `data/poetry/XXREUT/FINAL_EXTRACTION_REPORT.md`
- `data/poetry/XXREUT/V1_EXTRACTION_EVALUATION.md`

Important pipeline state:

- Gold standard + evaluation framework exist.
- 6 extraction bugs were fixed.
- Precision-first strategy chosen.
- EU copyright safety is a central constraint.

## Current git state at review

- Branch was `main`; created `sloem-state`.
- Initial commit contains pipeline/spec/design assets.
- Actual current app files are untracked:
  - `apps/web/index.html`
  - `apps/ios/`
  - `apps/web/src/app.jsx`
  - `apps/web/src/daily-poem.jsx`
  - `apps/web/src/data.jsx`
  - `docs/design/`
  - `apps/web/src/ios-frame.jsx`
  - `apps/web/manifest.webmanifest`
  - `apps/web/src/onboarding.jsx`
  - `apps/web/src/screens.jsx`
  - `apps/web/sw.js`
  - `apps/web/src/tabbar.jsx`
  - `apps/web/src/theme.jsx`
  - `apps/web/src/tweaks-panel.jsx`

## Known issues / risks

1. App prototype/native app is untracked; commit or intentionally split repo.
2. Hardcoded sample poems are not wired to SQLite/Supabase.
3. Need canonical DB decision: refined 713-poem DB vs older 7209-poem DB vs merged/new extraction.
4. Docs and actual DB counts disagree.
5. Taste tags in app are sample/manual, not derived from real corpus.
6. Legal review needed before shipping sample poets/poems commercially in EU.
7. No Supabase/Auth/PostHog/Sentry/TestFlight setup yet.
8. Native code is currently monolithic in one Swift file; fine for prototype, should split before production.

## Next best actions

1. Commit current prototype/native app on this branch or split into dedicated app repo.
2. Decide canonical content database.
3. Reconcile DB-count documentation.
4. Create SQLite → app JSON/Supabase import pipeline.
5. Add/derive taste-axis tags for real poems.
6. Replace hardcoded poem list in web/native with imported real content.
7. Pick primary delivery target:
   - SwiftUI native as production app
   - React/PWA as prototype/design reference
8. Prepare TestFlight path:
   - signing/team
   - privacy policy
   - app icon/assets
   - notification permission polish
   - crash/analytics hooks
