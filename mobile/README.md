# P1-Mobile / M0

No root, external electronics, or Android SDK needed. Install Termux and Termux:API from the same supported distribution/signing source. In Termux:

```sh
pkg update
pkg install git python termux-api
git clone https://github.com/gahitchi/em_scanner.git
cd em_scanner
python mobile/baseline.py --self-test
termux-sensor -l
```

Choose the exact calibrated magnetic sensor name from the returned list, not orientation, virtual compass heading or a nonmagnetic sensor. Replace MAGNETOMETER_NAME below. A substring may select the shortest matching sensor; verify the JSON key.

```sh
mkdir -p captures
SENSOR='MAGNETOMETER_NAME'
termux-sensor -s "$SENSOR" -d 100 -n 600 > captures/baseline.json
python mobile/baseline.py captures/baseline.json --sensor "$SENSOR" | tee captures/baseline-summary.json
```

Start with the phone stationary on a nonmagnetic table, unplugged, away from magnets/steel and appliances; remove magnetic accessories. Keep orientation fixed. Record a quiet baseline, then repeat with radios enabled/disabled, display brightness changed, and a known ordinary appliance switched on/off at a documented distance (no exposed mains or electrical modifications). Repeat controls. Keep the capture filenames distinct. Use termux-sensor -c to release the listener after an interrupted capture. Never publish private recordings or surroundings metadata without reviewing them.

Termux:API emits snapshots of latest values, not the hardware-event timestamp; the 100 ms delay is a requested output interval, not guaranteed sensor sampling rate. Do not estimate calibrated noise density, FFT frequency axes or latency from these captures. Native SensorManager acquisition is the next stage. Raw data and motion controls are essential; an anomaly is not evidence of biological activity.

Sources:
- https://developer.android.com/develop/sensors-and-location/sensors/sensors_position
- https://developer.android.com/develop/sensors-and-location/sensors/sensors_overview
- https://github.com/termux/termux-api
- https://github.com/termux/termux-api-package/blob/master/scripts/termux-sensor.in
- https://github.com/termux/termux-api/blob/master/app/src/main/java/com/termux/api/apis/SensorAPI.java
