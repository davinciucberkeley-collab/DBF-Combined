# Holybro Kakute H743-Wing: board layout for CAD (T-300)

Facts about one part. All pages read 2026-12-22. No scout template file exists in `knowledge/`, so this uses plain tables.

**Frame:** origin = board centre, z = 0 at the bottom face of the power (lower) board. +a along the arrow, +r to the right of the arrow. mm.
**Marks:** READ = dimensioned or written in the source. SCALED = measured by me from a drawing or photo. NP = not published.

## Sources
| Key | Source |
|---|---|
| DIM | https://docs.holybro.com/autopilot/kakute-h743-wing/dimensions (line drawing; 43.2 px/mm, +-0.2 mm) |
| PIN | https://docs.holybro.com/autopilot/kakute-h743-wing/pinout (board photos, **RC04**, pin tables; photo +-0.5 mm) |
| OVW | https://docs.holybro.com/autopilot/kakute-h743-wing/overview (spec text and overview picture, **RC02**) |
| AP | https://ardupilot.org/plane/docs/common-kakuteh7wing.html (3/4 photo, layout picture **RC02**) |
| GH | https://www.farnell.com/datasheets/5438.pdf (JST GH data sheet) |

## Read this first
1. **Two board revisions with different pad names.** PIN shows flight board **RC04**. OVW and AP show **RC02**. Outline and connectors look the same. The small pads are assigned differently. The CAD should use RC04 and the delivered board must be checked.
2. The printed "Top Board" (silk RC01) matches the **RC02** pad names. Do not wire an RC04 board from it.
3. The 14.6 mm height in DIM has no top board on it. Its thickness and mounting height are NP.
4. OVW text says 45 x 30 x **13.5** mm; DIM says **14.6**. OVW picture says 25.5 mm hole pattern; DIM says **25**. Use DIM.

## 1. Outline and stack
| Item | Value | Mark, source |
|---|---|---|
| Outline, both boards | 45 +-0.1 (along a) x 30 +-0.1 (along r) | READ, DIM |
| Corner radius | NP (DIM draws square corners) | NP |
| Board thickness | 1.6 +-0.1 each | READ, DIM |
| Gap between boards | 7 +-0.1 | READ, DIM |
| Total height | 14.6 +-0.1 | READ, DIM |
| z: power board / gap / flight board / top of GH sockets | 0-1.6 / 1.6-8.6 / 8.6-10.2 / 14.6 | derived: 1.6 + 7 + 1.6 + 4.4 |
| Power board parts | face up, into the gap; tallest about 4.0 (z 5.6). Bottom face bare | SCALED, DIM, PIN |
| Flight board underside parts (USB socket, header, SD slot) | about 2.5 down (z 6.1); SD slot height not separately readable | SCALED, DIM |
| Flight board top chips | about 1 (z 11.2) | SCALED, DIM |
| Standoffs | 4, about 4.2 across, at the mounting holes | SCALED, DIM side view |
| Board-to-board header | 2 x 5, centre r +1.8, a +10.6, about 10.7 x 4.6 | SCALED, PIN |
| Screw head height above flight board | NP | NP |

## 2. Mounting holes
4 holes, dia 2.2 +-0.1, on a 25 +-0.1 square: r = +-12.5, a = +-12.5. READ, DIM. Same on both boards (PIN photos).

## 3. Connectors
GH body sizes are READ from GH (side entry: width 8.25 for 4 pin, 10.75 for 6 pin; height 4.25; depth 4.05; pitch 1.25). The part numbers SM04B-GHS-TB / SM06B-GHS-TB are my match from width and photos, not stated by Holybro. Positions are SCALED from DIM.

| Name | Type | Board, face | Edge | Centre r, a | Footprint (r x a) | Opens | Pins (order) |
|---|---|---|---|---|---|---|---|
| GPS & I2C1 | JST GH 6 pin | flight, top | aft | -0.5, -20.0 | 10.8 x 4.5 | aft (-a) | 5V, TX1, RX1, SCL1, SDA1, GND; pin 1 at -r |
| I2C2 | JST GH 4 pin | flight, top | aft | +10.2, -20.0 | 8.3 x 4.5 | aft (-a) | 5V, SCL2, SDA2, GND; pin 1 at -r |
| CAN | JST GH 4 pin | flight, top | left | -12.5, -5.2 | 4.5 x 8.4 | left (-r) | 5V, H, L, GND; pin 1 at +a |
| USB lead | JST SH 6 pin (to USB extender) | flight, **underside** | left | -13.0, -5.5 | 4.5 x 8.7 | left (-r) | 3V3, Boot, VBUS, D-, D+, GND; pin 1 at -a |

- Mated GH plug: overall 7.15 deep and 4.35 high (READ, GH). It sticks out about 3 past the board edge (EST from 7.15 - 4.05), before the wire bend.
- SH body size: JST data sheet not opened; values above are SCALED from PIN (+-0.5).

## 4. Solder pads
Through pads on the flight board: pitch 2.54, hole about 1.0 (SCALED, DIM). 77 holes. Power pads are flat pads on the power board.

### Grids (positions, both revisions)
| Grid | Edge | r columns | a rows |
|---|---|---|---|
| Front 12 x 3 | front | -13.97 + 2.54 x i, i = 0..11 | 21.34, 18.80, 16.26 |
| Motor 8 x 3 | right | 8.75 (M), 11.29 (Vx), 13.83 (G) | M1 -8.89, M2 -6.35, M3 -3.81, M4 -1.27, M5 1.27, M6 3.81, M7 6.35, M8 8.89 |
| Left 2 x 4 | left, forward of CAN | -13.50, -10.96 | 8.76, 6.23, 3.69, 1.15 |
| Aft-left 3 x 3 | aft-left corner | -13.75, -11.23, -8.69 | -16.3, -18.8, -21.4 |

