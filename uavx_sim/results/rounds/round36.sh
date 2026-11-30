# Round 36: organisers' 30 Nov update (R_COMM 100 default, new geofence): full re-validation
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
P=/home/user/uavx-swarm-work/uavx_sim/tools/params
cd /home/user/uavx-swarm-work/uavx_sim
r(){ n=$1; tag=$2; s0=$3; shift 3; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds $n --seed0 $s0 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
r 20 n100 0
r 20 hn100 20
r 20 n50 0 UAVX_RCOMM=50
r 20 hn50 20 UAVX_RCOMM=50
r 10 N_rc30 40 UAVX_RCOMM=30
r 10 N_rc40 40 UAVX_RCOMM=40
r 10 N_rc50 40 UAVX_RCOMM=50
r 10 N_rc150 40 UAVX_RCOMM=150
r 10 N_rs30 40 UAVX_RSAFE=30
r 10 N_b15 40 UAVX_PARAMS=$P/batt15.yaml
r 10 N_b30 40 UAVX_PARAMS=$P/batt30.yaml
r 40 finn 40
echo ROUND36_DONE
