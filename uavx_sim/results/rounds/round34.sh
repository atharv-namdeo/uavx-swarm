# Round 34: R_COMM 40 at 12 m/s with KEEP_LAND on (default now), after round 32
until grep -q ROUND32_DONE /home/user/uavx-swarm-work/uavx_sim/results/rounds/round32.out; do sleep 30; done
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
cd /home/user/uavx-swarm-work/uavx_sim
env UAVX_JOBS=4 UAVX_SPEED=12 UAVX_RCOMM=40 $V/python tools/org_categories.py --seeds 10 --seed0 40 --tag K12_rc40 > results/log_K12_rc40.txt 2>&1; echo "done K12_rc40"
echo ROUND34_DONE
