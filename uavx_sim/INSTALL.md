# Stage 2 installation and organiser run

The old Stage 1 Webots installation notes are preserved in [README_stage1_webots.md](README_stage1_webots.md) for historical reference only.

Follow [docs/ORGANISER_RUN.md](docs/ORGANISER_RUN.md) for the Stage 2 procedure: clone this repository and the organisers' `meity_grand_challenge` repository side by side, start the organisers' Docker container with this folder mounted at `/ace`, prepare the eight-vehicle forest-rescue scenario, run `/ace/run_ace_swarm.sh`, then pack the run with `uavsim down`.

For panel controls at port 8765, read [docs/OPERATOR_GUIDE.md](docs/OPERATOR_GUIDE.md). For implementation details and safety evidence, read [docs/GAZEBO.md](docs/GAZEBO.md).

**Important:** the previously recorded full eight-UAV mission did not satisfy the 20 m separation rule or the team's 10% landing reserve. A new clean full mission and passing results audit are required before claiming operational safety.
