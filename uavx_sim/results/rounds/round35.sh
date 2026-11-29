# Round 35: final validation of the defaults (12 m/s + KEEP_LAND + all fixes): seeds 0-39, fresh 40-79, stress 40-49.
# Starts once hsp14 (round 32) has finished; round 32's remaining 14 m/s runs are stopped (14 m/s is an option only).
until grep -q "done hsp14" /home/user/uavx-swarm-work/uavx_sim/results/rounds/round32.out; do sleep 30; done
pkill -f "bash /home/user/uavx-swarm-work/uavx_sim/results/rounds/round32.sh"; pkill -f "bash uavx_sim/results/rounds/round32.sh"; sleep 2; pkill -f "tag fin14"; sleep 2
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
P=/home/user/uavx-swarm-work/uavx_sim/tools/params
cd /home/user/uavx-swarm-work/uavx_sim
r(){ n=$1; tag=$2; s0=$3; shift 3; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds $n --seed0 $s0 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
r 20 v0 0
r 20 hv0 20
r 40 finv 40
r 10 V_rc30 40 UAVX_RCOMM=30
r 10 V_rc40 40 UAVX_RCOMM=40
r 10 V_rc100 40 UAVX_RCOMM=100
r 10 V_rs30 40 UAVX_RSAFE=30
r 10 V_b15 40 UAVX_PARAMS=$P/batt15.yaml
r 10 V_b30 40 UAVX_PARAMS=$P/batt30.yaml
echo ROUND35_DONE
