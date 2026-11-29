# Round 22: if-lost briefing v2 (overdue owners, adjacent span, no chaining), seeds 0-39
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
cd /home/user/uavx-swarm-work/uavx_sim
r(){ tag=$1; s0=$2; shift 2; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds 20 --seed0 $s0 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
r ol2 0 UAVX_IFLOST=2
r hol2 20 UAVX_IFLOST=2
echo ROUND22_DONE
