# Round 18: our final config (shadow + span push + adaptive mule slots) under the same stress
# conditions as the friend's version (round 17f), then both versions on 40 fresh seeds (40-79).
until grep -q ROUND17F_DONE round17f.out; do sleep 30; done
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
TF=/home/user/uavx-team-final; P=/home/user/uavx-swarm-work/uavx_sim/tools/params
RES=/home/user/uavx-swarm-work/uavx_sim/results
# 17f's copy step looked for org_categories_F_rc30.json, but a non-50 m radio adds _r30 to the name
cp $TF/uavx_sim/results/org_categories_r*_F_rc*.* $TF/uavx_sim/results/log_F_*.txt $RES/ 2>/dev/null
have(){ ls $RES/org_categories*_$1.json >/dev/null 2>&1; }
cd /home/user/uavx-swarm-work/uavx_sim
o(){ tag=$1; s0=$2; n=$3; shift 3; have $tag && return; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds $n --seed0 $s0 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
o O_rc30 40 10 UAVX_RCOMM=30
o O_rc40 40 10 UAVX_RCOMM=40
o O_rc100 40 10 UAVX_RCOMM=100
o O_rs30 40 10 UAVX_RSAFE=30
o O_b15 40 10 UAVX_PARAMS=$P/batt15.yaml
o O_b30 40 10 UAVX_PARAMS=$P/batt30.yaml
o fin_ours 40 40
# friend's version, same 40 seeds (our org_categories copied in for --seed0/--tag, then reverted)
cp tools/org_categories.py $TF/uavx_sim/tools/org_categories.py
cd $TF/uavx_sim
if ! have fin_friend; then env UAVX_JOBS=4 $V/python tools/org_categories.py --seeds 40 --seed0 40 --tag fin_friend > results/log_fin_friend.txt 2>&1; cp results/org_categories_fin_friend.* results/log_fin_friend.txt $RES/; echo "done fin_friend"; fi
git -C $TF checkout -- uavx_sim/tools/org_categories.py
echo ROUND18_DONE
