# Round 33: KEEP_LAND on, failure categories, seeds 0-39 at 10 m/s (paired with d0/hd0); runs alongside 31/32
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
cd /home/user/uavx-swarm-work/uavx_sim
env UAVX_JOBS=2 UAVX_KEEPLAND=1 $V/python tools/org_categories.py --seeds 40 --seed0 0 --only uav_failure,double_failure,failsafe_failure,battery_fault,combined --tag kl1 > results/log_kl1.txt 2>&1; echo "done kl1"
echo ROUND33_DONE
