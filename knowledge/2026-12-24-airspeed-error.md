# Airspeed error at 18.3 m/s, RMRC MS4525 kit (T-391, scout)

All sources checked 2026-12-24. No TEMPLATE-*.md file exists in `knowledge/`, so the headings follow the brief.
EST = our estimate. "-" = not found. Nothing was simulated, flown or bench tested.

## Basis

| Item | Value | How |
|---|---|---|
| Speed V (true) | 18.3 m/s | brief |
| Air density | 1.20 kg/m3 | brief |
| Dynamic pressure q | 201 Pa | 0.5 x 1.20 x 18.3^2 |
| Small-error rule | dV = dp / (rho V) = dp / 21.96 | derivative of q |
| Large errors | V = sqrt(2 (q + dp) / rho) | exact |

## 1. Sensor (TE MS4525DO data sheet, 07/2023)

Source: https://www.te.com/commerce/DocumentDelivery/DDEController?Action=showdoc&DocId=Data+Sheet%7FMS4525DO%7FB10%7Fpdf%7FEnglish%7FENG_DS_MS4525DO_B10.pdf (checked 2026-12-24)

| Item | Data sheet | For the 001 differential part |
|---|---|---|
| Range | differential = -Prange to +Prange | +/-1 psi, span 2 psi = 13,790 Pa |
| Accuracy (straight-line fit at 25 C: non-linearity, hysteresis, repeatability) | +/-0.25 % span | +/-34.5 Pa |
| Total error band (adds thermal, zero and span tolerance, -10 to 85 C) | +/-1.0 % span | +/-138 Pa |
| Long-term stability (zero and span) | +/-0.5 % span | +/-69 Pa |
| Resolution | 14 bit; output type A = 10 to 90 % of counts | 13,107 counts over span = 1.05 Pa (type B: 0.94 Pa) |
| Zero drift with temperature, stated alone | - | - |

| Pressure error | Speed at 18.3 m/s | % | When it applies |
|---|---|---|---|
| +/-138 Pa | +5.5 / -8.1 m/s | +30 / -44 | no zero at power-up (worst case) |
| +/-69 Pa | +2.9 / -3.5 m/s | +16 / -19 | old stored zero, long-term drift bound |
| +/-34.5 Pa | +1.5 / -1.6 m/s | +8.4 / -9.0 | **after a zero at power-up (our reading of the sheet)** |
| 1.05 Pa (1 count) | 0.05 m/s | 0.3 | always |

- After a zero, the zero tolerance is removed. The data sheet does not give a post-zero figure. We use the +/-0.25 % accuracy line as the bound; it leaves out temperature drift after the zero, which is not specified (EST).
- The span (gain) tolerance acts like a ratio error, so the ratio calibration removes it.

## 2. ArduPilot

Sources (checked 2026-12-24):
- A: https://ardupilot.org/plane/docs/calibrating-an-airspeed-sensor.html
- B: https://raw.githubusercontent.com/ArduPilot/ardupilot/master/libraries/AP_Airspeed/AP_Airspeed_Params.cpp
- C: https://raw.githubusercontent.com/ArduPilot/ardupilot/master/libraries/AP_Airspeed/AP_Airspeed.cpp

B and C are the master branch, not the 4.7 release.

| Item | What the source says | Source |
|---|---|---|
| Zero | taken at start-up; cover the pitot loosely; wait at least 1 min for temperature | A |
| Zero method | average of at least 15 samples over at least 1 s, after 5 discarded | C |
| Formula | airspeed = sqrt(abs(filtered pressure) x ratio) | C |
| ARSPD_RATIO default | 2 | B (A: "about 2.0") |
| ARSPD_PSI_RANGE default | 1.0 | B |
| Normal ratio after autocal | 1.5 to 3.0; outside this, look for leaks or move the probe | A |
| ARSPD_AUTOCAL | set 1, fly a repeated circuit or circular loiter about 5 min, set 0 after landing; uses ground speed; long straight flight can give a very poor ratio | A |
| Autocal saving | every 2 min, only if the change is over 5 % | A, B |
| Manual method | NEW = OLD x ((avg airspeed + increase) / avg airspeed)^2, from a circling flight log | A |
| Stated accuracy | - | - |
| Wind limit for autocal | - | - |

Ratio error to speed error: reading / true = sqrt(ratio set / ratio true).

| True ratio (set = 2) | Reading error | At 18.3 m/s |
|---|---|---|
| 1.5 | +15.5 % | +2.8 m/s |
| 1.633 (perfect probe, derived: 2 / 1.225) | +10.7 % | +2.0 m/s |
| 2.0 | 0 | 0 |
| 3.0 | -18.4 % | -3.4 m/s |
| set ratio off by 5 % (below the save threshold) | about 2.5 % | 0.45 m/s |

