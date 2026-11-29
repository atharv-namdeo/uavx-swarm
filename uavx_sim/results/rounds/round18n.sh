# Round 18n (replaces 18/19/19b, same runs, reordered): our candidate switches first (seeds 0-39),
# then the friend's version on fresh seeds 40-79; the winner's stress + fresh runs are queued after.
until grep -q ROUND17F_DONE round17f.out; do sleep 30; done
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
TF=/home/user/uavx-team-final; RES=/home/user/uavx-swarm-work/uavx_sim/results
# 17f's copy step looked for org_categories_F_rc30.json, but a non-50 m radio adds _r30 to the name
cp $TF/uavx_sim/results/org_categories_r*_F_rc*.* $TF/uavx_sim/results/log_F_*.txt $RES/ 2>/dev/null
cd /home/user/uavx-swarm-work/uavx_sim
r(){ tag=$1; s0=$2; shift 2; [ -f results/org_categories_$tag.json ] && return; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds 20 --seed0 $s0 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
r r1_resume 0 UAVX_RESUME=1
r hr1_resume 20 UAVX_RESUME=1
r ma1_metalive 0 UAVX_METALIVE=1
r hma1_metalive 20 UAVX_METALIVE=1
r rm1_resume_metalive 0 UAVX_RESUME=1 UAVX_METALIVE=1
r hrm1_resume_metalive 20 UAVX_RESUME=1 UAVX_METALIVE=1
echo VARIANTS_DONE
cp tools/org_categories.py $TF/uavx_sim/tools/org_categories.py
cd $TF/uavx_sim
if [ ! -f $RES/org_categories_fin_friend.json ]; then env UAVX_JOBS=4 $V/python tools/org_categories.py --seeds 40 --seed0 40 --tag fin_friend > results/log_fin_friend.txt 2>&1; cp results/org_categories_fin_friend.* results/log_fin_friend.txt $RES/; echo "done fin_friend"; fi
git -C $TF checkout -- uavx_sim/tools/org_categories.py
echo ROUND18N_DONE
