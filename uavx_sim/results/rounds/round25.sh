# Round 25: final defaults (gap merge + GCS-deaf guard, no avoid guard): seeds 0-39 check vs ol2/hol2, then re-run T_MAX 15 and R_COMM 40
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
P=/home/user/uavx-swarm-work/uavx_sim/tools/params
cd /home/user/uavx-swarm-work/uavx_sim
r(){ n=$1; tag=$2; s0=$3; shift 3; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds $n --seed0 $s0 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
r 10 F2_b15 40 UAVX_PARAMS=$P/batt15.yaml
r 20 d0 0
r 20 hd0 20
r 10 F2_rc40 40 UAVX_RCOMM=40
echo ROUND25_DONE
