# Round 23: paired re-test of pass resume on top of the final defaults, new seeds 80-99
until grep -q ROUND20_DONE round20.out; do sleep 30; done
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
cd /home/user/uavx-swarm-work/uavx_sim
r(){ tag=$1; s0=$2; shift 2; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds 20 --seed0 $s0 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
r n80_def 80
r n80_resume 80 UAVX_RESUME=1
echo ROUND23_DONE