The 1.633 row is derived from the formula in C, assuming sea-level density 1.225 for indicated airspeed. It is not stated by ArduPilot.

## 3. Accuracy after calibration (measured)

| Figure | What it is | Use for us | Source (checked 2026-12-24) |
|---|---|---|---|
| Airspeed error after ARSPD_AUTOCAL or GPS circle / out-and-back, small fixed wing | - | no reliable measured value found | - |
| 0.53 m/s test RMSE (0.84 to 0.94 fit) | tailsitter UAV: fitted airspeed model against pitot and GPS flight data | not a pitot calibration accuracy; scale only | https://arxiv.org/html/2507.03456v1 |
| Circle fit gave 16.99 m/s for 17 m/s demanded | one circle flight used to calibrate; demand against fit, no independent reference | not an accuracy figure | https://arxiv.org/pdf/1704.08695 |

This was a short search (not exhaustive).

## 4. Position error (probe 0.13 m ahead of a 0.24 m chord = 0.54 chord)

| Item | Value | Source (checked 2026-12-24) |
|---|---|---|
| Trend | static-pressure error falls with distance ahead of the leading edge and grows with lift coefficient (NACA TN 2311, 0.5 to 2 chord) | https://basicairdata.eu/knowledge-center/design/wing-tip-pitot-probe-placement/ |
| Rule of thumb | one chord ahead is enough for "uncertainty below 5 % of the total pressure" (secondary source, their reading of TN 2311 figure 7) | same |
| Value at 0.54 chord | - (NACA TN 2311 itself not opened) | - |
| Our figure | **EST +/-3 % speed (+/-0.55 m/s)** before calibration; absorbed by the ratio at the calibration speed | EST |

- The TN 2311 data are for a wingtip-style boom; our mounting and propeller flow are not covered (EST: not assessed).
- RMRC's page does not say whether the probe is pitot-static, nor the sensor range. "001" is still unconfirmed: https://www.readymaderc.com/products/details/rmrc-digital-air-speed-sensor-pixhawk-ii-2 (checked 2026-12-24).

## 5. Wind / airspeed estimate without a sensor

| Figure | What it is | Source (checked 2026-12-24) |
|---|---|---|
| ArduPilot EKF3 wind or synthetic airspeed error | - (not found) | - |
| 1.95 m/s horizontal wind RMSE (EKF); 1.86 m/s with their adaptive version | flight test, Skywalker X8, 27 m/s, about 10 m/s wind with gusts, vane reference; the authors' own EKF with angle of attack and sideslip inputs, **not ArduPilot** | https://arxiv.org/pdf/2604.20290 |

## Summary: error at 18.3 m/s

| Part (speed %) | (a) kit as delivered, zeroed only | (b) after autocal or GPS calibration |
|---|---|---|
| Ratio | +/-11 % (EST: default 2 against a perfect probe) | +/-3 % (EST, no measured source) |
| Sensor after zero, +/-34.5 Pa | +/-8.6 % | +/-8.6 % |
| Position | +/-3 % (EST) | in the ratio |
| Resolution | 0.3 % | 0.3 % |
| **Root-sum-square** | **+/-14 % = +/-2.6 m/s** | **+/-9 % = +/-1.7 m/s** |
| **Worst case** | **+25 / -26 % = +4.6 / -4.7 m/s** | **+12 / -12 % = +2.1 / -2.1 m/s** |

How combined:
- RSS: square root of the sum of squares of the column above (small-error values).
- Worst (a): multiplied exactly, ratio true 1.5 or 3.0 (the ArduPilot normal range, taken to include position error) with -/+34.5 Pa.
- Worst (b): ratio +/-3 % (EST) multiplied with +/-34.5 Pa.
- Temperature drift after the zero is not in any row (not specified).

Reading notes:
- (b) is set mostly by the sensor bound, a data-sheet limit and not a typical value. If a covered-pitot log before and after flight showed zero held within 5 Pa (EST example, not measured), the sensor part falls to 1.2 % and (b) RSS to about 3 % = 0.6 m/s.
- A reading that is high means the aircraft flies slower than shown. In the worst case (a), an indicated 18 m/s is about 14.4 m/s true (18 / 1.25, density correction ignored), against Vs 13.81 m/s (A.param comment, D-292).

## Sources not opened or not usable

| Source | Result |
|---|---|
| ardupilot.org/plane/docs/airspeed-parameters.html | HTTP 404; not retried. B used instead |
| ardupilot.org/plane/docs/parameters.html | only the first part returned, no airspeed text |
| AP_Airspeed.cpp at tag Plane-4.6 | HTTP 404; master used |
| https://par.nsf.gov/servlets/purl/10354754 | too large to fetch |
| NASA NTRS 20240001832 | redirected to a signed link; not followed |
