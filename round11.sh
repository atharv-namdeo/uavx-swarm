cd /home/user/uavx-swarm-work/uavx_sim
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
r(){ tag=$1; shift; [ -f results/org_categories_$tag.json ] && return; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds 20 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
r t1_linger5 UAVX_LINGER=5
r t2_linger10 UAVX_LINGER=10
echo ROUND11_DONE
