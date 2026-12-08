# EM Scanner Android — M1

Native Java Android app (min API 26, target 34, compile 35). No root, Termux:API, internet permission, location permission, or runtime dependencies. The phone must expose a magnetic sensor. SensorManager requests 100 Hz with no intentional batching; actual rate varies. Only foreground acquisition is supported. Keep the screen on during a stationary test.

## Install from CI
Open https://github.com/gahitchi/em_scanner/actions/workflows/android.yml and select a successful Android APK run for the intended commit. Download the em-scanner-debug artifact (GitHub may require login), extract its ZIP, and open app-debug.apk on Android. Allow installation from that source only if you trust the repository and have verified the SHA256 in the artifact. This is a debug-signed research build. CI-generated debug keys may change across runs, preventing in-place updates. Export captures before uninstalling; uninstall destroys app-private recordings. Never use a public signing key for production.

## First physical test
1. Open the app and note sensor inventory (sensor name, vendor, resolution, range, minimum delay, registration status).
2. Remove magnetic case/accessories, unplug the phone and place it on a nonmagnetic surface. Avoid steel or moving equipment.
3. Start recording, leave stationary for 60 seconds, then stop.
4. Export latest CSV via system file picker to Downloads. Keep personal data local.
5. Repeat with airplane mode, brightness changes, and a known ordinary appliance on/off at fixed position and documented distance. Avoid exposed mains and strong magnets.
6. In Termux, run termux-setup-storage if needed, then from repository root: python mobile/native_analysis.py ~/storage/downloads/capture-REPLACE.csv

## Data contract
CSV rows record Android hardware-event timestamp (ns, monotonic boot clock), callback receipt time from elapsedRealtimeNanos, sensor type, name, vendor, nominal resolution/range, accuracy flag, validity, requested period and up to six raw values. Type 2 calibrated B in µT; type 14 uncalibrated B in µT, v3–v5 estimated hard-iron bias; type 1 accelerometer m/s²; type 4 gyro rad/s. Device-frame axes. Do not mix calibrated and uncalibrated streams. Validity checks finite data and increasing per-sensor timestamps, not physical accuracy. Duplicate/invalid rows retained with valid=0. Live display prefers calibrated B, updates at most ~5 Hz; set-reference only subtracts a magnitude reference, not calibration.

Internal CSV is buffered on the callback thread; disk stalls and process death can cause delays or partial files. Recording stops when activity pauses. Export uses the system picker, copies on a worker thread. Only latest capture is exportable through the UI in this revision; export each before starting the next. No background service, absolute clock calibration, complete gap detection, FFT, automated anomaly classification, source localization, or physical performance claims. Android timestamps support later timing analysis; not a calibrated latency measurement.

## Build
JDK 17, Android SDK 35, Gradle 8.9, AGP 8.7.3:
```sh
cd android
gradle --no-daemon :app:assembleDebug :app:lintDebug
```
CI runs these commands and publishes a debug APK plus checksum. No Gradle wrapper is committed yet; CI installs the pinned Gradle version. No phone instrumentation test has run.

## Sources
- https://developer.android.com/reference/android/hardware/SensorEvent
- https://developer.android.com/develop/sensors-and-location/sensors/sensors_overview
- https://developer.android.com/training/data-storage/shared/documents-files
- https://developer.android.com/build/releases/agp-8-7-0-release-notes
