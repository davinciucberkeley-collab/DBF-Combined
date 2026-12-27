Flights: 809 planned, 809 judged, 0 never flown, 0 not judged, 0 not flown right. Complete.
Limits of this round: hand wind 2 m/s with a transition, 2.5 m/s in the hover; entry thrust 1.3 to 1.44 x weight; 1.85 to 2.02 kg. Judging scripts since the start of the round: R32 and R33 added after FN7, both stricter (T-429); every flight here is judged with them.

Wind: the mean of 60 s read by hand 2 m above the ground, at most 2 m/s for a flight with a transition and 2.5 m/s for a flight that stays in the hover. In every flight of this table the wind grows with height, except the hover-only runs and the 8 m/s gust, which have the same at every height as it meets the aircraft (log law, ground roughness 0.03 m, open grass, EST): x 1.38 at 10 m, 1.68 at 35 m, 1.77 at 50 m. Over rougher ground upwind the factor at 50 m is 2.07 (roughness 0.10 m), 2.55 (0.25 m, scattered trees and buildings) or 3.00 (0.40 m), and these flights then do not cover the same hand reading. Gusts: 0.26 x the hand reading, rms, plus the single gusts named in the run. The script entry.lua sets the thrust of the forward transition and changes the modes; the simulated pilot moves one switch when it reports ready and leaves the throttle stick centred until the landing.

## Inside the flight card: 377 flights, every limit counts

| Limit | Phase | Worst | Limit value | Margin | Result | Worst run | Runs over |
|---|---|---|---|---|---|---|---|
| pitch use | hover | 0.114 of 15 deg | 0.6 | 80.9 % | pass | FN7_way_1_a90_s4 | 0 of 377 |
| pitch use | forward | 0.492 of 15 deg | 0.6 | 18.0 % | pass | T430h_gcr1_turn_a20 | 0 of 241 |
| pitch use | return | 0.558 of 15 deg | 0.6 | 7.0 % | pass | FN7_sd_cg24.0_a20_s4 | 0 of 225 |
| elevon at the stop | hover | 0.000 s | 0 | - | pass | T430v_way_1_a90_s1 | 0 of 377 |
| elevon at the stop | forward | 0.000 s | 0 | - | pass | T430v_th_cg24_a20_s6 | 0 of 241 |
| elevon at the stop | return | 0.000 s | 0 | - | pass | T430v_th_cg24_a20_s6 | 0 of 225 |
| motor >= 0.85, motors steer | hover | 0.350 s | 0.5 | 30.0 % | pass | FN7_way_1_a90_s4 | 0 of 377 |
| motor >= 0.85, motors steer | forward | 0.000 s | 0.5 | 100.0 % | pass | T430v_th_cg24_a20_s6 | 0 of 241 |
| motor >= 0.85, motors steer | return | 0.650 s | 0.5 | -30.0 % | FAIL | FN7_ab1_10_calm | 1 of 225 |
| motor at full | hover | 0.000 s | 0 | - | pass | T430v_way_1_a90_s1 | 0 of 377 |
| motor at full | forward | 0.000 s | 0 | - | pass | T430v_th_cg24_a20_s6 | 0 of 241 |
| motor at full | return | 0.000 s | 0 | - | pass | T430v_th_cg24_a20_s6 | 0 of 225 |
| motor winding current | hover | 13.270 A | 24.94 | 46.8 % | pass | FN7_way_1_a90_s4 | 0 of 377 |
| motor winding current | forward | 12.810 A | 24.94 | 48.6 % | pass | T430v_ed1.44_a340_s3 | 0 of 241 |
| motor winding current | return | 14.540 A | 24.94 | 41.7 % | pass | FN7_ab1_10_calm | 0 of 225 |
| highest point | all | 72.257 m | 100 | 27.7 % | pass | FN7_co_hi_m1_cg30_high_a340_s3 | 0 of 377 |
| farthest point | all | 224.830 m | 215 | -4.6 % | FAIL | FN7_ab1_10_calm | 1 of 328 |
| farthest point, breach on purpose | all | 305.519 m | 350 | 12.7 % | pass | FN7_fo_calm | 0 of 34 |
| airspeed | hover | 7.640 m/s | 21.6 | 64.6 % | pass | FN7_way_1_a90_s3 | 0 of 377 |
| airspeed | forward | 20.410 m/s | 21.6 | 5.5 % | pass | FN7_cg24.0_wind_hi | 0 of 241 |
| airspeed | return | 20.080 m/s | 21.6 | 7.0 % | pass | T430v_ab1_3_a340 | 0 of 225 |
| hover lean | hover | 37.640 deg | 40 | 5.9 % | pass | FN7_way_1_a180_s4 | 0 of 377 |
| hover lean | return | 54.200 deg | 40 | -35.5 % | FAIL | FN7_ab1_10_calm | 1 of 225 |
| sink at touchdown | touchdown | 1.042 m/s | 1.2 | 13.2 % | pass | T430v_gps12_a270_s2 | 0 of 356 |
| side speed, belly to back | touchdown | 0.679 m/s | 0.5 | -35.7 % | FAIL | T430v_gps12_a90_s2 | 3 of 356 |
| side speed, along the span | touchdown | 0.550 m/s | 0.9 | 38.9 % | pass | T430v_gps12_a270_s1 | 0 of 356 |
| fell over | touchdown | 0.040 deg | 45 | 99.9 % | pass | FN7_calm_s24 | 0 of 356 |
| lean after contact | touchdown | 6.070 deg | 20.5 | 70.4 % | pass | FN7_grip_calm_s2 | 0 of 356 |
| hand-over completed | forward | 0.000  | 1 | - | FAIL | FN7_hv0.31 | 3 of 238 |
| landed | touchdown | 1.000  | 1 | - | pass | FN7_2laps | 0 of 356 |
| airspeed guard takes out a good sensor | forward | 0.000  | 0 | - | pass | T430v_th_cg24_a20_s6 | 0 of 241 |
| log after contact | touchdown | 9.201 s | 5 | 84.0 % | pass | T430h_gho_a0 | 0 of 356 |
| climb in the transition | forward | 35.857 m | 60 | 40.2 % | pass | FN7_th_hi_cg24_a340_s3 | 0 of 241 |
| time to 1.3 Vs | forward | nan s | 15 | nan % | FAIL | FN7_hv0.31 | 3 of 225 |
| stall margin in the turns, median | forward | 1.200 x stall at the flown bank | 1.21 | -0.9 % | FAIL | FN7_RQ4s2 | 3 of 222 |
| stall margin in the turns, lowest moment | forward | 1.140 x stall at the flown bank | 1.13 | 0.9 % | thin | FN7_roll100_high | 0 of 222 |
| lowest height in forward flight | forward | 41.432 m | 15 | 176.2 % | pass | FN7_roll100_high | 0 of 235 |
| angle of attack in forward flight | forward | 12.140 deg | 12.3 | 1.3 % | thin | FN7_RQ4s2 | 0 of 235 |
| speed over stall speed after the switch to cruise | forward | 1.103 x stall in level flight | 1 | 10.3 % | pass | FN7_th_high_a340_s4 | 0 of 235 |
| height lost after the switch to cruise | forward | 7.852 m | 10 | 21.5 % | pass | FN7_th_hi_cg24_a340_s3 | 0 of 235 |
| height reached | hover | 1.000  | 1 | - | pass | FN7_2laps | 0 of 377 |
| a turn was flown | forward | 1.000  | 1 | - | pass | FN7_2laps | 0 of 104 |
| farthest point after a failsafe | all | 247.510 m | 350 | 29.3 % | pass | FN7_leg340_s2 | 0 of 100 |
| flies again after the landing | touchdown | 0.351 m | 1 | 64.9 % | pass | FN7_land0_s2 | 0 of 356 |
| 60 deg bank change | roll test | 1.050 s | 1.7 | 38.2 % | pass | FN7_roll100_high | 0 of 3 |
| roll rate | roll test | 87.600 deg/s | 44.8 | 95.5 % | pass | FN7_roll100_high | 0 of 3 |

