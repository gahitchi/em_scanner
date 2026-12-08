#!/usr/bin/env python3
"""P1-Mobile M0: summarize a Termux magnetometer snapshot stream.

These are API snapshots, not uniquely timestamped hardware events.
Do not infer sensor bandwidth or noise spectral density from this file.
"""
import argparse
import json
import math
import statistics
from pathlib import Path


def documents(text):
    decoder = json.JSONDecoder()
    pos = 0
    while pos < len(text):
        while pos < len(text) and text[pos].isspace():
            pos += 1
        if pos == len(text):
            break
        obj, pos = decoder.raw_decode(text, pos)
        if not isinstance(obj, dict):
            raise ValueError("Expected a JSON object")
        yield obj


def analyze(text, name):
    vectors = []
    missing = 0
    for obj in documents(text):
        if name not in obj:
            missing += 1
            continue
        values = obj[name]["values"]
        if len(values) < 3 or not all(
            isinstance(v, (int, float)) and not isinstance(v, bool)
            and math.isfinite(v) for v in values[:3]
        ):
            raise ValueError("Invalid magnetic vector")
        vectors.append(tuple(float(v) for v in values[:3]))
    if len(vectors) < 2:
        raise ValueError("Need at least two valid snapshots of the named magnetic sensor")
    axes = list(zip(*vectors))
    magnitude = [math.hypot(*v) for v in vectors]
    repeated = sum(a == b for a, b in zip(vectors, vectors[1:]))
    return {
        "sensor": name,
        "unit": "uT (only if selected sensor is Android magnetic field)",
        "snapshots": len(vectors),
        "missing_snapshots": missing,
        "consecutive_identical_vectors": repeated,
        "axis_mean_uT": [statistics.mean(a) for a in axes],
        "axis_sample_sd_uT": [statistics.stdev(a) for a in axes],
        "magnitude_mean_uT": statistics.mean(magnitude),
        "magnitude_sample_sd_uT": statistics.stdev(magnitude),
        "magnitude_min_uT": min(magnitude),
        "magnitude_max_uT": max(magnitude),
        "limitations": "Stationary snapshot variability only; may include stale values, environment and motion. No hardware timestamps, PSD or calibrated sensitivity.",
    }


def self_test():
    sample = '\n'.join(json.dumps({"Mag": {"values": v}}) for v in
                       [[3, 4, 0], [3, 4, 0], [0, 0, 10]])
    out = analyze(sample, "Mag")
    assert out["snapshots"] == 3
    assert out["consecutive_identical_vectors"] == 1
    assert math.isclose(out["magnitude_mean_uT"], 20/3)
    assert out["magnitude_min_uT"] == 5
    assert out["magnitude_max_uT"] == 10
    for invalid in ['{}', '{"Mag":{"values":[1,2]}}', '{broken']:
        try:
            analyze(invalid, "Mag")
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid capture accepted")
    print("M0 synthetic self-test PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", nargs="?", type=Path)
    parser.add_argument("--sensor", help="Exact magnetic sensor key in capture")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if args.capture is None or not args.sensor:
        parser.error("Provide capture and --sensor, or --self-test")
    try:
        result = analyze(args.capture.read_text(), args.sensor)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.exit(2, f"Capture rejected: {exc}\n")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
