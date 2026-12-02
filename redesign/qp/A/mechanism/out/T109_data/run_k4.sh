#!/bin/bash
# T-109 round K4: aft pack travel 28-30 mm (CG 26.72 / 27.0) with the K1 best controls (UP20 + TCONST 0.8) on T074 (NP 47, CG 24.16, 1.918 kg; basis = run_np_basis.sh A1 set)
cd /c/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/sitl
export SCR=C:/Users/dillo/tools/ardupilot-sitl A_MOTOR=x2216
PY=$SCR/venv/Scripts/python.exe
LOG=../mechanism/out/T109_data/sitl_k4.log; : > $LOG
M=1.918; CG=24.16
A1="fw_hold=1.0 P:TECS_SPDWEIGHT=0.5 cg=$CG P:AIRSPEED_CRUISE=18 P:AIRSPEED_MAX=20 P:RLL2SRV_RMAX=45 P:RLL2SRV_TCONST=0.9"
f(){ tag=$1; inst=$2; np=$3; shift 3; ( s=$(date +%s); A_NP_X=$np $PY run_fwd.py $tag inst=$inst speedup=8 "$@" > runs/$tag.out 2>&1; echo "$tag NP $np exit $? wall $(( $(date +%s)-s )) s" >> $LOG; $PY fwd_sum.py $tag >> $LOG 2>&1 ) & }
T="case=trans mass=$M wind=0 hold=25 cruise_s=8 r=1.33 $A1"
K="P:PTCH2SRV_RMAX_UP=20 P:PTCH2SRV_TCONST=0.8"
G="c3g=1 gv_vert=1.62 gv_side=2.52 gv_dur=1.08"
f T109K4_RQ4_267 0 0.0470 case=trans mass=$M wind=0 hold=25 r=1.33 $A1 $K cg=26.72 cruise_s=16 $G c3g_pre=6 c3g_stick=0.667
f T109K4_RQ4_270 1 0.0470 case=trans mass=$M wind=0 hold=25 r=1.33 $A1 $K cg=27.0 cruise_s=16 $G c3g_pre=6 c3g_stick=0.667
f T109K4_Z5_270 2 0.0470 case=trans mass=$M wind=0 from=0 chain=1 hold=30 cruise_s=15 P:THR_MAX=80 P:Q_WVANE_ENABLE=0 $A1 $K cg=27.0
f T109K4_T074_270 3 0.0470 $T $K cg=27.0
wait
echo SITLDONE >> $LOG
