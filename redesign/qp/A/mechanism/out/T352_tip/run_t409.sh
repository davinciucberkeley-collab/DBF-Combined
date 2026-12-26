#!/bin/bash
# T-409 (review T-408, B2): the window of the entry thrust. At 1.22 x weight the wing is stalled (20 to 23 deg) for 1.2 to 1.6 s after the aircraft has passed its stall speed. usage: N=18 bash run_t409.sh [lo] [hi] [pre]
#   lo   lower edge: 1.25 to 1.28, two masses, still air and wind 340 / 0 / 20 deg; CG limits, high drag and side CG at 1.27 and 1.28
#   hi   upper edge: 1.40 to 1.44 with today's settings (T-366 failed at 1.40 with the settings of that time)
#   pre  QSTABILIZE held 1.5 s instead of 1.0 s before FBWA: more climb speed, so less angle of attack. 1.22, 1.24 and 1.37
H=$(cd "$(dirname "$0")" && pwd); cd "$H"; export HOV=3.0 BACK=50 HW=2.0 TB=0.52 LEG=75 BANK=25 LANE=74.8 LOG=$H/../T336_sims/sitl_T409.log PLAN=$H/../T353_table/planned_T409.txt; [ -n "$DRY" ] && unset PLAN || : > "$PLAN"; . "$H/env7.sh"; N=${N:-18}; n=0
q(){ t=T409_$1; shift; f $t $n "$@" landlua=landing_v8t; n=$(( (n+1) % N )); [ $n = 0 ] && wait; }; e(){ wait; n=0; }
T="case=trans hold=15 fw_hold=1.0 steer=1 cruise_s=2 laps=1 chain=1"; W="wind=4 turb=0.5"; P2="mass=2.02 P:Q_M_THST_HOVER=0.3512 vrest=15.45 vret=14.92"; LIM="cgy=-5.0 cgz=8.0"
four(){ q $1_calm $T "${@:2}"; for a in 340 0 20; do q $1_a$a $T "${@:2}" $W from=$a seed=1; done; }
lo(){ for r in 1.25 1.26 1.27 1.28; do four lo${r}_m1 r=$r; four lo${r}_m2 $P2 r=$r; done; for r in 1.27 1.28; do for c in 24.0 30.35; do q lo${r}_cg$c $T r=$r cg=$c $W from=0 seed=1; done; q lo${r}_high $T r=$r drag=high; q lo${r}_lim $T r=$r $LIM $W from=340 seed=1; done; }
hi(){ for r in 1.40 1.42 1.44; do four hi${r}_m1 r=$r; four hi${r}_m2 $P2 r=$r; done; for r in 1.40 1.42; do for c in 24.0 30.35; do q hi${r}_cg$c $T r=$r cg=$c $W from=0 seed=1; done; q hi${r}_low $T r=$r drag=low; q hi${r}_lim $T r=$r $LIM $W from=340 seed=1; done; }
pre(){ for r in 1.22 1.24 1.37; do four pre${r} r=$r preclimb=1.5; done; }
for k in ${@:-lo hi pre}; do $k; e; [ -n "$DRY" ] || echo "$k DONE" >> $LOG; done; [ -n "$DRY" ] || echo "t409 DONE" >> $LOG
