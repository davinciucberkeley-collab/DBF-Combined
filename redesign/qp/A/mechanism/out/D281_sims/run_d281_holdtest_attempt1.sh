#!/bin/bash
# T-151A part 2: SITL test of the spin_cap.lua hold-on-bad-reading branch. Hover case as D280 h(), Lua script loaded, fresh pack 16.8 V (cap 0.931 expected),
# SIM_BATT_VOLTAGE injected mid-hover: 5 s after hold start -> 10.0 V (below V_MIN 12 V: bad reading while armed), 25 s -> 14.92 V (recovery, cap rises to 1.0).
cd /c/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/sitl
export SCR=C:/Users/dillo/tools/ardupilot-sitl A_MOTOR=x2216
export PYTHONPATH="C:/Users/dillo/AppData/Local/Temp/claude/s/138491285484/scratchpad/npdir"
PY=$SCR/venv/Scripts/python.exe
LOG=../mechanism/out/D281_sims/sitl_d281_holdtest.log; : > $LOG
t=D281_holdtest; mkdir -p runs/$t/scripts; cp lua/spin_cap.lua runs/$t/scripts/
LUA="P:SCR_ENABLE=1 P:BATT_MONITOR=4 P:BATT_VOLT_MULT=10.1 P:BATT_AMP_PERVLT=17 P:SIM_BATT_VOLTAGE=16.8 P:BATT_ARM_VOLT=0 P:Q_M_BAT_VOLT_MAX=0 P:Q_M_BAT_VOLT_MIN=0"
s=$(date +%s)
timeout 1500 $PY run_case.py $t inst=4 hold=45 arm=1.2 cant=17 mass=1.9625 cg=27.53 x2216_hover=1 vrest=14.92 $LUA bat_seq=5:10.0,25:14.92 > runs/$t.out 2>&1
echo "$t exit $? wall $(( $(date +%s)-s )) s" >> $LOG
