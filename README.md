# Sloem

Sloem is a poetry ritual app: one poem per day, no feed, no noise.

## Project layout

```text
apps/
  web/              React-in-browser PWA prototype
    index.html
    src/            JSX modules loaded by index.html
    assets/         PWA icon and web assets
  ios/              Native SwiftUI iPhone app/Xcode project
data/
  poetry/           Poem databases, extraction scripts, corpus notes
docs/
  product/          Product/spec documents
  design/           Design exports and references
PROJECT_COMPACT.md  Current project state summary
```

## Run the web prototype

Open `apps/web/index.html` in a browser, or serve it locally:

```bash
cd apps/web
python3 -m http.server 8000
```

Then open <http://localhost:8000>.

## Open the iOS app

```bash
open apps/ios/Sloem.xcodeproj
```

Choose the `Sloem` scheme, select an iPhone Simulator, then press Run.
