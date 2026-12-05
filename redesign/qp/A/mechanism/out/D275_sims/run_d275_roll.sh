#!/bin/bash
# D275 roll runs (D-255 A1 run T101TU09_T074 / T133_TU09_T074 arguments). D275_TU09_T074: current design (1.949 kg, CG 26.87 mm). D275_TU09_T074rec: arguments identical to T133_TU09_T074 (1.881 kg, CG 23.49) as control. Both with the current A.param.
cd /c/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/sitl
export SCR=C:/Users/dillo/tools/ardupilot-sitl A_MOTOR=x2216
PY=$SCR/venv/Scripts/python.exe
LOG=../mechanism/out/D275_sims/sitl_d275_roll.log; : > $LOG
r(){ tag=$1; inst=$2; m=$3; cg=$4; ( s=$(date +%s); $PY run_fwd.py $tag inst=$inst speedup=8 case=trans mass=$m wind=0 hold=25 r=1.33 fw_hold=1.0 P:TECS_SPDWEIGHT=0.5 cg=$cg P:AIRSPEED_CRUISE=18 P:RLL2SRV_RMAX=45 cruise_s=18 c3g=1 gv_vert=1.62 gv_side=2.52 gv_dur=1.08 c3g_pre=6 c3g_stick=0.667 c3g_leg=2.0 P:RLL2SRV_TCONST=0.9 > runs/$tag.out 2>&1; echo "$tag exit $? wall $(( $(date +%s)-s )) s" >> $LOG ) & }
r D275_TU09_T074 0 1.949 26.87
r D275_TU09_T074rec 1 1.881 23.49
wait
echo ALLDONE >> $LOG
