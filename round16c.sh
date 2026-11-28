until grep -q ROUND16B_DONE round16b.out; do sleep 30; done
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
cd /home/user/uavx-swarm-work/uavx_sim
r(){ tag=$1; shift; [ -f results/org_categories_$tag.json ] && return; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds 20 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
r x240 UAVX_SHADOW=0 UAVX_SPANPUSH=1 UAVX_MULEDEFER=240
r x0 UAVX_SHADOW=0 UAVX_SPANPUSH=1
r x240n UAVX_SHADOW=0 UAVX_SPANPUSH=1 UAVX_MULEDEFER=240 UAVX_MULEDEFER_D=450
echo ROUND16C_DONE
