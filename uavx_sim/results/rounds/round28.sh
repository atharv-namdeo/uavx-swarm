# Round 28: R_COMM 40 stress with the final defaults (avoid guard 2), after round 27
until grep -q ROUND27_DONE round27.out; do sleep 30; done
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
cd /home/user/uavx-swarm-work/uavx_sim
env UAVX_JOBS=4 UAVX_RCOMM=40 $V/python tools/org_categories.py --seeds 10 --seed0 40 --tag G2_rc40 > results/log_G2_rc40.txt 2>&1; echo "done G2_rc40"
echo ROUND28_DONE
