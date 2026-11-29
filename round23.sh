# Round 23: re-run T_MAX 15 min (merge crash fixed), avoid-guard check (safety), then pass-resume re-test
until grep -q ROUND20_DONE round20.out; do sleep 30; done
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
P=/home/user/uavx-swarm-work/uavx_sim/tools/params
cd /home/user/uavx-swarm-work/uavx_sim
r(){ n=$1; tag=$2; s0=$3; shift 3; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds $n --seed0 $s0 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
r 10 O_b15 40 UAVX_PARAMS=$P/batt15.yaml
r 10 ag_rc40 40 UAVX_AVOIDGUARD=1 UAVX_RCOMM=40
r 20 ag0 0 UAVX_AVOIDGUARD=1
echo GUARD_DONE
r 20 n80_def 80
r 20 n80_resume 80 UAVX_RESUME=1
echo ROUND23_DONE
