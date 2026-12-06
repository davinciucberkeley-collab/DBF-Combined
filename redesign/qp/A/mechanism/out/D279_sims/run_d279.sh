#!/bin/bash
# D279-SITL (T-144, AM-120): D-278 / D-279 state (span 0.95 m, strips, S 0.2262). M=1.9625 kg (CL-A-MASS-PRED 1.962527), flying CG 27.53 mm (pack at 29 mm aft stop), forward CG 22.96 mm, NP 47 mm EST.
# Lua schedule cases: P:SCR_ENABLE=1 and sitl/lua/spin_cap.lua copied to runs/<tag>/scripts/; cruise 18 m/s; the Z5 case uses THR_MAX=80 as in D275.
# Control set as T-109/T-115: PTCH2SRV_RMAX_UP 26, TCONST 0.8, RLL 0.6, RLL2SRV_TCONST 0.9, RMAX 45, Q_TAILSIT_RAT_FW 10, AIRSPEED_CRUISE 18.
cd /c/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/sitl
export SCR=C:/Users/dillo/tools/ardupilot-sitl A_MOTOR=x2216
# T-144: since T-143c a_aero / a_plant import planform_a -> CAD common -> numpy; the SITL venv has none (same Python 3.14.2), so the system numpy is exposed through a junction dir (no code edited, venv untouched)
export PYTHONPATH="C:\Users\dillo\AppData\Local\Temp\claude\s\138491285484\scratchpad\npdir"
PY=$SCR/venv/Scripts/python.exe
LOG=../mechanism/out/D279_sims/sitl_d279.log; : > $LOG
M=1.9625; CG=27.53; CGF=22.96
mk(){ echo "fw_hold=1.0 P:TECS_SPDWEIGHT=0.5 cg=$1 P:AIRSPEED_CRUISE=18 P:AIRSPEED_MAX=20 P:RLL2SRV_RMAX=45 P:RLL2SRV_TCONST=0.9 P:PTCH2SRV_RMAX_UP=26 P:PTCH2SRV_TCONST=0.8 P:PTCH2SRV_RLL=0.6 P:Q_TAILSIT_RAT_FW=10"; }
A1=$(mk $CG); AF=$(mk $CGF)
G="c3g=1 gv_vert=1.62 gv_side=2.52 gv_dur=1.08"
f(){ tag=$1; inst=$2; np=$3; shift 3; ( s=$(date +%s); A_NP_X=$np $PY run_fwd.py $tag inst=$inst speedup=8 "$@" > runs/$tag.out 2>&1; echo "$tag NP $np exit $? wall $(( $(date +%s)-s )) s" >> $LOG ) & }
Z="case=trans mass=$M wind=0 from=0 chain=1 hold=30 cruise_s=15 P:THR_MAX=80 P:Q_WVANE_ENABLE=0"
T="case=trans mass=$M wind=0 hold=25 cruise_s=8 r=1.33"
f D279_Z5 0 0.0470 $Z $A1
f D279_T074 1 0.0470 $T $A1
f D279_RQ4 2 0.0470 case=trans mass=$M wind=0 hold=25 r=1.33 $A1 cruise_s=16 $G c3g_pre=6 c3g_stick=0.667
f D279_RQ5 3 0.0470 case=trans mass=$M wind=0 hold=25 r=1.33 $A1 cruise_s=8 $G c3g_stick=0.333
wait
f D279_T074b 0 0.0470 $T $A1
f D279_T074c 1 0.0470 $T $A1
f D279_RQ4b 2 0.0470 case=trans mass=$M wind=0 hold=25 r=1.33 $A1 cruise_s=16 $G c3g_pre=6 c3g_stick=0.667
f D279_RQ5b 3 0.0470 case=trans mass=$M wind=0 hold=25 r=1.33 $A1 cruise_s=8 $G c3g_stick=0.333
wait
f D279_Z5b 0 0.0470 $Z $A1
f D279_NP44_T074 1 0.0440 $T $A1
f D279_FWDCG_T074 2 0.0470 $T $AF
f D279_FWDCG_RQ4 3 0.0470 case=trans mass=$M wind=0 hold=25 r=1.33 $AF cruise_s=16 $G c3g_pre=6 c3g_stick=0.667
wait
h(){ i=$1; tag=$2; shift 2; ( s=$(date +%s); timeout 900 $PY run_case.py $tag inst=$i hold=45 arm=1.2 cant=17 mass=$M cg=$CG x2216_hover=1 vrest=14.92 "$@" > runs/$tag.out 2>&1; echo "$tag exit $? wall $(( $(date +%s)-s )) s" >> $LOG ) & }
h 0 D279_h60 turb=1.0 wind=4 from=60; h 1 D279_h60s2 turb=1.0 wind=4 from=60 seed=2; h 2 D279_h60s3 turb=1.0 wind=4 from=60 seed=3; h 3 D279_h70 turb=1.0 wind=4 from=70
wait
h 0 D279_h90 turb=1.0 wind=4 from=90; h 1 D279_h70s2 turb=1.0 wind=4 from=70 seed=2; h 2 D279_h80 turb=1.0 wind=4 from=80; h 3 D279_belly5 turb=1.0 wind=5 from=0
wait
# --- Lua spin cap cases (D-277 lever 4; T-141 review M-4). The runner loads a script from runs/<tag>/scripts/ (as T097 run_sitl_t097.sh) with the LUA parameter string.
LUA="P:SCR_ENABLE=1 P:BATT_MONITOR=4 P:BATT_VOLT_MULT=10.1 P:BATT_AMP_PERVLT=17 P:SIM_BATT_VOLTAGE=14.92 P:BATT_ARM_VOLT=0 P:Q_M_BAT_VOLT_MAX=0 P:Q_M_BAT_VOLT_MIN=0"
for t in D279_Z5_lua D279_T074_lua D279_T074_lua_fresh D279_T074_lua_nobatt; do mkdir -p runs/$t/scripts; cp lua/spin_cap.lua runs/$t/scripts/; done
f D279_Z5_lua 0 0.0470 $Z $A1 $LUA                                   # sagged 14.92 V rest: cap 1.0 expected, sagged C3 pitch-over with the cap
f D279_T074_lua 1 0.0470 $T $A1 $LUA
f D279_T074_lua_fresh 2 0.0470 $T $A1 $LUA P:SIM_BATT_VOLTAGE=16.8   # fresh pack: cap 0.931 expected (read Q_M_SPIN_MAX in the log; rpm <= 11,667)
f D279_T074_lua_nobatt 3 0.0470 $T $A1 $LUA P:BATT_MONITOR=0         # bad / absent battery reading while armed: the cap must be HELD (no step); script-absent case = the D279_T074 run above (static 0.94)
wait
echo SITLDONE >> $LOG
echo ALLDONE >> $LOG
# latdir run separately with system python (venv python has no numpy; as D272): python -I sitl/latdir_a.py 18 27.53 0.3 1.9625
