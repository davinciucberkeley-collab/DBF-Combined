#!/bin/bash
# AM-077 (2026-11-30): re-run the D-255 / D-258 SITL cases on the D-262 aircraft: 1.918 kg EST (CL-A-MASS-PRED), flying CG 24.16 mm
# (CAD CG 22.73 mm + pack 273.4 g x 10 mm aft / 1,918 g = 1.43 mm, D-255 pack at the aft slot end), NP 38.2 mm (sitl/a_aero.py NP_X),
# X2216 with the phase-lead loss (prop_a.py Rm 0.106), A.param as of D-262 (Q_M_SPIN_MAX 0.94, AIRSPEED_STALL 14.0, Q_ASSIST_SPEED 16, AIRSPEED_MIN 17).
# Cases unchanged from run_sitl_t101_adopt.sh (A1 controls; Z5, T074; RQ4, RQ5) and run_sitl_ap8.sh (seven hover-wind cases + belly 5 m/s). Lua cases dropped (D-256).
cd /c/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/sitl
export SCR=C:/Users/dillo/tools/ardupilot-sitl A_MOTOR=x2216
PY=$SCR/venv/Scripts/python.exe
LOG=../mechanism/out/AM077_data/sitl_batch_AM077.log; : > $LOG
M=1.918; CG=24.16
A1="fw_hold=1.0 P:TECS_SPDWEIGHT=0.5 cg=$CG P:AIRSPEED_CRUISE=18 P:AIRSPEED_MAX=20 P:RLL2SRV_RMAX=45 P:RLL2SRV_TCONST=0.9"
G="c3g=1 gv_vert=1.62 gv_side=2.52 gv_dur=1.08"
f(){ tag=$1; inst=$2; shift 2; ( s=$(date +%s); $PY run_fwd.py $tag inst=$inst speedup=8 "$@" > runs/$tag.out 2>&1; echo "$tag exit $? wall $(( $(date +%s)-s )) s" >> $LOG; $PY fwd_sum.py $tag >> $LOG 2>&1 ) & }
f AM077_Z5 0 case=trans mass=$M wind=0 from=0 chain=1 hold=30 cruise_s=15 P:THR_MAX=80 P:Q_WVANE_ENABLE=0 $A1
f AM077_T074 1 case=trans mass=$M wind=0 hold=25 cruise_s=8 r=1.33 $A1
f AM077RQ4_T074 2 case=trans mass=$M wind=0 hold=25 r=1.33 $A1 cruise_s=16 $G c3g_pre=6 c3g_stick=0.667
f AM077RQ5_T074 3 case=trans mass=$M wind=0 hold=25 r=1.33 $A1 cruise_s=8 $G c3g_stick=0.333
wait
h(){ i=$1; tag=$2; shift 2; ( s=$(date +%s); timeout 900 $PY run_case.py $tag inst=$i hold=45 arm=1.2 cant=17 mass=$M cg=$CG x2216_hover=1 vrest=14.92 "$@" > runs/$tag.out 2>&1; echo "$tag exit $? wall $(( $(date +%s)-s )) s" >> $LOG ) & }
h 0 AM077_h60 turb=1.0 wind=4 from=60; h 1 AM077_h60s2 turb=1.0 wind=4 from=60 seed=2; h 2 AM077_h60s3 turb=1.0 wind=4 from=60 seed=3; h 3 AM077_h70 turb=1.0 wind=4 from=70
wait
h 0 AM077_h90 turb=1.0 wind=4 from=90; h 1 AM077_h70s2 turb=1.0 wind=4 from=70 seed=2; h 2 AM077_h80 turb=1.0 wind=4 from=80; h 3 AM077_belly5 turb=1.0 wind=5 from=0
wait
echo SITLDONE >> $LOG
cd ..
$PY -I sitl/latdir_a.py 18 $CG 0.3 $M > mechanism/out/AM077_data/latdir_am077.txt 2>&1; echo "latdir exit $?" >> mechanism/out/AM077_data/sitl_batch_AM077.log
echo ALLDONE >> mechanism/out/AM077_data/sitl_batch_AM077.log
