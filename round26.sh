# Round 26: pass resume on top of the final defaults, seeds 0-39 (paired with d0/hd0)
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
cd /home/user/uavx-swarm-work/uavx_sim
r(){ n=$1; tag=$2; s0=$3; shift 3; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds $n --seed0 $s0 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
r 20 rs0 0 UAVX_RESUME=1
r 20 hrs0 20 UAVX_RESUME=1
echo ROUND26_DONE