## 8 m/s gust, survive and land: 4 flights, every limit counts

| Limit | Phase | Worst | Limit value | Margin | Result | Worst run | Runs over |
|---|---|---|---|---|---|---|---|
| pitch use | hover | 0.055 of 15 deg | 0.6 | 90.9 % | pass | FN7_g8c | 0 of 4 |
| elevon at the stop | hover | 0.000 s | 0 | - | pass | FN7_g8d | 0 of 4 |
| motor >= 0.85, motors steer | hover | 0.150 s | 0.5 | 70.0 % | pass | FN7_g8b | 0 of 4 |
| motor at full | hover | 0.000 s | 0 | - | pass | FN7_g8d | 0 of 4 |
| motor winding current | hover | 12.630 A | 24.94 | 49.4 % | pass | FN7_g8b | 0 of 4 |
| highest point | all | 20.414 m | 100 | 79.6 % | pass | FN7_g8d | 0 of 4 |
| farthest point | all | 8.210 m | 215 | 96.2 % | pass | FN7_g8c | 0 of 4 |
| airspeed | hover | 4.290 m/s | 21.6 | 80.1 % | pass | FN7_g8d | 0 of 4 |
| hover lean | hover | 18.700 deg | 40 | 53.2 % | pass | FN7_g8c | 0 of 4 |
| sink at touchdown | touchdown | 0.306 m/s | 1.2 | 74.5 % | pass | FN7_g8a | 0 of 4 |
| side speed, belly to back | touchdown | 0.008 m/s | 0.5 | 98.3 % | pass | FN7_g8c | 0 of 4 |
| side speed, along the span | touchdown | 0.067 m/s | 0.9 | 92.6 % | pass | FN7_g8c | 0 of 4 |
| fell over | touchdown | 0.020 deg | 45 | 100.0 % | pass | FN7_g8d | 0 of 4 |
| lean after contact | touchdown | 3.830 deg | 20.5 | 81.3 % | pass | FN7_g8a | 0 of 4 |
| landed | touchdown | 1.000  | 1 | - | pass | FN7_g8a | 0 of 4 |
| log after contact | touchdown | 11.997 s | 5 | 139.9 % | pass | FN7_g8a | 0 of 4 |
| height reached | hover | 1.000  | 1 | - | pass | FN7_g8a | 0 of 4 |
| flies again after the landing | touchdown | 0.336 m | 1 | 66.4 % | pass | FN7_g8c | 0 of 4 |

## Heaviest aircraft of the card: 346 flights, every limit counts

