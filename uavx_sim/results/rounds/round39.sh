# Round 39: organisers' 30 Nov rules with the apron deadlock fix (UAVX_APRONFIX=1): full re-validation
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
P=/home/user/uavx-swarm-work/uavx_sim/tools/params
cd /home/user/uavx-swarm-work/uavx_sim
r(){ n=$1; tag=$2; s0=$3; shift 3; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds $n --seed0 $s0 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
r 40 X_finn 40
r 20 X_n100 0
r 20 X_hn100 20
r 10 X_rs30 40 UAVX_RSAFE=30
r 10 X_rc30 40 UAVX_RCOMM=30
r 10 X_rc30b 50 UAVX_RCOMM=30
r 10 X_b15 40 UAVX_PARAMS=$P/batt15.yaml
r 10 X_b30 40 UAVX_PARAMS=$P/batt30.yaml
r 10 X_rc40 40 UAVX_RCOMM=40
r 10 X_rc50 40 UAVX_RCOMM=50
r 10 X_rc150 40 UAVX_RCOMM=150
r 10 X_rc35 40 UAVX_RCOMM=35
r 20 X_n50 0 UAVX_RCOMM=50
r 20 X_hn50 20 UAVX_RCOMM=50
echo ROUND39_DONE
cd /tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/tf30/uavx_sim && env UAVX_JOBS=4 $V/python tools/org_categories.py --seeds 10 --seed0 0 --tag tf_n100 > /tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/tf30/log_tf_n100.txt 2>&1; echo "done tf_n100"
echo ROUND39_ALL
