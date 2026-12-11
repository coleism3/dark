# dark/launch

A one-page launcher for Android 10–13. You open it in a browser, and it jumps straight to
system settings screens, built-in apps and dialer codes. It also has mirrored APKs of open-source
debugging and debloating tools.

**Live:** https://coleism3.github.io/dark/

## What's on it

- **Settings shortcuts:** about 40 `android.settings.*` screens: Wi-Fi, Bluetooth, VPN, data usage,
  storage, battery optimization, usage access, accounts, keyboards and more.
- **Built-in apps:** dialer, messages, email, maps, assistant and Play Store.
- **Dialer codes:** `*#*#4636#*#*`, `*#06#` and Samsung service codes. Each one opens the dialer with
  the code filled in, and you retype the last character to run it.
- **Via Play Store:** Smart Switch, Samsung Internet, Files, Calculator, Clock and more. Each opens the
  app's Play Store page, where you tap **Open**.
- **APK downloads:** Shizuku, Canta, Hail, App Manager, Activity Launcher, Inure, LibChecker, LogFox,
  PCAPdroid, SystemUI Tuner, Material Files, Termux, NetGuard, Lawnchair, Obtainium, Droid-ify.

## Tested

Every shortcut was tap-tested on an Android 13 emulator in Chrome 109. Chrome only opens screens that
accept outside links, so it blocks Developer options, Default apps, Do Not Disturb, hotspot, the
overlay and unknown-sources permissions, the Testing activity, Camera, Clock and Calculator. Those links
aren't on the page. Use **Activity Launcher** or **App Manager** from the downloads to reach them.
Samsung One UI and newer Chrome versions weren't tested.

## APK mirror

The APKs aren't modified. They're copied from each project's own GitHub releases into this repo's
[`apks` release](https://github.com/coleism3/dark/releases/tag/apks). [`manifest.json`](manifest.json)
records each file's version, size, SHA-256 and a link to its exact source code. All of these apps are
open source (GPL-3.0, Apache-2.0, LGPL-3.0, MIT or ISC). The source links are there to comply with those licenses.

To update: **Actions → Mirror APKs → Run workflow**. Only apps with a new version get re-downloaded.
To add or remove an app, edit [`apps.json`](apps.json). Pushing that change runs the mirror.

## Files

| File | What it is |
|---|---|
| `index.html` | the whole page |
| `creature.png` | header sprite, from the [Casualties: Unknown wiki](https://casualtiesunknown.miraheze.org/) |
| `apps.json` | apps to mirror and how to pick their APK |
| `scripts/mirror.py` | downloads the latest releases and writes `manifest.json` |
| `.github/workflows/mirror-apks.yml` | runs the mirror on demand |
