# Round 37: short radio under the new fence with the apron-final-only rule (R_COMM < ~38 m)
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
cd /home/user/uavx-swarm-work/uavx_sim
until grep -q ROUND36_DONE results/rounds/round36.out 2>/dev/null; do sleep 60; done
r(){ n=$1; tag=$2; s0=$3; shift 3; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds $n --seed0 $s0 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
r 10 A_rc30 40 UAVX_RCOMM=30
r 10 A_rc30b 50 UAVX_RCOMM=30
r 10 B_rc30b 50 UAVX_RCOMM=30 UAVX_APRONFINAL=0
r 10 A_rc35 40 UAVX_RCOMM=35
echo ROUND37_DONE
