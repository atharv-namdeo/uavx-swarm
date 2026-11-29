# Round 24: final code (gap merge, GCS-deaf guard) + avoid guard: seeds 0-39, then fresh 40-79 and stress 40-49
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
P=/home/user/uavx-swarm-work/uavx_sim/tools/params
cd /home/user/uavx-swarm-work/uavx_sim
r(){ n=$1; tag=$2; s0=$3; shift 3; env UAVX_JOBS=4 UAVX_AVOIDGUARD=1 "$@" $V/python tools/org_categories.py --seeds $n --seed0 $s0 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
r 20 g0 0
r 20 hg0 20
echo DEVHELD_DONE
r 10 G_b15 40 UAVX_PARAMS=$P/batt15.yaml
r 10 G_rc40 40 UAVX_RCOMM=40
r 40 fin_g 40
r 10 G_rc30 40 UAVX_RCOMM=30
r 10 G_rc100 40 UAVX_RCOMM=100
r 10 G_rs30 40 UAVX_RSAFE=30
r 10 G_b30 40 UAVX_PARAMS=$P/batt30.yaml
echo ROUND24_DONE
