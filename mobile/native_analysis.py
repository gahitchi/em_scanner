#!/usr/bin/env python3
"""Analyze M1 native CSV without assuming uniform sampling or calibrated noise."""
import argparse
import csv
import json
import math
import statistics as st
from collections import defaultdict
from pathlib import Path
import io


def analyze(stream):
    groups = defaultdict(list)
    rejected = defaultdict(int)
    seen = {}
    reader = csv.DictReader(stream)
    required = {"timestamp_ns", "received_ns", "sensor_type", "sensor_name",
                "vendor", "resolution", "max_range", "accuracy", "valid",
                "requested_period_us", "v0", "v1", "v2", "v3", "v4", "v5"}
    if not required.issubset(reader.fieldnames or []):
        raise ValueError("Not an EM Scanner M1 CSV")
    for row in reader:
        key = (int(row["sensor_type"]), row["sensor_name"], row["vendor"])
        if row["valid"] not in ("0", "1"):
            raise ValueError("Bad validity flag")
        if row["valid"] == "0":
            rejected[key] += 1
            continue
        t, recv = int(row["timestamp_ns"]), int(row["received_ns"])
        v = tuple(float(row["v"+str(i)]) for i in range(3))
        if t <= 0 or t <= seen.get(key, 0) or not all(map(math.isfinite, v)):
            raise ValueError("Invalid or nonmonotonic event marked valid")
        seen[key] = t
        groups[key].append((t, recv, v, int(row["accuracy"])))
    if not groups:
        raise ValueError("No valid events")
    result = []
    for key in sorted(set(groups) | set(rejected)):
        rows = groups[key]
        kind, name, vendor = key
        entry = {"type": kind, "name": name, "vendor": vendor,
                 "valid_events": len(rows), "invalid_events": rejected[key]}
        if rows:
            entry["accuracy_counts"] = {str(a): sum(r[3] == a for r in rows)
                                        for a in sorted(set(r[3] for r in rows))}
            delays = [(r[1]-r[0])/1e6 for r in rows]
            entry["callback_delay_ms_median"] = st.median(delays)
            entry["negative_callback_delays"] = sum(d < 0 for d in delays)
        if len(rows) > 1:
            dt = [(b[0]-a[0])/1e9 for a,b in zip(rows, rows[1:])]
            med = st.median(dt)
            entry.update(observed_rate_hz=(len(rows)-1)/((rows[-1][0]-rows[0][0])/1e9),
                         median_interval_ms=med*1000,
                         max_interval_ms=max(dt)*1000,
                         intervals_over_2x_median=sum(x>2*med for x in dt))
            if kind in (2,14):
                axes = list(zip(*(r[2] for r in rows)))
                mag = [math.hypot(*r[2]) for r in rows]
                entry.update(axis_mean_uT=[st.mean(a) for a in axes],
                             axis_sd_uT=[st.stdev(a) for a in axes],
                             magnitude_mean_uT=st.mean(mag),
                             magnitude_sd_uT=st.stdev(mag),
                             magnitude_min_uT=min(mag), magnitude_max_uT=max(mag))
        result.append(entry)
    return {"sensors": result, "limitations": "Event-rate and variability estimates only. Callback delay is not detection latency. Gaps are candidates, not proven lost events. No intrinsic sensitivity or PSD established."}


def self_test():
    header = "timestamp_ns,received_ns,sensor_type,sensor_name,vendor,resolution,max_range,accuracy,valid,requested_period_us,v0,v1,v2,v3,v4,v5\n"
    rows = ["1000000000,1001000000,2,Mag,Test,0.1,100,3,1,10000,3,4,0,,,\n",
            "1010000000,1011000000,2,Mag,Test,0.1,100,3,1,10000,0,0,10,,,\n",
            "1010000000,1012000000,2,Mag,Test,0.1,100,3,0,10000,0,0,10,,,\n"]
    a = analyze(io.StringIO(header+"".join(rows)))["sensors"][0]
    assert a["valid_events"] == 2 and a["invalid_events"] == 1
    assert a["observed_rate_hz"] == 100
    assert a["magnitude_mean_uT"] == 7.5
    assert a["callback_delay_ms_median"] == 1
    for bad in ["x,y\n1,2\n", header+rows[0]+rows[0]]:
        try:
            analyze(io.StringIO(bad))
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid input accepted")
    print("M1 native CSV synthetic self-test PASS")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("capture", type=Path, nargs="?")
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args()
    if args.self_test:
        self_test()
    elif args.capture:
        try:
            with args.capture.open(newline="", encoding="utf-8") as f:
                print(json.dumps(analyze(f), indent=2, allow_nan=False))
        except (ValueError, KeyError, TypeError, OSError) as exc:
            p.exit(2, f"Capture rejected: {exc}\n")
    else:
        p.error("Supply CSV path or --self-test")
