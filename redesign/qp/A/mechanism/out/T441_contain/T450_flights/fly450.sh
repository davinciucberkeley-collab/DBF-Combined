#!/bin/bash
# T-450 / AM-471: two flights, nothing else. The arguments are those of T-444 and T-446 (lap flight FN7_hi_a340_s1, loss at course 126 deg in the first turn) with the third trial script, 2.0 and 1.0 m/s of wind at the hand (gusts 0.26 of it, as in the round), a radio contact of 0.7 s 22 s after the script acts, and the memory report of the scripts switched on. usage: bash fly450.sh
H=$(cd "$(dirname "$0")" && pwd); export LOG="$H/sitl_T450.log"; . "$H/../../T336_sims/env.sh"
C="speedup=8 mass=1.9810 cg=27.06 prof=1 aim=60 leg=75 bank=25 lane=74.8 P:SIM_ARSPD_RATIO=1.896 P:THR_MAX=71 P:TRIM_THROTTLE=67 desc=45 back=50 vrest=15.65 vret=14.92 entry=script hot=0.97 case=trans hold=15 fw_hold=1.0 steer=1 cruise_s=2 laps=1 chain=1 r=1.44 landlua=landing_t450 bothlost=126 contact=22:0.7 P:SCR_DEBUG_OPTS=8 P:LOG_DISARMED=1"
for t in T450_both_w2 T450_both_w1; do [ -e runs/$t/result.json ] && { echo "$t is flown; a repeat needs a new go, a new name and a new folder"; exit 1; }; done
one(){ t=$1; shift; s=$(date +%s); timeout 1500 $PY run_fwd_t444.py $t $C "$@" > runs/$t.out 2>&1; echo "$t exit $? wall $(( $(date +%s)-s )) s" >> "$LOG"; }
one T450_both_w2 inst=11 wind=2.0 turb=0.52 from=340 seed=1 & one T450_both_w1 inst=12 wind=1.0 turb=0.26 from=340 seed=1 & wait; cat "$LOG"
