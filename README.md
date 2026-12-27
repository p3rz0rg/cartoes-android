# Cartões EU — European Portuguese flashcards (Android, fully offline)

620 curated European Portuguese cards (500 words + 120 everyday conversational sentences) with spaced repetition and **bundled native-quality audio**
— no dependence on the phone's TTS engine, no internet needed after install.

## What's in the box

```
cartoes-android/
├── www/
│   ├── index.html      # the whole app (vanilla JS, no build step)
│   ├── deck.js         # 500 cards (append-only — see note below)
│   └── audio/          # 500 MP3s appear here after step 1
├── tools/
│   ├── generate_audio.py   # creates the 500 voice clips
│   └── additions.json      # source data for cards 312–500
├── package.json
└── capacitor.config.json
```

## Build steps

**Prerequisites:** Python 3.8+, Node.js LTS, Android Studio (or just the
Android SDK command-line tools + a JDK).

### 1. Generate the audio (~5–10 minutes, one time)

```bash
pip install edge-tts
python3 tools/generate_audio.py            # female EP voice (Raquel)
# or: python3 tools/generate_audio.py pt-PT-DuarteNeural   # male EP voice
```

This uses Microsoft's free European Portuguese neural voices and writes
`www/audio/0001.mp3 … 0500.mp3` (~4–7 MB total). It needs internet **once**;
the finished app does not. Safe to re-run — existing clips are skipped.

Sanity check: `ls www/audio | wc -l` should print 500.

### 2. Wrap it as an Android app

```bash
npm install
npx cap add android
npx cap sync android
```

### 3. Build the APK

Easiest: open the `android/` folder in Android Studio →
**Build → Build App Bundles / APK(s) → Build APK(s)**.

Or from the command line:

```bash
cd android
./gradlew assembleDebug
# APK lands at: android/app/build/outputs/apk/debug/app-debug.apk
```

Copy `app-debug.apk` to your phone and install it (you'll need to allow
"install from unknown sources" for your file manager, once).

## Safety checklist (worth 2 minutes)

This app is designed to be as boring as an app can be, security-wise:

- **No permissions needed.** It never uses camera, location, contacts,
  storage, or microphone. For a guaranteed-offline build, open
  `android/app/src/main/AndroidManifest.xml` after step 2 and delete the
  line `<uses-permission android:name="android.permission.INTERNET" />`
  (Capacitor adds it by default; this app doesn't need it).
- **All data stays on the device.** Progress lives in the app's local
  storage. Nothing is sent anywhere. Verify yourself: enable airplane
  mode — everything, including audio, keeps working.
- **You are the signer.** A debug APK you build is signed with *your*
  machine's debug key, meaning nobody can push updates to it but you.
  For a longer-lived install, create a release key
  (`keytool -genkey -v -keystore cartoes.keystore -alias cartoes
  -keyalg RSA -validity 10000`) and build a signed release in Android
  Studio. Never install APKs of this app from anywhere you didn't
  build yourself.

## Adding words later

- **In the app:** + Add or ⇪ Import (paste `português ; english ; note`,
  one per line). These cards use the device voice as audio fallback.
- **With bundled audio:** append new entries to the END of the array in
  `www/deck.js` (order is identity — never insert in the middle or
  existing progress maps to the wrong cards), re-run
  `python3 tools/generate_audio.py` (only new clips are generated),
  then `npx cap sync android` and rebuild.

## Why this architecture

The app is a plain HTML/JS page in a Capacitor webview: no framework,
no build step, no runtime dependencies, and every asset local. That is
what makes it small (~10 MB), auditable (read `www/index.html` end to
end), and immune to the webview-TTS flakiness that motivated the rewrite.
