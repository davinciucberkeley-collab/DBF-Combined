#!/bin/bash
# T-109 check 2: pitch-over rate Q_TAILSIT_RAT_FW 10 / 9 (was 12) with PTCH2SRV_RMAX_UP 26 (covers a 45 deg level turn at AIRSPEED_MIN 17 m/s: g tan45 sin45 / 17 = 23.4 deg/s) instead of 20; pack aft travel 29 mm (flying CG 26.87 mm = 22.73 + 29 x 0.1426, 1.918 kg basis), NP 47 mm EST,
# controls K = PTCH2SRV_RMAX_UP 20 + PTCH2SRV_TCONST 0.8, turn compensation PTCH2SRV_RLL 0.6; cases as AM-077 (run_am077.sh), plus repeats and NP 51.1.
cd /c/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/sitl
export SCR=C:/Users/dillo/tools/ardupilot-sitl A_MOTOR=x2216
PY=$SCR/venv/Scripts/python.exe
LOG=../mechanism/out/T109_data/sitl_fw.log; : > $LOG
M=1.918; CG=26.87
A1="fw_hold=1.0 P:TECS_SPDWEIGHT=0.5 cg=$CG P:AIRSPEED_CRUISE=18 P:AIRSPEED_MAX=20 P:RLL2SRV_RMAX=45 P:RLL2SRV_TCONST=0.9 P:PTCH2SRV_RMAX_UP=26 P:PTCH2SRV_TCONST=0.8 P:PTCH2SRV_RLL=0.6"
G="c3g=1 gv_vert=1.62 gv_side=2.52 gv_dur=1.08"
f(){ tag=$1; inst=$2; np=$3; shift 3; ( s=$(date +%s); A_NP_X=$np $PY run_fwd.py $tag inst=$inst speedup=8 "$@" > runs/$tag.out 2>&1; echo "$tag NP $np exit $? wall $(( $(date +%s)-s )) s" >> $LOG ) & }
T="case=trans mass=$M wind=0 hold=25 cruise_s=8 r=1.33 $A1"
f T109W10_T074 0 0.0470 $T P:Q_TAILSIT_RAT_FW=10
f T109W10_T074b 1 0.0470 $T P:Q_TAILSIT_RAT_FW=10
f T109W9_T074 2 0.0470 $T P:Q_TAILSIT_RAT_FW=9
f T109W9_T074b 3 0.0470 $T P:Q_TAILSIT_RAT_FW=9
wait
f T109W10_Z5 0 0.0470 case=trans mass=$M wind=0 from=0 chain=1 hold=30 cruise_s=15 P:THR_MAX=80 P:Q_WVANE_ENABLE=0 $A1 P:Q_TAILSIT_RAT_FW=10
f T109W10_T074c 1 0.0470 $T P:Q_TAILSIT_RAT_FW=10
f T109W10_RQ5 2 0.0470 case=trans mass=$M wind=0 hold=25 r=1.33 $A1 cruise_s=8 $G c3g_stick=0.333 P:Q_TAILSIT_RAT_FW=10
f T109W10_NP51_T074 3 0.0511 $T P:Q_TAILSIT_RAT_FW=10
wait
echo SITLDONE >> $LOG
