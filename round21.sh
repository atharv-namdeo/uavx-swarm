# Round 21: candidate fixes on the merged defaults (+ failsafe-descent separation), seeds 0-19 all categories
until grep -q EM1_DONE em1.out; do sleep 30; done
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
cd /home/user/uavx-swarm-work/uavx_sim
r(){ tag=$1; s0=$2; shift 2; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds 20 --seed0 $s0 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
r il1 0 UAVX_IFLOST=1
r il2 0 UAVX_IFLOST=2
r cr1 0 UAVX_CREDIT=1
echo DEV_DONE
