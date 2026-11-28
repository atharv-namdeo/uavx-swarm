cd /home/user/uavx-swarm-work/uavx_sim
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
r(){ tag=$1; shift; [ -f results/org_categories_$tag.json ] && return; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds 20 --seed0 20 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
r u1_norotate_s20
r u2_linger5_s20 UAVX_LINGER=5
r u0_orig_s20 UAVX_BASEALT=22 UAVX_EARLYSWAP=250 UAVX_RELIEF=0 UAVX_CIRC=0 UAVX_RETASK=0 UAVX_ABORT=300 UAVX_PDEADLINE=0 UAVX_MULEFIX=0
echo ROUND12_DONE
