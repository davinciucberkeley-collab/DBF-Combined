#!/bin/bash
# T-387: three more groups for the final round (review T-385 M2, B1 and B3). usage: RUN=FN6 PLAN=<file> N=18 bash run_t387.sh
#   tp11   the flight before the stall test: cruise 18.5 m/s, 3 m/s of wind at most (TEST-PLAN-O4B TP-11), at the predicted and at the heaviest mass, middle and high drag
#   gps    GPS lost 3 or 12 s after an automatic landing starts; the pilot takes over in QHOVER 3 s later and lands by hand (EST pilot model, run_fwd.py pilot_lands)
#   grip   the landings with the most side drift so far, on ground with friction 0.9 (asphalt) instead of the simulator's 0.6
H=$(cd "$(dirname "$0")" && pwd); R=$H/../T336_sims; RUN=${RUN:-FN6}; export LOG=$R/sitl_$RUN.log; . "${ENVSH:-$R/env.sh}"; N=${N:-18}; n=0
q(){ t=${RUN}_$1; shift; f $t $n "$@"; n=$(( (n+1) % N )); [ $n = 0 ] && wait; }; e(){ wait; n=0; }; side(){ [ "$1" -gt 180 ] && echo "side=left"; }
P2="mass=2.02 P:Q_M_THST_HOVER=$(awk 'BEGIN{printf "%.4f", 0.3425+0.2225*(2.02-1.981)}')"; L="case=land hold=15 wind=4 turb=1.0"; CALM="case=land hold=15 wind=1 turb=1.0"
tp11(){ for p in 1 2; do [ $p = 1 ] && Y= || Y=$P2; for d in mid high; do T="case=trans hold=15 fw_hold=1.0 steer=1 r=${RM:-1.30} cruise_s=2 laps=1 chain=1 desc=0 vrest=15.45 vret=14.92 P:AIRSPEED_CRUISE=18.5 drag=$d $Y"; q tp${p}_${d}_calm $T; for a in 340 20; do q tp${p}_${d}_a$a $T wind=3 turb=0.5 from=$a seed=1 $(side $a); done; done; done; }
gps(){ for g in 3 12; do for a in 0 90 180 270; do for s in 1 2; do q gps${g}_a${a}_s$s $L from=$a seed=$s gpsoff=$g takeover=3; done; done; done; }
grip(){ q grip_calm_s2 $CALM seed=2 mu=0.9; for a in 90 225 270; do for s in 1 2; do q grip_${a}_s$s $L from=$a seed=$s mu=0.9; done; done; for a in 90 270; do q grip_mf_${a}_s2 $L $P2 from=$a seed=2 mu=0.9; done; }
for g in ${GROUPS_:-tp11 gps grip}; do $g; e; echo "$g DONE" >> $LOG; done; echo "t387 DONE" >> $LOG
