# Round 20: merged defaults on fresh seeds 40-79 + stress tests (seeds 40-49), after round 18n
until grep -q ROUND18N_DONE round18n.out && [ -f GO20 ]; do sleep 30; done
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
P=/home/user/uavx-swarm-work/uavx_sim/tools/params
cd /home/user/uavx-swarm-work/uavx_sim
r(){ n=$1; tag=$2; s0=$3; shift 3; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds $n --seed0 $s0 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
r 40 fin_ours 40
r 10 O_rc30 40 UAVX_RCOMM=30
r 10 O_rc40 40 UAVX_RCOMM=40
r 10 O_rc100 40 UAVX_RCOMM=100
r 10 O_rs30 40 UAVX_RSAFE=30
r 10 O_b15 40 UAVX_PARAMS=$P/batt15.yaml
r 10 O_b30 40 UAVX_PARAMS=$P/batt30.yaml
echo ROUND20_DONE
