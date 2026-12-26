#!/bin/bash
# FN5: the final simulator round. Changes against run_fin4.sh: Q_TAILSIT_THR_VT 68 in A.param (D-298), heaviest aircraft 2.02 kg, group "seeds" (more gust seeds in the cases that were thin in FN4). Everything is flown the way the flight card says (T-364 to T-384): nose heading into the wind +-20 deg at the transition, first turn into the wind,
#   entry thrust between RL and RH, drawn CG (side, belly to back) and drawn thrust line from cad_mass.json. Replaces run_fin4.sh.
#   usage: RUN=FN5 PLAN=<file> N=<flights at once> bash run_fin5.sh      RESUME=1 skips runs already in the log
RL=${RL:-1.22}; RM=${RM:-1.30}; RH=${RH:-1.37}      # lower edge, card mark, upper edge of the entry thrust / weight
CF=${CF:-24.0}; CA=${CA:-30.35}                    # forward and aft flying CG limit, mm
LIM=${LIM:-"cgy=-5.0 cgz=8.0"}                     # CG at the side limit and 1 mm further back than drawn
MF=${MF:?heaviest built mass, D-297}; VF="vrest=15.45 vret=14.92"      # heavier than predicted: forward transition on a fresh pack, return on a used one
H=$(cd "$(dirname "$0")" && pwd); R=$H/../T336_sims; RUN=${RUN:?}; export LOG=$R/sitl_$RUN.log; . "${ENVSH:-$R/env.sh}"; N=${N:-8}; n=0; X="steer=1"
q(){ t=${RUN}_$1; shift; f $t $n "$@"; n=$(( (n+1) % N )); [ $n = 0 ] && wait; }; e(){ wait; n=0; }
side(){ [ "$1" -gt 180 ] && echo "side=left"; }     # wind from the left: first turn to the left
B="hold=15 fw_hold=1.0 $X"; T="case=trans $B cruise_s=2 laps=1 chain=1"; W="wind=4 turb=0.5"; F="case=battL hold=15 fw_hold=1.0 r=$RM $W"; L="case=land hold=15 wind=4 turb=1.0"
echo "mass $M kg, flying CG $CG mm, forward stop $CGF mm; entry $RL $RM $RH; CG limits $CF $CA" >> $LOG
trans(){ q lo $T r=$RL; q mid $T r=$RM; q hi $T r=$RH; q lo_high $T r=$RL drag=high; q mid_high $T r=$RM drag=high; q hi_high $T r=$RH drag=high; q mid_low $T r=$RM drag=low; q hi_fresh $T r=$RH vrest=16.8; q mid_v162 $T r=$RM vrest=16.2 vret=15.2      # 16.2 and 15.2 V: the pack as it really is at the two mode changes (EST)
  for a in 340 0 20; do for s in 1 2; do q lo_a${a}_s$s $T r=$RL $W from=$a seed=$s $(side $a); q mid_a${a}_s$s $T r=$RM $W from=$a seed=$s $(side $a); q hi_a${a}_s$s $T r=$RH $W from=$a seed=$s $(side $a); done; done
  for a in 340 20; do q lo_lim_a$a $T r=$RL $LIM $W from=$a seed=1 $(side $a); q hi_lim_a$a $T r=$RH $LIM $W from=$a seed=1 $(side $a); done; q 2laps case=trans $B cruise_s=2 laps=2 chain=1 r=$RM $W from=340 side=left; }
