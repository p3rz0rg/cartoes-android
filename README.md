# Cartões — European Portuguese flashcards (Android, fully offline)

620 curated EP cards — 500 words + 120 everyday conversational sentences —
with spaced repetition and **bundled native-quality audio**. No dependence
on the phone's TTS engine, no internet needed after install.

## What's in the deck

- **500 vocabulary cards**: greetings, numbers, days/months, food & drink,
  shopping, transport, home, family, body, weather, colours, adjectives,
  question words, and ~70 core verbs with tu-form conjugation notes.
- **120 conversational sentences** across 10 daily scenarios, written as
  call-and-response pairs so you learn both sides of an exchange:
  - Greetings & small talk
  - Café / pastelaria ordering
  - Restaurant (ordering, allergies, paying)
  - Shopping & checkout
  - Directions & transport
  - Introducing yourself
  - Phone calls & appointments
  - Asking for help
  - Weather small talk
  - Farewells

Every card carries a note where it matters most: European-vs-Brazilian
differences (*autocarro* vs *ônibus*, *estou a comer* vs *estou comendo*),
pronunciation tips (final *-s* as /ʃ/), and typical replies for the
sentence cards, so cards chain into short back-and-forth exchanges.

## What's in the box

```
cartoes-android/
├── www/
│   ├── index.html      # the whole app (vanilla JS, no build step)
│   ├── deck.js         # 620 cards (append-only — see note below)
│   └── audio/          # 620 MP3s appear here after the audio step
├── tools/
│   ├── generate_audio.py       # creates the voice clips
│   ├── additions.json          # source data for word cards 312–500
│   └── additions-sentences.json # source data for the 120 sentence cards
├── .github/workflows/build.yml # builds everything in the cloud
├── package.json
└── capacitor.config.json
```

## Building the APK — the easy way (no local tools needed)

The repo includes a GitHub Actions workflow that does the entire build
in the cloud: generates all 620 audio clips, wraps the app with
Capacitor, strips the app's internet permission, and compiles the APK.

1. Push or upload the project to a GitHub repository (if you haven't
   already — including the hidden `.github/workflows/build.yml` file;
   browser uploaders often skip hidden folders, so if it's missing,
   create it manually via **Add file → Create new file** and type the
   path `.github/workflows/build.yml` directly).
2. Any push to `main` triggers the build automatically. To trigger it
   without changing anything, go to the **Actions** tab → *Build
   Cartões APK* → **Run workflow**.
3. Wait for the green check (~8–15 minutes for 620 clips).
4. Open the finished run → **Artifacts** → download `cartoes-apk`,
   which contains `app-debug.apk`.
5. Transfer the APK to your phone and tap to install (allow "install
   from unknown sources" once, for whichever app you used to open it).

The workflow verifies the clip count against the deck size before
building, so a green checkmark is proof all 620 cards got real audio —
not just a hope.

## Building locally instead (optional)

**Prerequisites:** Python 3.8+, Node.js LTS, Android Studio (or the
Android SDK command-line tools + a JDK).

```bash
# 1. Generate the audio (~10–15 minutes, one time, needs internet)
pip install edge-tts
python3 tools/generate_audio.py                    # female EP voice (Raquel)
# or: python3 tools/generate_audio.py pt-PT-DuarteNeural   # male EP voice

# 2. Wrap it as an Android app
npm install
npx cap add android
npx cap sync android

# 3. Build the APK
cd android
./gradlew assembleDebug
# APK lands at: android/app/build/outputs/apk/debug/app-debug.apk
```

Or skip the command line for step 3: open `android/` in Android Studio →
**Build → Build App Bundles / APK(s) → Build APK(s)**.

## Safety checklist (worth 2 minutes)

- **No permissions needed.** The app never touches camera, location,
  contacts, storage, or microphone. The build workflow already strips
  the default INTERNET permission Capacitor adds, so the shipped APK
  is provably offline — verify yourself by checking
  `android/app/src/main/AndroidManifest.xml` for zero
  `uses-permission` lines, or just install it and turn on airplane mode.
- **All data stays on the device.** Progress lives in the app's local
  storage only. Nothing is sent anywhere, ever.
- **You are the signer.** A debug APK is signed with a debug key
  generated at build time, so nobody but you can push updates to it.
  For a longer-lived install, generate a release key
  (`keytool -genkey -v -keystore cartoes.keystore -alias cartoes
  -keyalg RSA -validity 10000`) and build a signed release instead.
  Only ever install APKs of this app that you built yourself.

## Adding more words or sentences later

- **In the app:** use + Add or ⇪ Import (paste
  `português ; english ; note`, one per line, semicolon/tab/|
  separated). These cards use the device's built-in voice as a
  fallback, since they weren't in the deck when audio was generated.
- **With bundled audio:** append new entries to the **end** of the
  array in `www/deck.js` — order is identity, so inserting mid-array
  would scramble which audio file and saved progress belongs to which
  card. Then re-run `python3 tools/generate_audio.py` (only new clips
  are generated; existing ones are skipped) or just push the change
  and let the GitHub Actions workflow regenerate everything.

## Why this architecture

The app is a single HTML/JS page running in a Capacitor webview: no
framework, no build step for the app itself, every asset local. That
keeps it small (roughly 10–15 MB with 620 audio clips), fully
auditable by reading `www/index.html` top to bottom, and immune to the
webview-TTS reliability issues that motivated the switch to bundled
audio in the first place.
