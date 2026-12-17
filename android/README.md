# Expense Tracker for Android

This Android project packages the **existing** Expense Tracker application rather than reimplementing its feature set.

## Architecture

- **Android shell:** Java Activity + Android WebView.
- **Embedded Python:** Chaquopy runs the original Python package inside the APK.
- **Local API:** the original Flask app is served on `127.0.0.1:8765`; it is not bound to the LAN or exposed as a remote service. Each launch uses a random bootstrap token and an HttpOnly, same-site cookie to protect API routes from other local clients.
- **UI:** Flask renders the same HTML template and serves the same JavaScript and CSS from `src/expense_tracker`.
- **Storage:** the original SQLite repositories use the app-private file `files/expenses.db`.
- **Charts:** the existing Chart.js dependency is retained.

There is one Python codebase for desktop and Android. The Android Gradle source set points at the repository's existing `src/` directory, so API routes, models, analytics, reports, localizations, and database migrations are not forked.

## Features available in the Android shell

The app exposes the original dashboard features: expenses, categories, wallets, currency handling, budgets, recurring expenses, tags, notifications, monthly reports, heatmaps, Financial Intelligence, and advanced analytics. Existing theme and English/Persian localization preferences continue to use Web Storage.

Android-specific integration handles:

- Private per-installation SQLite storage.
- Native file selection for any browser upload fields.
- CSV/JSON export downloads through Android Download Manager.
- System back navigation, keyboard resizing, safe-area insets, and an app loading/retry screen.

## Requirements

- Android Studio with Android SDK Platform 36 and Build Tools 36.0.0.
- JDK 17.
- Python 3.13 available on PATH for Chaquopy's build-time packaging.
- Gradle 8.13 (or Android Studio's compatible Gradle integration).

The app supports Android API 24 and newer. Python 3.13 builds the `arm64-v8a` and `x86_64` ABIs.

## Build locally

From the repository root:

```powershell
cd android
gradle --no-daemon :app:assembleDebug
```

The installable debug APK is:

```text
android/app/build/outputs/apk/debug/app-debug.apk
```

Install it with ADB:

```powershell
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

On macOS/Linux, use the same Gradle task and path.

## Automated APK

The `.github/workflows/android-apk.yml` workflow runs Python regression tests and builds `app-debug.apk` on pushes to `feat/android-mobile-app`, relevant pull requests, or manual dispatch. Download the `expense-tracker-android-apk` artifact from the successful Actions run.

The generated APK uses Android's debug signing key. It is suitable for installation and testing, but a production/Play Store release should be signed with a private release key stored in GitHub Actions secrets. Do not commit signing keys or passwords.

## Database and backups

The mobile database is isolated from the desktop database and stored in the app's private files directory. It is not synchronized with another device or installation. Android uninstall removes that private app data, so export a backup before uninstalling.

The desktop CLI continues to use `~/.expense_tracker/expenses.db` (or the existing Windows equivalent). The only storage change is an optional `EXPENSE_TRACKER_DB_PATH` override, which defaults to the historical desktop location when unset.

## Security notes

- The embedded service binds to `127.0.0.1` only.
- No external server is started and no inbound LAN access is required.
- The Android manifest disables automatic app-data backup; use explicit exports to move data.
- Network permission is retained for the existing remote currency-rate fallback and Chart.js CDN reference.
