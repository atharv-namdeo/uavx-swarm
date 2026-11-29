# Round 32: cruise 14 m/s: held-out seeds 20-39, fresh seeds 40-79, stress (seeds 40-49), after round 31
until grep -q ROUND31_DONE /home/user/uavx-swarm-work/uavx_sim/results/rounds/round31.out; do sleep 30; done
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
P=/home/user/uavx-swarm-work/uavx_sim/tools/params
cd /home/user/uavx-swarm-work/uavx_sim
r(){ n=$1; tag=$2; s0=$3; shift 3; env UAVX_JOBS=4 UAVX_SPEED=14 "$@" $V/python tools/org_categories.py --seeds $n --seed0 $s0 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
r 20 hsp14 20
r 40 fin14 40
r 10 S14_rc30 40 UAVX_RCOMM=30
r 10 S14_rc40 40 UAVX_RCOMM=40
r 10 S14_rc100 40 UAVX_RCOMM=100
r 10 S14_rs30 40 UAVX_RSAFE=30
r 10 S14_b15 40 UAVX_PARAMS=$P/batt15.yaml
r 10 S14_b30 40 UAVX_PARAMS=$P/batt30.yaml
echo ROUND32_DONE
