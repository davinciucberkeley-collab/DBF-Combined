#!/bin/bash
# T-151A part 2, attempt 3 = attempt 2 plus polling Q_M_SPIN_MAX over MAVLink every 0.5 s of sim time (the dataflash PARM records do not log param:set writes of the script). Start pack 15.0 V (cap 1.0, distinct from the static 0.94); inject SIM_BATT_VOLTAGE 6.0 at 5 s after hold start (reading below V_MIN 12), restore 16.8 V at 25 s (cap must fall back toward 0.931).
cd /c/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/sitl
export SCR=C:/Users/dillo/tools/ardupilot-sitl A_MOTOR=x2216
export PYTHONPATH="C:/Users/dillo/AppData/Local/Temp/claude/s/138491285484/scratchpad/npdir"
PY=$SCR/venv/Scripts/python.exe
LOG=../mechanism/out/D281_sims/sitl_d281_holdtest3.log; : > $LOG
t=D281_holdtest3; mkdir -p runs/$t/scripts; cp lua/spin_cap.lua runs/$t/scripts/
LUA="P:SCR_ENABLE=1 P:BATT_MONITOR=4 P:BATT_VOLT_MULT=10.1 P:BATT_AMP_PERVLT=17 P:SIM_BATT_VOLTAGE=15.0 P:BATT_ARM_VOLT=0 P:Q_M_BAT_VOLT_MAX=0 P:Q_M_BAT_VOLT_MIN=0"
s=$(date +%s)
timeout 1500 $PY run_case.py $t inst=4 hold=45 arm=1.2 cant=17 mass=1.9625 cg=27.53 x2216_hover=1 vrest=14.92 $LUA bat_seq=5:6.0,25:16.8 poll=Q_M_SPIN_MAX > runs/$t.out 2>&1
echo "$t exit $? wall $(( $(date +%s)-s )) s" >> $LOG
