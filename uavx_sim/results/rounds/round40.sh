# Round 40: organisers 30 Nov rules, final code: apron deadlock breaker only (UAVX_APRONFIX=1). Round 39 = mode 2 (hold-out + breaker), stopped after 3 sets
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
P=/home/user/uavx-swarm-work/uavx_sim/tools/params
cd /home/user/uavx-swarm-work/uavx_sim
r(){ n=$1; tag=$2; s0=$3; shift 3; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds $n --seed0 $s0 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
r 20 Y_n100 0
r 20 Y_hn100 20
r 40 Y_finn 40
r 10 Y_rs30 40 UAVX_RSAFE=30
r 10 Y_rc30 40 UAVX_RCOMM=30
r 10 Y_rc30b 50 UAVX_RCOMM=30
r 10 Y_b15 40 UAVX_PARAMS=$P/batt15.yaml
r 10 Y_b30 40 UAVX_PARAMS=$P/batt30.yaml
r 10 Y_rc40 40 UAVX_RCOMM=40
r 10 Y_rc50 40 UAVX_RCOMM=50
r 10 Y_rc150 40 UAVX_RCOMM=150
r 10 Y_rc35 40 UAVX_RCOMM=35
r 20 Y_n50 0 UAVX_RCOMM=50
r 20 Y_hn50 20 UAVX_RCOMM=50
echo ROUND40_DONE
cd /tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/tf30/uavx_sim && env UAVX_JOBS=4 $V/python tools/org_categories.py --seeds 10 --seed0 0 --tag tf_n100 > /tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/tf30/log_tf_n100.txt 2>&1; echo "done tf_n100"
echo ROUND40_ALL