| Limit | Phase | Worst | Limit value | Margin | Result | Worst run | Runs over |
|---|---|---|---|---|---|---|---|
| pitch use | hover | 0.109 of 15 deg | 0.6 | 81.8 % | pass | FN7_way_2_a180_s4 | 0 of 346 |
| pitch use | forward | 0.498 of 15 deg | 0.6 | 16.9 % | pass | T430h_gcr2_down_a20 | 0 of 266 |
| pitch use | return | 0.573 of 15 deg | 0.6 | 4.4 % | thin | T430h_b0_cg24.0_high_a350_s2 | 0 of 266 |
| elevon at the stop | hover | 0.000 s | 0 | - | pass | T430v_way_2_a180_s3 | 0 of 346 |
| elevon at the stop | forward | 0.000 s | 0 | - | pass | T430v_sd_mf_cg24.0_a340_s3 | 0 of 266 |
| elevon at the stop | return | 0.000 s | 0 | - | pass | T430v_sd_mf_cg24.0_a340_s3 | 0 of 266 |
| motor >= 0.85, motors steer | hover | 0.350 s | 0.5 | 30.0 % | pass | T430v_way_2_a180_s3 | 0 of 346 |
| motor >= 0.85, motors steer | forward | 0.050 s | 0.5 | 90.0 % | pass | FN7_mf_r1.44_a340 | 0 of 266 |
| motor >= 0.85, motors steer | return | 0.650 s | 0.5 | -30.0 % | FAIL | FN7_ab2_10_calm | 3 of 266 |
| motor at full | hover | 0.000 s | 0 | - | pass | T430v_way_2_a180_s3 | 0 of 346 |
| motor at full | forward | 0.000 s | 0 | - | pass | T430v_sd_mf_cg24.0_a340_s3 | 0 of 266 |
| motor at full | return | 0.100 s | 0 | - | FAIL | FN7_ab2_10_calm | 1 of 266 |
| motor winding current | hover | 13.370 A | 24.94 | 46.4 % | pass | FN7_way_2_a90_s4 | 0 of 346 |
| motor winding current | forward | 12.950 A | 24.94 | 48.1 % | pass | FN7_ed1.44_mf_a340_s3 | 0 of 266 |
| motor winding current | return | 14.950 A | 24.94 | 40.1 % | pass | FN7_ab2_10_calm | 0 of 266 |
| highest point | all | 78.181 m | 100 | 21.8 % | pass | T430h_b1.5_cg30.35_low_a350_s4 | 0 of 346 |
| farthest point | all | 225.742 m | 215 | -5.0 % | FAIL | FN7_ab2_10_calm | 1 of 284 |
| farthest point, breach on purpose | all | 289.881 m | 350 | 17.2 % | pass | FN7_bxl_a340_s1 | 0 of 62 |
| airspeed | hover | 7.830 m/s | 21.6 | 63.8 % | pass | FN7_hd10_a180_s2 | 0 of 346 |
| airspeed | forward | 20.560 m/s | 21.6 | 4.8 % | thin | T430h_b3.8_cg24.0_low_a350_s4 | 0 of 266 |
| airspeed | return | 20.380 m/s | 21.6 | 5.6 % | pass | T430h_b2.5_cg24.0_low_a350_s4 | 0 of 266 |
| hover lean | hover | 36.640 deg | 40 | 8.4 % | pass | FN7_way_2_a180_s4 | 0 of 346 |
| hover lean | return | 55.920 deg | 40 | -39.8 % | FAIL | FN7_ab2_10_calm | 1 of 266 |
| sink at touchdown | touchdown | 0.531 m/s | 1.2 | 55.8 % | pass | T430v_c_gpsc_down_a20 | 0 of 337 |
| side speed, belly to back | touchdown | 0.380 m/s | 0.5 | 24.1 % | pass | T430h_gql3_a270 | 0 of 337 |
| side speed, along the span | touchdown | 0.624 m/s | 0.9 | 30.6 % | pass | T430h_ghd15_a180_s2 | 0 of 337 |
| fell over | touchdown | 0.020 deg | 45 | 100.0 % | pass | T430v_sd_mf_cg24.0_a340_s3 | 0 of 337 |
| lean after contact | touchdown | 4.270 deg | 20.5 | 79.2 % | pass | FN7_mf_land0_s2 | 0 of 337 |
| hand-over completed | forward | 1.000  | 1 | - | pass | FN7_ab2_10_a20 | 0 of 263 |
| landed | touchdown | 1.000  | 1 | - | pass | FN7_ab2_-2_a340 | 0 of 337 |
| airspeed guard takes out a good sensor | forward | 0.000  | 0 | - | pass | T430v_sd_mf_cg24.0_a340_s3 | 0 of 266 |
| log after contact | touchdown | 9.251 s | 5 | 85.0 % | pass | T430h_glb15_a20_s1 | 0 of 337 |
| climb in the transition | forward | 38.130 m | 60 | 36.5 % | pass | T430v_mix_low_1.44_a0 | 0 of 266 |
| time to 1.3 Vs | forward | nan s | 15 | nan % | FAIL | T430h_crt_a20_s3 | 3 of 199 |
| stall margin in the turns, median | forward | 1.195 x stall at the flown bank | 1.21 | -1.2 % | FAIL | T430h_gcr2_turn_a20 | 6 of 196 |
| stall margin in the turns, lowest moment | forward | 1.132 x stall at the flown bank | 1.13 | 0.2 % | thin | FN7_sd_mf_cg24.0_a340_s5 | 0 of 196 |
| lowest height in forward flight | forward | 41.474 m | 15 | 176.5 % | pass | T430v_gr_tr_a20 | 0 of 263 |
| angle of attack in forward flight | forward | 10.220 deg | 12.3 | 16.9 % | pass | FN7_lb2_low_c_a340 | 0 of 260 |
| speed over stall speed after the switch to cruise | forward | 0.923 x stall in level flight | 1 | -7.7 % | FAIL | T430h_b0_cg24.0_high_a350_s2 | 3 of 263 |
| height lost after the switch to cruise | forward | 10.650 m | 10 | -6.5 % | FAIL | T430h_via_a20_s3 | 1 of 263 |
| height reached | hover | 1.000  | 1 | - | pass | FN7_ab2_-2_a340 | 0 of 346 |
| a turn was flown | forward | 1.000  | 1 | - | pass | FN7_co_hi_m2_cg24_a340_s1 | 0 of 75 |
| farthest point after a failsafe | all | 253.659 m | 350 | 27.5 % | pass | FN7_c_leg_a340_s4 | 0 of 105 |
| flies again after the landing | touchdown | 0.344 m | 1 | 65.6 % | pass | FN7_mf_land0_s2 | 0 of 337 |

## Lighter aircraft: 21 flights, every limit counts

