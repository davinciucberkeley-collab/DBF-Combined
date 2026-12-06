#!/bin/bash
# D279 roll runs (D-255 A1 run T101TU09_T074 / T133_TU09_T074 arguments). D279_TU09_T074: current design (1.9625 kg, CG 27.53 mm). Both with the current A.param.
cd /c/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/sitl
export SCR=C:/Users/dillo/tools/ardupilot-sitl A_MOTOR=x2216
# T-144: since T-143c a_aero / a_plant import planform_a -> CAD common -> numpy; the SITL venv has none (same Python 3.14.2), so the system numpy is exposed through a junction dir (no code edited, venv untouched)
export PYTHONPATH="C:\Users\dillo\AppData\Local\Temp\claude\s\138491285484\scratchpad\npdir"
PY=$SCR/venv/Scripts/python.exe
LOG=../mechanism/out/D279_sims/sitl_d279_roll.log; : > $LOG
r(){ tag=$1; inst=$2; m=$3; cg=$4; ( s=$(date +%s); $PY run_fwd.py $tag inst=$inst speedup=8 case=trans mass=$m wind=0 hold=25 r=1.33 fw_hold=1.0 P:TECS_SPDWEIGHT=0.5 cg=$cg P:AIRSPEED_CRUISE=18 P:RLL2SRV_RMAX=45 cruise_s=18 c3g=1 gv_vert=1.62 gv_side=2.52 gv_dur=1.08 c3g_pre=6 c3g_stick=0.667 c3g_leg=2.0 P:RLL2SRV_TCONST=0.9 > runs/$tag.out 2>&1; echo "$tag exit $? wall $(( $(date +%s)-s )) s" >> $LOG ) & }
r D279_TU09_T074 0 1.9625 27.53

wait
echo ALLDONE >> $LOG
