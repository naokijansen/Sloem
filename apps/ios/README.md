# Sloem Native

This is the native SwiftUI iPhone app version of Sloem.

## Open In Xcode

Open:

```text
apps/ios/Sloem/sloem.xcodeproj
```

Choose the `sloem` scheme, select an iPhone Simulator, then press Run.

## Build From Terminal

```bash
xcodebuild -project apps/ios/Sloem/sloem.xcodeproj -scheme sloem -destination 'generic/platform=iOS Simulator' build
```

## Current Native App

- SwiftUI app lifecycle
- Onboarding flow
- Bundled poem JSON loaded at launch
- Today view showing unlocked Sloems
- Calendar view limited to unlocked poem dates
- Kept poems with UserDefaults persistence
- Full poem detail view
- Cream background and status-bar blur polish