| Limit | Phase | Worst | Limit value | Margin | Result | Worst run | Runs over |
|---|---|---|---|---|---|---|---|
| pitch use | hover | 0.133 of 15 deg | 0.6 | 77.8 % | pass | FN7_way_L_a90_s4 | 0 of 21 |
| pitch use | forward | 0.390 of 15 deg | 0.6 | 35.1 % | pass | FN7_co_hi_p18_cg24_low_a340_s3 | 0 of 9 |
| pitch use | return | 0.545 of 15 deg | 0.6 | 9.2 % | pass | T430h_b1_cg24_li_a350_s2 | 0 of 9 |
| elevon at the stop | hover | 0.000 s | 0 | - | pass | T430h_b1_cg24_li_calm | 0 of 21 |
| elevon at the stop | forward | 0.000 s | 0 | - | pass | T430h_b1_cg24_li_calm | 0 of 9 |
| elevon at the stop | return | 0.000 s | 0 | - | pass | T430h_b1_cg24_li_calm | 0 of 9 |
| motor >= 0.85, motors steer | hover | 0.200 s | 0.5 | 60.0 % | pass | FN7_way_L_a90_s4 | 0 of 21 |
| motor >= 0.85, motors steer | forward | 0.000 s | 0.5 | 100.0 % | pass | T430h_b1_cg24_li_calm | 0 of 9 |
| motor >= 0.85, motors steer | return | 0.000 s | 0.5 | 100.0 % | pass | T430h_b1_cg24_li_calm | 0 of 9 |
| motor at full | hover | 0.000 s | 0 | - | pass | T430h_b1_cg24_li_calm | 0 of 21 |
| motor at full | forward | 0.000 s | 0 | - | pass | T430h_b1_cg24_li_calm | 0 of 9 |
| motor at full | return | 0.000 s | 0 | - | pass | T430h_b1_cg24_li_calm | 0 of 9 |
| motor winding current | hover | 12.950 A | 24.94 | 48.1 % | pass | FN7_way_L_a90_s4 | 0 of 21 |
| motor winding current | forward | 12.000 A | 24.94 | 51.9 % | pass | FN7_co_hi_p18_cg24_low_a340_s3 | 0 of 9 |
| motor winding current | return | 11.530 A | 24.94 | 53.8 % | pass | T430h_b1_cg24_li_calm | 0 of 9 |
| highest point | all | 72.063 m | 100 | 27.9 % | pass | FN7_co_hi_p18_cg24_low_a340_s3 | 0 of 21 |
| farthest point | all | 177.922 m | 215 | 17.2 % | pass | FN7_co_hi_p18_cg24_low_a340_s3 | 0 of 9 |
| farthest point, breach on purpose | all | 230.057 m | 350 | 34.3 % | pass | FN7_way_L_a180_s3 | 0 of 12 |
| airspeed | hover | 7.650 m/s | 21.6 | 64.6 % | pass | FN7_way_L_a90_s3 | 0 of 21 |
| airspeed | forward | 19.880 m/s | 21.6 | 8.0 % | pass | FN7_li_hi_w | 0 of 9 |
| airspeed | return | 18.720 m/s | 21.6 | 13.3 % | pass | FN7_co_hi_p18_cg24_low_a340_s3 | 0 of 9 |
| hover lean | hover | 37.810 deg | 40 | 5.5 % | pass | FN7_way_L_a180_s3 | 0 of 21 |
| hover lean | return | 24.710 deg | 40 | 38.2 % | pass | T430h_b1_cg24_li_a350_s2 | 0 of 9 |
| sink at touchdown | touchdown | 0.304 m/s | 1.2 | 74.7 % | pass | FN7_li_mid | 0 of 21 |
| side speed, belly to back | touchdown | 0.171 m/s | 0.5 | 65.9 % | pass | FN7_way_L_a90_s1 | 0 of 21 |
| side speed, along the span | touchdown | 0.084 m/s | 0.9 | 90.7 % | pass | FN7_way_L_a180_s4 | 0 of 21 |
| fell over | touchdown | 0.020 deg | 45 | 100.0 % | pass | FN7_way_L_a180_s3 | 0 of 21 |
| lean after contact | touchdown | 1.360 deg | 20.5 | 93.4 % | pass | FN7_way_L_a0_s2 | 0 of 21 |
| hand-over completed | forward | 1.000  | 1 | - | pass | FN7_co_hi_p18_cg24_low_a340_s3 | 0 of 9 |
| landed | touchdown | 1.000  | 1 | - | pass | FN7_co_hi_p18_cg24_low_a340_s3 | 0 of 21 |
| airspeed guard takes out a good sensor | forward | 0.000  | 0 | - | pass | T430h_b1_cg24_li_calm | 0 of 9 |
| log after contact | touchdown | 11.895 s | 5 | 137.9 % | pass | FN7_li_lo_w | 0 of 21 |
| climb in the transition | forward | 36.031 m | 60 | 39.9 % | pass | FN7_co_hi_p18_cg24_low_a340_s3 | 0 of 9 |
| time to 1.3 Vs | forward | 7.422 s | 15 | 50.5 % | pass | FN7_li_high | 0 of 6 |
| stall margin in the turns, median | forward | 1.288 x stall at the flown bank | 1.21 | 6.5 % | pass | FN7_li_lo_w | 0 of 6 |
| stall margin in the turns, lowest moment | forward | 1.205 x stall at the flown bank | 1.13 | 6.6 % | pass | FN7_co_hi_p18_cg24_low_a340_s3 | 0 of 6 |
| lowest height in forward flight | forward | 43.077 m | 15 | 187.2 % | pass | FN7_co_hi_p18_cg24_low_a340_s3 | 0 of 9 |
| angle of attack in forward flight | forward | 9.170 deg | 12.3 | 25.4 % | pass | FN7_co_hi_p18_cg24_low_a340_s3 | 0 of 9 |
| speed over stall speed after the switch to cruise | forward | 1.176 x stall in level flight | 1 | 17.6 % | pass | T430h_b1_cg24_li_a350_s2 | 0 of 9 |
| height lost after the switch to cruise | forward | 7.524 m | 10 | 24.8 % | pass | T430h_b1_cg24_li_a20_s3 | 0 of 9 |
| height reached | hover | 1.000  | 1 | - | pass | FN7_co_hi_p18_cg24_low_a340_s3 | 0 of 21 |
| a turn was flown | forward | 1.000  | 1 | - | pass | FN7_co_hi_p18_cg24_low_a340_s3 | 0 of 6 |
| flies again after the landing | touchdown | 0.321 m | 1 | 67.9 % | pass | FN7_way_L_a0_s2 | 0 of 21 |

