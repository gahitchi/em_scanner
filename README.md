# EM Scanner

Passive and active electromagnetic observatory research, starting with a phone-only prototype. Long-term goals: 10 m observation volume (source dependent), full spherical coverage, calibrated measurement, event recording and localization when observable. These are goals, not demonstrated capabilities.

## P1-Mobile
Start with [mobile instructions](mobile/README.md) to inventory Android's magnetic sensors and record low-rate snapshots without root or hardware purchases. Then develop native acquisition with hardware-event timestamps, accelerometer and gyro for motion rejection.

A phone cannot measure arbitrary RF waveforms, electrostatic fields, or natural cardiac/brain magnetic emissions at useful distances. A single magnetometer measures a vector at one point, not the bearing or distance of an unknown source. Wi-Fi/Bluetooth readings are protocol-specific metadata, not a broadband spectrum analyzer.

## Original P0/P1 engineering reference
The previous 20-file engineering package is preserved under [reference/p1](reference/p1/). Read [P0](reference/p1/docs/P0.md), [P1](reference/p1/docs/P1.md), [BOM](reference/p1/hardware/bom.csv), [interfaces](reference/p1/hardware/interfaces.md), and [qualification](reference/p1/docs/qualification.md). The reference contains historical synthetic test receipts, not physical measurements. Its historical publish.sh is not required and should not be run for this repository.

## Roadmap
- M0: sensor inventory and stationary baseline, controls for self-interference.
- M1: native Android sensor logger with hardware-event timestamps and metadata.
- M2: motion-aware analysis, PSD, detection and local recordings; benchmark false alarms and latency.
- M3: optional USB external magnetic and RF sensors; retain common measurement interfaces.
- P1: dedicated calibrated fluxgate, induction, electrometer, synchronized ADC and quiet power platform.
- P2–P8: RF, localization, radar, atomic magnetometry, Rydberg sensors, integration, qualification.

Status: phone hardware untested; no performance claims or license assigned. This repository is public; do not publish personal recordings or location data.

## Native Android prototype (M1)

[Android app instructions](android/README.md) · [APK build runs](https://github.com/gahitchi/em_scanner/actions/workflows/android.yml)

The native app eliminates the Google Play Termux:API dependency. It requests 100 Hz sensor events, displays magnetic magnitude/vector and observed rate, records timestamped magnetic and motion events, and exports CSV locally. Run `python mobile/native_analysis.py --self-test` or analyze an exported CSV with `python mobile/native_analysis.py path/to/capture.csv`. The app and analyzer require build/test verification; no phone measurement or physical qualification is claimed. Debug APKs may require uninstall/reinstall between CI runs due to signing key changes; export data first.
