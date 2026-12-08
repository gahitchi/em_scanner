# EM Scanner

Passive electromagnetic observatory research, starting with a phone-only prototype. Long-term goals: 10 m observation volume (source dependent), full spherical coverage, active and passive sensing, calibrated measurement, event recording and localization when observable. These are goals, not demonstrated capabilities.

## P1-Mobile

Use Android's built-in three-axis magnetometer and eventually native sensor timestamps, accelerometer and gyro for motion rejection. Start with Termux + Termux:API to inventory sensors and record low-rate snapshots without root or hardware purchases. See [mobile instructions](mobile/README.md).

A phone cannot measure arbitrary RF waveforms, electrostatic fields, or natural cardiac/brain magnetic emissions at useful distances. A single magnetometer measures a vector at one point, not the bearing or distance of an unknown source. Wi-Fi/Bluetooth readings are protocol-specific metadata, not a broadband spectrum analyzer.

## Roadmap

- M0: sensor inventory and stationary baseline, controls for self-interference.
- M1: native Android sensor logger with hardware-event timestamps and metadata.
- M2: motion-aware analysis, PSD, detection and local recordings; benchmark false alarms and latency.
- M3: optional USB external magnetic and RF sensors; retain common measurement interfaces.
- P1: dedicated calibrated fluxgate, induction, electrometer, synchronized ADC and quiet power platform.
- P2–P8: RF, localization, radar, atomic magnetometry, Rydberg sensors, integration, qualification.

Status: phone hardware untested; earlier P0/P1 reference archive is separate until imported. No performance claims or license assigned. Do not publish personal recordings or location data.