## Airspeed sensor 10 % low or worse, or lost: 38 flights, every limit counts until the sensor has died or landing.lua has answered, afterwards those of the short list

| Limit | Phase | Worst | Limit value | Margin | Result | Worst run | Runs over |
|---|---|---|---|---|---|---|---|
| pitch use | hover | 0.053 of 15 deg | 0.6 | 91.2 % | pass | T430v_snoff_low_w | 0 of 38 |
| pitch use | forward | 0.343 of 15 deg | 0.6 | 42.9 % | pass | FN7_snoff_low | 0 of 38 |
| pitch use | return | 0.555 of 15 deg | 0.6 | 7.5 % | pass | FN7_snx_20_high | 0 of 12 |
| elevon at the stop | hover | 0.000 s | 0 | - | pass | T430v_snoff_low_w | 0 of 38 |
| elevon at the stop | forward | 0.000 s | 0 | - | pass | T430v_snoff_low_w | 0 of 38 |
| elevon at the stop | return | 0.000 s | 0 | - | pass | FN7_snx_20_low | 0 of 12 |
| motor >= 0.85, motors steer | hover | 0.000 s | 0.5 | 100.0 % | pass | T430v_snoff_low_w | 0 of 38 |
| motor >= 0.85, motors steer | forward | 0.500 s | 0.5 | 0.0 % | thin | T430h_sn30_high_w | 0 of 38 |
| motor >= 0.85, motors steer | return | 0.550 s | 0.5 | -10.0 % | FAIL | FN7_snx_rtl | 1 of 40 |
| motor at full | hover | 0.000 s | 0 | - | pass | T430v_snoff_low_w | 0 of 38 |
| motor at full | forward | 0.200 s | 0 | - | FAIL | T430v_sn30_high_w | 4 of 38 |
| motor at full | return | 0.050 s | 0 | - | FAIL | FN7_snx_rtl_w | 1 of 40 |
| motor winding current | hover | 11.540 A | 24.94 | 53.7 % | pass | T430h_snoff0_low_w | 0 of 38 |
| motor winding current | forward | 13.190 A | 24.94 | 47.1 % | pass | T430h_sn30_high_w | 0 of 38 |
| motor winding current | return | 12.950 A | 24.94 | 48.1 % | pass | FN7_sn10_low | 0 of 12 |
| highest point | all | 69.234 m | 100 | 30.8 % | pass | T430h_snoff0_low | 0 of 38 |
| farthest point | all | 193.172 m | 215 | 10.2 % | pass | FN7_sn10_low | 0 of 36 |
| farthest point, breach on purpose | all | 333.909 m | 350 | 4.6 % | thin | FN7_snx_rtl | 0 of 2 |
| airspeed | hover | 4.180 m/s | 21.6 | 80.6 % | pass | T430h_sn30_low_w | 0 of 38 |
| airspeed | forward | 21.500 m/s | 21.6 | 0.5 % | thin | T430v_sn30_low_w | 0 of 38 |
| airspeed | return | 19.810 m/s | 21.6 | 8.3 % | pass | FN7_snx_rtl | 0 of 38 |
| hover lean | hover | 30.280 deg | 40 | 24.3 % | pass | FN7_snoff_high_w | 0 of 38 |
| hover lean | return | 30.230 deg | 40 | 24.4 % | pass | FN7_snx_rtl_w | 0 of 38 |
| sink at touchdown | touchdown | 0.309 m/s | 1.2 | 74.2 % | pass | T430v_sn30_low_w | 0 of 38 |
| side speed, belly to back | touchdown | 0.110 m/s | 0.5 | 77.9 % | pass | T430v_sn25_high_w | 0 of 38 |
| side speed, along the span | touchdown | 0.055 m/s | 0.9 | 93.9 % | pass | FN7_snx_30_high | 0 of 38 |
| fell over | touchdown | 0.020 deg | 45 | 100.0 % | pass | T430v_sn30_low_w | 0 of 38 |
| lean after contact | touchdown | 1.580 deg | 20.5 | 92.3 % | pass | T430v_sn30_high_w | 0 of 38 |
| hand-over completed | forward | 0.000  | 1 | - | FAIL | FN7_snoff0_high | 8 of 38 |
| landed | touchdown | 1.000  | 1 | - | pass | FN7_sn10_high | 0 of 38 |
| log after contact | touchdown | 11.895 s | 5 | 137.9 % | pass | FN7_snoff0_low_w | 0 of 38 |
| climb in the transition | forward | 31.225 m | 60 | 48.0 % | pass | T430v_sn30_low | 0 of 38 |
| time to 1.3 Vs | forward | 7.015 s | 15 | 53.2 % | pass | FN7_snoff_high | 0 of 30 |
| stall margin in the turns, median | forward | 1.221 x stall at the flown bank | 1.21 | 0.9 % | thin | T430v_snoff_low_w | 0 of 18 |
| stall margin in the turns, lowest moment | forward | 1.144 x stall at the flown bank | 1.13 | 1.2 % | thin | FN7_snx_rtl_w | 0 of 18 |
| dead airspeed sensor answered | forward | 1.000  | 1 | - | pass | FN7_snoff0_high | 0 of 14 |
| lowest height in forward flight | forward | 32.049 m | 15 | 113.7 % | pass | FN7_sn20_high | 0 of 38 |
| angle of attack in forward flight | forward | 9.930 deg | 12.3 | 19.3 % | pass | T430v_snoff_low_w | 0 of 30 |
| speed over stall speed after the switch to cruise | forward | 1.138 x stall in level flight | 1 | 13.8 % | pass | T430v_sn25_high | 0 of 30 |
| height lost after the switch to cruise | forward | 19.022 m | 10 | -90.2 % | FAIL | T430h_sn30_high | 16 of 30 |
| height reached | hover | 1.000  | 1 | - | pass | FN7_sn10_high | 0 of 38 |
| a turn was flown | forward | 1.000  | 1 | - | pass | FN7_sn10_high | 0 of 10 |
| farthest point after a failsafe | all | 202.397 m | 350 | 42.2 % | pass | FN7_snx_30_low | 0 of 36 |
| flies again after the landing | touchdown | 0.323 m | 1 | 67.7 % | pass | T430v_sn30_high_w | 0 of 38 |

