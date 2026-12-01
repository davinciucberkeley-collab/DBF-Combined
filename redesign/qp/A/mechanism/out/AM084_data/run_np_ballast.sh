#!/bin/bash
# AM-084 NP bracket (D-265 input): forward-flight cases at the cited Ribner NP range (46.2 / 51.1 mm, SCOUT-PROP-NORMAL-FORCE.md) and the
# old uncited rule's worst case (33.7 mm, props at -121 mm); 1.918 kg, flying CG 24.16 mm (D-255), otherwise as AM-077 (run_am077.sh).
cd /c/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/sitl
export SCR=C:/Users/dillo/tools/ardupilot-sitl A_MOTOR=x2216
PY=$SCR/venv/Scripts/python.exe
LOG=../mechanism/out/AM084_data/sitl_np_ballast.log; : > $LOG
M=1.926; CG=28.1
G="c3g=1 gv_vert=1.62 gv_side=2.52 gv_dur=1.08"
A1="fw_hold=1.0 P:TECS_SPDWEIGHT=0.5 cg=$CG P:AIRSPEED_CRUISE=18 P:AIRSPEED_MAX=20 P:RLL2SRV_RMAX=45 P:RLL2SRV_TCONST=0.9"
f(){ tag=$1; inst=$2; np=$3; shift 3; ( s=$(date +%s); A_NP_X=$np $PY run_fwd.py $tag inst=$inst speedup=8 "$@" > runs/$tag.out 2>&1; echo "$tag NP $np exit $? wall $(( $(date +%s)-s )) s" >> $LOG; $PY fwd_sum.py $tag >> $LOG 2>&1 ) & }
f AM084B_NP47_T074 0 0.0470 case=trans mass=$M wind=0 hold=25 cruise_s=8 r=1.33 $A1
f AM084B_NP51_T074 1 0.0511 case=trans mass=1.949 wind=0 hold=25 cruise_s=8 r=1.33 $A1 cg=32.1
f AM084B_NP47_Z5 2 0.0470 case=trans mass=$M wind=0 from=0 chain=1 hold=30 cruise_s=15 P:THR_MAX=80 P:Q_WVANE_ENABLE=0 $A1
f AM084B_NP47_RQ4 3 0.0470 case=trans mass=$M wind=0 hold=25 r=1.33 $A1 cruise_s=16 $G c3g_pre=6 c3g_stick=0.667
wait
echo SITLDONE >> $LOG
