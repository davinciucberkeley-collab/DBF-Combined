#!/bin/bash
# T-452 / AM-472: the 21 flights of T-441 stage 2, once each, with the fourth trial script lua/landing_t452.lua. list452.txt: name :: arguments. Refuses a name that is flown: a repeat needs a new go.
# usage: [N=11] bash fly452.sh      DRY=1: checks only, starts nothing
H=$(cd "$(dirname "$0")" && pwd); LIST="$H/list452.txt"; export LOG="$H/sitl_T452.log"; . "$H/../../T336_sims/env.sh"; N=${N:-11}
F="lua/landing_t452.lua lua/entry.lua lua/spin_cap.lua lua/landing.lua ../A.param run_fwd_t444.py pilot_turn.py prearm_check.py a_plant.py a_aero.py cad_mass.json planform_a.json ../params-A.json"; S(){ md5sum $F "$LIST" "$H/judge452.py" "$H/expect452.txt" "$H/../../../../../../../docs/audits/2026-12-26-T452-both-lost-21-flights.md" | awk '{printf "%s ", substr($1,1,8)}'; }
[ "$(wc -l < "$LIST")" = 21 ] || { echo "not 21 flights"; exit 1; }; [ "$(cut -d' ' -f1 "$LIST" | sort -u | wc -l)" = 21 ] || { echo "a name twice"; exit 1; }
for t in $(cut -d' ' -f1 "$LIST"); do [ -e runs/$t ] && { echo "$t is flown; a repeat needs a new go"; exit 1; }; done
tasklist 2>/dev/null | grep -qi arduplane && { echo "a simulator is running already"; exit 1; }
[ -n "$DRY" ] && { S; echo; echo "21 flights, $N at a time"; exit 0; }
a=$(S); echo "files $a" > "$LOG"; n=0
while IFS= read -r l; do t=${l%% :: *}; g=${l##* :: }
  ( s=$(date +%s); timeout 1500 $PY run_fwd_t444.py $t inst=$n speedup=8 $g > runs/$t.out 2>&1 < /dev/null; echo "$t exit $? wall $(( $(date +%s)-s )) s" >> "$LOG" ) &
  n=$(( (n+1) % N )); [ $n = 0 ] && wait; done < "$LIST"
wait; [ "$a" = "$(S)" ] && echo "ALL DONE, files unchanged" >> "$LOG" || echo "ALL DONE, FILES CHANGED DURING THE ROUND" >> "$LOG"; cat "$LOG"
