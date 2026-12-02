#!/bin/bash
# T-109 check 3: RQ4 gust case (x2), RQ5 repeat and Z5 repeat with the chosen set (RMAX_UP 26, TCONST 0.8, RLL 0.6, Q_TAILSIT_RAT_FW 10), CG 26.87, NP 47 EST.
# Hover cases are not re-run: RAT_FW acts only in the back-transition-free forward pitch-over, and hover results were identical across CG in run_final.sh.
cd /c/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/sitl
export SCR=C:/Users/dillo/tools/ardupilot-sitl A_MOTOR=x2216
PY=$SCR/venv/Scripts/python.exe
LOG=../mechanism/out/T109_data/sitl_fw2.log; : > $LOG
M=1.918; CG=26.87
A1="fw_hold=1.0 P:TECS_SPDWEIGHT=0.5 cg=$CG P:AIRSPEED_CRUISE=18 P:AIRSPEED_MAX=20 P:RLL2SRV_RMAX=45 P:RLL2SRV_TCONST=0.9 P:PTCH2SRV_RMAX_UP=26 P:PTCH2SRV_TCONST=0.8 P:PTCH2SRV_RLL=0.6"
G="c3g=1 gv_vert=1.62 gv_side=2.52 gv_dur=1.08"
f(){ tag=$1; inst=$2; np=$3; shift 3; ( s=$(date +%s); A_NP_X=$np $PY run_fwd.py $tag inst=$inst speedup=8 "$@" > runs/$tag.out 2>&1; echo "$tag NP $np exit $? wall $(( $(date +%s)-s )) s" >> $LOG ) & }
T="case=trans mass=$M wind=0 hold=25 cruise_s=8 r=1.33 $A1"
f T109W10_RQ4 0 0.0470 case=trans mass=$M wind=0 hold=25 r=1.33 $A1 cruise_s=16 $G c3g_pre=6 c3g_stick=0.667 P:Q_TAILSIT_RAT_FW=10
f T109W10_RQ4b 1 0.0470 case=trans mass=$M wind=0 hold=25 r=1.33 $A1 cruise_s=16 $G c3g_pre=6 c3g_stick=0.667 P:Q_TAILSIT_RAT_FW=10
f T109W10_RQ5b 2 0.0470 case=trans mass=$M wind=0 hold=25 r=1.33 $A1 cruise_s=8 $G c3g_stick=0.333 P:Q_TAILSIT_RAT_FW=10
f T109W10_Z5b 3 0.0470 case=trans mass=$M wind=0 from=0 chain=1 hold=30 cruise_s=15 P:THR_MAX=80 P:Q_WVANE_ENABLE=0 $A1 P:Q_TAILSIT_RAT_FW=10
wait
echo SITLDONE >> $LOG
