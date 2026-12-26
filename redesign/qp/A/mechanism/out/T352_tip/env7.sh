# T-407: settings of the last full round, FN7 = env6.sh and TRIM_THROTTLE. FN6 was stopped, docs/audits/2026-12-24-T407-cruise-switch.md. Sourced instead of T336_sims/env.sh (ENVSH=...). It leaves the older flight lists as they are and changes what every flight gets:
#   wind      wind=4 or 3 of the older lists becomes the card's limit HW, read at the hand at 2 m, and grows with height (prof=1). In case=land, takeoff and hdrift (a flight that stays in the hover) it becomes HOV, the card's limit for those (review T-400, B1; T-402: 3.0, was 4); turb=0.5 becomes TB = 0.26 x HW, or 0.26 x HOV (sigma_w = 0.1 W at 6 m, both horizontal axes; turb=1.0 stays, harsher)
#             the gust-survival flights (gust=...) keep their uniform wind at the aircraft (prof=0), and so does the hover group (h, run_case.py)
#   laps      LEG / BANK / LANE, always clockwise (side=left dropped), laps at DESC m also in the battery and radio cases (M7), pilot aims 60 m past the end of the leg
#   start     every flight with a transition starts BACK m downwind of home (T-401)
#   sensor    airspeed reads 2.7 % high, toward the stall, after the first-flight calibration
#   throttle  TRIM_THROTTLE = the reading of the first level flight by drag: low 63, middle 67, high 70; THR_MAX = the reading + 4 (T-390, T-407). With a THR_MAX in the list (first level flight, 70) TRIM_THROTTLE is the 67 of A.param
# DRY=1 prints the arguments instead of flying
. "$(dirname "${BASH_SOURCE[0]}")/../T336_sims/env.sh"
HW=${HW:?hand wind limit}; TB=${TB:?turbulence}; LEG=${LEG:?}; BANK=${BANK:?}; LANE=${LANE:?}; DESC=${DESC:-45}; BACK=${BACK:?start behind home, m}; HOV=${HOV:?hand wind limit of a hover-only flight}; TV=$(awk "BEGIN{printf \"%.2f\", 0.26*$HOV}"); [ -n "$DRY" ] && LOG=/dev/null
f(){ tag=$1; inst=$(( $2 + ${I0:-0} )); shift 2; plan $tag; done_ok $tag && return 0
  local a=() d=mid c= pr=1 th=1 ds=1 lp= x; for x in "$@"; do case $x in case=*) c=${x#case=};; laps=0) lp=0;; laps=*) lp=1;; esac; done; for x in "$@"; do case $x in
    wind=4|wind=3) case $c in land|takeoff|hdrift) a+=("wind=$HOV");; *) a+=("wind=$HW");; esac;; turb=0.5) case $c in land|takeoff|hdrift) a+=("turb=$TV");; *) a+=("turb=$TB");; esac;; side=left) ;; desc=35) a+=("desc=$DESC"); ds=;; desc=*) a+=("$x"); ds=;; drag=*) d=${x#drag=}; a+=("$x");; prof=1) ;;
    P:THR_MAX=*) th=; a+=("$x");; gust=*) pr=0; a+=("$x");; *) a+=("$x");; esac; done
  if [ $pr = 0 ]; then a=(); for x in "$@"; do a+=("$x"); done; fi
  local g=(prof=$pr aim=60 leg=$LEG bank=$BANK lane=$LANE P:SIM_ARSPD_RATIO=1.896); [ -n "$th" ] && case $d in low) g+=(P:THR_MAX=67 P:TRIM_THROTTLE=63);; high) g+=(P:THR_MAX=74 P:TRIM_THROTTLE=70);; *) g+=(P:THR_MAX=71 P:TRIM_THROTTLE=67);; esac; [ -n "$ds" ] && case $c in trans) g+=(desc=$DESC);; battL|battC|allfs|rcC) [ "$lp" != 0 ] && g+=(desc=$DESC);; esac; case $c in trans|battL|battC|allfs|rcC|moC|roll) g+=(back=$BACK);; esac
  [ -n "$FP" ] && case $c in trans|battL|battC|allfs|rcC|moC|roll) case " $* " in *" vrest="*) ;; *) g+=(vrest=$FP vret=14.92);; esac;; esac      # FP: rest voltage of the pack at every forward transition (T-412, D-304); from the hand-over on the used pack
  [ -n "$FP" ] && case $c in trans|battL|battC|allfs|rcC|moC|roll) case " $* " in *" vrest=15.45 "*) a+=(vrest=$FP);; esac;; esac      # T-420 V2: the 15.45 typed into the lists follows FP; a fuller pack in a list stays
  [ -n "$ENTRY" ] && { g+=(entry=$ENTRY); case $c in trans|battL|battC|allfs|rcC|moC|roll) g+=(hot=0.97);; esac; }      # D-307: ENTRY=script loads entry.lua in every flight, as on the aircraft; it sets the thrust (r = asked thrust / weight) and the stick stays centred. hot: the 3 % loss of warm motors on every pack, not only under 15.5 V (T-419)
  [ -n "$STK" ] && [ -z "$ENTRY" ] && case $c in trans|battL|battC|allfs|rcC|moC) case " $* " in *" cstk="*) ;; *) g+=(cstk=$([ "$STK" = 99 ] && echo never || echo $STK));; esac;; esac      # STK: when the pilot centres the throttle stick, s after the switch to CRUISE (T-418)
  case $c in land|hdrift) case " $* " in *" vrest=15.45 "*) a+=(vrest=14.92);; esac;; esac      # T-417 T1: vret= only acts at the forward hand-over; a flight that stays in the hover is flown on the used pack from the start (the last value counts)
  case " $* " in *" case=roll "*|*" c3g=1 "*) g+=(P:ROLL_LIMIT_DEG=45);; esac      # the roll and gust tests ask what the elevons can do (60 deg bank change, a gust at 25, 30 and 37 deg of bank), more than the 25 deg of the card
  if [ -n "$DRY" ]; then echo "$tag :: ${g[*]} ${a[*]}"; return 0; fi
  ( s=$(date +%s); timeout 1800 $PY run_fwd.py $tag inst=$inst speedup=8 mass=$M cg=$CG "${g[@]}" "${a[@]}" > runs/$tag.out 2>&1; echo "$tag exit $? wall $(( $(date +%s)-s )) s" >> $LOG ) & }
if [ -n "$DRY" ]; then h(){ plan $1; echo "$1 :: hover ${*:3}"; }; fi
