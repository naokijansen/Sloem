# Sloem Native

This is the native SwiftUI iPhone app version of Sloem.

## Open In Xcode

Open:

```text
apps/ios/Sloem.xcodeproj
```

Choose the `Sloem` scheme, select an iPhone Simulator, then press Run.

## If Simulator Tools Are Missing

This Mac is currently using Command Line Tools:

```text
/Library/Developer/CommandLineTools
```

For Simulator builds, install Xcode from the App Store or Apple Developer, then select it:

```bash
sudo xcode-select -s /Applications/Xcode.app/Contents/Developer
```

After that, this should work:

```bash
cd apps/ios
xcodebuild -project Sloem.xcodeproj -scheme Sloem -destination 'platform=iOS Simulator,name=iPhone 16' build
```

## What Is Native Now

- SwiftUI app lifecycle
- Onboarding taste calibration
- Daily poem selection algorithm
- Recent archive
- Kept poems
- Personal notes
- Free vs unlimited gating
- Notification time preference with local notification scheduling
- Native share sheet
- Dark reading mode
- Persistent state with UserDefaults