Turns: 1.24 x stall at the flown bank is 1.3 x stall in level flight carried to 25 deg of bank; the line used is 1.21 (T-390, D-300). Flights under 1.24: 91 of 442, lowest 1.195 (T430h_gcr2_turn_a20).
Airspeed guard with a good sensor: 0 false trips in 516 flights.

Crossed the 215 m fence after a failsafe: 26 flights (FN7_cg24.0_leg0, FN7_cg24.0_leg340, FN7_cg30.35_leg0, FN7_cg30.35_leg340, FN7_leg0_s1, FN7_leg0_s2, FN7_leg20_s1, FN7_leg20_s2, FN7_leg340_s1, FN7_leg340_s2, FN7_c_leg_a0_s3, FN7_c_leg_a0_s4, FN7_c_leg_a20_s3, FN7_c_leg_a20_s4, FN7_c_leg_a340_s3, FN7_c_leg_a340_s4, T430h_glb15_a20_s1, T430h_glb15_a20_s2, T430h_glb15_a340_s1, T430h_glb15_a340_s2, T430h_glb15_calm, T430h_glb3_a20_s1, T430h_glb3_a20_s2, T430h_glb3_a340_s1, T430h_glb3_a340_s2, T430h_glb3_calm).
Fell back to the backup position estimator in the air: T430h_gba_a0, T430h_gba_a180, T430h_gba_a90, T430h_gblip4_a340, T430h_gcr1_down_a20, T430h_gcr1_down_a340, T430h_gcr1_down_calm, T430h_gcr1_turn_a20, T430h_gcr1_turn_a340, T430h_gcr1_turn_calm, T430h_gho_a0, T430h_gho_a180, T430h_gho_a270, T430h_gho_a90, T430v_gps12_a0_s1, T430v_gps12_a0_s2, T430v_gps12_a180_s1, T430v_gps12_a180_s2, T430v_gps12_a270_s1, T430v_gps12_a270_s2, T430v_gps12_a90_s1, T430v_gps12_a90_s2, T430v_gps3_a0_s1, T430v_gps3_a0_s2, T430v_gps3_a180_s1, T430v_gps3_a180_s2, T430v_gps3_a270_s1, T430v_gps3_a270_s2, T430v_gps3_a90_s1, T430v_gps3_a90_s2, T430h_gcr2_down_a20, T430h_gcr2_down_a340, T430h_gcr2_down_calm, T430h_gcr2_turn_a20, T430h_gcr2_turn_a340, T430h_gcr2_turn_calm, T430h_ghd15_a0_s1, T430h_ghd15_a0_s2, T430h_ghd15_a180_s1, T430h_ghd15_a180_s2, T430h_ghd15_a90_s1, T430h_ghd15_a90_s2, T430h_ghd40_a0, T430h_ghd40_a180, T430h_ghd40_a90, T430h_glb15_a20_s1, T430h_glb15_a20_s2, T430h_glb15_a340_s1, T430h_glb15_a340_s2, T430h_glb15_calm, T430h_glb3_a20_s1, T430h_glb3_a20_s2, T430h_glb3_a340_s1, T430h_glb3_a340_s2, T430h_glb3_calm, T430h_gps_a20_s3, T430h_gps_a350_s2, T430h_gps_calm, T430h_gql12_a0, T430h_gql12_a180, T430h_gql12_a270, T430h_gql12_a90, T430h_gql3_a0, T430h_gql3_a180, T430h_gql3_a270, T430h_gql3_a90, T430v_c_gps_a0, T430v_c_gps_a180, T430v_c_gps_a90, T430v_c_gpsc_calm, T430v_c_gpsc_down_a20, T430v_c_gpsc_down_a340, T430v_c_gpsc_turn_a20, T430v_c_gpsc_turn_a340.
Planned and not flown right: none.

Broken airspeed sensor, landing.lua did not answer (every limit counts to the end): 10 of 38 flights (FN7_sn10_high, FN7_sn10_high_w, FN7_sn10_low, FN7_sn10_low_w, FN7_sn20_high, FN7_sn20_high_w, FN7_sn20_low, FN7_sn20_low_w, FN7_snx_20_high, FN7_snx_20_low).

## Information: the other lines in the flights with a broken airspeed sensor (worst value of the whole flight; up to the fault they count above)

