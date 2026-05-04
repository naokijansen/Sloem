# Sloem — vibe coding plan

**The workflow for every step:**
1. Read what you're about to build/change (understand the goal, 2 min)
2. Prompt AI with exactly what you want
3. Read the code back — ask AI to explain any line you don't follow
4. Paste into Xcode, build, run in simulator
5. Iterate until it looks/works right

Design decisions are yours. Code is AI's. Never paste code you can't at least roughly explain.

---

## Where you actually are

Starting from scratch. Fresh Xcode project at `apps/ios/` — nothing there yet.

The previous AI-generated app lives at `apps/ios_reference/` as a fallback.
Do not work in it. Only look at it if you get genuinely stuck and need to see
how something was structured. Treat it as a reference, not a starting point.

The poem JSON is ready at:
`data/poetry/revised_corpus/exports/sloem_poems_candidates.json`
150 poems. Each has: `id` (Int), `title`, `author`, `text` (plain string).

---

## Phase 0 — Create the project

**Step 1: Create a new Xcode project**
- Open Xcode → Create New Project → iOS → App
- Product Name: `Sloem`
- Bundle Identifier: `com.naokijansen.sloem`
- Interface: SwiftUI — Language: Swift — uncheck Include Tests
- Save inside `apps/ios/`

**Step 2: Understand what Xcode gave you**
Before writing a single line, ask AI:
*"Explain the files in a fresh SwiftUI Xcode project — what is @main, what is ContentView,
what is the Assets catalogue, what is Info.plist, and how do they relate to each other."*
Read the explanation. This is your foundation.

**Step 3: Run it**
Hit play. See "Hello, world!" in the simulator. The project is alive.

**Step 4: Add the poem JSON to the bundle**
- In Xcode's file navigator, right-click the `Sloem` group → Add Files to "Sloem"
- Navigate to `data/poetry/revised_corpus/exports/sloem_poems_candidates.json`
- Check "Copy items if needed" and "Add to target: Sloem"

---

## Phase 1 — Data layer (AI writes, you read)

**Step 5: Poem model**
Prompt: *"Write a Swift struct called Poem that decodes from JSON with fields:
id (Int), title (String), author (String), text (String).
Make it Codable and Identifiable."*

Create a new file `Poem.swift`, paste the code. Read every line. Ask about anything unclear.

**Step 6: Poem loader**
Prompt: *"Write a Swift class called PoemStore marked as @Observable that loads
sloem_poems_candidates.json from the app bundle at init and stores the poems
in a property called `poems` as [Poem]. Print the count to the console so I can verify."*

Create `PoemStore.swift`, paste, read it.

**Step 7: Wire it and verify**
Prompt: *"Inject PoemStore into the SwiftUI environment in SloemApp.swift so all views can access it."*

Run the app. Check the console — you should see `150 poems loaded`. Fix before moving on.

---

## Phase 2 — Design pass (your decisions, AI executes)

Do not start this phase until Phase 1 is fully working.

**Step 8: Complete issue #20 (design taste)**
Before asking AI to restyle anything, do the design taste exercise.
Collect 5–10 apps you admire. Write one sentence per app on WHY it feels good.
Define Sloem's design language in 3 words.
Write a one-paragraph design brief.

This is human work. Take an afternoon.

**Step 9: Style each screen with a brief**
Go screen by screen. Write a brief like:

> *"Restyle DailyPoemView: [your design language]. Background [colour]. Serif font for poem body.
> Author in small caps. Generous line spacing. No cards, no rounded corners. Minimal action bar."*

AI executes. You review on simulator. Iterate.

Screens in order:
1. Onboarding (most important — sets the tone)
2. Today / poem preview card
3. Poem detail (fullscreen reading view)
4. Archive
5. Kept poems
6. Paywall / upgrade sheet
7. Profile

---

## Phase 3 — Infrastructure (in this order)

These don't require design decisions first. Do them in parallel with or after Phase 2.

**Step 10: Apple Developer account (#3)**
$99. Do it. Everything downstream is blocked until this exists.

**Step 11: Notifications (#15)**
Already implemented in `NotificationScheduler`. Verify it actually fires on a real device
after you have the developer account and can sign a build.

**Step 12: RevenueCat (#9)**
Prompt: *"Add the RevenueCat SDK via Swift Package Manager to the Sloem project.
Replace the `isPaid` boolean in SloemStore with a RevenueCat entitlement check.
Show me the changes."*
Requires App Store Connect products to be configured first (#3 → #9).

**Step 13: PostHog (#4)**
Prompt: *"Add the PostHog Swift SDK via Swift Package Manager.
Initialise it in SloemApp with my project API key.
Add event tracking for: onboarding_completed, poem_viewed, poem_kept, poem_shared, paywall_seen, subscription_started."*

---

## Phase 4 — Widgets (#8, #13, #14)

Do this last. It requires a separate Xcode target, App Groups provisioning, and a real device.
Save it until everything else is working.

**Step 14: WidgetKit target (#8)**
Prompt: *"Add a WidgetKit extension target to the Sloem Xcode project.
Configure an App Group so the main app and widget can share data.
Show me the steps and the code."*

**Step 15: Home screen widget (#13)**
**Step 16: Lock screen widget (#14)**

---

## Phase 5 — Ship (#17, #18, #19)

**Step 17:** App Store Connect metadata + screenshots
**Step 18:** TestFlight — archive and test on device
**Step 19:** App Store submission

---

## What to do right now

Open Xcode. Create the project (Step 1). Run it (Step 3). That's it for today's start.
Do Step 2 — the explanation exercise — before writing any real code.
