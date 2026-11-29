# Round 30: cruise speed on held-out seeds 20-39 (12 m/s) and 14 m/s on seeds 0-19, after round 29
until grep -q ROUND29_DONE /home/user/uavx-swarm-work/uavx_sim/results/rounds/round29.out; do sleep 30; done
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
cd /home/user/uavx-swarm-work/uavx_sim
r(){ n=$1; tag=$2; s0=$3; shift 3; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds $n --seed0 $s0 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
r 20 hsp12 20 UAVX_SPEED=12
r 20 sp14 0 UAVX_SPEED=14
echo ROUND30_DONE