window(){ for c in $CF $CA; do q cg${c} $T r=$RM cg=$c; q cg${c}_high $T r=$RM cg=$c drag=high; q cg${c}_wind_lo $T r=$RL cg=$c $W from=0 seed=1; q cg${c}_wind_hi $T r=$RH cg=$c $W from=0 seed=1; q cg${c}_high_wind $T r=$RM cg=$c drag=high $W from=0 seed=1
    for a in 340 0; do q cg${c}_leg$a $F cruise_s=0 laps=0 from=$a cg=$c seed=1; done; done; q cg3075 $T r=$RM cg=30.75; e
  export A_NP_X=0.0430; q NP43 $T r=$RM; q cg${CA}_NP43 $T r=$RM cg=$CA; e; export A_NP_X=0.0470; q cg${CF}_NP47 $T r=$RM cg=$CF; q cg${CF}_RQ4_NP47 case=trans hold=15 fw_hold=1.0 r=$RM c3g=1 gv_vert=1.62 gv_side=2.52 gv_dur=1.08 P:FENCE_TYPE=1 cruise_s=16 c3g_pre=6 c3g_stick=0.667 c3g_leg=2.0 cg=$CF; e; unset A_NP_X; }
roll(){ Z="case=roll hold=15 fw_hold=1.0 cruise_s=12 r=$RM rollthr=1800 P:FENCE_TYPE=1"; q roll100 $Z; q roll125 $Z elv_scale=1.25; q roll100_high $Z drag=high
  G="case=trans hold=15 fw_hold=1.0 r=$RM c3g=1 gv_vert=1.62 gv_side=2.52 gv_dur=1.08 P:FENCE_TYPE=1"; q RQ4 $G cruise_s=16 c3g_pre=6 c3g_stick=0.667 c3g_leg=2.0; q RQ5 $G cruise_s=8 c3g_stick=0.333; q RQ4s2 $G cruise_s=16 c3g_pre=6 c3g_stick=0.667 elv_scale=1.25; }
failsafe(){ for a in 340 0 20; do for s in 1 2; do q leg${a}_s$s $F cruise_s=0 laps=0 from=$a seed=$s; done; for t in leg turn; do q st${a}_$t $F $X cruise_s=2 laps=1 from=$a trig=$t $(side $a); done; done
  C="case=battL $B r=$RM cruise_s=2 laps=1"; q stcalm_leg $C trig=leg; q stcalm_turn $C trig=turn; q allfs case=allfs $B cruise_s=2 r=$RM; q allfs_w case=allfs $B cruise_s=2 r=$RM $W from=0; q rcC case=rcC $B cruise_s=2 laps=1 r=$RM; q battH case=battH hold=15 $X; q rcH case=rcH hold=15 $X
  for a in 340 0 20; do for s in 1 2; do q br${a}_s$s case=allfs cruise_s=2 hold=15 fw_hold=1.0 r=$RM $W from=$a seed=$s; done; done; }      # battery and radio lost 18 m inside the fence: breach on purpose
land(){ for a in 0 45 90 135 180 225 270 315; do for s in 1 2 3 4; do q land${a}_s$s $L from=$a seed=$s; done; done; for a in 0 180; do for s in 1 2; do q land${a}_lim_s$s $L $LIM from=$a seed=$s; done; done
  q calm_s1 case=land hold=15 wind=0 turb=0 seed=1; q calm_s2 case=land hold=15 wind=1 turb=1.0 seed=2; q calm_s3 case=land hold=15 wind=2 turb=0.5 from=0 seed=3; q calm_s4 case=land hold=15 wind=2 turb=0.5 from=180 seed=4
  q g8a case=land hold=15 wind=4 from=0 gust=4 gust_at=35; q g8b case=land hold=15 wind=4 from=0 gust=4 gust_at=50; q g8c case=land hold=15 wind=4 from=180 gust=4 gust_at=50; q g8d case=land hold=15 wind=4 from=0 gust=4 gust_at=60; }      # A-P8: survive and land in an 8 m/s gust
info(){ q thr66 $T r=$RM P:THR_MAX=66; q thr66_high $T r=$RM drag=high P:THR_MAX=66; q thr66_wind $T r=$RH $W from=0 seed=1 P:THR_MAX=66      # first level flight at THR_MAX 66
  :; }
