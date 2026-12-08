# Electromagnetic Observatory

Single-instrument, omnidirectional electromagnetic research platform. Target observation radius 10 m (source-dependent), real-time event reporting, raw event recording and passive/active modes. Research equipment, not medical or safety equipment. Use biological measurements only with informed consent.

## Status (2026-12-01)
- P0: requirements and analytical baseline documented.
- P1: engineering reference design, numerical models, calibrated-data pipeline, synthetic acquisition and automated tests. No physical build or measurement yet. Do not treat synthetic results as hardware qualification.
- P2–P8: planned; see [roadmap](docs/P0.md).

Read [P1 design](docs/P1.md), [hardware interface](hardware/interfaces.md), [BOM](hardware/bom.csv), [qualification](docs/qualification.md), and [sources](docs/sources.md).

## Reproduce the reference software
Python 3.11+ with NumPy and SciPy. On Arch Linux or another supported OS:
```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m observatory.demo --out recordings/demo
```
The demo produces synthetic physical-unit data, spectra, gradient data and event metadata. All output is explicitly marked synthetic. It does not access actual ADC hardware. The reference algorithms are Python for verification; production acquisition will use a deterministic Rust/C++/FPGA implementation after interface validation.

## Publishing
`bash publish.sh` creates a **new private** GitHub repository named `electromagnetic-observatory` under the authenticated GitHub CLI account and pushes the initial commit. It refuses to modify an existing repository. No license chosen yet; do not assume public redistribution rights.
