#!/bin/bash
# T-207 (D-286): copy of the D282 script; ONLY changes: mass 1.9625 -> 1.9788 kg (CL-A-MASS-PRED 1.978814, 4 decimals as before), tags / log names D282 -> D286. Gains, seeds, wind, limits, CG, NP, INS_HNTCH_* unchanged.
# T-152 (AM-130): the 8 hover wind runs of run_d281.sh (lines 33-37, NOTCH1=1) with roll rate gains x 0.95 (P 0.19, I 0.2375, D 0.00285). Nothing else changed.
cd /c/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/sitl
export SCR=C:/Users/dillo/tools/ardupilot-sitl A_MOTOR=x2216 NOTCH1=1
export PYTHONPATH="C:/Users/dillo/AppData/Local/Temp/claude/s/138491285484/scratchpad/npdir"
PY=$SCR/venv/Scripts/python.exe
LOG=../mechanism/out/D286_sims/sitl_d286_hover.log; : > $LOG
M=1.9788; CG=27.53
G="P:Q_A_RAT_RLL_P=0.19 P:Q_A_RAT_RLL_I=0.2375 P:Q_A_RAT_RLL_D=0.00285"
h(){ i=$1; tag=$2; shift 2; ( s=$(date +%s); timeout 900 $PY run_case.py $tag inst=$i hold=45 arm=1.2 cant=17 mass=$M cg=$CG x2216_hover=1 vrest=14.92 "$@" $G > runs/$tag.out 2>&1; echo "$tag exit $? wall $(( $(date +%s)-s )) s" >> $LOG ) & }
h 0 D286_h60 turb=1.0 wind=4 from=60; h 1 D286_h60s2 turb=1.0 wind=4 from=60 seed=2; h 2 D286_h60s3 turb=1.0 wind=4 from=60 seed=3; h 3 D286_h70 turb=1.0 wind=4 from=70
wait
h 0 D286_h90 turb=1.0 wind=4 from=90; h 1 D286_h70s2 turb=1.0 wind=4 from=70 seed=2; h 2 D286_h80 turb=1.0 wind=4 from=80; h 3 D286_belly5 turb=1.0 wind=5 from=0
wait
echo ALLDONE >> $LOG
