cd /home/user/uavx-swarm-work/uavx_sim
V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
r(){ tag=$1; shift; [ -f results/org_categories_$tag.json ] && return; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds 10 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
r v1_sh120 UAVX_SHADOW=120 UAVX_SHADOWMAX=300
r v2_sh180 UAVX_SHADOW=180 UAVX_SHADOWMAX=300
r v3_checkin300 UAVX_CHECKIN=300
r v4_sh180_n9 UAVX_SHADOW=180 UAVX_SHADOWMAX=300 UAVX_N=9 UAVX_SPARES=2
r v5_alt26 UAVX_BASEALT=26
r v6_alt28 UAVX_BASEALT=28
r v7_sh180_alt26 UAVX_SHADOW=180 UAVX_SHADOWMAX=300 UAVX_BASEALT=26
echo ROUND1_DONE
