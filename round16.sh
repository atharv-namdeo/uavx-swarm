until grep -q ROUND15_DONE round15.out; do sleep 30; done
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
cd /home/user/uavx-swarm-work/uavx_sim
r(){ tag=$1; shift; [ -f results/org_categories_$tag.json ] && return; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds 20 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
r d120 UAVX_MULEDEFER=120
r d240 UAVX_MULEDEFER=240
r d240n UAVX_MULEDEFER=240 UAVX_MULEDEFER_D=500
echo ROUND16_DONE