| Limit | Phase | Worst | Limit value | Margin | Result | Worst run | Runs over |
|---|---|---|---|---|---|---|---|
| pitch use | hover | 0.053 of 15 deg | 0.6 | 91.2 % | pass | T430v_snoff_low_w | 0 of 28 |
| pitch use | forward | 0.504 of 15 deg | 0.6 | 16.1 % | pass | T430v_sn25_high_w | 0 of 28 |
| pitch use | return | 0.669 of 15 deg | 0.6 | -11.6 % | FAIL | T430v_sn25_high_w | 3 of 28 |
| elevon at the stop | hover | 0.000 s | 0 | - | pass | T430v_snoff_low_w | 0 of 28 |
| elevon at the stop | forward | 0.000 s | 0 | - | pass | T430v_snoff_low_w | 0 of 28 |
| elevon at the stop | return | 0.000 s | 0 | - | pass | T430v_snoff_low_w | 0 of 28 |
| motor >= 0.85, motors steer | hover | 0.000 s | 0.5 | 100.0 % | pass | T430v_snoff_low_w | 0 of 28 |
| motor >= 0.85, motors steer | forward | 0.500 s | 0.5 | 0.0 % | thin | T430h_sn30_high_w | 0 of 28 |
| motor at full | hover | 0.000 s | 0 | - | pass | T430v_snoff_low_w | 0 of 28 |
| motor at full | forward | 0.250 s | 0 | - | FAIL | FN7_snoff_high_w | 6 of 28 |
| motor winding current | hover | 11.540 A | 24.94 | 53.7 % | pass | T430h_snoff0_low_w | 0 of 28 |
| motor winding current | forward | 13.190 A | 24.94 | 47.1 % | pass | T430h_sn30_high_w | 0 of 28 |
| motor winding current | return | 12.960 A | 24.94 | 48.0 % | pass | T430h_sn30_high | 0 of 28 |
| farthest point | all | 202.397 m | 215 | 5.9 % | pass | FN7_snx_30_low | 0 of 26 |
| hover lean | hover | 30.280 deg | 40 | 24.3 % | pass | FN7_snoff_high_w | 0 of 28 |
| climb in the transition | forward | 31.225 m | 60 | 48.0 % | pass | T430v_sn30_low | 0 of 28 |
| time to 1.3 Vs | forward | nan s | 15 | nan % | FAIL | FN7_snoff0_high | 8 of 28 |
| stall margin in the turns, median | forward | 1.224 x stall at the flown bank | 1.21 | 1.2 % | thin | T430v_snoff_low_w | 0 of 8 |
| stall margin in the turns, lowest moment | forward | 1.144 x stall at the flown bank | 1.13 | 1.2 % | thin | FN7_snx_rtl_w | 0 of 8 |
| angle of attack in forward flight | forward | 9.930 deg | 12.3 | 19.3 % | pass | T430v_snoff_low_w | 0 of 20 |
| speed over stall speed after the switch to cruise | forward | 1.138 x stall in level flight | 1 | 13.8 % | pass | T430v_sn25_high | 0 of 20 |

Angle of attack: at 12.14 deg (FN7_RQ4s2, the highest that passes) the simulated wing gives 100.0 % of its most lift. The room is small in lift even where it looks fair in degrees.

## Information: lift coefficient at the switch to cruise: the line as it stood when round FN6 started. The simulated wing gives less lift once it has stalled, so this line cannot show a stall (review T-404 M4). Judged instead: angle of attack, speed and height lost

| Limit | Phase | Worst | Limit value | Margin | Result | Worst run | Runs over |
|---|---|---|---|---|---|---|---|
| lift coefficient at the switch to cruise | forward | 0.626  | 0.75 | 16.6 % | pass | T430v_ab1_1_a340 | 0 of 235 |
| lift coefficient at the switch to cruise | forward | 0.653  | 0.75 | 13.0 % | pass | T430h_b1_cg30.35_high_a350_s2 | 0 of 263 |
| lift coefficient at the switch to cruise | forward | 0.612  | 0.75 | 18.4 % | pass | T430h_b1_cg24_li_a350_s2 | 0 of 9 |
| lift coefficient at the switch to cruise | forward | 0.576  | 0.75 | 23.3 % | pass | T430h_sn30_high_w | 0 of 30 |

## Information: heavier than the card allows (FN7_stab_a0, FN7_stab_a20, FN7_stab_a340)

| Limit | Phase | Worst | Limit value | Margin | Result | Worst run | Runs over |
|---|---|---|---|---|---|---|---|
| stall margin in the turns, median | forward | 1.240 x stall at the flown bank | 1.21 | 2.5 % | thin | FN7_stab_a340 | 0 of 3 |
| stall margin in the turns, lowest moment | forward | 1.178 x stall at the flown bank | 1.13 | 4.3 % | thin | FN7_stab_a0 | 0 of 3 |

## Information: landing script changed (FN7_wrong0_s1, FN7_wrong0_s2, FN7_wrong0_s3, FN7_wrong0_s4, FN7_wrong180_s1, FN7_wrong180_s2, FN7_wrong180_s3, FN7_wrong180_s4)

All limits met.

## Hover only: 12 runs

**Flown without `landing.lua` and `entry.lua`, only `spin_cap.lua` was on the card (T-448, note added by hand on 2026-12-26). They do not count for the final configuration until flown again.**

| Run | Wind | Gust | Lean, deg | Limit | Highest output | 0.85 or more, s | Full, s | Result |
|---|---|---|---|---|---|---|---|---|
| FN7_belly5 | 5 | 0 | 28.6 | 40 | 0.752 | 0.00 | 0.00 | pass |
| FN7_h60s1 | 4 | 0 | 12.7 | 40 | 0.791 | 0.00 | 0.00 | pass |
| FN7_h60s2 | 4 | 0 | 18.9 | 40 | 0.776 | 0.00 | 0.00 | pass |
| FN7_h60s3 | 4 | 0 | 19.6 | 40 | 0.774 | 0.00 | 0.00 | pass |
| FN7_h70s1 | 4 | 0 | 10.1 | 40 | 0.779 | 0.00 | 0.00 | pass |
| FN7_h70s2 | 4 | 0 | 15.5 | 40 | 0.774 | 0.00 | 0.00 | pass |
| FN7_h80s1 | 4 | 0 | 10.7 | 40 | 0.785 | 0.00 | 0.00 | pass |
| FN7_h90s1 | 4 | 0 | 11.2 | 40 | 0.780 | 0.00 | 0.00 | pass |
| FN7_w7_0 | 7 | 0 | 33.6 | 45 | 0.727 | 0.00 | 0.00 | pass |
| FN7_w7_45 | 7 | 0 | 27.6 | 45 | 0.781 | 0.00 | 0.00 | pass |
| FN7_w7_90 | 7 | 0 | 12.5 | 45 | 0.767 | 0.00 | 0.00 | pass |
| FN7_w8g | 4 | 4 | 28.1 | 45 | 0.724 | 0.00 | 0.00 | pass |

