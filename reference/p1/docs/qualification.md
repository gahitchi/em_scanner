# Physical qualification — not run

Record serial numbers, firmware, calibrated transfer functions, uncertainties, settings, temperature/humidity, mounting geometry, clock configuration, raw data SHA256, analysis revision, date and operator. Never substitute synthetic tests for evidence.

| Gate | Procedure | Pass target |
|---|---|---|
| A | Input range, bias, linearity with traceable calibrated fields | ±100 µT; gain error ≤5% |
| B | Terminated input electronics PSD, 1/10/100 Hz and full band, compare sensors | electronics ASD ≤1/3 channel target; report ENBW |
| C | Low-voltage parallel plates, rotate electrode, zero-input leakage test | ≤1 mV/m/√Hz at 10 Hz (intrinsic) |
| D | Induction swept response and calibration phase | ≤10 pT/√Hz at 10 Hz; document 1–70 kHz response |
| E | Uniform field common-mode injection and gradient source | report gain/phase mismatch, CMRR, baseline uncertainty |
| F | Shared waveform channel delay and sample-counter gaps | ≤10 µs residual skew; no silent drops |
| G | Low-frequency calibrated magnetic noise | ≤100 pT/√Hz at 10 Hz intrinsic; separate ambient ASD |
| H | Component on/off A/B/A comparison, environmental noise | report differences and confidence intervals |
| I | Randomized blinded injections, separate background recording | ≥95% detection at explicitly stated amplitude and waveform; ≤100 ms alert latency for qualifying events; ≤1 false alert/hour observed; 24 h acquisition |

Use calibrated reference coil, low-noise current monitor, calibrated voltage source, shorted ADC, screened tests when appropriate. For Helmholtz R=.25 m, N=100 turns each, separation R, center field ≈359.7 µT/A, i.e. 359.7 pT/µA. Uniform volume is limited; do not place both 0.8 m spaced sensors in this fixture and assume equal field. Calibrate separately or use larger characterized coils. Electric plates E≈V/d only with fringe and perturbation corrections; 100 µV across 0.1 m corresponds to 1 mV/m. Verify plate voltage independently. No unshielded measurement can establish intrinsic noise absent validated reference methods.

Detection and false alarm confidence: report denominators, event matching windows, latency including acquisition/filter/group delay, binomial confidence intervals and Poisson upper bound for false alarm rate. Zero false alarms over 3 h gives approximate 95% upper bound 1/hour under stationary Poisson assumption; use 24 h and report nonstationarity. Thresholds set on separate training data, not test injection. Saturation and invalid gaps cannot count as true negatives. Complete acceptance only after physical receipts reviewed.
