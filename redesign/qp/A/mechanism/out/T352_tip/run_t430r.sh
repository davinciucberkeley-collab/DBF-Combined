#!/bin/bash
# T-430r: 21 flights of the list again. Their last argument carried a carriage return: 19 never took off ("drag=low<CR>"), 2 turned at the end of the leg instead of the top of the turn ("trig=turn<CR>"). The other 202 end with a number or trig=leg, which reads the same.
# usage: N=18 bash run_t430.sh      RESUME=1 skips finished flights, DRY=1 prints the first and the last flight and the start checks only
H=$(cd "$(dirname "$0")" && pwd); cd "$H"; T3=$H/../T353_table; A=$H/../../..; O=$H/../T336_sims/sitl_T430r.log; R7=$H/../T336_sims/sitl_FN7.log; LIST=$H/prep/t430r_list.txt; N=${N:-18}; . "$H/../T336_sims/env.sh"
J(){ echo "judge $(cd $T3 && md5sum results_t353.py final_t353.py hover_t353.py | tr -d '*' | awk '{printf "%s:%s ", $2, substr($1,1,8)}')"; }
S(){ echo "files $( (cd $A && md5sum sitl/lua/landing.lua sitl/lua/spin_cap.lua sitl/lua/entry.lua A.param params-A.json sitl/run_fwd.py sitl/pilot_turn.py sitl/run_case.py sitl/a_plant.py sitl/a_aero.py sitl/a_apc_data.py prop_a.py sitl/cad_mass.json sitl/planform_a.json planform_a.py; cd "$H" && md5sum prep/t430r_list.txt run_t430r.sh) | tr -d '*' | awk '{printf "%s:%s ", $2, substr($1,1,8)}')"; }
cmp -s "$A/sitl/lua/landing_t428.lua" "$A/sitl/lua/landing.lua" && cmp -s "$H/prep/entry_final.lua" "$A/sitl/lua/entry.lua" || { echo "final scripts not installed"; exit 2; }
[ -n "$DRY" ] && { grep -m1 "^card" $R7; J; S; wc -l < "$LIST"; sed -n '1p;$p' "$LIST"; exit; }
cd "$A/sitl"
if [ -z "$RESUME" ]; then { grep -m1 "^card" $R7; J; S; } > "$O"; sed 's/ :: .*//' "$LIST" > "$T3/planned_T430r.txt"; fi
[ "$(grep -m1 '^files' "$O")" = "$(S)" ] || { echo "files changed since the start"; exit 3; }
a=$(S); n=0
while IFS= read -r l; do l=${l%$'\r'}; t=${l%% :: *}; g=${l##* :: }; [ -n "$RESUME" ] && grep -q "^$t exit 0 " "$O" && continue
  ( s=$(date +%s); timeout 1800 $PY run_fwd.py $t inst=$n speedup=8 mass=$M cg=$CG $g > runs/$t.out 2>&1 < /dev/null; echo "$t exit $? wall $(( $(date +%s)-s )) s" >> "$O" ) &
  n=$(( (n+1) % N )); [ $n = 0 ] && wait; done < "$LIST"
wait; [ "$a" = "$(S)" ] && echo "t430r ALL DONE, files unchanged" >> "$O" || echo "t430r ALL DONE, FILES CHANGED DURING THE ROUND" >> "$O"
