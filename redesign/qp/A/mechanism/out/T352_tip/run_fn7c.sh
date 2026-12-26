#!/bin/bash
# T-407: the flights of the supplement T-405 and of the review T-408, in the last full round. env7.sh sets the wind (HW with a transition, HOV in the hover), the lap and the throttle. usage: as run_fn6x.sh
#   way     home as a hover from 45 m at the hover wind limit: 1.85, 1.981 and 2.02 kg, wind from 0 / 90 / 180 deg, gust patterns 1 to 4 (T-404 M2, M3); 2.02 kg with patterns 1 and 2 is in run_fn6x.sh (hd45_*)
#   corner  low battery and GPS loss on the way home; GPS loss in cruise; landing at the CG limits; aft CG with low drag; 1.981 kg with low drag in wind; more take-offs in wind; low battery above 50 m with more gust patterns
#   edge    T-408: lower and upper edge of the entry thrust with the CG limits, the drag limits, both masses and more gust patterns (B2)
#   thin    T-416: lower edge with high drag, gust patterns 4 to 9 (two of these missed at 10 deg/s), the stall cases at the forward CG, and the three nearest to a line at the upper edge
#   comb    T-420 V5: the heaviest and the lightest aircraft together with a CG limit at both edges of the entry thrust, and one landing
#   light   T-408 m4: 1.85 kg with a transition: middle, upper edge in wind, high drag
#   turn25  T-408 B1, T-410 S4: the gust of the elevon test in a turn at the 25 deg of the card and at 30 deg. Bank asked for = c3g_stick x 500 us / 400 us x 45 deg. The old tests (RQ4, RQ4s2, cg24.0_RQ4_NP47, stick 0.667) were meant for 30 deg and ask for 37.5; they stay in the round and count
H=$(cd "$(dirname "$0")" && pwd); R=$H/../T336_sims; RUN=${RUN:-FN7}; export LOG=$R/sitl_$RUN.log; . "${ENVSH:-$H/env7.sh}"; N=${N:-18}; n=0
q(){ t=${RUN}_$1; shift; f $t $n "$@"; n=$(( (n+1) % N )); [ $n = 0 ] && wait; }; e(){ wait; n=0; }
P2="mass=2.02 P:Q_M_THST_HOVER=0.3512 vrest=15.45 vret=14.92"; PL="mass=1.85 P:Q_M_THST_HOVER=0.316"      # 0.316: EST, the trend of the three heavier masses
B="hold=15 fw_hold=1.0 steer=1 r=${RM:-1.30} cruise_s=2"; T="case=trans $B laps=1 chain=1"; W="wind=4 turb=0.5"; D="case=hdrift alt0=45 hold=10 $W"
way(){ for s in 1 2 3 4; do for a in 0 90 180; do q way_L_a${a}_s$s $D $PL from=$a seed=$s; q way_1_a${a}_s$s $D from=$a seed=$s; [ $s -gt 2 ] && q way_2_a${a}_s$s $D $P2 from=$a seed=$s; done; done; }
corner(){ for a in 0 90 180; do q c_lb_a$a $D $P2 lowbat=15 from=$a seed=1; q c_gps_a$a $D $P2 gpsloss=15 from=$a seed=1; done
  for k in down turn; do for a in 340 20; do q c_gpsc_${k}_a$a $T $P2 abort=$k gpscut=3 $W from=$a seed=1; done; done; q c_gpsc_calm $T $P2 abort=down gpscut=3
  for c in 24.0 30.35; do for a in 0 90 180; do q c_ld${c}_a$a case=land hold=15 $W cg=$c from=$a seed=1; done; done
  for a in 340 0 20; do q c_aft_low_a$a $T cg=30.35 drag=low $W from=$a seed=1; for s in 1 2; do q c_m1_low_a${a}_s$s $T drag=low $W from=$a seed=$s; done; done
  for a in 0 90 180; do for s in 2 3; do q c_to1_a${a}_s$s case=takeoff $W from=$a seed=$s; q c_to2_a${a}_s$s case=takeoff $P2 $W from=$a seed=$s; done; done
  for s in 3 4; do for a in 340 0 20; do q c_leg_a${a}_s$s case=battL hold=15 fw_hold=1.0 r=${RM:-1.30} cruise_s=0 laps=0 $P2 $W from=$a seed=$s; done; done; }
