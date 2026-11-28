# Round 19b: shadow selection counts silence from the last shadow meeting (UAVX_METALIVE=1), alone and
# with pass resume, seeds 0-39
until grep -q ROUND19_DONE round19.out; do sleep 30; done
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
cd /home/user/uavx-swarm-work/uavx_sim
r(){ tag=$1; s0=$2; shift 2; [ -f results/org_categories_$tag.json ] && return; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds 20 --seed0 $s0 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
r ma1_metalive 0 UAVX_METALIVE=1
r hma1_metalive 20 UAVX_METALIVE=1
r rm1_resume_metalive 0 UAVX_RESUME=1 UAVX_METALIVE=1
r hrm1_resume_metalive 20 UAVX_RESUME=1 UAVX_METALIVE=1
$V/python tools/targets.py results/org_categories_s1_spanpush.json results/org_categories_r1_resume.json results/org_categories_ma1_metalive.json results/org_categories_rm1_resume_metalive.json
$V/python tools/targets.py results/org_categories_hs1.json results/org_categories_hr1_resume.json results/org_categories_hma1_metalive.json results/org_categories_hrm1_resume_metalive.json
echo ROUND19B_DONE
