#!/bin/bash
# T-436: home switch in a landing that began by itself (landing.lua), stall test from the middle of the throttle stick
# usage: [SUF=t] N=18 bash run_t436.sh
H=$(cd "$(dirname "$0")" && pwd); cd "$H"; T3=$H/../T353_table; A=$H/../../..; O=$H/../T336_sims/sitl_T436${SUF}.log; R7=$H/../T336_sims/sitl_FN7.log; LIST=$H/prep/t436${SUF}_list.txt; N=${N:-18}; . "$H/../T336_sims/env.sh"
J(){ echo "judge $(cd $T3 && md5sum results_t353.py final_t353.py hover_t353.py | tr -d '*' | awk '{printf "%s:%s ", $2, substr($1,1,8)}')"; }
S(){ echo "files $( (cd $A && md5sum sitl/lua/landing.lua sitl/lua/spin_cap.lua sitl/lua/entry.lua A.param params-A.json sitl/run_fwd.py sitl/pilot_turn.py sitl/run_case.py sitl/a_plant.py sitl/a_aero.py sitl/a_apc_data.py prop_a.py sitl/cad_mass.json sitl/planform_a.json planform_a.py; cd "$H" && md5sum prep/t436${SUF}_list.txt run_t436.sh) | tr -d '*' | awk '{printf "%s:%s ", $2, substr($1,1,8)}')"; }
cmp -s "$A/sitl/lua/landing_t436.lua" "$A/sitl/lua/landing.lua" && cmp -s "$A/sitl/lua/entry_t435.lua" "$A/sitl/lua/entry.lua" || { echo "final scripts not installed"; exit 2; }
[ -n "$DRY" ] && { grep -m1 "^card" $R7; J; S; wc -l < "$LIST"; sed -n '1p;$p' "$LIST"; exit; }
cd "$A/sitl"
if [ -z "$RESUME" ]; then { grep -m1 "^card" $R7; J; S; } > "$O"; sed 's/ :: .*//' "$LIST" > "$T3/planned_T436${SUF}.txt"; fi
[ "$(grep -m1 '^files' "$O")" = "$(S)" ] || { echo "files changed since the start"; exit 3; }
a=$(S); n=0
while IFS= read -r l; do l=${l%$'\r'}; t=${l%% :: *}; g=${l##* :: }; [ -n "$RESUME" ] && grep -q "^$t exit 0 " "$O" && continue
  ( s=$(date +%s); timeout 1800 $PY run_fwd.py $t inst=$n speedup=8 mass=$M cg=$CG $g > runs/$t.out 2>&1 < /dev/null; echo "$t exit $? wall $(( $(date +%s)-s )) s" >> "$O" ) &
  n=$(( (n+1) % N )); [ $n = 0 ] && wait; done < "$LIST"
wait; [ "$a" = "$(S)" ] && echo "t436 ALL DONE, files unchanged" >> "$O" || echo "t436 ALL DONE, FILES CHANGED DURING THE ROUND" >> "$O"
