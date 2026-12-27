#!/bin/bash
# T-446 / AM-470: the two flights of T-444 once more with the second trial script, nothing else. The arguments are those of FN7_hi_a340_s1 (the lap flight with the farthest calculated place, 317 m), with the trial script and the loss at course 126 deg in the first turn, where that calculation has it. The second flight is the same without wind. usage: bash fly446.sh
H=$(cd "$(dirname "$0")" && pwd); export LOG="$H/sitl_T446.log"; . "$H/../../T336_sims/env.sh"
C="speedup=8 mass=1.9810 cg=27.06 prof=1 aim=60 leg=75 bank=25 lane=74.8 P:SIM_ARSPD_RATIO=1.896 P:THR_MAX=71 P:TRIM_THROTTLE=67 desc=45 back=50 vrest=15.65 vret=14.92 entry=script hot=0.97 case=trans hold=15 fw_hold=1.0 steer=1 cruise_s=2 laps=1 chain=1 r=1.44 landlua=landing_t446 bothlost=126"
[ -e runs/T446_both_a340 ] && { echo "flown on 2026-12-26 without its script; a repeat needs a new go, new names and a new folder (review T-447, F2)"; exit 1; }
one(){ t=$1; shift; s=$(date +%s); timeout 1500 $PY run_fwd_t444.py $t $C "$@" > runs/$t.out 2>&1; echo "$t exit $? wall $(( $(date +%s)-s )) s" >> "$LOG"; }
one T446_both_a340 inst=11 wind=2.0 turb=0.52 from=340 seed=1 & one T446_both_calm inst=12 from=340 seed=1 & wait; cat "$LOG"
