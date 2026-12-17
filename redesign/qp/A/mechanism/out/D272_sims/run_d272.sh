#!/bin/bash
# D272-SITL: D-272 final geometry. M=1.934 kg (CL-A-MASS-PRED), flying CG 27.76 mm (pack at 29 mm aft stop), forward CG 23.12 mm, NP 47 mm EST.
# Control set as T-109/T-115: PTCH2SRV_RMAX_UP 26, TCONST 0.8, RLL 0.6, RLL2SRV_TCONST 0.9, RMAX 45, Q_TAILSIT_RAT_FW 10, AIRSPEED_CRUISE 18.
cd /c/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/sitl
export SCR=C:/Users/dillo/tools/ardupilot-sitl A_MOTOR=x2216
PY=$SCR/venv/Scripts/python.exe
LOG=../mechanism/out/D272_sims/sitl_d272.log; : > $LOG
M=1.934; CG=27.76; CGF=23.12
mk(){ echo "fw_hold=1.0 P:TECS_SPDWEIGHT=0.5 cg=$1 P:AIRSPEED_CRUISE=18 P:AIRSPEED_MAX=20 P:RLL2SRV_RMAX=45 P:RLL2SRV_TCONST=0.9 P:PTCH2SRV_RMAX_UP=26 P:PTCH2SRV_TCONST=0.8 P:PTCH2SRV_RLL=0.6 P:Q_TAILSIT_RAT_FW=10"; }
A1=$(mk $CG); AF=$(mk $CGF)
G="c3g=1 gv_vert=1.62 gv_side=2.52 gv_dur=1.08"
f(){ tag=$1; inst=$2; np=$3; shift 3; ( s=$(date +%s); A_NP_X=$np $PY run_fwd.py $tag inst=$inst speedup=8 "$@" > runs/$tag.out 2>&1; echo "$tag NP $np exit $? wall $(( $(date +%s)-s )) s" >> $LOG ) & }
Z="case=trans mass=$M wind=0 from=0 chain=1 hold=30 cruise_s=15 P:THR_MAX=80 P:Q_WVANE_ENABLE=0"
T="case=trans mass=$M wind=0 hold=25 cruise_s=8 r=1.33"
f D272_Z5 0 0.0470 $Z $A1
f D272_T074 1 0.0470 $T $A1
f D272_RQ4 2 0.0470 case=trans mass=$M wind=0 hold=25 r=1.33 $A1 cruise_s=16 $G c3g_pre=6 c3g_stick=0.667
f D272_RQ5 3 0.0470 case=trans mass=$M wind=0 hold=25 r=1.33 $A1 cruise_s=8 $G c3g_stick=0.333
wait
f D272_T074b 0 0.0470 $T $A1
f D272_T074c 1 0.0470 $T $A1
f D272_RQ4b 2 0.0470 case=trans mass=$M wind=0 hold=25 r=1.33 $A1 cruise_s=16 $G c3g_pre=6 c3g_stick=0.667
f D272_RQ5b 3 0.0470 case=trans mass=$M wind=0 hold=25 r=1.33 $A1 cruise_s=8 $G c3g_stick=0.333
wait
f D272_Z5b 0 0.0470 $Z $A1
f D272_NP44_T074 1 0.0440 $T $A1
f D272_FWDCG_T074 2 0.0470 $T $AF
f D272_FWDCG_RQ4 3 0.0470 case=trans mass=$M wind=0 hold=25 r=1.33 $AF cruise_s=16 $G c3g_pre=6 c3g_stick=0.667
wait
h(){ i=$1; tag=$2; shift 2; ( s=$(date +%s); timeout 900 $PY run_case.py $tag inst=$i hold=45 arm=1.2 cant=17 mass=$M cg=$CG x2216_hover=1 vrest=14.92 "$@" > runs/$tag.out 2>&1; echo "$tag exit $? wall $(( $(date +%s)-s )) s" >> $LOG ) & }
h 0 D272_h60 turb=1.0 wind=4 from=60; h 1 D272_h60s2 turb=1.0 wind=4 from=60 seed=2; h 2 D272_h60s3 turb=1.0 wind=4 from=60 seed=3; h 3 D272_h70 turb=1.0 wind=4 from=70
wait
h 0 D272_h90 turb=1.0 wind=4 from=90; h 1 D272_h70s2 turb=1.0 wind=4 from=70 seed=2; h 2 D272_h80 turb=1.0 wind=4 from=80; h 3 D272_belly5 turb=1.0 wind=5 from=0
wait
echo SITLDONE >> $LOG
cd ..
s=$(date +%s); $PY -I sitl/latdir_a.py 18 $CG 0.3 $M > mechanism/out/D272_sims/latdir_d272.txt 2>&1; echo "latdir exit $? wall $(( $(date +%s)-s )) s" >> $LOG
echo ALLDONE >> $LOG
