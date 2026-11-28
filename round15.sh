V=/tmp/claude-0/-home-user/16c4a180-a225-5315-8e13-e30b6cb66c0e/scratchpad/venv_swarm/bin
r(){ dir=$1; tag=$2; seed0=$3; shift 3; cd $dir/uavx_sim; [ -f results/org_categories_$tag.json ] && return; env UAVX_JOBS=4 "$@" $V/python tools/org_categories.py --seeds 20 --seed0 $seed0 --tag $tag > results/log_$tag.txt 2>&1; echo "done $tag"; }
TF=/home/user/uavx-team-final; MG=/home/user/uavx-swarm-work
r $MG h0_merged 20
r $MG h1_merged_noshadow 20 UAVX_SHADOW=0
r $TF hf_team_final 20
echo ROUND15_DONE
