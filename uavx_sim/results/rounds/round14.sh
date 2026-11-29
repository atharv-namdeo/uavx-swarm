V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
cd /home/user/uavx-swarm-work/uavx_sim
r(){ tag=$1; shift; [ -f results/org_categories_$tag.json ] && return; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds 20 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
r n0_spares0 UAVX_SPARES=0
r n1_rotate UAVX_ROTATE=1
r n2_proof120 UAVX_SHADOWPROOF=120
r n3_sh180_proof120 UAVX_SHADOW=180 UAVX_SHADOWMAX=300 UAVX_SHADOWPROOF=120
echo ROUND14_DONE
