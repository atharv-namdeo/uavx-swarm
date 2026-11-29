cd /home/user/uavx-swarm-work/uavx_sim
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
r(){ tag=$1; shift; [ -f results/org_categories_$tag.json ] && return; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds 20 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
r s1_norotate UAVX_ROTATE=0
r s2_norelief UAVX_RELIEF=0
r s3_altstep0 UAVX_ALTSTEP=0
echo ROUND10_DONE
