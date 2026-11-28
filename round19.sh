# Round 19: resume a part-swept pass after a mule trip (UAVX_RESUME=1), seeds 0-39, vs round 16c s1/hs1
until grep -q ROUND18_DONE round18.out; do sleep 30; done
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
cd /home/user/uavx-swarm-work/uavx_sim
r(){ tag=$1; s0=$2; shift 2; [ -f results/org_categories_$tag.json ] && return; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds 20 --seed0 $s0 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
r r1_resume 0 UAVX_RESUME=1
r hr1_resume 20 UAVX_RESUME=1
$V/python tools/targets.py results/org_categories_s1_spanpush.json results/org_categories_r1_resume.json results/org_categories_hs1.json results/org_categories_hr1_resume.json
echo ROUND19_DONE
