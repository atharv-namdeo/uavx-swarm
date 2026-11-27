cd /home/user/uavx-swarm-work/uavx_sim
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
r(){ tag=$1; shift; [ -f results/org_categories_$tag.json ] && return; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds 10 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
until grep -q ROUND2_DONE ../round2.out; do sleep 10; done
r x1_sp2_rot UAVX_SPARES=2 UAVX_RELIEF=1 UAVX_ROTATE=1 UAVX_ROTKEEP=1 UAVX_EARLYSWAP=0
r x2_sp2_rot_sh UAVX_SPARES=2 UAVX_RELIEF=1 UAVX_ROTATE=1 UAVX_ROTKEEP=1 UAVX_EARLYSWAP=0 UAVX_SHADOW=180 UAVX_SHADOWMAX=300
r x3_rot_noes_bat60 UAVX_RELIEF=1 UAVX_ROTATE=1 UAVX_EARLYSWAP=0 UAVX_ROTBAT=60
echo ROUND3_DONE
