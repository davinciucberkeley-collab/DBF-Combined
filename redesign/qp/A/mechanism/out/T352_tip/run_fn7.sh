#!/bin/bash
# T-407: the last full round, FN7, on the final files: the four flight lists of FN6 with env7.sh, and the flights the reviews T-404 and T-408 asked for (run_fn7c.sh).
# usage: HOV=<hover wind limit> RL=<lower edge> RM=<card mark> RH=<upper edge of the entry thrust> RT=<pitch-over rate, deg/s> [FP=<pack at rest at each forward transition, V, 15.45>] ENTRY=script (or hand, with STK=<stick timing, s>) FP=<V> N=18 bash run_fn7.sh      RESUME=1 skips finished flights, DRY=1 prints the arguments
# The log starts with the limits of the round ("card", read by final_t353.py), the fingerprint of the judging scripts ("judge") and of every file a flight reads ("files"). expected_<round>.txt is written before the first flight
H=$(cd "$(dirname "$0")" && pwd); cd "$H"; export ENVSH=$H/env7.sh HW=2.0 TB=0.52 HOV=${HOV:?hover wind limit} RL=${RL:?lower edge} RM=${RM:?card mark} RH=${RH:?upper edge} RT=${RT:?pitch-over rate, deg/s} STK=${STK:-99} ENTRY=${ENTRY:?script = entry.lua sets the thrust (D-307), hand = the pilot} LEG=75 BANK=25 LANE=74.8 BACK=50 RUN=${RUN:-FN7} MF=2.02 FP=${FP:-15.45} N=${N:-18}; A=$H/../../..; O=$H/../T336_sims/sitl_$RUN.log; T3=$H/../T353_table; SIM=$(. ../T336_sims/env.sh >/dev/null; echo "$SCR") || exit 2      # SIM: folder of the simulator program
J(){ echo "judge $(cd $T3 && md5sum results_t353.py final_t353.py hover_t353.py | tr -d '*' | awk '{printf "%s:%s ", $2, substr($1,1,8)}')"; }      # tr: Git Bash writes a star before each name (T-410 S3)
C(){ echo "card HOV=$HOV HW=$HW LO=$RL HI=$RH MF=$MF RM=$RM FP=$FP RT=$RT $([ $ENTRY = script ] && echo ENT=1 || echo STK=$STK)"; }
S(){ echo "files $( (cd $A && md5sum sitl/lua/landing.lua sitl/lua/spin_cap.lua sitl/lua/entry.lua A.param params-A.json sitl/run_fwd.py sitl/pilot_turn.py sitl/run_case.py sitl/a_plant.py sitl/a_aero.py sitl/a_apc_data.py prop_a.py sitl/cad_mass.json sitl/planform_a.json planform_a.py; cd "$SIM" && md5sum sitl/ArduPlane.elf src/quadplane.parm; cd "$H" && md5sum env7.sh ../T336_sims/env.sh run_fn7.sh run_fin5.sh run_t386.sh run_t387.sh run_fn6x.sh run_fn7c.sh) | tr -d '*' | awk '{printf "%s:%s ", $2, substr($1,1,8)}')"; }
[ $ENTRY = hand ] && ENTRY=
all(){ GROUPS_="trans window roll failsafe land heavy hovthr wrong hover seeds" bash run_fin5.sh; GROUPS_= bash run_t386.sh; GROUPS_="gps grip" bash run_t387.sh; GROUPS_= bash run_fn6x.sh; GROUPS_= bash run_fn7c.sh; }
[ -n "$DRY" ] && { all; exit; }
grep -q "^FENCE_RADIUS,215" $A/A.param && grep -q "^Q_P_NE_VEL_P," $A/A.param && grep -q "^TRIM_THROTTLE,67" $A/A.param && grep -q "^PTCH_TRIM_DEG,3" $A/A.param && grep -Eq "^Q_TAILSIT_RAT_FW,$RT\s*$" $A/A.param && grep -q "^Q_ASSIST_SPEED,10" $A/A.param && grep -q "^FLTMODE3,19" $A/A.param && grep -q "^FLTMODE2,19" $A/A.param && cmp -s prep/landing_final.lua $A/sitl/lua/landing.lua || { echo "files not installed"; exit 2; }
export PLAN=${PLAN:-$T3/planned_$RUN.txt}
if [ -z "$RESUME" ]; then : > "$PLAN"; { C; J; S; } > "$O"; PLAN= DRY=1 bash run_fn7.sh 2>/dev/null | grep " :: " | sed 's/ :: .*//' > "$T3/expected_$RUN.txt"; fi
[ $(wc -l < "$T3/expected_$RUN.txt") -ge 600 ] || { echo "no complete list of the planned flights" | tee -a "$O"; exit 4; }
S 2>&1 >/dev/null | grep . && { echo "a file of the list is missing" | tee -a "$O"; exit 5; }
a=$(grep -m1 "^files" "$O"); [ "$a" = "$(S)" ] || { echo "files changed since the round started" | tee -a "$O"; exit 3; }
[ "$(grep -m1 "^card" "$O")" = "$(C)" ] && [ "$(grep -m1 "^judge" "$O")" = "$(J)" ] || { echo "limits or judging scripts are not those of the start" | tee -a "$O"; exit 3; }
[ -n "$CHECK" ] && { echo "start checks passed"; exit; }
all
[ "$a" = "$(S)" ] && echo "fn7 ALL DONE, files unchanged" >> "$O" || echo "fn7 ALL DONE, FILES CHANGED DURING THE ROUND" >> "$O"
