#!/bin/bash
# T-386: the flights the fresh review T-385 missed (B1, B2, B3), on the settled files, part of round FN5. usage: PLAN=<file> N=<flights at once> bash run_t386.sh   RESUME=1 skips finished ones
#   low35  low battery at 35 m on the last lap: under Q_RTL_ALT 50 the autopilot goes to QLAND at once, wherever the aircraft is. In the middle of the leg flown with the wind behind (d) and in a banked turn (t).
#          Every earlier low-battery flight was at about 70 m, where the aircraft first circles down to 50 m for about 20 s
#   low70  the same warning at 70 m on the downwind leg (c). desc=0: without it env7.sh flies the laps at 45 m and the 12 flights were copies of low35 (review T-408 M3)
#   abort  the pilot breaks the transition off: 2 s after the FBWA command (before the hand-over), 1, 3 and 10 s after the hand-over, in the first turn and on the downwind leg, then QLOITER and QLAND
#   qhov   the return in QHOVER with centred sticks for 15 s (what the card asks after a GPS loss)
H=$(cd "$(dirname "$0")" && pwd); R=$H/../T336_sims; RUN=${RUN:-FN5}; export LOG=$R/sitl_$RUN.log; . "${ENVSH:-$R/env.sh}"; N=${N:-18}; n=0
q(){ t=${RUN}_$1; shift; f $t $n "$@"; n=$(( (n+1) % N )); [ $n = 0 ] && wait; }; e(){ wait; n=0; }; side(){ [ "$1" -gt 180 ] && echo "side=left"; }
W="wind=4 turb=0.5"; P1=""; P2="mass=2.02 P:Q_M_THST_HOVER=$(awk 'BEGIN{printf "%.4f", 0.3425+0.2225*(2.02-1.981)}') vrest=15.45 vret=14.92"; B="hold=15 fw_hold=1.0 steer=1 r=${RM:-1.30} cruise_s=2"
low35(){ for p in 1 2; do [ $p = 1 ] && Y=$P1 || Y=$P2; for d in mid high; do L="case=battL $B laps=1 desc=35 drag=$d $Y"; q lb${p}_${d}_d_calm $L trig=down; q lb${p}_${d}_t_calm $L trig=turn
    for a in 340 0 20; do for s in 1 2 3; do q lb${p}_${d}_d_a${a}_s$s $L trig=down $W from=$a seed=$s $(side $a); done; done; for a in 340 20; do for s in 1 2; do q lb${p}_${d}_t_a${a}_s$s $L trig=turn $W from=$a seed=$s $(side $a); done; done; done; done; }
low70(){ for p in 1 2; do [ $p = 1 ] && Y=$P1 || Y=$P2; for d in low mid high; do for a in 340 0 20; do q lb${p}_${d}_c_a$a case=battL $B laps=1 desc=0 drag=$d $Y trig=down $W from=$a seed=1 $(side $a); done; done; done; }
abort(){ for p in 1 2; do [ $p = 1 ] && Y=$P1 || Y=$P2; for b in -2 1 3 10 turn down; do q ab${p}_${b}_calm case=trans $B chain=1 abort=$b $Y; for a in 340 20; do q ab${p}_${b}_a$a case=trans $B chain=1 abort=$b $Y $W from=$a seed=1 $(side $a); done; done; done; for b in 3 down; do q ab1_${b}_high case=trans $B chain=1 abort=$b drag=high $W from=0 seed=2; done; }
qhov(){ for p in 1 2; do [ $p = 1 ] && Y=$P1 || Y=$P2; for d in mid high; do q qh${p}_${d}_calm case=trans $B laps=1 chain=1 backmode=qhov drag=$d $Y; for a in 340 20; do q qh${p}_${d}_a$a case=trans $B laps=1 chain=1 backmode=qhov drag=$d $Y $W from=$a seed=1 $(side $a); done; done; done; }
for g in ${GROUPS_:-low35 low70 abort qhov}; do $g; e; echo "$g DONE" >> $LOG; done; echo "t386 DONE" >> $LOG
