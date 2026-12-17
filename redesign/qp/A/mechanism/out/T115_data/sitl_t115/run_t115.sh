#!/bin/bash
# T-115 / D-272: T-109 transition + cruise-gust set (run_fw.sh / run_fw2.sh params) re-run with the D-272 mass and the pack at its aft stop.
# mass 1.935 kg = CL-A-MASS-PRED (CAD basic 1.689 kg + growth); CG 28.15 mm = CL-A-CG-TRIM-AFT (cad_mass cg_x 23.51 + pack shift at the 29 mm aft stop); SITL gets it via cg=<mm> (re-references the aero arms).
cd /c/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/sitl
export SCR=C:/Users/dillo/tools/ardupilot-sitl A_MOTOR=x2216
PY=$SCR/venv/Scripts/python.exe
LOG=../mechanism/out/T115_data/sitl_t115/sitl_t115.log; : > $LOG
M=1.935; CG=28.15
A1="fw_hold=1.0 P:TECS_SPDWEIGHT=0.5 cg=$CG P:AIRSPEED_CRUISE=18 P:AIRSPEED_MAX=20 P:RLL2SRV_RMAX=45 P:RLL2SRV_TCONST=0.9 P:PTCH2SRV_RMAX_UP=26 P:PTCH2SRV_TCONST=0.8 P:PTCH2SRV_RLL=0.6 P:Q_TAILSIT_RAT_FW=10"
G="c3g=1 gv_vert=1.62 gv_side=2.52 gv_dur=1.08"
f(){ tag=$1; inst=$2; shift 2; ( s=$(date +%s); A_NP_X=0.0470 $PY run_fwd.py $tag inst=$inst speedup=8 "$@" > runs/$tag.out 2>&1; echo "$tag exit $? wall $(( $(date +%s)-s )) s" >> $LOG ) & }
T="case=trans mass=$M wind=0 hold=25 cruise_s=8 r=1.33 $A1"
f t115_T074 0 $T
f t115_T074b 1 $T
f t115_T074c 2 $T
f t115_RQ5 3 case=trans mass=$M wind=0 hold=25 r=1.33 $A1 cruise_s=8 $G c3g_stick=0.333
wait
f t115_Z5 0 case=trans mass=$M wind=0 from=0 chain=1 hold=30 cruise_s=15 P:THR_MAX=80 P:Q_WVANE_ENABLE=0 $A1
f t115_Z5b 1 case=trans mass=$M wind=0 from=0 chain=1 hold=30 cruise_s=15 P:THR_MAX=80 P:Q_WVANE_ENABLE=0 $A1
f t115_RQ4 2 case=trans mass=$M wind=0 hold=25 r=1.33 $A1 cruise_s=16 $G c3g_pre=6 c3g_stick=0.667
f t115_RQ4b 3 case=trans mass=$M wind=0 hold=25 r=1.33 $A1 cruise_s=16 $G c3g_pre=6 c3g_stick=0.667
wait
echo SITLDONE >> $LOG
