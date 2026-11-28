cd /home/user/uavx-swarm-work/uavx_sim
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
r(){ tag=$1; shift; [ -f results/org_categories_$tag.json ] && return; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds 10 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
B="UAVX_BASEALT=25 UAVX_RELIEF=1 UAVX_ROTATE=1 UAVX_EARLYSWAP=0 UAVX_CIRC=1 UAVX_RETASK=1"
r p1_retask $B
r p2_retask_bat90 $B UAVX_ROTBAT=90
r p3_retask_bat70 $B UAVX_ROTBAT=70
echo ROUND6_DONE