edge(){ for x in ${RL:?lower edge} ${RH:?upper edge}; do for c in 24.0 30.35; do q ed${x}_cg${c}_high $T r=$x cg=$c drag=high; q ed${x}_cg${c}_low_w $T r=$x cg=$c drag=low $W from=20 seed=2; done
  for s in 2 3; do for a in 340 0 20; do q ed${x}_mf_a${a}_s$s $T $P2 r=$x $W from=$a seed=$s; done; done; for a in 340 20; do q ed${x}_a${a}_s3 $T r=$x drag=high $W from=$a seed=3; done; done; }
thin(){ for s in 4 5 6 7 8 9; do q th_cg30_high_a0_s$s $T r=$RL cg=30.35 drag=high $W from=0 seed=$s; q th_high_a340_s$s $T r=$RL drag=high $W from=340 seed=$s; done      # T-416: the corner that missed at 10 deg/s (seeds 4 to 6), and three patterns nobody has flown
  for a in 0 20; do for s in 2 6; do q th_cg24_a${a}_s$s $T r=$RL cg=24.0 $W from=$a seed=$s; done; done; q th_hi_cg24_a340_s3 $T r=$RH cg=24.0 $W from=340 seed=3; q th_hi_cg24_a0_s6 $T r=$RH cg=24.0 $W from=0 seed=6; q th_hi_m2_a340_s1 $T $P2 r=$RH $W from=340 seed=1; }      # the last one is the same flight as mf_r${RH}_a340 of run_fin5.sh, on purpose: equal flights spread, and this corner is the nearest to the motor line (T-419)
comb(){ q co_lo_m2_cg30_high_a0_s6 $T $P2 r=$RL cg=30.35 drag=high $W from=0 seed=6; q co_lo_m2_cg24_a0_s2 $T $P2 r=$RL cg=24.0 $W from=0 seed=2; q co_lo_p18_cg30_high_a0_s6 $T $PL r=$RL cg=30.35 drag=high $W from=0 seed=6; q co_lo_m1_cg24_high_a340_s6 $T r=$RL cg=24.0 drag=high $W from=340 seed=6
  q co_hi_m2_cg24_a340_s1 $T $P2 r=$RH cg=24.0 $W from=340 seed=1; q co_hi_m1_cg30_high_a340_s3 $T r=$RH cg=30.35 drag=high $W from=340 seed=3; q co_hi_p18_cg24_low_a340_s3 $T $PL r=$RH cg=24.0 drag=low $W from=340 seed=3; q co_land_m2_cg30_a90_s1 case=land hold=15 $P2 $W cg=30.35 from=90 seed=1; }
light(){ q li_mid $T $PL; q li_hi_w $T $PL r=${RH:?} $W from=20 seed=1; q li_lo_w $T $PL r=${RL:?} $W from=340 seed=1; q li_high $T $PL drag=high $W from=0 seed=2; }
turn25(){ G="case=trans hold=15 fw_hold=1.0 r=${RM:-1.30} c3g=1 gv_vert=1.62 gv_side=2.52 gv_dur=1.08 P:FENCE_TYPE=1 cruise_s=16 c3g_pre=6"; for p in 25:0.444 30:0.533; do b=${p%:*}; g="$G c3g_stick=${p#*:}"; q RQ4_$b $g c3g_leg=2.0; q RQ4s2_$b $g elv_scale=1.25; for c in 24.0 30.35; do q RQ4_${b}_cg$c $g c3g_leg=2.0 cg=$c; done; done; }
for k in ${GROUPS_:-way corner edge thin comb light turn25}; do $k; e; echo "$k DONE" >> $LOG; done; echo "fn7c DONE" >> $LOG
