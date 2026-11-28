until grep -q ROUND16B_DONE round16b.out; do sleep 30; done
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
cd /home/user/uavx-swarm-work/uavx_sim
r(){ tag=$1; seed0=$2; shift 2; [ -f results/org_categories_$tag.json ] && return; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds 20 --seed0 $seed0 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
r x0 0 UAVX_SHADOW=0 UAVX_SPANPUSH=1
r hx0 20 UAVX_SHADOW=0 UAVX_SPANPUSH=1
r hs1 20 UAVX_SPANPUSH=1
echo ROUND16C_DONE