### RC04 names (PIN photo)
| Grid row | Names, from -r to +r |
|---|---|
| Front a 21.34 | G, 5V, R7, T7, RTS, CTS, G, G, G, G, G, G |
| Front a 18.80 | G, 5V, CAM1, T3, R3, IO2, Vx, Vx, Vx, Vx, Vx, Vx |
| Front a 16.26 | G, 5V, CAM2, T2, R2, IO1, M14, M13, M12, M11, M10, M9 |
| Left a 8.76 | G, G |
| Left a 6.23 | 5V, 9V |
| Left a 3.69 | R6, V0 |
| Left a 1.15 | T6, T5 |
| Aft-left a -16.3 | Curr2, R5, R8 |
| Aft-left a -18.8 | Vbat2, Buz+, T8 |
| Aft-left a -21.4 | G, Buz-, RSI |

M1 to M8 are the same on RC02. RC02 differs on the front, left and aft-left grids (see the AP picture).

### Power board pads (top face, aft edge; SCALED from the AP layout picture, +-0.5)
All span a -16.3 to -22.4 (centre -19.4).
| Pad | Centre r | Width |
|---|---|---|
| BAT-IN (battery +) | -12.8 | 3.9 |
| Shunt (part, not a pad) | -5.0 | 7.3 |
| BAT-OUT (ESC +) | +1.7 | 4.1 |
| GND | +7.4 | 4.1 |
| GND | +12.7 | 4.1 |

- "BO / BI" = BAT-OUT / BAT-IN. There is no ESC signal plug; ESC signals use the M pads. A separate CUR / telemetry pad is NP.
- Vx (servo power, 6 V default, 8 V by jumper, READ PIN) = the Vx pads in the motor and front grids.
- Jumpers (9/12 V, 6/8 V) are on the power board bottom face (PIN photo).

## 5. USB, SD card, boot button
| Item | Position | Mark |
|---|---|---|
| USB-C and boot button | on a separate small extender board, wired to the SH 6 pin socket. Its size is NP | READ, PIN, OVW |
| microSD slot | flight board underside, aft of centre: about r -6 to +6, a -7.5 to -21 | SCALED, AP layout picture, +-0.7 |
| Card insertion direction | not determined from the photos | NP |

## 6. Arrow and IMU
| Item | r, a | Mark |
|---|---|---|
| Arrow on flight board top | about +6.8, -2.6 (base) to +0.8 (tip), points +a | SCALED, PIN |
| IMU ICM-42688-P, flight board top | 0.0, +2.7, about 3 x 3 | SCALED, PIN (position is my reading of the chip marked I428P; OVW labels it) |

## 7. Mass
28 g with USB extender. READ, OVW. Board-only mass NP.

## 8. Which side is up
- Up = the face of the flight board with the GH sockets, the STM32 chip and the arrow. The power board is below, bare face down (AP 3/4 photo: https://ardupilot.org/plane/_images/Kakute_H743-Wing.jpg).
- The underside of the flight board carries the SD slot and USB socket, facing the power board.
- Battery pads are at the same end as the GPS and I2C sockets (aft). BAT-IN is on the CAN side (-r).

## Mounted: arrow toward the left wing tip, top up
Aircraft frame: x aft, y right, z up. Arrow (+a) = -y. Board right (+r) = forward x up with forward = -y, which is -x (toward the leading edge).

So, from the board centre (X0, Y0): **x = X0 - r, y = Y0 - a**, z unchanged (rotation about z, AHRS_ORIENTATION 6 = yaw 270 as in the V2 audit).

| Board edge | Faces | What ends up there |
|---|---|---|
| Right (+r) | leading edge (-x) | M1-M8 pads (M1 inboard at y = Y0 + 8.9, M8 outboard at y = Y0 - 8.9) |
| Left (-r) | trailing edge (+x) | CAN, USB socket, left 2 x 4 pads; plugs go out aft |
| Aft (-a) | +y (inboard, if the board is left of the centreline) | GPS, I2C, BAT-IN / BAT-OUT / GND, aft-left 3 x 3 |
| Front (+a) | -y (outboard, left tip) | front 12 x 3 pads (M9-M14) |

| Item | x - X0 | y - Y0 |
|---|---|---|
| GPS socket | +0.5 | +20.0 |
| I2C socket | -10.2 | +20.0 |
| CAN socket | +12.5 | +5.2 |
| USB SH socket (underside) | +13.0 | +5.5 |
| Motor signal column / Vx / G | -8.75 / -11.3 / -13.8 | +8.9 (M1) to -8.9 (M8) |
| BAT-IN | +12.8 | +19.4 |
| BAT-OUT | -1.7 | +19.4 |
| GND, GND | -7.4, -12.7 | +19.4 |
| IMU | 0.0 | -2.7 |
| Mounting holes | +-12.5 | +-12.5 |

Outline in aircraft axes: 30 along x, 45 along y.

## Not obtained
- Holybro shop page https://holybro.com/products/kakute-h743-wing: HTTP 429 on two tries. Nothing above comes from it.
- JST's own site: HTTP 403. The Farnell copy of the GH data sheet was used.
- No 3-D model was looked for on the Holybro downloads page.
- Drawings saved in the session scratchpad `T-300/dl/` (dim.jpg, pinout.jpg, ov1.jpg, ap1.jpg, ap2.jpg, gh.pdf).
