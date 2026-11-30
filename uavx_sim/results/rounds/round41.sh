# Round 41: R_COMM 30 (slots on the apron) with the fixed short-radio rule: right of way as soon as the cleared UAV
# is right over its pad, at any height (was: only once below its layer -> could never start descending, R_COMM 30 baseline 50)
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
cd /home/user/uavx-swarm-work/uavx_sim
until grep -q ROUND40_ALL results/rounds/round40.out 2>/dev/null; do sleep 60; done
r(){ n=$1; tag=$2; s0=$3; shift 3; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds $n --seed0 $s0 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
r 10 Z_rc30 40 UAVX_RCOMM=30
r 10 Z_rc30b 50 UAVX_RCOMM=30
echo ROUND41_DONE
