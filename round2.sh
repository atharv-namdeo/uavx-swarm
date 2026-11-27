cd /home/user/uavx-swarm-work/uavx_sim
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
r(){ tag=$1; shift; [ -f results/org_categories_$tag.json ] && return; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds 10 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
r w1_relief UAVX_RELIEF=1
r w2_rotate UAVX_RELIEF=1 UAVX_ROTATE=1
r w3_rotate_noes UAVX_RELIEF=1 UAVX_ROTATE=1 UAVX_EARLYSWAP=0
r w4_noes UAVX_EARLYSWAP=0
r w5_rotate_sh180 UAVX_RELIEF=1 UAVX_ROTATE=1 UAVX_SHADOW=180 UAVX_SHADOWMAX=300
echo ROUND2_DONE
