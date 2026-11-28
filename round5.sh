cd /home/user/uavx-swarm-work/uavx_sim
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
r(){ tag=$1; shift; [ -f results/org_categories_$tag.json ] && return; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds 10 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
r n1_rot_circ UAVX_BASEALT=25 UAVX_RELIEF=1 UAVX_ROTATE=1 UAVX_EARLYSWAP=0 UAVX_CIRC=1
r n2_alt25_fix UAVX_BASEALT=25
r n3_sh_circ UAVX_BASEALT=25 UAVX_SHADOW=180 UAVX_SHADOWMAX=300 UAVX_CIRC=1
r n4_rot_circ_gap UAVX_BASEALT=25 UAVX_RELIEF=1 UAVX_ROTATE=1 UAVX_EARLYSWAP=0 UAVX_CIRC=1 UAVX_ROTGAP=150
echo ROUND5_DONE
