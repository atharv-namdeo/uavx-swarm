# Stress tests, friend's version (team-final): 10 seeds x 10 categories per condition
until grep -q ROUND16C_DONE round16c.out; do sleep 30; done
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
TF=/home/user/uavx-team-final; P=/home/user/uavx-swarm-work/uavx_sim/tools/params
cp /home/user/uavx-swarm-work/uavx_sim/tools/org_categories.py $TF/uavx_sim/tools/org_categories.py
cd $TF/uavx_sim
r(){ tag=$1; shift; [ -f /home/user/uavx-swarm-work/uavx_sim/results/org_categories_$tag.json ] && return; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds 10 --seed0 40 --tag $tag > results/log_$tag.txt 2>&1; cp results/org_categories_$tag.* results/log_$tag.txt /home/user/uavx-swarm-work/uavx_sim/results/; echo "done $tag"; }
r F_rc30 UAVX_RCOMM=30
r F_rc40 UAVX_RCOMM=40
r F_rc100 UAVX_RCOMM=100
r F_rs30 UAVX_RSAFE=30
r F_b15 UAVX_PARAMS=$P/batt15.yaml
r F_b30 UAVX_PARAMS=$P/batt30.yaml
r F_base
git -C $TF checkout -- uavx_sim/tools/org_categories.py
echo ROUND17F_DONE
