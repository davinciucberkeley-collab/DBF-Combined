#!/bin/bash
# T-109 adoption set: pack aft travel 29 mm (flying CG 26.87 mm = 22.73 + 29 x 0.1426, 1.918 kg basis), NP 47 mm EST,
# controls K = PTCH2SRV_RMAX_UP 20 + PTCH2SRV_TCONST 0.8, turn compensation PTCH2SRV_RLL 0.6; cases as AM-077 (run_am077.sh), plus repeats and NP 51.1.
cd /c/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/sitl
export SCR=C:/Users/dillo/tools/ardupilot-sitl A_MOTOR=x2216
PY=$SCR/venv/Scripts/python.exe
LOG=../mechanism/out/T109_data/sitl_final.log; : > $LOG
M=1.918; CG=26.87
A1="fw_hold=1.0 P:TECS_SPDWEIGHT=0.5 cg=$CG P:AIRSPEED_CRUISE=18 P:AIRSPEED_MAX=20 P:RLL2SRV_RMAX=45 P:RLL2SRV_TCONST=0.9 P:PTCH2SRV_RMAX_UP=20 P:PTCH2SRV_TCONST=0.8 P:PTCH2SRV_RLL=0.6"
G="c3g=1 gv_vert=1.62 gv_side=2.52 gv_dur=1.08"
f(){ tag=$1; inst=$2; np=$3; shift 3; ( s=$(date +%s); A_NP_X=$np $PY run_fwd.py $tag inst=$inst speedup=8 "$@" > runs/$tag.out 2>&1; echo "$tag NP $np exit $? wall $(( $(date +%s)-s )) s" >> $LOG ) & }
f T109F_Z5 0 0.0470 case=trans mass=$M wind=0 from=0 chain=1 hold=30 cruise_s=15 P:THR_MAX=80 P:Q_WVANE_ENABLE=0 $A1
f T109F_T074 1 0.0470 case=trans mass=$M wind=0 hold=25 cruise_s=8 r=1.33 $A1
f T109F_RQ4 2 0.0470 case=trans mass=$M wind=0 hold=25 r=1.33 $A1 cruise_s=16 $G c3g_pre=6 c3g_stick=0.667
f T109F_RQ5 3 0.0470 case=trans mass=$M wind=0 hold=25 r=1.33 $A1 cruise_s=8 $G c3g_stick=0.333
wait
f T109F_T074b 0 0.0470 case=trans mass=$M wind=0 hold=25 cruise_s=8 r=1.33 $A1
f T109F_T074c 1 0.0470 case=trans mass=$M wind=0 hold=25 cruise_s=8 r=1.33 $A1
f T109F_RQ4b 2 0.0470 case=trans mass=$M wind=0 hold=25 r=1.33 $A1 cruise_s=16 $G c3g_pre=6 c3g_stick=0.667
f T109F_NP51_T074 3 0.0511 case=trans mass=$M wind=0 hold=25 cruise_s=8 r=1.33 $A1
wait
f T109F_NP51_RQ4 0 0.0511 case=trans mass=$M wind=0 hold=25 r=1.33 $A1 cruise_s=16 $G c3g_pre=6 c3g_stick=0.667
f T109F_NP44_T074 1 0.0440 case=trans mass=$M wind=0 hold=25 cruise_s=8 r=1.33 $A1
f T109F_Z5b 2 0.0470 case=trans mass=$M wind=0 from=0 chain=1 hold=30 cruise_s=15 P:THR_MAX=80 P:Q_WVANE_ENABLE=0 $A1
f T109F_RQ5b 3 0.0470 case=trans mass=$M wind=0 hold=25 r=1.33 $A1 cruise_s=8 $G c3g_stick=0.333
wait
h(){ i=$1; tag=$2; shift 2; ( s=$(date +%s); timeout 900 $PY run_case.py $tag inst=$i hold=45 arm=1.2 cant=17 mass=$M cg=$CG x2216_hover=1 vrest=14.92 "$@" > runs/$tag.out 2>&1; echo "$tag exit $? wall $(( $(date +%s)-s )) s" >> $LOG ) & }
h 0 T109F_h60 turb=1.0 wind=4 from=60; h 1 T109F_h60s2 turb=1.0 wind=4 from=60 seed=2; h 2 T109F_h60s3 turb=1.0 wind=4 from=60 seed=3; h 3 T109F_h70 turb=1.0 wind=4 from=70
wait
h 0 T109F_h90 turb=1.0 wind=4 from=90; h 1 T109F_h70s2 turb=1.0 wind=4 from=70 seed=2; h 2 T109F_h80 turb=1.0 wind=4 from=80; h 3 T109F_belly5 turb=1.0 wind=5 from=0
wait
echo SITLDONE >> $LOG
cd ..
$PY -I sitl/latdir_a.py 18 $CG 0.3 $M > mechanism/out/T109_data/latdir_t109.txt 2>&1; echo "latdir exit $?" >> mechanism/out/T109_data/sitl_final.log
echo ALLDONE >> $LOG
