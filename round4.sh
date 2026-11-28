cd /home/user/uavx-swarm-work/uavx_sim
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
r(){ tag=$1; shift; [ -f results/org_categories_$tag.json ] && return; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds 10 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
r m1_mule
r m2_mule_alt25 UAVX_BASEALT=25
r m3_mule_alt25_sh UAVX_BASEALT=25 UAVX_SHADOW=180 UAVX_SHADOWMAX=300
r m4_mule_alt25_rot UAVX_BASEALT=25 UAVX_RELIEF=1 UAVX_ROTATE=1 UAVX_EARLYSWAP=0
echo ROUND4_DONE
