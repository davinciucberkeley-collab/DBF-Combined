#!/bin/bash
# T-133 phase 2 (D-274, AM-113 approval for hover / roll-handling cases only): the eight D-272 hover-wind cases re-run with the A.param now carrying
# INS_HNTC2 fixed notch 120 / 40 / 30 and Q_A_RAT_RLL_FLTD 20. Arguments identical to mechanism/out/D272_sims/run_d272.sh h() lines.
cd /c/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/sitl
export SCR=C:/Users/dillo/tools/ardupilot-sitl A_MOTOR=x2216
PY=$SCR/venv/Scripts/python.exe
LOG=../mechanism/out/T133_sitl/sitl_t133.log; : > $LOG
M=1.934; CG=27.76
h(){ i=$1; tag=$2; shift 2; ( s=$(date +%s); timeout 900 $PY run_case.py $tag inst=$i hold=45 arm=1.2 cant=17 mass=$M cg=$CG x2216_hover=1 vrest=14.92 "$@" > runs/$tag.out 2>&1; echo "$tag exit $? wall $(( $(date +%s)-s )) s" >> $LOG ) & }
h 0 T133_h60 turb=1.0 wind=4 from=60; h 1 T133_h60s2 turb=1.0 wind=4 from=60 seed=2; h 2 T133_h60s3 turb=1.0 wind=4 from=60 seed=3; h 3 T133_h70 turb=1.0 wind=4 from=70
wait
h 0 T133_h90 turb=1.0 wind=4 from=90; h 1 T133_h70s2 turb=1.0 wind=4 from=70 seed=2; h 2 T133_h80 turb=1.0 wind=4 from=80; h 3 T133_belly5 turb=1.0 wind=5 from=0
wait
echo SITLDONE >> $LOG
