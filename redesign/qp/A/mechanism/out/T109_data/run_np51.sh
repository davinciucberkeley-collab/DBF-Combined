#!/bin/bash
# T-109 NP plan check: if the NP is at the cited high end (51.1 mm EST), what restores pitch use <= 0.60?
# Levers: Q_TAILSIT_RAT_FW 9 (altitude and 1.3 Vs time inside limits at NP 47, run_fw.sh), and aft ballast in the fin tubes
# (x about 300 mm aft of the LE: dCG = m_b (300 - 26.87) / (1918 + m_b); 22.3 g -> +3.13 mm, CG 30.0 mm, 1.940 kg; hard aft limit at NP 51.1 is 51.1 - 12.25 = 38.85 mm).
cd /c/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/sitl
export SCR=C:/Users/dillo/tools/ardupilot-sitl A_MOTOR=x2216
PY=$SCR/venv/Scripts/python.exe
LOG=../mechanism/out/T109_data/sitl_np51.log; : > $LOG
A1="fw_hold=1.0 P:TECS_SPDWEIGHT=0.5 P:AIRSPEED_CRUISE=18 P:AIRSPEED_MAX=20 P:RLL2SRV_RMAX=45 P:RLL2SRV_TCONST=0.9 P:PTCH2SRV_RMAX_UP=26 P:PTCH2SRV_TCONST=0.8 P:PTCH2SRV_RLL=0.6"
G="c3g=1 gv_vert=1.62 gv_side=2.52 gv_dur=1.08"
f(){ tag=$1; inst=$2; np=$3; shift 3; ( s=$(date +%s); A_NP_X=$np $PY run_fwd.py $tag inst=$inst speedup=8 "$@" > runs/$tag.out 2>&1; echo "$tag NP $np exit $? wall $(( $(date +%s)-s )) s" >> $LOG ) & }
f T109N51_W9_T074 0 0.0511 case=trans mass=1.918 cg=26.87 wind=0 hold=25 cruise_s=8 r=1.33 $A1 P:Q_TAILSIT_RAT_FW=9
f T109N51_W10B_T074 1 0.0511 case=trans mass=1.940 cg=30.0 wind=0 hold=25 cruise_s=8 r=1.33 $A1 P:Q_TAILSIT_RAT_FW=10
f T109N51_W9B_T074 2 0.0511 case=trans mass=1.940 cg=30.0 wind=0 hold=25 cruise_s=8 r=1.33 $A1 P:Q_TAILSIT_RAT_FW=9
f T109N51_W10_RQ4 3 0.0511 case=trans mass=1.918 cg=26.87 wind=0 hold=25 r=1.33 $A1 cruise_s=16 $G c3g_pre=6 c3g_stick=0.667 P:Q_TAILSIT_RAT_FW=10
wait
echo SITLDONE >> $LOG