## Every margin under 10 %

| Limit | Worst | Limit value | Margin | Run |
|---|---|---|---|---|
| height lost after the switch to cruise, forward | 19 m | 10 | -90.2 % **miss** | T430h_sn30_high |
| hover lean, return | 55.9 deg | 40 | -39.8 % **miss** | FN7_ab2_10_calm |
| side speed, belly to back, touchdown | 0.679 m/s | 0.5 | -35.7 % **miss** | T430v_gps12_a90_s2 |
| hover lean, return | 54.2 deg | 40 | -35.5 % **miss** | FN7_ab1_10_calm |
| motor >= 0.85, motors steer, return | 0.65 s | 0.5 | -30.0 % **miss** | FN7_ab1_10_calm |
| motor >= 0.85, motors steer, return | 0.65 s | 0.5 | -30.0 % **miss** | FN7_ab2_10_calm |
| motor >= 0.85, motors steer, return | 0.55 s | 0.5 | -10.0 % **miss** | FN7_snx_rtl |
| speed over stall speed after the switch to cruise, forward | 0.923 x stall in level flight | 1 | -7.7 % **miss** | T430h_b0_cg24.0_high_a350_s2 |
| height lost after the switch to cruise, forward | 10.7 m | 10 | -6.5 % **miss** | T430h_via_a20_s3 |
| farthest point, all | 226 m | 215 | -5.0 % **miss** | FN7_ab2_10_calm |
| farthest point, all | 225 m | 215 | -4.6 % **miss** | FN7_ab1_10_calm |
| stall margin in the turns, median, forward | 1.2 x stall at the flown bank | 1.21 | -1.2 % **miss** | T430h_gcr2_turn_a20 |
| stall margin in the turns, median, forward | 1.2 x stall at the flown bank | 1.21 | -0.9 % **miss** | FN7_RQ4s2 |
| motor >= 0.85, motors steer, forward | 0.5 s | 0.5 | 0.0 % thin | T430h_sn30_high_w |
| stall margin in the turns, lowest moment, forward | 1.13 x stall at the flown bank | 1.13 | 0.2 % thin | FN7_sd_mf_cg24.0_a340_s5 |
| airspeed, forward | 21.5 m/s | 21.6 | 0.5 % thin | T430v_sn30_low_w |
| stall margin in the turns, lowest moment, forward | 1.14 x stall at the flown bank | 1.13 | 0.9 % thin | FN7_roll100_high |
| stall margin in the turns, median, forward | 1.22 x stall at the flown bank | 1.21 | 0.9 % thin | T430v_snoff_low_w |
| stall margin in the turns, lowest moment, forward | 1.14 x stall at the flown bank | 1.13 | 1.2 % thin | FN7_snx_rtl_w |
| angle of attack in forward flight, forward | 12.1 deg | 12.3 | 1.3 % thin | FN7_RQ4s2 |
| pitch use, return | 0.573 of 15 deg | 0.6 | 4.4 % thin | T430h_b0_cg24.0_high_a350_s2 |
| farthest point, breach on purpose, all | 334 m | 350 | 4.6 % thin | FN7_snx_rtl |
| airspeed, forward | 20.6 m/s | 21.6 | 4.8 % thin | T430h_b3.8_cg24.0_low_a350_s4 |
| airspeed, forward | 20.4 m/s | 21.6 | 5.5 % | FN7_cg24.0_wind_hi |
| hover lean, hover | 37.8 deg | 40 | 5.5 % | FN7_way_L_a180_s3 |
| airspeed, return | 20.4 m/s | 21.6 | 5.6 % | T430h_b2.5_cg24.0_low_a350_s4 |
| hover lean, hover | 37.6 deg | 40 | 5.9 % | FN7_way_1_a180_s4 |
| stall margin in the turns, median, forward | 1.29 x stall at the flown bank | 1.21 | 6.5 % | FN7_li_lo_w |
| stall margin in the turns, lowest moment, forward | 1.21 x stall at the flown bank | 1.13 | 6.6 % | FN7_co_hi_p18_cg24_low_a340_s3 |
| pitch use, return | 0.558 of 15 deg | 0.6 | 7.0 % | FN7_sd_cg24.0_a20_s4 |
| airspeed, return | 20.1 m/s | 21.6 | 7.0 % | T430v_ab1_3_a340 |
| pitch use, return | 0.555 of 15 deg | 0.6 | 7.5 % | FN7_snx_20_high |
| airspeed, forward | 19.9 m/s | 21.6 | 8.0 % | FN7_li_hi_w |
| airspeed, return | 19.8 m/s | 21.6 | 8.3 % | FN7_snx_rtl |
| hover lean, hover | 36.6 deg | 40 | 8.4 % | FN7_way_2_a180_s4 |
| pitch use, return | 0.545 of 15 deg | 0.6 | 9.2 % | T430h_b1_cg24_li_a350_s2 |

Radius fence off on purpose (straight test legs), farthest point not judged: FN7_RQ4, FN7_RQ4_25, FN7_RQ4_25_cg24.0, FN7_RQ4_25_cg30.35, FN7_RQ4_30, FN7_RQ4_30_cg24.0, FN7_RQ4_30_cg30.35, FN7_RQ4s2, FN7_RQ4s2_30, FN7_RQ5, FN7_cg24.0_RQ4_NP47, FN7_roll100, FN7_roll100_high, FN7_roll125, T430v_RQ4s2_25.
Not judged: none. Planned and never flown: none.