heavy(){ TH=$(awk "BEGIN{printf \"%.4f\", 0.3425+0.2225*($MF-1.981)}"); Y="mass=$MF P:Q_M_THST_HOVER=$TH"      # the heaviest aircraft of the card (D-297); the hover throttle follows the mass (T-372)
  for r in $RL $RM $RH; do q mf_r$r $T $VF $Y r=$r; q mf_r${r}_high $T $VF $Y r=$r drag=high; for a in 340 0 20; do q mf_r${r}_a$a $T $VF $Y r=$r $W from=$a seed=1 $(side $a); done; done
  for c in $CF $CA; do q mf_cg${c} $T $VF $Y r=$RM cg=$c; q mf_cg${c}_w $T $VF $Y r=$RM cg=$c drag=high $W from=0 seed=1; done; q mf_lim $T $VF $Y r=$RL $LIM $W from=340 seed=1 side=left
  for a in 340 20; do for t in leg turn; do q mf_st${a}_$t $F $X $VF $Y cruise_s=2 laps=1 from=$a trig=$t $(side $a); done; done; q mf_stcalm case=battL $B r=$RM $VF $Y cruise_s=2 laps=1 trig=leg
  for a in 0 90 180 270; do for s in 1 2; do q mf_land${a}_s$s $L $Y from=$a seed=$s; done; done
  :; }
hovthr(){ for h in 0.31 0.37; do Y="P:Q_M_THST_HOVER=$h"; q hv${h} $T $Y r=$RM; q hv${h}_w $T $Y r=$RM $W from=340 seed=1 side=left; q hv${h}_turn $F $X $Y cruise_s=2 laps=1 from=340 trig=turn side=left; for a in 0 180; do q hv${h}_land$a $L $Y from=$a seed=1; done; done; }      # hover throttle learned on a full pack is 9 % lower than the one on a used pack (T-377)
wrong(){ for a in 0 180; do for s in 1 2 3 4; do q wrong${a}_s$s $L from=$a seed=$s landing=all:60; done; done; }      # the script believes it is on the ground from 60 m down: may never happen before contact
seeds(){ TH=$(awk "BEGIN{printf \"%.4f\", 0.3425+0.2225*($MF-1.981)}"); Y="mass=$MF P:Q_M_THST_HOVER=$TH $VF"      # wind: one gust seed per case was not enough in FN4
  for s in 3 4 5; do for a in 340 0 20; do q sd_cg${CF}_a${a}_s$s $T r=$RM cg=$CF drag=high $W from=$a seed=$s $(side $a); q sd_mf_cg${CF}_a${a}_s$s $T $Y r=$RM cg=$CF drag=high $W from=$a seed=$s $(side $a); done; done
  for s in 2 3; do for a in 340 20; do q sd_st${a}_turn_s$s $F $X cruise_s=2 laps=1 from=$a seed=$s trig=turn $(side $a); q sd_mf_st${a}_turn_s$s $F $X $Y cruise_s=2 laps=1 from=$a seed=$s trig=turn $(side $a); done; done
  for s in $(seq 11 28); do q calm_s$s case=land hold=15 wind=1 turb=1.0 seed=$s; done; for s in $(seq 11 16); do for a in 45 90 270; do q land${a}_s$s $L from=$a seed=$s; done; done; }
hover(){ Q(){ t=${RUN}_$1; shift; h $t $n "$@"; n=$(( (n+1) % N )); [ $n = 0 ] && wait; }; for a in "60 1" "60 2" "60 3" "70 1" "70 2" "80 1" "90 1"; do set -- $a; Q h$1s$2 turb=1.0 wind=4 from=$1 seed=$2; done; Q belly5 turb=1.0 wind=5 from=0; for a in 0 45 90; do Q w7_$a wind=7 from=$a; done; Q w8g wind=4 from=0 gust=4; }
for g in ${GROUPS_:-trans window roll failsafe land heavy hovthr info wrong hover seeds}; do $g; e; echo "$g DONE" >> $LOG; done; echo "fin5 DONE" >> $LOG
