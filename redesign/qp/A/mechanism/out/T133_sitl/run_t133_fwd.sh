#!/bin/bash
# T-133 review fixes M4 (AM-113 / AM-114 analysis run): the 12 D-272 transition / gust / forward-CG runs and the D-255 A1 roll run, re-run with the
# D-274 A.param (INS_HNTC2 120 / 40 / 30, Q_A_RAT_RLL_FLTD 20). Arguments identical to D272_sims/run_d272.sh and T101_data/run_sitl_t101_tune.sh (T101TU09_T074).
cd /c/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/sitl
export SCR=C:/Users/dillo/tools/ardupilot-sitl A_MOTOR=x2216
PY=$SCR/venv/Scripts/python.exe
LOG=../mechanism/out/T133_sitl/sitl_t133_fwd.log; : > $LOG
M=1.934; CG=27.76; CGF=23.12
mk(){ echo "fw_hold=1.0 P:TECS_SPDWEIGHT=0.5 cg=$1 P:AIRSPEED_CRUISE=18 P:AIRSPEED_MAX=20 P:RLL2SRV_RMAX=45 P:RLL2SRV_TCONST=0.9 P:PTCH2SRV_RMAX_UP=26 P:PTCH2SRV_TCONST=0.8 P:PTCH2SRV_RLL=0.6 P:Q_TAILSIT_RAT_FW=10"; }
A1=$(mk $CG); AF=$(mk $CGF)
G="c3g=1 gv_vert=1.62 gv_side=2.52 gv_dur=1.08"
f(){ tag=$1; inst=$2; np=$3; shift 3; ( s=$(date +%s); A_NP_X=$np $PY run_fwd.py $tag inst=$inst speedup=8 "$@" > runs/$tag.out 2>&1; echo "$tag NP $np exit $? wall $(( $(date +%s)-s )) s" >> $LOG ) & }
Z="case=trans mass=$M wind=0 from=0 chain=1 hold=30 cruise_s=15 P:THR_MAX=80 P:Q_WVANE_ENABLE=0"
T="case=trans mass=$M wind=0 hold=25 cruise_s=8 r=1.33"
f T133_Z5 0 0.0470 $Z $A1
f T133_T074 1 0.0470 $T $A1
f T133_RQ4 2 0.0470 case=trans mass=$M wind=0 hold=25 r=1.33 $A1 cruise_s=16 $G c3g_pre=6 c3g_stick=0.667
f T133_RQ5 3 0.0470 case=trans mass=$M wind=0 hold=25 r=1.33 $A1 cruise_s=8 $G c3g_stick=0.333
wait
f T133_T074b 0 0.0470 $T $A1
f T133_T074c 1 0.0470 $T $A1
f T133_RQ4b 2 0.0470 case=trans mass=$M wind=0 hold=25 r=1.33 $A1 cruise_s=16 $G c3g_pre=6 c3g_stick=0.667
f T133_RQ5b 3 0.0470 case=trans mass=$M wind=0 hold=25 r=1.33 $A1 cruise_s=8 $G c3g_stick=0.333
wait
f T133_Z5b 0 0.0470 $Z $A1
f T133_NP44_T074 1 0.0440 $T $A1
f T133_FWDCG_T074 2 0.0470 $T $AF
f T133_FWDCG_RQ4 3 0.0470 case=trans mass=$M wind=0 hold=25 r=1.33 $AF cruise_s=16 $G c3g_pre=6 c3g_stick=0.667
wait
( s=$(date +%s); $PY run_fwd.py T133_TU09_T074 inst=0 speedup=8 case=trans mass=1.881 wind=0 hold=25 r=1.33 fw_hold=1.0 P:TECS_SPDWEIGHT=0.5 cg=23.49 P:AIRSPEED_CRUISE=18 P:RLL2SRV_RMAX=45 cruise_s=18 c3g=1 gv_vert=1.62 gv_side=2.52 gv_dur=1.08 c3g_pre=6 c3g_stick=0.667 c3g_leg=2.0 P:RLL2SRV_TCONST=0.9 > runs/T133_TU09_T074.out 2>&1; echo "T133_TU09_T074 exit $? wall $(( $(date +%s)-s )) s" >> $LOG )
echo SITLDONE >> $LOG
