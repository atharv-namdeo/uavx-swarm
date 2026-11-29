until grep -q ROUND16_DONE round16.out; do sleep 30; done
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
TF=/home/user/uavx-team-final
cp /home/user/uavx-swarm-work/uavx_sim/tools/org_categories.py $TF/uavx_sim/tools/org_categories.py
cd $TF/uavx_sim
[ -f results/org_categories_hf_team_final.json ] || env UAVX_JOBS=4 $V/python tools/org_categories.py --seeds 20 --seed0 20 --tag hf_team_final > results/log_hf_team_final.txt 2>&1
git -C $TF checkout -- uavx_sim/tools/org_categories.py
cp results/org_categories_hf_team_final.* results/log_hf_team_final.txt /home/user/uavx-swarm-work/uavx_sim/results/
echo "done hf_team_final"
echo ROUND16B_DONE
