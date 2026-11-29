# skip hcr1 (pass credit rejected on seeds 0-19)
until grep -q "done hil1" round21b.out; do sleep 5; done
pkill -f "bash round21b.sh"; sleep 1; pkill -f "tag hcr1"; echo "skipped hcr1"
